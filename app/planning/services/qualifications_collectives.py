import hashlib
import json
from datetime import timedelta
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from ..autorisations import exiger_permission, provenance_habilitations
from ..models import Competence, CompetenceAgent, PrevisualisationQualifications, ProfilAgent, SecuriteCompte
from .agents import charger_auteur, verifier_identifiant
from .competences import (
    appliquer_modifications_collectives,
    etat_attribution,
    verifier_cible_qualification,
    verifier_dates_validite,
)
from .messages_confirmation import CONFIRMATION_INDISPONIBLE
from .securite import verifier_protection_confirmations


DUREE_PREVISUALISATION = timedelta(minutes=30)
LIMITE_OPERATIONS = 5000
ACTIONS = (
    ("attribuer", "Attribuer aux agents qui ne l’ont pas"),
    ("modifier", "Modifier les dates des qualifications attribuées"),
    ("retirer", "Retirer la qualification"),
)
PERMISSIONS = {
    "attribuer": "planning.add_competenceagent",
    "modifier": "planning.change_competenceagent",
    "retirer": "planning.delete_competenceagent",
}
LIBELLES_CHANGEMENTS = {
    "attributions": "Nouvelles attributions",
    "modifications": "Modifications de dates",
    "retraits": "Retraits",
    "inchanges": "Qualifications inchangées",
}


LIBELLES_LIGNES = {
    "attributions": "Attribution",
    "modifications": "Dates modifiées",
    "retraits": "Retrait",
    "inchanges": "Inchangée",
}


def normaliser_operations(operations, *, fonctions=False):
    if not isinstance(operations, list) or not 0 < len(operations) <= LIMITE_OPERATIONS:
        raise ValidationError(f"Préparez entre 1 et {LIMITE_OPERATIONS} modifications.")
    couples = set()
    lot = []
    champs_dates = {"date_validation", "date_expiration"}
    champs_requis = {"profil_id", "competence_id", "action"}
    for operation in operations:
        if not isinstance(operation, dict) or not (
            champs_requis <= operation.keys() <= champs_requis | champs_dates
        ):
            raise ValidationError("Opération invalide.")
        action = operation["action"]
        if (not isinstance(action, str) or action not in PERMISSIONS
                or fonctions and action == "modifier"):
            raise ValidationError("Action invalide.")
        profil_id = verifier_identifiant(operation["profil_id"])
        competence_id = verifier_identifiant(operation["competence_id"])
        couple = (profil_id, competence_id)
        if couple in couples:
            raise ValidationError("Un couple agent et compétence figure plusieurs fois dans le lot.")
        couples.add(couple)
        if action == "modifier" and not champs_dates <= operation.keys():
            raise ValidationError("Les deux champs de date doivent être transmis pour modifier les dates.")
        debut, fin = verifier_dates_validite(
            operation.get("date_validation"), operation.get("date_expiration"),
        )
        if (action == "retirer" or fonctions) and (debut or fin):
            raise ValidationError("Le retrait ne peut pas modifier les dates.")
        lot.append({
            "profil_id": profil_id, "competence_id": competence_id, "action": action,
            "date_validation": debut.isoformat() if debut else "",
            "date_expiration": fin.isoformat() if fin else "",
        })
    return lot


def _analyser_selection(*, auteur, lot):
    droits = provenance_habilitations(auteur)
    for action in {operation["action"] for operation in lot}:
        exiger_permission(auteur, PERMISSIONS[action], droits=droits)

    profils_ids = {operation["profil_id"] for operation in lot}
    competences_ids = {operation["competence_id"] for operation in lot}
    competences = Competence.objects.filter(active=True).select_related("categorie").in_bulk(competences_ids)
    if len(competences) != len(competences_ids):
        raise ValidationError("Une compétence est inexistante ou archivée.")

    profils = ProfilAgent.objects.select_related("utilisateur", "grade").in_bulk(profils_ids)
    if len(profils) != len(profils_ids):
        raise ValidationError("Un agent sélectionné n’existe plus.")
    for profil in profils.values():
        verifier_cible_qualification(auteur, profil)

    couples = {(operation["profil_id"], operation["competence_id"]) for operation in lot}
    attributions = {
        (attribution.profil_id, attribution.competence_id): attribution
        for attribution in CompetenceAgent.objects.filter(
            profil_id__in=profils, competence_id__in=competences,
        ).order_by().iterator()
        if (attribution.profil_id, attribution.competence_id) in couples
    }
    operations, lignes, etats = [], [], []
    personnel = False
    bilan = dict.fromkeys(LIBELLES_CHANGEMENTS, 0)

    for operation in lot:
        action = operation["action"]
        profil = profils[operation["profil_id"]]
        competence = competences[operation["competence_id"]]
        attribution = attributions.get((profil.pk, competence.pk))
        debut, fin = verifier_dates_validite(operation["date_validation"], operation["date_expiration"])
        avant = (attribution.date_validation, attribution.date_expiration) if attribution else None
        apres = avant
        changement = "inchanges"
        if action == "attribuer" and attribution is None:
            changement, apres = "attributions", (debut, fin)
            operations.append({
                "action": action, "profil_id": profil.pk, "competence_id": competence.pk,
                "date_validation": debut, "date_expiration": fin,
            })
        elif action == "modifier" and attribution and avant != (debut, fin):
            changement, apres = "modifications", (debut, fin)
            operations.append({
                "action": action, "attribution_id": attribution.pk,
                "date_validation": debut, "date_expiration": fin,
            })
        elif action == "retirer" and attribution:
            changement, apres = "retraits", None
            operations.append({"action": action, "attribution_id": attribution.pk})

        personnel |= changement != "inchanges" and profil.utilisateur_id == auteur.pk
        bilan[changement] += 1
        lignes.append({
            "profil": profil, "competence": competence, "avant": avant, "apres": apres,
            "changement": LIBELLES_LIGNES[changement], "code_changement": changement,
        })
        utilisateur = profil.utilisateur
        etats.append((
            profil.pk, utilisateur.pk, utilisateur.username, utilisateur.first_name,
            utilisateur.last_name, utilisateur.is_active, profil.grade_id,
            profil.grade.nom if profil.grade else None,
            str(profil.grade.version) if profil.grade else None,
            competence.pk, competence.code, competence.nom, competence.etat_categorie, str(competence.version),
            (attribution.pk, etat_attribution(attribution)) if attribution else None,
        ))

    empreinte = hashlib.sha256(json.dumps(etats, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return {
        "confirmation_personnelle": personnel,
        "lignes": lignes, "bilan": bilan, "operations": operations, "empreinte": empreinte,
        "nombre_agents": len(profils), "nombre_modifications": len(operations),
    }


def purger_previsualisations_qualifications():
    return PrevisualisationQualifications.objects.filter(expire_le__lte=timezone.now()).delete()[0]


def preparer_previsualisation(*, auteur_id, profils, competence_id, action,
                              date_validation=None, date_expiration=None):
    ids = dict.fromkeys(verifier_identifiant(pk) for pk in profils)
    return preparer_lot(
        auteur_id=auteur_id,
        operations=[{
            "profil_id": pk, "competence_id": competence_id, "action": action,
            "date_validation": date_validation, "date_expiration": date_expiration,
        } for pk in ids],
    )


@transaction.atomic
def preparer_lot(*, auteur_id, operations):
    auteur = charger_auteur(auteur_id)
    verifier_protection_confirmations()
    lot = normaliser_operations(operations)
    apercu = _analyser_selection(auteur=auteur, lot=lot)
    return enregistrer_previsualisation(PrevisualisationQualifications, auteur, lot, apercu)


def enregistrer_previsualisation(modele, auteur, lot, apercu):
    securite, _ = SecuriteCompte.objects.get_or_create(utilisateur=auteur)
    # La révision du compte couvre aussi une perte de droits suivie d'un rétablissement.
    selection = {"lot": lot, "version": securite.version, "generation": securite.generation_import.hex}
    modele.objects.filter(expire_le__lte=timezone.now()).delete()
    brouillon, _ = modele.objects.update_or_create(
        auteur=auteur,
        defaults={
            "identifiant": uuid4(), "selection": selection,
            "empreinte": apercu["empreinte"], "expire_le": timezone.now() + DUREE_PREVISUALISATION,
        },
    )
    return brouillon.identifiant, apercu


def charger_previsualisation(auteur_id, identifiant, modele=PrevisualisationQualifications):
    auteur = charger_auteur(auteur_id)
    verifier_protection_confirmations()
    brouillon = modele.objects.filter(
        auteur=auteur, identifiant=identifiant, expire_le__gt=timezone.now(),
    ).first()
    if brouillon is None:
        raise ValidationError(CONFIRMATION_INDISPONIBLE)
    return auteur, brouillon


def verifier_previsualisation(auteur, brouillon, analyser_selection=_analyser_selection):
    selection = brouillon.selection
    securite = SecuriteCompte.objects.filter(utilisateur=auteur).first()
    if (securite is None or securite.version != selection["version"]
            or securite.generation_import.hex != selection["generation"]):
        raise ValidationError("Les accès ont changé. Renouvelez la prévisualisation.")
    if "lot" not in selection:
        raise ValidationError("Cette prévisualisation utilise un ancien format. Renouvelez-la.")
    try:
        apercu = analyser_selection(auteur=auteur, lot=selection["lot"])
    except ValidationError as erreur:
        raise ValidationError("La sélection a changé. Renouvelez la prévisualisation.") from erreur
    if apercu["empreinte"] != brouillon.empreinte:
        raise ValidationError("Les données ont changé. Renouvelez la prévisualisation.")
    return apercu


def consommer_previsualisation(brouillon):
    if not type(brouillon).objects.filter(
        pk=brouillon.pk, identifiant=brouillon.identifiant, expire_le__gt=timezone.now(),
    ).delete()[0]:
        raise ValidationError("Cette prévisualisation n’est plus disponible.")


@transaction.atomic
def reprendre_previsualisation(*, auteur_id, identifiant):
    auteur, brouillon = charger_previsualisation(auteur_id, identifiant)
    verifier_previsualisation(auteur, brouillon)
    consommer_previsualisation(brouillon)
    return brouillon.selection["lot"]


@transaction.atomic
def confirmer_previsualisation(*, auteur_id, identifiant, confirmation, confirmation_retraits,
                               confirmation_personnelle=False):
    auteur, brouillon = charger_previsualisation(auteur_id, identifiant)
    if not confirmation:
        raise ValidationError("Cochez la confirmation générale avant d’enregistrer.")

    apercu = verifier_previsualisation(auteur, brouillon)
    if apercu["bilan"]["retraits"] and not confirmation_retraits:
        raise ValidationError("Confirmez spécifiquement le retrait des qualifications.")

    # Le retrait du brouillon et les écritures métier partagent la même transaction.
    consommer_previsualisation(brouillon)
    bilan = appliquer_modifications_collectives(
        operations=apercu["operations"], validateur_id=auteur.pk,
        confirmation_personnelle=confirmation_personnelle,
    )
    bilan["inchanges"] += apercu["bilan"]["inchanges"]
    return bilan


def annuler_previsualisation(*, auteur_id, identifiant):
    supprimes, _ = PrevisualisationQualifications.objects.filter(
        auteur_id=auteur_id, identifiant=identifiant,
    ).delete()
    return bool(supprimes)
