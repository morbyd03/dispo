from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from ..autorisations import exiger_gestion_compte, exiger_permission, peut_gerer_fonctions
from ..identites import (
    normaliser_nom, normaliser_prenom, verifier_email_unique, verifier_matricule_unique,
)
from ..models import Competence, CompetenceAgent, DemandeProfil, FonctionAgent, Grade, ProfilAgent, SecuriteCompte
from .agents import appliquer_identite_demandee, charger_auteur, verifier_identifiant
from .competences import (
    attribuer_competence, modifier_competence, retirer_competence,
    verifier_cible_qualification, verifier_dates_validite,
)
from .fonctions import appliquer_fonction, verifier_attribution_fonctions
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
    Nature.MATRICULE: "username", Nature.EMAIL: "email",
}


def droits_demandes(auteur):
    if not auteur.is_authenticated or not auteur.is_active:
        return False, []
    administration = peut_gerer_fonctions(auteur)
    qualifications = [
        operation for operation, droit in PERMISSIONS_QUALIFICATION.items()
        if auteur.has_perm(droit)
    ]
    return administration, qualifications


def demandes_visibles(auteur, droits):
    administration, qualifications = droits
    types = Q(nature=Nature.QUALIFICATION, operation__in=qualifications)
    if administration:
        types |= ~Q(nature=Nature.QUALIFICATION)

    demandes = DemandeProfil.objects.filter(
        types, demandeur__is_staff=False, demandeur__is_superuser=False,
    ).exclude(demandeur=auteur).exclude(etat=Etat.VERIFICATION)
    if not auteur.is_superuser:
        utilisateur = auteur.__class__
        demandes = demandes.filter(
            ~Exists(utilisateur.groups.through.objects.filter(user_id=OuterRef("demandeur_id"))),
            ~Exists(utilisateur.user_permissions.through.objects.filter(user_id=OuterRef("demandeur_id"))),
        )
    return demandes


def compter_demandes(auteur, droits):
    if not any(droits):
        return 0
    return demandes_visibles(auteur, droits).filter(
        etat=Etat.ATTENTE, demandeur__is_active=True,
    ).filter(Exists(ProfilAgent.objects.filter(
        pk=OuterRef("profil_origine"), utilisateur_id=OuterRef("demandeur_id"),
    ))).count()


def verifier_validateur(auteur, demande, profil):
    if demande.nature == Nature.QUALIFICATION:
        exiger_permission(auteur, PERMISSIONS_QUALIFICATION[demande.operation])
        verifier_cible_qualification(auteur, profil)
    elif demande.nature == Nature.FONCTION:
        verifier_attribution_fonctions(auteur, profil)
    else:
        exiger_gestion_compte(auteur, profil.utilisateur)
        exiger_permission(auteur, "auth.change_user")


def lire_attribution(profil, reference):
    return CompetenceAgent.objects.filter(profil=profil, competence_id=reference).first()


def etat_officiel(profil, nature, reference):
    if nature in CHAMPS_COMPTE:
        return getattr(profil.utilisateur, CHAMPS_COMPTE[nature])
    if nature == Nature.GRADE:
        return profil.grade_id
    if nature == Nature.FONCTION:
        return profil.fonctions.filter(pk=reference).exists()
    attribution = lire_attribution(profil, reference)
    if attribution is None:
        return None
    return dates_json(attribution.date_validation, attribution.date_expiration)


def dates_json(debut, fin):
    return [debut.isoformat() if debut else None, fin.isoformat() if fin else None]


def obtenir_reference(modele, identifiant, *, active=False):
    cible = modele.objects.filter(pk=verifier_identifiant(identifiant)).first()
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
    elif nature == Nature.EMAIL:
        proposee = verifier_email_unique(valeur, profil.utilisateur_id)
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
        etat=Etat.VERIFICATION if nature == Nature.EMAIL else Etat.ATTENTE,
    )
    if nature == Nature.EMAIL:
        from .verification_email import contexte_email

        SecuriteCompte.objects.get_or_create(utilisateur=auteur)
        demande.contexte_email = contexte_email(auteur)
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
    demande.validateur = auteur if etat != Etat.ANNULEE else None
    demande.commentaire_decision = commentaire
    demande.preuve_email = demande.contexte_email = ""
    demande.preuve_expire_le = None
    demande.save(update_fields=[
        "etat", "traite_le", "validateur", "commentaire_decision",
        "preuve_email", "preuve_expire_le", "contexte_email",
    ])
    journaliser(auteur=auteur, action=f"demande_profil.{etat}", objet=demande)


@transaction.atomic
def annuler_demande(*, auteur_id, identifiant):
    auteur = charger_auteur(auteur_id)
    demande = DemandeProfil.objects.filter(pk=identifiant, demandeur=auteur).first()
    if demande is None or not demande.annulable:
        raise ValidationError("Cette demande ne peut plus être annulée.")
    terminer(demande, Etat.ANNULEE, auteur=auteur)


def situation_demande(demande, profil, actuelle):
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
            verifier_matricule_unique(demande.proposee, profil.utilisateur_id)
        elif demande.nature == Nature.EMAIL:
            from .verification_email import contexte_email

            if demande.contexte_email != contexte_email(profil.utilisateur):
                raise ValidationError("Le contexte de sécurité du compte a changé.")
            verifier_email_unique(demande.proposee, profil.utilisateur_id)
        elif demande.nature == Nature.GRADE:
            obtenir_reference(Grade, demande.proposee, active=True)
        elif demande.nature == Nature.FONCTION:
            obtenir_reference(FonctionAgent, demande.reference, active=demande.proposee)
        elif demande.nature == Nature.QUALIFICATION:
            obtenir_reference(Competence, demande.reference, active=demande.proposee is not None)
            if demande.proposee is not None:
                verifier_dates_validite(*demande.proposee)
    except ValidationError as erreur:
        return Etat.OBSOLETE, " ".join(erreur.messages)
    return None, ""


def appliquer_proposition(auteur, demande, profil):
    if demande.nature == Nature.FONCTION:
        fonction = obtenir_reference(FonctionAgent, demande.reference, active=demande.proposee)
        appliquer_fonction(auteur=auteur, profil=profil, fonction=fonction, attribuer=demande.proposee)
    elif demande.nature == Nature.QUALIFICATION:
        arguments = {"validateur_id": auteur.pk}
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
def decider_demande(*, auteur_id, identifiant, decision, commentaire=""):
    auteur = charger_auteur(auteur_id)
    demande = DemandeProfil.objects.select_related("demandeur").filter(pk=identifiant).first()
    if demande is None:
        raise ValidationError("Demande introuvable.")
    profil = ProfilAgent.objects.filter(utilisateur=demande.demandeur).first()
    # Les protections s’appliquent aussi à la clôture si le profil a disparu.
    cible = profil if profil is not None else ProfilAgent(utilisateur=demande.demandeur)
    verifier_validateur(auteur, demande, cible)
    if demande.etat != Etat.ATTENTE:
        raise ValidationError("Cette demande n’est plus en attente.")

    commentaire = valider_commentaire(commentaire)
    actuelle = etat_officiel(profil, demande.nature, demande.reference) if profil else None
    situation, raison = situation_demande(demande, profil, actuelle)
    if decision == Etat.REFUSEE:
        if not commentaire:
            raise ValidationError("Indiquez le motif du refus.")
    elif decision == Etat.ACCEPTEE:
        if situation is not None:
            raise ValidationError(raison)
        appliquer_proposition(auteur, demande, profil)
    elif not situation or decision != situation:
        raise ValidationError("L’état officiel ne permet pas cette décision.")

    if decision in {Etat.OBSOLETE, Etat.SATISFAITE} and not commentaire:
        commentaire = raison
    terminer(demande, decision, auteur=auteur, commentaire=commentaire)
    return demande
