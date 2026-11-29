import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import OperationalError, transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from django.views.decorators.http import require_http_methods, require_POST

from .autorisations import (
    peut_consulter_gestion_agents,
    peut_gerer_qualifications,
    est_administrateur_dispo,
    exiger_administrateur_dispo,
    exiger_permission,
    exiger_gestion_compte,
)
from .filtres_agents import FiltresAgentsForm
from .models import ProfilAgent
from .formulaires_agents import AgentForm, AgentModificationForm
from .formulaires_securite import DefinitionMotDePasseForm
from .identites import comptes_par_email
from .limitations_securite import reserver_courriel
from .securite_jetons import generateur_jetons_compte
from .securite_sessions import actualiser_utilisateur_session
from .securite_vues import reponse_conflit_securite
from .services.mots_de_passe import definir_mot_de_passe_agent, preparer_definition_mot_de_passe
from .services.securite import changement_mot_de_passe_requis
from .services.agents import (
    creer_agent,
    modifier_agent as modifier_profil_agent,
    modifier_statut_agent,
)
from .activation_agents import (
    envoyer_activation_agent,
    envoyer_reinitialisation_agent,
)


logger = logging.getLogger(__name__)


def verifier_acces_gestion(utilisateur, permission):
    exiger_administrateur_dispo(utilisateur)
    exiger_permission(utilisateur, permission)


def obtenir_profil_modifiable(request, pk):
    verifier_acces_gestion(
        request.user, "auth.change_user"
    )

    profil = get_object_or_404(
        ProfilAgent.objects.select_related(
            "utilisateur", "grade"
        ),
        pk=pk,
    )

    exiger_gestion_compte(
        request.user, profil.utilisateur
    )

    return profil


@login_required
def liste_agents(request):
    acces_administratif = peut_consulter_gestion_agents(
        request.user
    )

    acces_qualifications = peut_gerer_qualifications(
        request.user
    )

    if not acces_administratif and not acces_qualifications:
        raise PermissionDenied("Accès interdit.")

    filtres = FiltresAgentsForm(request.GET)
    profils = list(filtres.filtrer(
        ProfilAgent.objects
        .select_related("utilisateur", "grade")
        .prefetch_related(
            "fonctions",
            "attributions_competences__competence",
        )
    ))

    peut_modifier = (
        acces_administratif
        and request.user.has_perm("auth.change_user")
    )

    from .services.competences import verifier_cible_qualification

    for profil in profils:
        profil.qualifications_autorisees = False

        if acces_qualifications:
            try:
                verifier_cible_qualification(
                    request.user,
                    profil,
                )
            except PermissionDenied:
                pass
            else:
                profil.qualifications_autorisees = True

        profil.modification_autorisee = False

        if peut_modifier:
            try:
                exiger_gestion_compte(
                    request.user,
                    profil.utilisateur,
                )
            except PermissionDenied:
                pass
            else:
                profil.modification_autorisee = True

    return render(
        request,
        "planning/gestion_agents.html",
        {
            "profils": profils,
            "filtres": filtres,
            "acces_qualifications": acces_qualifications,
            "acces_administratif": acces_administratif,
            "peut_ajouter": (
                est_administrateur_dispo(request.user)
                and request.user.has_perm("auth.add_user")
            ),
        },
    )


@login_required
def ajouter_agent(request):
    verifier_acces_gestion(
        request.user, "auth.add_user"
    )

    if request.method == "POST":
        formulaire = AgentForm(request.POST)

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
        formulaire = AgentForm()

    return render(
        request,
        "planning/ajouter_agent.html",
        {"formulaire": formulaire},
    )


@login_required
def modifier_agent(request, pk):
    profil = obtenir_profil_modifiable(request, pk)

    if request.method == "POST":
        formulaire = AgentModificationForm(
            request.POST,
            profil=profil,
        )

        if formulaire.is_valid():
            try:
                with transaction.atomic():
                    modifier_profil_agent(
                        auteur_id=request.user.pk,
                        profil_id=profil.pk,
                        **formulaire.donnees_profil(),
                    )

                    modifier_statut_agent(
                        auteur_id=request.user.pk,
                        profil_id=profil.pk,
                        actif=formulaire.cleaned_data["actif"],
                    )

            except ValidationError as erreur:
                formulaire.add_error(None, erreur)
            else:
                messages.success(
                    request,
                    "Les informations de l'agent ont été modifiées.",
                )

                return redirect("liste_agents")
    else:
        formulaire = AgentModificationForm(
            profil=profil,
        )

    return render(
        request,
        "planning/modifier_agent.html",
        {
            "formulaire": formulaire,
            "profil": profil,
            "agent": profil.utilisateur,
        },
    )


@sensitive_variables("jeton")
@never_cache
@login_required
@require_POST
def reinitialiser_agent(request, pk):
    try:
        with transaction.atomic():
            if not actualiser_utilisateur_session(request):
                return redirect("login")
            profil = obtenir_profil_modifiable(request, pk)
            agent = profil.utilisateur
            if (not agent.is_active or not agent.email or
                list(comptes_par_email(agent.email).values_list("pk", flat=True)[:2]) != [agent.pk]):
                messages.error(request, "Ce compte ne peut pas recevoir de lien par e-mail.")
                return redirect("modifier_agent", pk=profil.pk)
            if not reserver_courriel(request, agent.pk, request.user.pk, maintenant=timezone.now()):
                messages.error(request, "Limite d’envoi atteinte. Réessayez dans quelques minutes.")
                return redirect("modifier_agent", pk=profil.pk)
            jeton = generateur_jetons_compte.make_token(agent)
    except OperationalError:
        return reponse_conflit_securite()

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




@sensitive_post_parameters()
@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def definir_mot_de_passe(request, pk):
    profil = obtenir_profil_modifiable(request, pk)
    if request.method == "POST":
        try:
            with transaction.atomic():
                if not actualiser_utilisateur_session(request):
                    return redirect("login")
                profil = obtenir_profil_modifiable(request, pk)
                formulaire = DefinitionMotDePasseForm(profil.utilisateur, request.POST)
                if formulaire.is_valid():
                    try:
                        definir_mot_de_passe_agent(request.user, profil, formulaire.cleaned_data)
                    except ValidationError as erreur:
                        formulaire.add_error(None, erreur)
                    else:
                        messages.success(request, "Le mot de passe de l’agent a été défini.")
                        return redirect("modifier_agent", pk=profil.pk)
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
def qualifications_agent(request, pk):
    from django.db import OperationalError

    from .formulaires_agents import QualificationsAgentForm
    from .services.competences import (
        empreinte_qualifications,
        verifier_empreinte_qualifications,
        verifier_cible_qualification,
        appliquer_modifications_collectives,
    )

    if not peut_gerer_qualifications(request.user):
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
                validateur=request.user,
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
                .select_related("competence")
            ),
        },
    )


@login_required
def droits_agent(request, pk):
    from django.db import OperationalError

    from .autorisations import exiger_superutilisateur
    from .formulaires_agents import DroitsAgentForm
    from .services.droits import (
        preparer_confirmation_droits,
        confirmer_modification_droits,
    )

    exiger_superutilisateur(request.user)

    profil = obtenir_profil_modifiable(request, pk)

    if request.method == "POST":
        jeton = request.POST.get("jeton", "")

        formulaire = DroitsAgentForm(
            request.POST,
            profil=profil,
        )

        if formulaire.is_valid():
            try:
                changement = confirmer_modification_droits(
                    auteur_id=request.user.pk,
                    profil_id=profil.pk,
                    jeton=jeton,
                    **formulaire.donnees_droits(),
                )

            except ValidationError as erreur:
                formulaire.add_error(None, erreur)

            except OperationalError:
                logger.exception(
                    "Conflit lors de la modification des droits"
                )

                formulaire.add_error(
                    None,
                    "Enregistrement impossible. "
                    "Rechargez la fiche avant de recommencer.",
                )

            else:
                if changement:
                    messages.success(
                        request,
                        "Les droits de l'agent ont été modifiés.",
                    )
                else:
                    messages.info(
                        request,
                        "Aucun changement de droits.",
                    )

                return redirect(
                    "droits_agent",
                    pk=profil.pk,
                )

    else:
        with transaction.atomic():
            profil.refresh_from_db()

            formulaire = DroitsAgentForm(
                profil=profil,
            )

            jeton = preparer_confirmation_droits(
                auteur_id=request.user.pk,
                profil=profil,
            )

    return render(
        request,
        "planning/droits_agent.html",
        {
            "profil": profil,
            "agent": profil.utilisateur,
            "formulaire": formulaire,
            "jeton": jeton,
        },
    )
