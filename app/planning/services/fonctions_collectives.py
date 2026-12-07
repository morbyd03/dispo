from collections import defaultdict
import hashlib
import json

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from ..autorisations import ADMINISTRATION, charger_attributions, provenance_habilitations
from ..models import FonctionAgent, JournalAction, PrevisualisationFonctions, ProfilAgent
from . import droits as service_droits
from .agents import charger_auteur
from .fonctions import appliquer_fonction, verifier_attribution_fonctions
from .journal import valeurs_action
from .qualifications_collectives import (
    LIBELLES_LIGNES, charger_previsualisation, consommer_previsualisation,
    enregistrer_previsualisation, normaliser_operations, verifier_previsualisation,
)
from .securite import verifier_protection_confirmations


LIBELLES = {"attributions": "Attributions", "retraits": "Retraits", "inchanges": "Fonctions inchangées"}


def proposer_profils(operations):
    par_agent = defaultdict(dict)
    for op in operations:
        fonction = op["fonction"]
        if fonction.profil_habilitation_id:
            par_agent[op["profil"]].setdefault(fonction.profil_habilitation_id, set()).add(op["attribuer"])
    if not par_agent:
        return [], []
    attributions = charger_attributions([p.utilisateur for p in par_agent])
    utilisees = defaultdict(list)
    for agent, profil, nom in FonctionAgent.objects.filter(agents__in=par_agent).values_list(
        "agents", "profil_habilitation_id", "nom",
    ).order_by("pk"):
        utilisees[agent, profil].append(nom)
    propositions, etats = [], []
    profils = {}
    for agent, associations in par_agent.items():
        attr = attributions[agent.utilisateur_id]
        for pk, demandes in associations.items():
            if pk not in profils:
                profil = service_droits.lire_profil(pk)
                try:
                    service_droits.verifier_profil_attribuable(profil)
                    permis = True
                except ValidationError:
                    permis = False
                profils[pk] = profil, permis
            profil, permis = profils[pk]
            autres = utilisees[agent.pk, pk]
            etats.append((agent.pk, pk, str(profil.revision), pk in attr.profils, autres))
            ajouter = pk not in attr.profils
            if ajouter not in demandes or profil.archive or not permis:
                continue
            propositions.append({"agent": agent.pk, "profil": pk, "libelle": profil.nom,
                "titulaire": str(agent), "attribuer": ajouter, "fonctions": autres,
                "cle": f"{agent.pk}/{pk}/{int(ajouter)}"})
    return propositions, etats


def analyser_selection(*, auteur, lot):
    profil_ids = {operation["profil_id"] for operation in lot}
    fonction_ids = {operation["competence_id"] for operation in lot}
    fonctions = FonctionAgent.objects.in_bulk(fonction_ids)
    profils = ProfilAgent.objects.select_related("utilisateur", "grade").in_bulk(profil_ids)
    if len(fonctions) != len(fonction_ids) or len(profils) != len(profil_ids):
        raise ValidationError("Un agent ou une fonction n’existe plus.")

    liaison = ProfilAgent.fonctions.through
    associations = set(liaison.objects.filter(
        profilagent_id__in=profils, fonctionagent_id__in=fonctions,
    ).values_list("profilagent_id", "fonctionagent_id"))
    etats, lignes, operations = [], [], []
    bilan = dict.fromkeys(LIBELLES, 0)
    droits = provenance_habilitations(auteur)
    for operation in lot:
        profil = profils[operation["profil_id"]]
        fonction = fonctions[operation["competence_id"]]
        avant = (profil.pk, fonction.pk) in associations
        apres = operation["action"] == "attribuer"
        verifier_attribution_fonctions(auteur, profil, apres, droits=droits)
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
    propositions, liens = proposer_profils(operations) if ADMINISTRATION in droits else ([], [])
    etats.append(liens)
    empreinte = hashlib.sha256(json.dumps(etats, ensure_ascii=False).encode()).hexdigest()
    return {
        "propositions": propositions, "lignes": lignes, "bilan": bilan, "operations": operations, "empreinte": empreinte,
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


def appliquer_operations_verifiees(auteur, operations):
    """Lot analysé dans la transaction courante, avant tout changement de droits."""
    groupes = defaultdict(list)
    traces = []
    for op in operations:
        fonction, agent, ajouter = op["fonction"], op["profil"], op["attribuer"]
        groupes[fonction, ajouter].append(agent.pk)
        traces.append(JournalAction(**valeurs_action(
            auteur=auteur, action="fonction.attribuer" if ajouter else "fonction.retirer", objet=agent,
            details={"fonction_id": fonction.pk, **({"modification_personnelle": True} if auteur.pk == agent.utilisateur_id else {})},
        )))
    for (fonction, ajouter), ids in groupes.items():
        (fonction.agents.add if ajouter else fonction.agents.remove)(*ids)
    JournalAction.objects.bulk_create(traces)
