from dataclasses import dataclass

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from .. import catalogue_habilitations as cat
from ..autorisations import ADMINISTRATION, exiger_cible_operationnelle, provenance_habilitations
from ..migrations import _declencheurs_demandes_0032
from ..models import (
    Competence, CompetenceAgent, DemandeProfil, ElementDemandeProfil, FonctionAgent, Grade, ProfilAgent,
    RevisionSituationDemande,
)
from .agents import appliquer_grade_demande, charger_auteur, verifier_identifiant
from .competences import (
    attribuer_competence, etat_attribution, modifier_competence, retirer_competence, verifier_dates_validite,
)
from .droits import empreinte
from .fonctions import appliquer_fonction
from .journal import journaliser
from .profil import charger_profil_personnel


Nature = DemandeProfil.Nature
Etat = DemandeProfil.Etat
Operation = DemandeProfil.Operation
Decision = ElementDemandeProfil.Decision
NATURES_ADMINISTRATIVES = (Nature.GRADE, Nature.FONCTION, Nature.QUALIFICATION)
NATURES_IDENTITE = (Nature.NOM, Nature.PRENOM, Nature.MATRICULE)
PERMISSIONS_QUALIFICATION = {
    Operation.ATTRIBUER: cat.QUALIFICATION_AJOUT,
    Operation.MODIFIER: cat.QUALIFICATION_DATES,
    Operation.RENOUVELER: cat.QUALIFICATION_DATES,
    Operation.RETIRER: cat.QUALIFICATION_RETRAIT,
}
PERMISSIONS_FONCTION = {
    Operation.ATTRIBUER: cat.FONCTION_AJOUT,
    Operation.RETIRER: cat.FONCTION_RETRAIT,
}
OPERATIONS = {
    Nature.GRADE: (Operation.MODIFIER,),
    Nature.FONCTION: tuple(PERMISSIONS_FONCTION),
    Nature.QUALIFICATION: tuple(PERMISSIONS_QUALIFICATION),
}
CONFLIT_APERCU = "La situation a changé. Vérifiez les valeurs actualisées et préparez un nouvel aperçu."


@dataclass(frozen=True)
class Situation:
    actuelle: object
    avant: dict
    revision: int
    reference: tuple
    raison: str = ""
    blocage: str = ""
    satisfaite: bool = False


def droits_demandes(auteur, *, droits=None):
    if droits is None:
        droits = provenance_habilitations(auteur)
    types = {}
    if ADMINISTRATION in droits:
        types.update(dict.fromkeys(NATURES_IDENTITE, (Operation.MODIFIER,)))
    if cat.DEMANDE_GRADE in droits and cat.MODIFIER in droits:
        types[Nature.GRADE] = OPERATIONS[Nature.GRADE]
    if cat.DEMANDE_FONCTION in droits:
        types[Nature.FONCTION] = tuple(op for op, droit in PERMISSIONS_FONCTION.items() if droit in droits)
    if cat.DEMANDE_QUALIFICATION in droits:
        types[Nature.QUALIFICATION] = tuple(op for op, droit in PERMISSIONS_QUALIFICATION.items() if droit in droits)
    return {nature: operations for nature, operations in types.items() if operations}


def demandes_visibles(droits):
    types = Q(pk__in=[])
    elements = ElementDemandeProfil.objects.filter(demande_id=OuterRef("pk")).order_by()
    for nature, operations in droits.items():
        if nature in NATURES_IDENTITE:
            types |= Q(nature=nature) & ~Q(etat=Etat.ATTENTE)
        else:
            types |= Q(nature=nature) & Q(Exists(elements)) & ~Q(Exists(elements.exclude(operation__in=operations)))
    return DemandeProfil.objects.filter(
        types, demandeur__is_staff=False, demandeur__is_superuser=False,
    ).exclude(etat=Etat.VERIFICATION)


def compter_demandes(droits):
    if not droits:
        return 0
    return demandes_visibles(droits).filter(
        etat=Etat.ATTENTE, demandeur__is_active=True,
    ).filter(Exists(ProfilAgent.objects.filter(
        pk=OuterRef("profil_origine"), utilisateur_id=OuterRef("demandeur_id"),
    ))).count()


def lire_attribution(profil, reference):
    return CompetenceAgent.objects.filter(profil=profil, competence_id=reference).first()


def dates_json(debut, fin):
    return [debut.isoformat() if debut else None, fin.isoformat() if fin else None]


def obtenir_reference(modele, identifiant, *, active=False):
    cible = modele.objects.filter(pk=verifier_identifiant(identifiant)).first()
    if cible is None or active and not cible.active:
        raise ValidationError("La valeur du référentiel est introuvable ou archivée.")
    return cible


def preparer_element(profil, nature, proposition):
    operation = proposition.get("operation")
    if operation not in OPERATIONS[nature]:
        raise ValidationError("Cette opération ne correspond pas à la demande.")
    valeur = proposition.get("valeur")
    debut, fin = proposition.get("debut"), proposition.get("fin")
    if (debut or fin) and (nature != Nature.QUALIFICATION or operation == Operation.RETIRER):
        raise ValidationError("Cette opération n’utilise pas de dates.")

    categorie, libelle_officielle = "", ""
    if nature == Nature.GRADE:
        cible = obtenir_reference(Grade, valeur, active=True)
        reference, officielle, proposee = 0, profil.grade_id, cible.pk
        libelle_officielle = profil.grade.nom if profil.grade_id else "Non renseigné"
    elif nature == Nature.FONCTION:
        cible = obtenir_reference(FonctionAgent, valeur, active=operation == Operation.ATTRIBUER)
        reference = cible.pk
        officielle = profil.fonctions.filter(pk=reference).exists()
        proposee = operation == Operation.ATTRIBUER
    else:
        cible = obtenir_reference(Competence, valeur, active=operation != Operation.RETIRER)
        reference, categorie = cible.pk, cible.libelle_categorie
        attribution = lire_attribution(profil, reference)
        officielle = dates_json(attribution.date_validation, attribution.date_expiration) if attribution else None
        proposee = None if operation == Operation.RETIRER else dates_json(*verifier_dates_validite(debut, fin))
        if (attribution is None) != (operation == Operation.ATTRIBUER):
            raise ValidationError(f"{cible.nom} : l’opération ne correspond plus à l’attribution actuelle.")

    if officielle == proposee:
        raise ValidationError(f"{cible.nom} : la valeur proposée est déjà officielle.")
    return ElementDemandeProfil(
        nature=nature, operation=operation, reference=reference, officielle=officielle, proposee=proposee,
        libelle_reference=cible.nom, libelle_categorie=categorie, libelle_officielle_origine=libelle_officielle,
        reserve_pour=profil.utilisateur_id,
    )


@transaction.atomic
def creer_demande_groupee(*, auteur_id, nature, propositions, commentaire=""):
    if nature not in NATURES_ADMINISTRATIVES:
        raise ValidationError("Choisissez une demande de grade, de fonctions ou de qualifications.")
    if not propositions or (nature == Nature.GRADE and len(propositions) != 1):
        raise ValidationError("Sélectionnez les modifications à demander. Le grade se demande seul.")
    auteur, profil = charger_profil_personnel(auteur_id)
    exiger_cible_operationnelle(auteur)
    elements = [preparer_element(profil, nature, proposition) for proposition in propositions]
    references = {element.reference for element in elements}
    if len(references) != len(elements):
        raise ValidationError("Une même information figure plusieurs fois dans la demande.")
    if ElementDemandeProfil.objects.filter(reserve_pour=auteur.pk, nature=nature, reference__in=references).exists():
        raise ValidationError("Une demande est déjà ouverte pour une information sélectionnée.")

    try:
        # Le savepoint transforme un conflit de réservation en erreur métier.
        with transaction.atomic():
            demande = DemandeProfil.objects.create(
                demandeur=auteur, profil_origine=profil.pk, nature=nature,
                commentaire=valider_commentaire(commentaire), etat=Etat.ATTENTE,
            )
            for element in elements:
                element.demande = demande
            ElementDemandeProfil.objects.bulk_create(elements)
    except IntegrityError as erreur:
        raise ValidationError("Une demande est déjà ouverte pour une information sélectionnée.") from erreur
    journaliser(auteur=auteur, action="demande_profil.creer", objet=demande,
                details={"elements": [element.pk for element in elements]})
    return demande


def creer_demande(*, auteur_id, nature, operation, valeur, debut=None, fin=None, commentaire=""):
    return creer_demande_groupee(
        auteur_id=auteur_id, nature=nature, commentaire=commentaire,
        propositions=[{"operation": operation, "valeur": valeur, "debut": debut, "fin": fin}],
    )


def valider_commentaire(commentaire):
    commentaire = commentaire.strip()
    if len(commentaire) > 1000:
        raise ValidationError("Le commentaire est limité à 1 000 caractères.")
    return commentaire


def terminer(demande, etat, *, auteur, commentaire="", details=None):
    demande.etat = etat
    demande.traite_le = timezone.now()
    demande.validateur = auteur if etat != Etat.ANNULEE and demande.nature != Nature.EMAIL else None
    demande.commentaire_decision = commentaire
    demande.preuve_email = demande.contexte_email = ""
    demande.preuve_expire_le = None
    demande.save(update_fields=[
        "etat", "traite_le", "validateur", "commentaire_decision",
        "preuve_email", "preuve_expire_le", "contexte_email",
    ])
    if demande.nature in NATURES_ADMINISTRATIVES:
        demande.elements.filter(reserve_pour__isnull=False).update(reserve_pour=None)
    details = dict(details or {})
    if demande.validateur_id == demande.demandeur_id:
        details["auto_traitement"] = True
    journaliser(auteur=auteur, action=f"demande_profil.{etat}", objet=demande, details=details)


@transaction.atomic
def annuler_demande(*, auteur_id, identifiant):
    auteur = charger_auteur(auteur_id)
    demande = DemandeProfil.objects.filter(pk=identifiant, demandeur=auteur).first()
    if demande is None or not demande.annulable:
        raise ValidationError("Cette demande ne peut plus être annulée.")
    terminer(demande, Etat.ANNULEE, auteur=auteur)


def charger_situations_demandes(demandes):
    """Charge les comparaisons d’une page ou d’un lot, sans lecture par élément."""
    attente = [demande for demande in demandes if demande.etat == Etat.ATTENTE]
    elements = [(demande, element) for demande in attente for element in demande.elements.all()]
    fonctions_ids = {e.reference for d, e in elements if d.nature == Nature.FONCTION}
    qualifications_ids = {e.reference for d, e in elements if d.nature == Nature.QUALIFICATION}
    profils = {d.pk: getattr(d.demandeur, "profil_agent", None) for d in attente}
    profils_ids = {p.pk for p in profils.values() if p is not None}
    grades = Grade.objects.in_bulk(
        {e.proposee for d, e in elements if d.nature == Nature.GRADE}
        | {p.grade_id for p in profils.values() if p and p.grade_id}
    )
    fonctions = FonctionAgent.objects.in_bulk(fonctions_ids)
    qualifications = Competence.objects.select_related("categorie").in_bulk(qualifications_ids)
    attributions_fonctions = set(ProfilAgent.fonctions.through.objects.filter(
        profilagent_id__in=profils_ids, fonctionagent_id__in=fonctions_ids,
    ).values_list("profilagent_id", "fonctionagent_id"))
    attributions_qualifications = {(a.profil_id, a.competence_id): a for a in CompetenceAgent.objects.filter(
        profil_id__in=profils_ids, competence_id__in=qualifications_ids,
    ).order_by()}
    revisions = {
        (nature, profil, reference): revision
        for nature, profil, reference, revision in RevisionSituationDemande.objects.filter(
            profil__in=profils_ids, reference__in={0, *fonctions_ids, *qualifications_ids},
        ).values_list("nature", "profil", "reference", "revision")
    }
    situations = {}
    for demande, element in elements:
        profil = profils[demande.pk]
        profil_id = profil.pk if profil else None
        if demande.nature == Nature.GRADE:
            actuelle = profil.grade_id if profil else None
            cible = grades.get(element.proposee)
            grade = grades.get(actuelle)
            avant = {"grade": actuelle, "libelle": grade.nom if grade else "Non renseigné"}
        elif demande.nature == Nature.FONCTION:
            cible = fonctions.get(element.reference)
            actuelle = (profil_id, element.reference) in attributions_fonctions
            avant = {"attribuee": actuelle}
        else:
            cible = qualifications.get(element.reference)
            attribution = attributions_qualifications.get((profil_id, element.reference))
            actuelle = dates_json(attribution.date_validation, attribution.date_expiration) if attribution else None
            avant = {"attribution": attribution.pk, **etat_attribution(attribution)} if attribution else {}
        raison, blocage, satisfaite = comparer(demande, element, profil, actuelle, cible)
        reference = (cible.pk, cible.nom, cible.active, str(cible.version)) if cible else ()
        if isinstance(cible, Competence):
            reference += (cible.libelle_categorie, cible.etat_categorie)
        situations[element.pk] = Situation(
            actuelle, avant, revisions.get((demande.nature, profil_id, element.reference), 0),
            reference, raison, blocage, satisfaite,
        )
    return situations


def comparer(demande, element, profil, actuelle, cible):
    if profil is None or profil.pk != demande.profil_origine:
        return "", "Le profil opérationnel a changé.", False
    if not demande.demandeur.is_active:
        return "", "Le compte est désactivé.", False
    if actuelle == element.proposee:
        return "La situation demandée est déjà officielle.", "", True
    raison = "La situation officielle a changé depuis le dépôt." if actuelle != element.officielle else ""
    if cible is None:
        return raison, "La référence est introuvable.", False
    if not cible.active and element.operation != Operation.RETIRER:
        return raison, "La référence est archivée.", False
    if demande.nature == Nature.QUALIFICATION and (actuelle is None) != (element.operation == Operation.ATTRIBUER):
        return raison, "L’opération ne correspond plus à l’attribution actuelle.", False
    return raison, "", False


def demandes_avec_elements(demandes):
    return demandes.select_related(
        "demandeur", "demandeur__profil_agent", "validateur",
    ).prefetch_related("elements")


def contexte_decision(demande, droits, situations):
    profil = getattr(demande.demandeur, "profil_agent", None)
    return empreinte([
        demande.pk, demande.etat, demande.demandeur_id, demande.demandeur.is_active,
        profil.pk if profil else None, droits.get(demande.nature),
        [(e.pk, e.operation, e.reference, e.officielle, e.proposee,
          s.actuelle, s.avant, s.revision, s.reference, s.blocage, s.satisfaite)
         for e in demande.elements.all() for s in (situations[e.pk],)],
    ])


def verifier_decisions(demande, situations, decisions, commentaire, confirmer_personnel, auteur):
    elements = list(demande.elements.all())
    if not elements or set(decisions) != {element.pk for element in elements}:
        raise ValidationError("Décidez chaque élément de la demande.")
    if auteur.pk == demande.demandeur_id and confirmer_personnel is not True:
        raise ValidationError("Confirmez explicitement la décision sur votre propre demande.")
    valider_commentaire(commentaire)
    for element in elements:
        decision, motif = decisions[element.pk]
        if decision not in Decision.values:
            raise ValidationError("Choisissez une décision explicite pour chaque élément.")
        if decision == Decision.REFUSE and not valider_commentaire(motif):
            raise ValidationError("Indiquez un motif pour chaque refus.")
        if decision == Decision.ACCEPTE and situations[element.pk].blocage:
            raise ValidationError(f"{element.libelle_reference} : {situations[element.pk].blocage}")


def appliquer_proposition(auteur, element, profil, *, confirmer_personnel):
    if element.nature == Nature.FONCTION:
        fonction = obtenir_reference(FonctionAgent, element.reference, active=element.proposee)
        appliquer_fonction(auteur=auteur, profil=profil, fonction=fonction, attribuer=element.proposee,
                          element_demande_id=element.pk)
    elif element.nature == Nature.QUALIFICATION:
        arguments = {
            "validateur_id": auteur.pk, "confirmation_personnelle": confirmer_personnel,
            "element_demande_id": element.pk,
        }
        if element.proposee is not None:
            arguments.update(zip(("date_validation", "date_expiration"), element.proposee))
        if element.operation == Operation.ATTRIBUER:
            attribuer_competence(profil_id=profil.pk, competence_id=element.reference, **arguments)
        else:
            attribution = lire_attribution(profil, element.reference)
            service = retirer_competence if element.operation == Operation.RETIRER else modifier_competence
            service(attribution_id=attribution.pk, **arguments)
    else:
        appliquer_grade_demande(auteur=auteur, profil=profil, valeur=element.proposee, element_demande_id=element.pk)


@transaction.atomic
def decider_demande(*, auteur_id, identifiant, decisions, revision, commentaire="", confirmer_personnel=False):
    auteur = charger_auteur(auteur_id)
    droits = droits_demandes(auteur)
    demande = demandes_avec_elements(demandes_visibles(droits)).filter(pk=identifiant).first()
    if demande is None:
        raise PermissionDenied("Vous ne pouvez plus traiter cette demande.")
    if demande.etat != Etat.ATTENTE:
        raise ValidationError("Cette demande n’est plus en attente.")
    if _declencheurs_demandes_0032.anomalies(connection):
        raise ValidationError("La protection des révisions est indisponible. Contactez l’administrateur.")

    situations = charger_situations_demandes([demande])
    if contexte_decision(demande, droits, situations) != revision:
        raise ValidationError(CONFLIT_APERCU)
    verifier_decisions(demande, situations, decisions, commentaire, confirmer_personnel, auteur)

    elements = list(demande.elements.all())
    profil = getattr(demande.demandeur, "profil_agent", None)
    appliques = set()
    for element in elements:
        decision, motif = decisions[element.pk]
        element.decision = decision
        element.motif = valider_commentaire(motif) if decision == Decision.REFUSE else ""
        if decision == Decision.ACCEPTE and not situations[element.pk].satisfaite:
            appliquer_proposition(auteur, element, profil, confirmer_personnel=confirmer_personnel)
            appliques.add(element.pk)

    # Recharger le grade en mémoire et relire le lot après les opérations.
    if profil and demande.nature == Nature.GRADE:
        profil.refresh_from_db(fields=["grade"])
    apres = charger_situations_demandes([demande]) if appliques else situations
    for element in elements:
        situation = situations[element.pk]
        element.bilan = {
            "avant": situation.avant, "apres": apres[element.pk].avant,
            "valeur_au_traitement": situation.actuelle,
            "valeur_a_la_cloture": apres[element.pk].actuelle,
            "reference_au_traitement": situation.reference[:3],
            "applique": element.pk in appliques, "deja_satisfait": situation.satisfaite,
            "revision_avant": situation.revision, "revision_apres": apres[element.pk].revision,
        }
    ElementDemandeProfil.objects.bulk_update(elements, ["decision", "motif", "bilan"])
    nombre_acceptes = sum(element.decision == Decision.ACCEPTE for element in elements)
    etat = Etat.REFUSEE if not nombre_acceptes else Etat.ACCEPTEE if nombre_acceptes == len(elements) else Etat.PARTIELLE
    terminer(demande, etat, auteur=auteur, commentaire=valider_commentaire(commentaire), details={
        "elements": [{"id": element.pk, "decision": element.decision,
                      "applique": element.pk in appliques, "deja_satisfait": situations[element.pk].satisfaite}
                     for element in elements],
    })
    return demande
