from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import OperationalError
from django.db.models import Exists, OuterRef, Q, Value
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from .autorisations import exiger_gestion_statuts
from .filtres_agents import CleAlphabetique
from .models import Disponibilite, StatutDisponibilite
from .services.statuts_disponibilite import (
    CHAMPS_STATUT, MESSAGE_IND, OPERATIONS_STATUT, ConflitStatut, appliquer_operation_statut, enregistrer_statut,
)


class ConfirmationStatutForm(forms.Form):
    version = forms.UUIDField(widget=forms.HiddenInput)
    confirmer = forms.BooleanField(label="Je confirme cette opération.", required=False)


class FiltresCatalogueForm(forms.Form):
    recherche = forms.CharField(label="Rechercher", required=False, max_length=150)
    etat = forms.ChoiceField(
        label="État", required=False,
        choices=(("", "Tous"), ("actifs", "Actifs"), ("archives", "Archivés")),
    )


def filtrer_catalogue(request, objets, champs, champ_actif="active"):
    formulaire = FiltresCatalogueForm(request.GET)
    if formulaire.is_valid():
        recherche = formulaire.cleaned_data["recherche"]
        if recherche:
            criteres = Q()
            for index, champ in enumerate(champs):
                alias = f"recherche_catalogue_{index}"
                objets = objets.alias(**{alias: CleAlphabetique(champ)})
                criteres |= Q(**{f"{alias}__contains": CleAlphabetique(Value(recherche))})
            objets = objets.filter(criteres)
        etat = formulaire.cleaned_data["etat"]
        if etat:
            objets = objets.filter(**{champ_actif: etat == "actifs"})
    return objets, formulaire


class StatutDisponibiliteForm(forms.ModelForm):
    version = forms.UUIDField(widget=forms.HiddenInput, required=False)
    confirmer = forms.BooleanField(
        label="Appliquer les modifications aux déclarations existantes.", required=False,
    )

    class Meta:
        model = StatutDisponibilite
        fields = CHAMPS_STATUT
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "couleur": forms.TextInput(attrs={"placeholder": "#RRGGBB"}),
        }
        labels = {"priorite": "Ordre"}
        help_texts = {
            "code": f"{StatutDisponibilite.LONGUEUR_CODE} caractères maximum.",
            "priorite": "Facultative. Définit l’ordre d’affichage.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["version"].required = True
            self.initial["version"] = self.instance.version
        if self.instance.est_systeme:
            for champ in CHAMPS_STATUT:
                if champ != "couleur":
                    del self.fields[champ]

    def clean(self):
        donnees = super().clean()
        if self.instance.est_systeme and self.data.keys() - {"couleur", "version", "confirmer", "csrfmiddlewaretoken"}:
            raise ValidationError(MESSAGE_IND)
        return donnees


@login_required
@never_cache
@require_safe
def liste_statuts_disponibilite(request):
    exiger_gestion_statuts(request.user)
    statuts = StatutDisponibilite.objects.annotate(
        utilise=Exists(Disponibilite.objects.filter(statut_id=OuterRef("pk"))),
    )
    statuts, filtres = filtrer_catalogue(
        request, statuts, ("code", "libelle", "description"), champ_actif="actif",
    )
    return render(request, "planning/statuts_disponibilite.html", {"statuts": statuts, "droit_statuts": True, "filtres": filtres})


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def formulaire_statut_disponibilite(request, pk=None):
    exiger_gestion_statuts(request.user, "add" if pk is None else "change")
    statut = None if pk is None else get_object_or_404(StatutDisponibilite, pk=pk)
    utilise = statut is not None and statut.declarations.exists()
    formulaire = StatutDisponibiliteForm(
        request.POST if request.method == "POST" else None, instance=statut,
    )
    code_http = 200
    if request.method == "POST" and formulaire.is_valid():
        try:
            enregistrer_statut(
                auteur_id=request.user.pk, statut_id=pk,
                donnees=formulaire.cleaned_data, version=formulaire.cleaned_data["version"],
                confirmer=formulaire.cleaned_data["confirmer"],
            )
        except ConflitStatut as erreur:
            code_http = 409
            formulaire.add_error(None, erreur)
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
            utilise = pk is not None and Disponibilite.objects.filter(statut_id=pk).exists()
        except OperationalError:
            code_http = 503
            formulaire.add_error(None, "Le catalogue est temporairement indisponible. Réessayez.")
        else:
            messages.success(request, "Statut enregistré.")
            return redirect("liste_statuts_disponibilite")

    return render(request, "planning/formulaire_statut_disponibilite.html", {
        "formulaire": formulaire, "modification": statut is not None, "utilise": utilise, "statut": statut,
    }, status=code_http)


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def operation_statut_disponibilite(request, pk, operation):
    if operation not in OPERATIONS_STATUT:
        raise Http404
    exiger_gestion_statuts(request.user, OPERATIONS_STATUT[operation])
    statut = get_object_or_404(StatutDisponibilite, pk=pk)
    if statut.est_systeme:
        raise PermissionDenied(MESSAGE_IND)
    formulaire = ConfirmationStatutForm(
        request.POST if request.method == "POST" else None, initial={"version": statut.version},
    )
    code_http = 200
    if request.method == "POST" and formulaire.is_valid():
        try:
            appliquer_operation_statut(
                auteur_id=request.user.pk, statut_id=pk, operation=operation,
                version=formulaire.cleaned_data["version"], confirmer=formulaire.cleaned_data["confirmer"],
            )
        except ConflitStatut as erreur:
            code_http = 409
            formulaire.add_error(None, erreur)
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
        except OperationalError:
            code_http = 503
            formulaire.add_error(None, "Le catalogue est temporairement indisponible. Réessayez.")
        else:
            messages.success(request, "Opération enregistrée.")
            return redirect("liste_statuts_disponibilite")

    return render(request, "planning/operation_statut_disponibilite.html", {
        "formulaire": formulaire, "statut": statut, "operation": operation,
        "suppression_interdite": operation == "supprimer" and (statut.deja_utilise is not False or statut.declarations.exists()),
        "decl_count": statut.declarations.count() if operation == "archiver" else None,
        "agents_count": statut.declarations.values("profil_id").distinct().count() if operation == "archiver" else None,
    }, status=code_http)
