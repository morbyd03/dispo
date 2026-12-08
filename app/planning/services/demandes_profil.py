from collections import defaultdict

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from .. import catalogue_habilitations as cat
from ..autorisations import provenance_habilitations
from ..identites import (
    cle_matricule, comptes_par_matricules, normaliser_matricule,
    normaliser_nom, normaliser_prenom, verifier_matricule_unique,
)
from ..models import Competence, CompetenceAgent, DemandeProfil, FonctionAgent, Grade, ProfilAgent
from .agents import appliquer_identite_demandee, charger_auteur, verifier_identifiant
from .competences import (
    attribuer_competence, modifier_competence, retirer_competence,
    verifier_dates_validite,
)
from .fonctions import appliquer_fonction
from .journal import journaliser
from .profil import charger_profil_personnel


Nature = DemandeProfil.Nature
Etat = DemandeProfil.Etat
Operation = DemandeProfil.Operation
PERMISSIONS_QUALIFICATION = {
    Operation.ATTRIBUER: "planning.add_competenceagent",
    Operation.MODIFIER: "planning.change_competenceagent",
    Operation.RENOUVELER: "planning.change_competenceagent",
    Operation.RETIRER: "planning.delete_competenceagent",
}
CHAMPS_COMPTE = {
    Nature.NOM: "last_name", Nature.PRENOM: "first_name",
    Nature.MATRICULE: "username",
}


def droits_demandes(auteur, *, droits=None):
    if droits is None:
        droits = provenance_habilitations(auteur)
    types = {}
    if cat.DEMANDE_IDENTITE in droits and cat.MODIFIER in droits:
        for nature in CHAMPS_COMPTE:
            types[nature] = (Operation.MODIFIER,)
    if cat.DEMANDE_GRADE in droits and cat.MODIFIER in droits:
        types[Nature.GRADE] = (Operation.MODIFIER,)
    if cat.DEMANDE_FONCTION in droits:
        types[Nature.FONCTION] = tuple(
            operation for operation, droit in (
                (Operation.ATTRIBUER, cat.FONCTION_AJOUT), (Operation.RETIRER, cat.FONCTION_RETRAIT),
            ) if droit in droits
        )
    if cat.DEMANDE_QUALIFICATION in droits:
        types[Nature.QUALIFICATION] = tuple(
            operation for operation, droit in PERMISSIONS_QUALIFICATION.items() if droit in droits
        )
    return {nature: operations for nature, operations in types.items() if operations}


def demandes_visibles(droits):
    types = Q(pk__in=[])
    for nature, operations in droits.items():
        types |= Q(nature=nature, operation__in=operations)
    demandes = DemandeProfil.objects.filter(
        types, demandeur__is_staff=False, demandeur__is_superuser=False,
    ).exclude(etat=Etat.VERIFICATION)
    return demandes


def compter_demandes(droits):
    if not droits:
        return 0
    return demandes_visibles(droits).filter(
        etat=Etat.ATTENTE, demandeur__is_active=True,
    ).filter(Exists(ProfilAgent.objects.filter(
        pk=OuterRef("profil_origine"), utilisateur_id=OuterRef("demandeur_id"),
    ))).count()


def verifier_validateur(auteur, demande):
    if not demandes_visibles(droits_demandes(auteur)).filter(pk=demande.pk).exists():
        raise PermissionDenied("Vous ne pouvez pas traiter cette demande.")


def lire_attribution(profil, reference):
    return CompetenceAgent.objects.filter(profil=profil, competence_id=reference).first()


def etat_officiel(profil, nature, reference, *, fonctions=None, qualifications=None):
    if nature in CHAMPS_COMPTE:
        return getattr(profil.utilisateur, CHAMPS_COMPTE[nature])
    if nature == Nature.GRADE:
        return profil.grade_id
    if nature == Nature.FONCTION:
        return ((profil.pk, reference) in fonctions if fonctions is not None
                else profil.fonctions.filter(pk=reference).exists())
    attribution = (qualifications.get((profil.pk, reference)) if qualifications is not None
                   else lire_attribution(profil, reference))
    if attribution is None:
        return None
    return dates_json(attribution.date_validation, attribution.date_expiration)


def dates_json(debut, fin):
    return [debut.isoformat() if debut else None, fin.isoformat() if fin else None]


def obtenir_reference(modele, identifiant, *, active=False):
    cible = modele.objects.filter(pk=verifier_identifiant(identifiant)).first()
    return verifier_reference_presente(cible, active=active)


def verifier_reference_presente(cible, *, active):
    if cible is None or active and not cible.active:
        raise ValidationError("La valeur du référentiel est introuvable ou archivée.")
    return cible


def normaliser_proposition(profil, nature, operation, valeur, debut, fin):
    reference, libelle = 0, ""
    if nature == Nature.FONCTION:
        fonction = obtenir_reference(FonctionAgent, valeur, active=operation == Operation.ATTRIBUER)
        reference, libelle = fonction.pk, fonction.nom
        proposee = operation == Operation.ATTRIBUER
    elif nature == Nature.QUALIFICATION:
        qualification = obtenir_reference(Competence, valeur, active=operation != Operation.RETIRER)
        reference, libelle = qualification.pk, qualification.nom
        proposee = (None if operation == Operation.RETIRER
                    else dates_json(*verifier_dates_validite(debut, fin)))
    elif nature == Nature.GRADE:
        grade = obtenir_reference(Grade, valeur, active=True)
        proposee, libelle = grade.pk, grade.nom
    elif nature == Nature.MATRICULE:
        proposee = verifier_matricule_unique(valeur, profil.utilisateur_id)
    else:
        proposee = (normaliser_nom if nature == Nature.NOM else normaliser_prenom)(valeur)
    return reference, libelle, proposee


def verifier_operation(nature, operation):
    if nature not in Nature.values:
        raise ValidationError("Nature de demande inconnue.")
    operations = {
        Nature.FONCTION: (Operation.ATTRIBUER, Operation.RETIRER),
        Nature.QUALIFICATION: Operation.values,
    }
    if operation not in operations.get(nature, (Operation.MODIFIER,)):
        raise ValidationError("Cette opération ne correspond pas à la demande.")


@transaction.atomic
def creer_demande(*, auteur_id, nature, operation, valeur, debut=None, fin=None, commentaire=""):
    if nature == Nature.EMAIL:
        raise ValidationError("L’adresse e-mail se modifie depuis le parcours personnel dédié.")
    verifier_operation(nature, operation)
    auteur, profil = charger_profil_personnel(auteur_id)
    if auteur.is_staff or auteur.is_superuser:
        raise PermissionDenied("Les comptes techniques sont protégés.")
    reference, libelle, proposee = normaliser_proposition(profil, nature, operation, valeur, debut, fin)
    officielle = etat_officiel(profil, nature, reference)
    if officielle == proposee:
        raise ValidationError("La valeur proposée est déjà officielle.")
    if nature == Nature.QUALIFICATION and (officielle is None) != (operation == Operation.ATTRIBUER):
        raise ValidationError("Cette opération ne correspond plus à l’attribution actuelle.")
    if DemandeProfil.objects.filter(
        demandeur=auteur, nature=nature, reference=reference, etat__in=DemandeProfil.EN_COURS,
    ).exists():
        raise ValidationError("Une demande est déjà ouverte pour cette information.")
    demande = DemandeProfil(
        demandeur=auteur, profil_origine=profil.pk, nature=nature, operation=operation,
        reference=reference, libelle_reference=libelle, officielle=officielle, proposee=proposee,
        libelle_officielle_origine=profil.grade.nom if nature == Nature.GRADE and profil.grade_id else "",
        commentaire=valider_commentaire(commentaire),
        etat=Etat.ATTENTE,
    )
    demande.save()
    journaliser(auteur=auteur, action="demande_profil.creer", objet=demande)
    return demande


def valider_commentaire(commentaire):
    commentaire = commentaire.strip()
    if len(commentaire) > 1000:
        raise ValidationError("Le commentaire est limité à 1 000 caractères.")
    return commentaire


def terminer(demande, etat, *, auteur, commentaire=""):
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
    auto_traitement = demande.validateur_id == demande.demandeur_id
    journaliser(auteur=auteur, action=f"demande_profil.{etat}", objet=demande,
                details={"auto_traitement": True} if auto_traitement else None)


@transaction.atomic
def annuler_demande(*, auteur_id, identifiant):
    auteur = charger_auteur(auteur_id)
    demande = DemandeProfil.objects.filter(pk=identifiant, demandeur=auteur).first()
    if demande is None or not demande.annulable:
        raise ValidationError("Cette demande ne peut plus être annulée.")
    terminer(demande, Etat.ANNULEE, auteur=auteur)


def situation_demande(demande, profil, actuelle, *, reference_courante=obtenir_reference,
                      matricule_disponible=verifier_matricule_unique):
    if profil is None or profil.pk != demande.profil_origine:
        return Etat.OBSOLETE, "Le profil opérationnel a changé."
    if not profil.utilisateur.is_active:
        return Etat.OBSOLETE, "Le compte est désactivé."
    if actuelle == demande.proposee:
        return Etat.SATISFAITE, "La valeur officielle correspond déjà à la proposition."
    if actuelle != demande.officielle:
        return Etat.OBSOLETE, "La valeur officielle a changé depuis la demande."

    try:
        if demande.nature == Nature.MATRICULE:
            matricule_disponible(demande.proposee, profil.utilisateur_id)
        elif demande.nature == Nature.GRADE:
            reference_courante(Grade, demande.proposee, active=True)
        elif demande.nature == Nature.FONCTION:
            reference_courante(FonctionAgent, demande.reference, active=demande.proposee)
        elif demande.nature == Nature.QUALIFICATION:
            reference_courante(Competence, demande.reference, active=demande.proposee is not None)
            if demande.proposee is not None:
                verifier_dates_validite(*demande.proposee)
    except ValidationError as erreur:
        return Etat.OBSOLETE, " ".join(erreur.messages)
    return None, ""


def charger_situations_demandes(demandes):
    """Charge les comparaisons d’une page. La décision refait les lectures en transaction."""
    en_attente = [demande for demande in demandes if demande.etat == Etat.ATTENTE]
    fonctions_ids = {d.reference for d in en_attente if d.nature == Nature.FONCTION}
    qualifications_ids = {d.reference for d in en_attente if d.nature == Nature.QUALIFICATION}
    references = {
        FonctionAgent: FonctionAgent.objects.in_bulk(fonctions_ids),
        Competence: Competence.objects.in_bulk(qualifications_ids),
        Grade: Grade.objects.in_bulk({d.proposee for d in en_attente if d.nature == Nature.GRADE}),
    }
    profils = {d.pk: getattr(d.demandeur, "profil_agent", None) for d in en_attente}
    profils_ids = {profil.pk for profil in profils.values() if profil is not None}
    fonctions = set(ProfilAgent.fonctions.through.objects.filter(
        profilagent_id__in=profils_ids, fonctionagent_id__in=fonctions_ids,
    ).values_list("profilagent_id", "fonctionagent_id"))
    qualifications = {(a.profil_id, a.competence_id): a for a in CompetenceAgent.objects.filter(
        profil_id__in=profils_ids, competence_id__in=qualifications_ids,
    )}
    cles_matricules = {cle_matricule(d.proposee.strip()) for d in en_attente if d.nature == Nature.MATRICULE}
    comptes = defaultdict(set)
    for identifiant, matricule in comptes_par_matricules(cles_matricules - {None}).values_list("pk", "username"):
        comptes[cle_matricule(matricule)].add(identifiant)

    def reference_courante(modele, identifiant, *, active=False):
        return verifier_reference_presente(references[modele].get(identifiant), active=active)

    def matricule_disponible(valeur, utilisateur_id):
        matricule = normaliser_matricule(valeur)
        if comptes[cle_matricule(matricule)] - {utilisateur_id}:
            raise ValidationError("Ce matricule est déjà utilisé, avec ou sans ses zéros initiaux.")

    situations = {}
    for demande in en_attente:
        profil = profils[demande.pk]
        actuelle = etat_officiel(
            profil, demande.nature, demande.reference, fonctions=fonctions, qualifications=qualifications,
        ) if profil else None
        situation, raison = situation_demande(
            demande, profil, actuelle, reference_courante=reference_courante, matricule_disponible=matricule_disponible,
        )
        situations[demande.pk] = (actuelle, situation, raison)
    return situations


def appliquer_proposition(auteur, demande, profil, *, confirmer_personnel):
    if demande.nature == Nature.FONCTION:
        fonction = obtenir_reference(FonctionAgent, demande.reference, active=demande.proposee)
        appliquer_fonction(auteur=auteur, profil=profil, fonction=fonction, attribuer=demande.proposee)
    elif demande.nature == Nature.QUALIFICATION:
        arguments = {"validateur_id": auteur.pk, "confirmation_personnelle": confirmer_personnel}
        if demande.proposee is not None:
            arguments.update(zip(("date_validation", "date_expiration"), demande.proposee))
        if demande.operation == Operation.ATTRIBUER:
            attribuer_competence(profil_id=profil.pk, competence_id=demande.reference, **arguments)
        else:
            attribution = lire_attribution(profil, demande.reference)
            service = retirer_competence if demande.operation == Operation.RETIRER else modifier_competence
            service(attribution_id=attribution.pk, **arguments)
    else:
        appliquer_identite_demandee(auteur=auteur, profil=profil, nature=demande.nature, valeur=demande.proposee)


@transaction.atomic
def decider_demande(*, auteur_id, identifiant, decision, commentaire="", confirmer_personnel=False):
    auteur = charger_auteur(auteur_id)
    demande = DemandeProfil.objects.select_related("demandeur").filter(pk=identifiant).first()
    if demande is None:
        raise ValidationError("Demande introuvable.")
    profil = ProfilAgent.objects.filter(utilisateur=demande.demandeur).first()
    # Les protections s’appliquent aussi à la clôture si le profil a disparu.
    verifier_validateur(auteur, demande)
    if demande.etat != Etat.ATTENTE:
        raise ValidationError("Cette demande n’est plus en attente.")

    if auteur.pk == demande.demandeur_id and confirmer_personnel is not True:
        raise ValidationError("Confirmez explicitement la décision sur votre propre demande.")

    commentaire = valider_commentaire(commentaire)
    actuelle = etat_officiel(profil, demande.nature, demande.reference) if profil else None
    situation, raison = situation_demande(demande, profil, actuelle)
    if decision == Etat.REFUSEE:
        if not commentaire:
            raise ValidationError("Indiquez le motif du refus.")
    elif decision == Etat.ACCEPTEE:
        if situation is not None:
            raise ValidationError(raison)
        appliquer_proposition(auteur, demande, profil, confirmer_personnel=confirmer_personnel)
    elif not situation or decision != situation:
        raise ValidationError("L’état officiel ne permet pas cette décision.")

    if decision in {Etat.OBSOLETE, Etat.SATISFAITE} and not commentaire:
        commentaire = raison
    terminer(demande, decision, auteur=auteur, commentaire=commentaire)
    return demande
