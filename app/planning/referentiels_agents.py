from functools import wraps

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import OperationalError
from django.db.models import Exists, OuterRef
from django.forms import modelform_factory
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from .autorisations import exiger_gestion_referentiel
from .galons import GALONS
from .models import Grade
from .referentiels import ConfirmationStatutForm, filtrer_catalogue
from .services.referentiels_agents import (
    REFERENTIELS, ConflitReferentiel, appliquer_operation, enregistrer_element, references, suppression_protegee,
)
from .services.statuts_disponibilite import OPERATIONS_STATUT


def contexte_catalogue(request, catalogue, action="view"):
    if catalogue not in REFERENTIELS:
        raise Http404
    modele, champs, titre = REFERENTIELS[catalogue]
    nom = modele._meta.model_name
    exiger_gestion_referentiel(request.user, nom, action)
    contexte = {
        "catalogue": catalogue, "titre_catalogue": titre,
        "ajout_autorise": request.user.has_perm(f"planning.add_{nom}"),
        "modification_autorisee": request.user.has_perm(f"planning.change_{nom}"),
        "suppression_autorisee": request.user.has_perm(f"planning.delete_{nom}"),
    }
    return modele, champs, contexte


def fabriquer_formulaire(modele, champs, objet, donnees):
    champs = tuple(champ for champ in champs if not (objet and champ == "code"))

    class Formulaire(forms.ModelForm):
        version = forms.UUIDField(widget=forms.HiddenInput, required=objet is not None)
        confirmer = forms.BooleanField(
            label="Appliquer les modifications aux agents concernés.", required=False,
        )

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            if modele is Grade:
                self.fields["galon"] = forms.ChoiceField(
                    choices=[("", "Aucun galon"), *GALONS.items()], required=False,
                    label="Galon", widget=forms.RadioSelect,
                )
                if objet and objet.galon and objet.galon not in GALONS:
                    self.fields["galon"].choices += [("conserver", "Conserver le galon existant")]
                    self.initial["galon"] = "conserver"

    classe = modelform_factory(
        modele, form=Formulaire, fields=champs,
        widgets={"description": forms.Textarea(attrs={"rows": 3})},
    )
    return classe(donnees, instance=objet, initial={"version": objet.version} if objet else None)


def echec_formulaire(formulaire, executer):
    try:
        executer()
    except ConflitReferentiel as erreur:
        formulaire.add_error(None, erreur)
        return 409
    except ValidationError as erreur:
        formulaire.add_error(None, erreur)
        return 200
    except OperationalError:
        formulaire.add_error(None, "Le catalogue est temporairement indisponible. Réessayez.")
        return 503
    return None


def repondre_si_catalogue_indisponible(vue):
    @wraps(vue)
    def appeler(*args, **kwargs):
        try:
            return vue(*args, **kwargs)
        except OperationalError:
            return HttpResponse(
                "Le catalogue est temporairement indisponible. Réessayez.",
                status=503, headers={"Retry-After": "5"}, content_type="text/plain; charset=utf-8",
            )
    return appeler


@login_required
@never_cache
@require_safe
@repondre_si_catalogue_indisponible
def liste(request, catalogue):
    modele, champs, contexte = contexte_catalogue(request, catalogue)
    objets, filtres = filtrer_catalogue(
        request, modele.objects.annotate(utilise=Exists(references(modele, OuterRef("pk")))),
        tuple(champ for champ in ("code", "nom", "description", "categorie") if champ in champs),
    )
    for objet in objets:
        objet.motif_suppression = suppression_protegee(objet, objet.utilise)
    return render(request, "planning/catalogue_agents.html", {**contexte, "objets": objets, "filtres": filtres})


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
@repondre_si_catalogue_indisponible
def formulaire(request, catalogue, pk=None):
    modele, champs, contexte = contexte_catalogue(request, catalogue, "add" if pk is None else "change")
    objet = get_object_or_404(modele, pk=pk) if pk is not None else None
    ancien_galon = objet.galon if isinstance(objet, Grade) else ""
    form = fabriquer_formulaire(modele, champs, objet, request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        if form.cleaned_data.get("galon") == "conserver":
            form.cleaned_data["galon"] = ancien_galon
        code = echec_formulaire(form, lambda: enregistrer_element(
            auteur_id=request.user.pk, catalogue=catalogue, pk=pk, donnees=form.cleaned_data,
            version=form.cleaned_data["version"], confirmer=form.cleaned_data["confirmer"],
        ))
        if code is None:
            messages.success(request, "Élément enregistré.")
            return redirect("liste_referentiel_agents", catalogue=catalogue)
    else:
        code = 200
    return render(request, "planning/formulaire_referentiel_agents.html", {
        **contexte, "formulaire": form, "objet": objet,
        "utilise": objet is not None and references(modele, pk).exists(),
    }, status=code)


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
@repondre_si_catalogue_indisponible
def operation(request, catalogue, pk, operation):
    if operation not in OPERATIONS_STATUT:
        raise Http404
    modele, _, contexte = contexte_catalogue(request, catalogue, OPERATIONS_STATUT[operation])
    objet = get_object_or_404(modele, pk=pk)
    form = ConfirmationStatutForm(
        request.POST if request.method == "POST" else None, initial={"version": objet.version},
    )
    if request.method == "POST" and form.is_valid():
        code = echec_formulaire(form, lambda: appliquer_operation(
            auteur_id=request.user.pk, catalogue=catalogue, pk=pk, operation=operation,
            version=form.cleaned_data["version"], confirmer=form.cleaned_data["confirmer"],
        ))
        if code is None:
            messages.success(request, "Opération enregistrée.")
            return redirect("liste_referentiel_agents", catalogue=catalogue)
    else:
        code = 200
    utilise = references(modele, pk).exists()
    return render(request, "planning/operation_referentiel_agents.html", {
        **contexte, "formulaire": form, "objet": objet, "operation": operation, "utilise": utilise,
        "motif_suppression": suppression_protegee(objet, utilise) if operation == "supprimer" else "",
    }, status=code)
