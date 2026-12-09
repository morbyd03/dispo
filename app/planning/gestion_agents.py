import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import Prefetch
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.urls import reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.http import urlencode
from django.views.decorators.cache import never_cache
from django.views.decorators.vary import vary_on_headers
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from django.views.decorators.http import require_http_methods, require_POST

from . import catalogue_habilitations as cat
from .autorisations import (
    habilitations_requete,
    exiger_cible_operationnelle, exiger_permission, exiger_gestion_compte,
    peut_consulter_annuaire, profils_visibles_annuaire,
)
from .filtres_agents import FiltresAnnuaireForm, TRIS_AGENTS
from .models import FonctionAgent, ProfilAgent
from .edition_fiches import edition_fiche
from .fiches_agents import afficher_fiche, coordonnees_annuaire, droit_courriel, lire_fiche, rubrique_matrice, url_fiche
from .formulaires_agents import AgentForm
from .formulaires_securite import DefinitionMotDePasseForm
from .securite_sessions import actualiser_utilisateur_session
from .securite_vues import reponse_conflit_securite
from .services.mots_de_passe import preparer_mot_de_passe_agent, preparer_definition_mot_de_passe
from .services.securite import changement_mot_de_passe_requis
from .services.agents import (
    creer_agent,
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


@login_required
@never_cache
@require_http_methods(["GET", "HEAD"])
@vary_on_headers("X-Dispo-Resultats")
def liste_agents(request):
    droits = habilitations_requete(request)
    acces_administratif = cat.CONSULTER in droits
    acces_qualifications = cat.CONSULTER_QUALIFICATIONS in droits
    if not peut_consulter_annuaire(request.user, droits=droits):
        raise PermissionDenied("Accès interdit.")

    filtres = FiltresAnnuaireForm(
        request.GET, avec_statut=acces_administratif,
        avec_desactives=acces_administratif or acces_qualifications,
    )
    selection = (
        profils_visibles_annuaire(droits)
        .select_related("utilisateur", "grade")
        .only("photo", "telephone", "utilisateur__username", "utilisateur__first_name",
              "utilisateur__last_name", "utilisateur__email", "utilisateur__is_active",
              "grade__nom", "grade__galon")
        .prefetch_related(Prefetch("fonctions", queryset=FonctionAgent.objects.only("nom", "active")))
    )
    if acces_administratif:
        selection = selection.annotate(etat_annuaire=TRIS_AGENTS["statut"])
    profils = list(filtres.filtrer(coordonnees_annuaire(selection, droits)))

    retour = "?" + urlencode({"retour": filtres.retour()})
    for profil in profils:
        if profil.utilisateur_id == request.user.pk:
            chemin = reverse("mon_profil")
        else:
            chemin = reverse("modifier_agent", args=[profil.pk])
        profil.url_annuaire = chemin + retour

    contexte = {
        "profils": profils,
        "filtres": filtres,
        "acces_administratif": acces_administratif,
        "peut_ajouter": cat.CREER in droits,
        "retour_annuaire": retour,
    }
    if request.headers.get("X-Dispo-Resultats") == "1":
        reponse = HttpResponse(render_to_string("planning/_resultats_annuaire.html", contexte))
        reponse["X-Dispo-Resultats"] = "1"
        return reponse
    return render(request, "planning/gestion_agents.html", contexte)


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
@require_http_methods(["GET", "HEAD", "POST"])
def modifier_agent(request, pk):
    droits = habilitations_requete(request)
    if (
        request.method in {"GET", "HEAD"} and cat.HISTORIQUE_DISPONIBILITES in droits
        and not {cat.CONSULTER, cat.CONSULTER_QUALIFICATIONS}.intersection(droits)
    ):
        cible = ProfilAgent.objects.select_related("utilisateur").filter(pk=pk, utilisateur__is_active=False).first()
        if cible is not None:
            exiger_cible_operationnelle(cible.utilisateur)
            return render(request, "planning/fiche_historique_disponibilites.html", {"profil": cible})
    profil = lire_fiche(request, pk, droits=droits)
    edition = request.GET.get("edition")
    personnel = request.user.pk == profil.utilisateur_id
    if personnel and request.method != "POST":
        edition = edition if edition in {"identite", "fonctions", "qualifications", "habilitations"} else None
        rubrique = rubrique_matrice(request)
        return redirect(url_fiche(request, profil, rubrique=edition or (rubrique if rubrique != "identite" else None),
                                  edition=edition))
    if request.method == "POST" or edition in {"identite", "fonctions"}:
        return edition_fiche(request, profil, rubrique=edition or "identite", personnel=personnel)
    return afficher_fiche(request, profil, droits=droits, rubrique=rubrique_matrice(request))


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
        return redirect(url_fiche(request, profil, rubrique="compte-securite"))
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
        return redirect(url_fiche(request, profil, rubrique="compte-securite"))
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

    return redirect(url_fiche(request, profil, rubrique="compte-securite"))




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
            "retour_fiche": url_fiche(request, profil, rubrique="compte-securite"),
        },
    )


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def qualifications_agent(request, pk):
    from .autorisations import peut_gerer_qualifications

    droits = habilitations_requete(request)
    if not peut_gerer_qualifications(request.user, droits=droits):
        raise PermissionDenied("Accès interdit.")
    profil = lire_fiche(request, pk, droits=droits)
    personnel = request.user.pk == profil.utilisateur_id
    if personnel and request.method == "GET":
        return redirect(url_fiche(request, profil, rubrique="qualifications", edition="qualifications"))
    return edition_fiche(request, profil, rubrique="qualifications", personnel=personnel)
