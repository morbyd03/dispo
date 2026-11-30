import hashlib
import json

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from ..models import FonctionAgent, PrevisualisationFonctions, ProfilAgent
from .agents import charger_auteur
from .fonctions import appliquer_fonction, verifier_attribution_fonctions
from .qualifications_collectives import (
    LIBELLES_LIGNES, charger_previsualisation, consommer_previsualisation,
    enregistrer_previsualisation, normaliser_operations, verifier_previsualisation,
)
from .securite import verifier_protection_confirmations


LIBELLES = {"attributions": "Attributions", "retraits": "Retraits", "inchanges": "Fonctions inchangées"}


def analyser_selection(*, auteur, lot):
    profil_ids = {operation["profil_id"] for operation in lot}
    fonction_ids = {operation["competence_id"] for operation in lot}
    fonctions = FonctionAgent.objects.in_bulk(fonction_ids)
    profils = ProfilAgent.objects.select_related("utilisateur", "grade").prefetch_related(
        "utilisateur__groups", "utilisateur__user_permissions",
    ).in_bulk(profil_ids)
    if len(fonctions) != len(fonction_ids) or len(profils) != len(profil_ids):
        raise ValidationError("Un agent ou une fonction n’existe plus.")
    for profil in profils.values():
        verifier_attribution_fonctions(auteur, profil)

    liaison = ProfilAgent.fonctions.through
    associations = set(liaison.objects.filter(
        profilagent_id__in=profils, fonctionagent_id__in=fonctions,
    ).values_list("profilagent_id", "fonctionagent_id"))
    etats, lignes, operations = [], [], []
    bilan = dict.fromkeys(LIBELLES, 0)
    for operation in lot:
        profil = profils[operation["profil_id"]]
        fonction = fonctions[operation["competence_id"]]
        avant = (profil.pk, fonction.pk) in associations
        apres = operation["action"] == "attribuer"
        if apres and not fonction.active and not avant:
            raise ValidationError("Une fonction archivée ne peut pas être attribuée.")
        cible = profil.utilisateur
        etats.append((
            profil.pk, cible.pk, cible.username, cible.first_name, cible.last_name, cible.is_active,
            profil.grade_id, fonction.pk, fonction.nom, fonction.active, str(fonction.version), avant,
        ))
        changement = "inchanges"
        if avant != apres:
            changement = "attributions" if apres else "retraits"
            operations.append({"profil": profil, "fonction": fonction, "attribuer": apres})
        bilan[changement] += 1
        lignes.append({
            "profil": profil, "competence": fonction, "avant": avant, "apres": apres,
            "changement": LIBELLES_LIGNES[changement], "code_changement": changement,
        })
    empreinte = hashlib.sha256(json.dumps(etats, ensure_ascii=False).encode()).hexdigest()
    return {
        "lignes": lignes, "bilan": bilan, "operations": operations, "empreinte": empreinte,
        "nombre_agents": len(profils), "nombre_modifications": len(operations),
    }


@transaction.atomic
def preparer_lot(*, auteur_id, operations):
    auteur = charger_auteur(auteur_id)
    verifier_protection_confirmations()
    lot = normaliser_operations(operations, fonctions=True)
    apercu = analyser_selection(auteur=auteur, lot=lot)
    return enregistrer_previsualisation(PrevisualisationFonctions, auteur, lot, apercu)


@transaction.atomic
def reprendre_previsualisation(*, auteur_id, identifiant):
    auteur, brouillon = charger_previsualisation(auteur_id, identifiant, PrevisualisationFonctions)
    verifier_previsualisation(auteur, brouillon, analyser_selection)
    consommer_previsualisation(brouillon)
    return brouillon.selection["lot"]


@transaction.atomic
def confirmer_previsualisation(*, auteur_id, identifiant, confirmation, confirmation_retraits):
    auteur, brouillon = charger_previsualisation(auteur_id, identifiant, PrevisualisationFonctions)
    if not confirmation:
        raise ValidationError("Cochez la confirmation générale avant d’enregistrer.")
    apercu = verifier_previsualisation(auteur, brouillon, analyser_selection)
    if apercu["bilan"]["retraits"] and not confirmation_retraits:
        raise ValidationError("Confirmez spécifiquement le retrait des fonctions.")

    consommer_previsualisation(brouillon)
    for operation in apercu["operations"]:
        appliquer_fonction(auteur=auteur, **operation)
    return apercu["bilan"]


def annuler_previsualisation(*, auteur_id, identifiant):
    return bool(PrevisualisationFonctions.objects.filter(auteur_id=auteur_id, identifiant=identifiant).delete()[0])


def purger_previsualisations_fonctions():
    return PrevisualisationFonctions.objects.filter(expire_le__lte=timezone.now()).delete()[0]
