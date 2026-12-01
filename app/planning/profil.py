from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .securite_vues import ChangementMotDePasseSecurise
from django.core.exceptions import ValidationError
from django.db import OperationalError
from django.http import FileResponse
from django.templatetags.static import static
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from . import catalogue_habilitations as cat
from .autorisations import (
    est_superutilisateur,
    ADMINISTRATION, habilitations_requete,
    peut_gerer_qualifications,
    exiger_cible_operationnelle,
    exiger_permission,
)
from .demandes_profil import CONFLIT, Nature, presenter_demandes
from .formulaires_profil import PhotoPersonnelleForm, TelephonePersonnelForm
from .models import DemandeProfil, ProfilAgent
from .services.profil import charger_profil_personnel, chemin_photo, modifier_photo, modifier_telephone
from .qualifications import etat_validite_competence


@login_required
@never_cache
@require_http_methods(["GET"])
def mon_profil(request):
    return afficher_profil(request)


def afficher_profil(request, *, telephone=None, photo=None):
    agent = request.user
    droits = habilitations_requete(request)

    profil = (
        ProfilAgent.objects
        .select_related("grade")
        .prefetch_related("fonctions")
        .filter(utilisateur=agent)
        .first()
    )

    if est_superutilisateur(agent):
        role = "Superutilisateur"
    elif ADMINISTRATION in droits:
        role = "Administrateur Dispo"
    elif peut_gerer_qualifications(agent, droits=droits):
        role = "Gestionnaire des qualifications"
    elif profil is not None:
        role = "Agent"
    else:
        role = "Compte sans profil opérationnel"

    from .habilitations import lignes_provenance

    competences = []

    if profil is not None:
        aujourd_hui = timezone.localdate()

        competences = list(
            profil.attributions_competences
            .select_related("competence__categorie")
            .order_by("competence__nom")
        )

        libelles = {
            "archivee": "Archivée",
            "future": "À venir",
            "expiree": "Expirée",
            "valide": "Valide",
        }

        for attribution in competences:
            attribution.etat_validite = libelles[
                etat_validite_competence(
                    attribution,
                    aujourd_hui,
                )
            ]

    return render(
        request,
        "planning/mon_profil.html",
        {
            "agent": agent,
            "profil": profil,
            "role": role, "habilitations": lignes_provenance(agent, droits=droits),
            "droits_communs": cat.DROITS_COMMUNS if profil else (),
            "competences": competences,
            "telephone_form": telephone if telephone is not None else TelephonePersonnelForm(
                initial={"telephone": profil.telephone} if profil else None,
            ),
            "photo_form": photo if photo is not None else PhotoPersonnelleForm(),
            "edition_demandes": profil is not None and not agent.is_staff and not agent.is_superuser,
            "demandes": presenter_demandes(DemandeProfil.objects.filter(demandeur=agent)),
            "natures": Nature.choices,
        },
    )


@login_required
@never_cache
@require_POST
def telephone_personnel(request):
    charger_profil_personnel(request.user.pk)
    formulaire = TelephonePersonnelForm(request.POST)
    if formulaire.is_valid():
        try:
            modifier_telephone(request.user.pk, formulaire.cleaned_data["telephone"])
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
        except OperationalError:
            formulaire.add_error(None, CONFLIT)
        else:
            messages.success(request, "Téléphone enregistré.")
            return redirect("mon_profil")
    return afficher_profil(request, telephone=formulaire)


@login_required
@never_cache
@require_POST
def photo_personnelle(request):
    charger_profil_personnel(request.user.pk)
    formulaire = PhotoPersonnelleForm(request.POST, request.FILES)
    supprimer = request.POST.get("action") == "supprimer" and not request.FILES
    if supprimer or formulaire.is_valid():
        try:
            modifier_photo(request.user.pk, None if supprimer else formulaire.cleaned_data["photo"])
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
        except (OperationalError, OSError):
            formulaire.add_error(None, "La photo n’a pas pu être enregistrée. Réessayez.")
        else:
            messages.success(request, "Photo supprimée." if supprimer else "Photo enregistrée.")
            return redirect("mon_profil")
    return afficher_profil(request, photo=formulaire)


@login_required
@never_cache
@require_http_methods(["GET", "HEAD"])
def consulter_photo(request, pk=None):
    if pk is None:
        _, profil = charger_profil_personnel(request.user.pk)
    else:
        profil = get_object_or_404(ProfilAgent.objects.select_related("utilisateur"), pk=pk)
        exiger_cible_operationnelle(profil.utilisateur)
        exiger_permission(request.user, cat.CONSULTER)

    chemin = chemin_photo(profil.photo)
    if chemin is not None:
        try:
            return FileResponse(chemin.open("rb"), content_type="image/jpeg")
        except OSError:
            pass
    return redirect(static("planning/avatar.svg"))


class ChangerMotDePasse(ChangementMotDePasseSecurise):
    template_name = "planning/changer_mot_de_passe.html"
    success_url = reverse_lazy("mon_profil")

    def form_valid(self, form):
        reponse = super().form_valid(form)

        messages.success(
            self.request,
            "Votre mot de passe a été modifié avec succès."
        )

        return reponse
