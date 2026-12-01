import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import Prefetch
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from django.views.decorators.http import require_http_methods, require_POST

from . import catalogue_habilitations as cat
from .autorisations import (
    compte_privilegie, habilitations_requete, peut_gerer_fonctions, peut_gerer_qualifications,
    exiger_cible_operationnelle, exiger_permission, exiger_gestion_compte,
)
from .filtres_agents import FiltresAgentsForm
from .models import CompetenceAgent, ProfilAgent
from .formulaires_agents import AgentForm, AgentModificationForm
from .formulaires_securite import DefinitionMotDePasseForm
from .securite_sessions import actualiser_utilisateur_session
from .securite_vues import reponse_conflit_securite
from .services.mots_de_passe import preparer_mot_de_passe_agent, preparer_definition_mot_de_passe
from .services.securite import changement_mot_de_passe_requis
from .services.agents import (
    creer_agent,
    modifier_agent as modifier_profil_agent,
    verifier_gestion_statut,
)
from .activation_agents import (
    envoyer_activation_agent,
    envoyer_reinitialisation_agent,
)


logger = logging.getLogger(__name__)


def obtenir_fiche_agent(request, pk, *, droits=None):
    exiger_permission(request.user, cat.CONSULTER, droits=droits)
    profil = get_object_or_404(ProfilAgent.objects.select_related("utilisateur", "grade"), pk=pk)
    exiger_cible_operationnelle(profil.utilisateur)
    return profil


def autorise(service, *args, **kwargs):
    try:
        service(*args, **kwargs)
    except PermissionDenied:
        return False
    return True


def droit_courriel(agent):
    return cat.RECUPERATION if agent.has_usable_password() else cat.ACTIVATION


@login_required
@never_cache
def liste_agents(request):
    droits = habilitations_requete(request)
    acces_administratif = cat.CONSULTER in droits
    acces_qualifications = cat.CONSULTER_QUALIFICATIONS in droits
    peut_modifier_qualifications = peut_gerer_qualifications(request.user, droits=droits)

    if not acces_administratif and not acces_qualifications:
        raise PermissionDenied("Accès interdit.")

    filtres = FiltresAgentsForm(request.GET)
    profils = list(filtres.filtrer(
        ProfilAgent.objects
        .select_related("utilisateur", "grade")
        .filter(utilisateur__is_staff=False, utilisateur__is_superuser=False)
        .prefetch_related(
            "fonctions",
            Prefetch("attributions_competences", queryset=CompetenceAgent.objects.select_related("competence__categorie")),
        )
    ))

    for profil in profils:
        profil.qualifications_autorisees = peut_modifier_qualifications
        profil.modification_autorisee = acces_administratif

    return render(
        request,
        "planning/gestion_agents.html",
        {
            "profils": profils,
            "filtres": filtres,
            "acces_qualifications": acces_qualifications,
            "acces_administratif": acces_administratif,
            "peut_ajouter": cat.CREER in droits,
        },
    )


@login_required
def ajouter_agent(request):
    droits = habilitations_requete(request)
    exiger_permission(request.user, cat.CREER, droits=droits)

    if request.method == "POST":
        formulaire = AgentForm(request.POST, auteur=request.user, droits=droits)

        if formulaire.is_valid():
            try:
                creer_agent(
                    auteur_id=request.user.pk,
                    **formulaire.donnees_creation(),
                )
            except ValidationError as erreur:
                formulaire.add_error(None, erreur)
            else:
                messages.success(
                    request,
                    "Agent créé. Aucun e-mail d'activation "
                    "n'a été envoyé automatiquement.",
                )

                return redirect("liste_agents")
    else:
        formulaire = AgentForm(auteur=request.user, droits=droits)

    return render(
        request,
        "planning/ajouter_agent.html",
        {"formulaire": formulaire},
    )


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def modifier_agent(request, pk):
    droits = habilitations_requete(request)
    profil = obtenir_fiche_agent(request, pk, droits=droits)
    agent = profil.utilisateur
    peut_modifier = cat.MODIFIER in droits or peut_gerer_fonctions(request.user, droits=droits)
    if request.method == "POST":
        if not peut_modifier:
            raise PermissionDenied("Vous ne pouvez pas modifier cette fiche.")
        try:
            with transaction.atomic():
                if not actualiser_utilisateur_session(request):
                    return redirect("login")
                droits = habilitations_requete(request)
                profil = obtenir_fiche_agent(request, pk, droits=droits)
                agent = profil.utilisateur
                formulaire = AgentModificationForm(request.POST, profil=profil, auteur=request.user, droits=droits)
                if formulaire.is_valid():
                    modifier_profil_agent(
                        auteur_id=request.user.pk, profil_id=profil.pk,
                        **formulaire.donnees_profil(),
                    )
                    messages.success(request, "Les informations de l’agent ont été enregistrées.")
                    return redirect("liste_agents")
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
        except OperationalError:
            return reponse_conflit_securite()
    else:
        formulaire = AgentModificationForm(profil=profil, auteur=request.user, droits=droits)
    controles = {"droits": droits, "cible_protegee": compte_privilegie(agent)}
    return render(request, "planning/modifier_agent.html", {
        "formulaire": formulaire, "profil": profil, "agent": agent,
        "peut_modifier": peut_modifier,
        "peut_changer_statut": autorise(verifier_gestion_statut, request.user, agent, **controles),
        "peut_definir_mot_de_passe": autorise(exiger_gestion_compte, request.user, agent, cat.MOT_DE_PASSE, **controles),
        "peut_envoyer_lien": autorise(exiger_gestion_compte, request.user, agent, droit_courriel(agent), **controles),
        "peut_revoquer": autorise(exiger_gestion_compte, request.user, agent, cat.REVOCATION, **controles),
    })


@login_required
@never_cache
@require_POST
def securite_agent(request, pk, action):
    profil = obtenir_fiche_agent(request, pk)
    agent = profil.utilisateur
    if action == "statut":
        verifier_gestion_statut(request.user, agent)
    elif action == "sessions":
        exiger_gestion_compte(request.user, agent, cat.REVOCATION)
    else:
        raise PermissionDenied
    from .habilitations import preparer
    try:
        return preparer(request, {"type": action, "agent": profil.pk, "actif": not agent.is_active})
    except ValidationError as erreur:
        messages.error(request, " ".join(erreur.messages))
        return redirect("modifier_agent", pk=pk)
    except (IntegrityError, OperationalError):
        return reponse_conflit_securite()


@never_cache
@login_required
@require_POST
def reinitialiser_agent(request, pk):
    profil = obtenir_fiche_agent(request, pk)
    agent = profil.utilisateur
    exiger_gestion_compte(request.user, agent, droit_courriel(agent))
    from .habilitations import preparer
    try:
        return preparer(request, {"type": "courriel", "agent": profil.pk})
    except ValidationError as erreur:
        messages.error(request, " ".join(erreur.messages))
        return redirect("modifier_agent", pk=pk)
    except OperationalError:
        return reponse_conflit_securite()


@sensitive_variables("jeton")
def envoyer_lien_prepare(request, profil, jeton):
    agent = profil.utilisateur
    try:
        if agent.has_usable_password():
            resultat = envoyer_reinitialisation_agent(
                agent, jeton=jeton,
            )
            nature = "réinitialisation"
        else:
            resultat = envoyer_activation_agent(
                agent, jeton=jeton,
            )
            nature = "activation"

        if resultat == 1:
            messages.success(
                request,
                f"E-mail de {nature} envoyé.",
            )
        else:
            messages.error(
                request,
                "Aucun e-mail envoyé.",
            )

    except Exception:
        logger.error(
            "Echec de l'envoi du courriel pour le profil %s",
            profil.pk,
        )

        messages.error(
            request,
            "Impossible d'envoyer l'e-mail.",
        )

    return redirect("modifier_agent", pk=profil.pk)




@sensitive_variables("brouillon", "formulaire")
@sensitive_post_parameters()
@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def definir_mot_de_passe(request, pk):
    profil = obtenir_fiche_agent(request, pk)
    exiger_gestion_compte(request.user, profil.utilisateur, cat.MOT_DE_PASSE)
    if request.method == "POST":
        try:
            with transaction.atomic():
                if not actualiser_utilisateur_session(request):
                    return redirect("login")
                profil = obtenir_fiche_agent(request, pk)
                exiger_gestion_compte(request.user, profil.utilisateur, cat.MOT_DE_PASSE)
                formulaire = DefinitionMotDePasseForm(profil.utilisateur, request.POST)
                if formulaire.is_valid():
                    try:
                        from .habilitations import afficher_apercu

                        brouillon, apercu = preparer_mot_de_passe_agent(request.user, profil, formulaire.cleaned_data)
                        return afficher_apercu(request, brouillon, apercu)
                    except ValidationError as erreur:
                        formulaire.add_error(None, erreur)

        except OperationalError:
            return reponse_conflit_securite()
    else:
        formulaire = DefinitionMotDePasseForm(
            profil.utilisateur,
            initial={"confirmation": preparer_definition_mot_de_passe(request.user, profil)},
        )
    return render(
        request, "planning/definir_mot_de_passe.html",
        {
            "form": formulaire,
            "agent": profil.utilisateur,
            "profil": profil,
            "changement_requis": changement_mot_de_passe_requis(profil.utilisateur_id),
        },
    )


@login_required
@never_cache
def qualifications_agent(request, pk):
    from django.db import OperationalError

    from .formulaires_agents import QualificationsAgentForm
    from .services.competences import (
        empreinte_qualifications,
        verifier_empreinte_qualifications,
        verifier_cible_qualification,
        appliquer_modifications_collectives,
    )

    droits = habilitations_requete(request)
    if not peut_gerer_qualifications(request.user, droits=droits):
        raise PermissionDenied("Accès interdit.")

    profil = get_object_or_404(
        ProfilAgent.objects.select_related(
            "utilisateur", "grade"
        ),
        pk=pk,
    )

    verifier_cible_qualification(
        request.user, profil
    )

    if request.method == "POST":
        empreinte = request.POST.get("empreinte", "")

        formulaire = QualificationsAgentForm(
            request.POST,
            profil=profil,
            validateur=request.user,
        )

        try:
            with transaction.atomic():
                if not actualiser_utilisateur_session(request):
                    return redirect("login")
                verifier_empreinte_qualifications(
                    profil, empreinte
                )

                formulaire = QualificationsAgentForm(
                    request.POST,
                    profil=profil,
                    validateur=request.user,
                )

                if formulaire.is_valid():
                    operations = formulaire.operations()

                    if operations:
                        appliquer_modifications_collectives(
                            operations=operations,
                            validateur_id=request.user.pk,
                            confirmation_personnelle=request.POST.get("confirmation_personnelle") == "oui",
                        )

                    messages.success(
                        request,
                        "Les qualifications ont été enregistrées.",
                    )

                    return redirect(
                        "qualifications_agent",
                        pk=profil.pk,
                    )

        except ValidationError as erreur:
            formulaire.add_error(None, erreur)

        except OperationalError:
            logger.exception(
                "Conflit lors de la modification des qualifications"
            )

            formulaire.add_error(
                None,
                "Enregistrement impossible. Rechargez "
                "la fiche avant de recommencer.",
            )

    else:
        with transaction.atomic():
            empreinte = empreinte_qualifications(profil)

            formulaire = QualificationsAgentForm(
                profil=profil,
                validateur=request.user, droits=droits,
            )

    return render(
        request,
        "planning/qualifications_agent.html",
        {
            "profil": profil,
            "agent": profil.utilisateur,
            "formulaire": formulaire,
            "empreinte": empreinte,
            "qualifications_inactives": (
                profil.attributions_competences
                .filter(competence__active=False)
                .select_related("competence__categorie")
            ),
        },
    )
