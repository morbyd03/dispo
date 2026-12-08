"""Parcours de préparation et de confirmation des modifications individuelles."""
from uuid import UUID

from django.contrib import messages
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, OperationalError, transaction
from django.shortcuts import redirect

from . import catalogue_habilitations as cat
from .autorisations import habilitations_requete, peut_gerer_fonctions, peut_gerer_qualifications
from .fiches_agents import afficher_fiche, lire_fiche, url_fiche
from .models import JournalAction
from .formulaires_agents import FonctionsAgentForm, IdentiteAgentForm, QualificationsAgentForm
from .securite_sessions import actualiser_utilisateur_session
from .securite_vues import reponse_conflit_securite
from .services import fonctions_collectives, qualifications_collectives
from .services.agents import modifier_agent
from .services.competences import empreinte_qualifications, verifier_empreinte_qualifications
from .services.droits import empreinte
from .services.securite import verifier_protection_confirmations


SEL_IDENTITE = "dispo.fiche.identite"
SEL_LOT = "dispo.fiche.lot"
DUREE_CONFIRMATION = qualifications_collectives.DUREE_PREVISUALISATION
MODIFICATION_OBSOLETE = "Les données ont changé ou la confirmation a expiré. Rechargez la fiche."


def lire_preuve(preuve, sel):
    try:
        return signing.loads(preuve, salt=sel, max_age=DUREE_CONFIRMATION)
    except signing.BadSignature as erreur:
        raise ValidationError(MODIFICATION_OBSOLETE) from erreur


def etat_identite(request, profil):
    agent = profil.utilisateur
    # Inclure le journal des mutations pour détecter un retour aux anciennes valeurs.
    revision = JournalAction.objects.filter(
        type_objet=profil._meta.label_lower,
        objet_id=profil.pk,
        action__in=("agent.modifier", "agent.identite_validee", "profil.telephone", "agent.activer", "agent.desactiver"),
    ).order_by("-pk").values_list("pk", flat=True).first()
    return empreinte([
        revision, request.user.pk, request.session.session_key, profil.pk, agent.pk, agent.is_active,
        agent.username, agent.first_name, agent.last_name, profil.grade_id,
        profil.grade.version if profil.grade else None, profil.telephone,
    ])


def verifier_edition(rubrique, auteur, droits):
    autorisations = {
        "identite": cat.MODIFIER in droits,
        "fonctions": peut_gerer_fonctions(auteur, droits=droits),
        "qualifications": peut_gerer_qualifications(auteur, droits=droits),
    }
    if not autorisations.get(rubrique):
        raise PermissionDenied("Vous ne pouvez pas modifier cette rubrique.")


def edition_fiche(request, profil, *, rubrique, personnel=False, telephone=None):
    droits = habilitations_requete(request)
    verifier_edition(rubrique, request.user, droits)
    if request.method == "POST" and telephone is None:
        try:
            with transaction.atomic():
                if not actualiser_utilisateur_session(request):
                    return redirect("login")
                droits = habilitations_requete(request)
                verifier_edition(rubrique, request.user, droits)
                profil = lire_fiche(request, profil.pk, droits=droits)
                if personnel and request.user.pk != profil.utilisateur_id:
                    raise PermissionDenied
                return traiter_edition(request, profil, rubrique, personnel, droits)
        except (IntegrityError, OperationalError):
            return reponse_conflit_securite()

    if rubrique == "identite":
        formulaire = IdentiteAgentForm(profil=profil, personnel=personnel)
        initial = signing.dumps(etat_identite(request, profil), salt=SEL_IDENTITE)
    elif rubrique == "fonctions":
        formulaire = FonctionsAgentForm(profil=profil, droits=droits)
        initial = None
    else:
        formulaire = QualificationsAgentForm(profil=profil, validateur=request.user, droits=droits)
        initial = empreinte_qualifications(profil, catalogue=formulaire.catalogue,
                                           attributions=formulaire.attributions.values())
    return afficher_fiche(request, profil, personnel=personnel, droits=droits,
                          rubrique=rubrique, formulaire=formulaire, empreinte=initial,
                          edition_telephone=personnel and rubrique == "identite", telephone=telephone)


def traiter_edition(request, profil, rubrique, personnel, droits):
    donnees = request.POST
    mode = donnees.get("mode", "preparer")
    retour = url_fiche(request, profil, rubrique=rubrique)
    contexte = {
        "personnel": personnel, "droits": droits, "rubrique": rubrique,
    }
    if rubrique == "identite":
        contexte["edition_telephone"] = personnel
        formulaire = IdentiteAgentForm(donnees, profil=profil, personnel=personnel)
        initial = donnees.get("empreinte", "")
        if mode == "corriger":
            return afficher_fiche(request, profil, **contexte, formulaire=formulaire, empreinte=initial)
        if formulaire.is_valid():
            if mode == "preparer" and not formulaire.has_changed():
                messages.info(request, "Aucune modification à enregistrer.")
                return redirect(retour)
            try:
                resultat = traiter_identite(request, profil, formulaire, mode)
            except ValidationError as erreur:
                formulaire.add_error(None, erreur)
            else:
                if resultat:
                    return afficher_fiche(request, profil, **contexte, formulaire=formulaire,
                                          empreinte=initial, apercu=resultat)
                messages.success(request, "Les informations de l’agent ont été enregistrées.")
                return redirect(retour)
        return afficher_fiche(request, profil, **contexte, formulaire=formulaire, empreinte=initial)

    fonctions = rubrique == "fonctions"
    service = fonctions_collectives if fonctions else qualifications_collectives
    cible = [request.user.pk, profil.pk, rubrique]
    initial = donnees.get("empreinte", "")
    formulaire = None
    try:
        if mode in {"confirmer", "corriger", "annuler"}:
            preuve = lire_preuve(donnees.get("confirmation_lot", ""), SEL_LOT)
            if preuve[:3] != cible:
                raise PermissionDenied
            identifiant = UUID(preuve[3])
            if mode == "annuler":
                service.annuler_previsualisation(auteur_id=request.user.pk, identifiant=identifiant)
                return redirect(retour)
            if mode == "confirmer":
                confirmer_lot(request, profil, service, identifiant)
                messages.success(request, "Les modifications ont été enregistrées.")
                return redirect(retour)
            lot = service.reprendre_previsualisation(auteur_id=request.user.pk, identifiant=identifiant)
            donnees = reprendre_donnees(profil, lot, fonctions)
            initial = None if fonctions else empreinte_qualifications(profil)

        if fonctions:
            formulaire = FonctionsAgentForm(donnees, profil=profil, droits=droits)
        else:
            formulaire = QualificationsAgentForm(donnees, profil=profil, validateur=request.user, droits=droits)
        if mode == "preparer" and formulaire.is_valid():
            if not fonctions:
                verifier_empreinte_qualifications(profil, initial)
            operations = formulaire.lot()
            if not operations:
                messages.info(request, "Aucune modification à enregistrer.")
                return redirect(retour)
            identifiant, apercu = service.preparer_lot(auteur_id=request.user.pk, operations=operations)
            apercu["identifiant"] = identifiant
            apercu["preuve"] = signing.dumps([*cible, str(identifiant)], salt=SEL_LOT)
            return afficher_fiche(request, profil, **contexte, apercu=apercu)
    except ValidationError as erreur:
        if formulaire is not None:
            formulaire.add_error(None, erreur)
        else:
            messages.error(request, " ".join(erreur.messages))
            return redirect(retour)
    return afficher_fiche(request, profil, **contexte, formulaire=formulaire, empreinte=initial)


def traiter_identite(request, profil, formulaire, mode):
    verifier_protection_confirmations()
    etat = etat_identite(request, profil)
    if lire_preuve(request.POST.get("empreinte", ""), SEL_IDENTITE) != etat:
        raise ValidationError(MODIFICATION_OBSOLETE)

    donnees = formulaire.donnees_profil()
    grade = formulaire.cleaned_data["grade"]
    signature = empreinte([etat, donnees, grade.version if grade else None])
    if mode == "preparer":
        return {
            "preuve": signing.dumps(signature, salt=SEL_IDENTITE),
            "revoquer_sessions": "matricule" in formulaire.changed_data,
            "identite": [(champ.label, champ.initial, formulaire.cleaned_data[champ.name])
                         for champ in formulaire if champ.name in formulaire.changed_data],
        }
    if (mode != "confirmer" or request.POST.get("confirmation") != "oui"
            or lire_preuve(request.POST.get("confirmation_lot", ""), SEL_IDENTITE) != signature):
        raise ValidationError("Confirmez les modifications présentées avant d’enregistrer.")
    modifier_agent(auteur_id=request.user.pk, profil_id=profil.pk, **donnees)
    return None


def confirmer_lot(request, profil, service, identifiant):
    donnees = request.POST
    personnelle = donnees.get("confirmation_personnelle") == "oui"
    if request.user.pk == profil.utilisateur_id and not personnelle:
        raise ValidationError("Confirmez la modification de vos propres informations.")
    arguments = {
        "auteur_id": request.user.pk, "identifiant": identifiant,
        "confirmation": donnees.get("confirmation") == "oui",
        "confirmation_retraits": donnees.get("confirmation_retraits") == "oui",
    }
    if service is qualifications_collectives:
        arguments["confirmation_personnelle"] = personnelle
    service.confirmer_previsualisation(**arguments)


def reprendre_donnees(profil, lot, fonctions):
    if fonctions:
        return {
            action: [str(op["competence_id"]) for op in lot if op["action"] == action]
            for action in ("attribuer", "retirer")
        }

    donnees = {
        f"competence_{pk}": "on" for pk in
        profil.attributions_competences.values_list("competence_id", flat=True)
    }
    for operation in lot:
        pk = operation["competence_id"]
        if operation["action"] == "retirer":
            donnees.pop(f"competence_{pk}", None)
            continue
        donnees.update({
            f"competence_{pk}": "on",
            f"date_validation_{pk}": operation["date_validation"],
            f"date_expiration_{pk}": operation["date_expiration"],
        })
    return donnees
