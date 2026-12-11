from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import transaction

from ..autorisations import exiger_gestion_statuts
from ..models import StatutDisponibilite
from .agents import charger_auteur
from .journal import differences_etats, journaliser


CHAMPS_STATUT = ("code", "libelle", "description", "couleur", "priorite", "mobilisable")
MESSAGE_IND = "Seule la couleur du statut système IND peut être modifiée."
OPERATIONS_STATUT = {
    "archiver": "change",
    "reactiver": "change",
    "supprimer": "delete",
}


class ConflitStatut(ValidationError):
    pass


def etat_statut(statut):
    return {champ: getattr(statut, champ) for champ in (*CHAMPS_STATUT, "actif")}


def charger_statut_a_modifier(statut_id, version):
    statut = StatutDisponibilite.objects.filter(pk=statut_id).first()
    if statut is None or statut.version != version:
        raise ConflitStatut("Ce statut a changé depuis l’ouverture de la page. Rouvrez le catalogue.")
    return statut


@transaction.atomic
def enregistrer_statut(*, auteur_id, donnees, statut_id=None, version=None, confirmer=False):
    auteur = charger_auteur(auteur_id)
    creation = statut_id is None
    exiger_gestion_statuts(auteur, "add" if creation else "change")
    statut = StatutDisponibilite() if creation else charger_statut_a_modifier(statut_id, version)
    avant = etat_statut(statut)
    if not creation and statut.est_systeme:
        proteges = {**avant, "id": statut.pk, "pk": statut.pk}
        if any(champ != "couleur" and champ in donnees and donnees[champ] != valeur
               for champ, valeur in proteges.items()):
            raise ValidationError(MESSAGE_IND)
        champs = ("couleur",)
    else:
        if donnees["code"].upper() == StatutDisponibilite.CODE_IND:
            raise ValidationError("Le code IND est réservé au statut système.")
        champs = CHAMPS_STATUT
    for champ in champs:
        setattr(statut, champ, donnees[champ])
    statut.full_clean()
    apres = etat_statut(statut)
    changements = differences_etats(avant, apres)

    if creation:
        statut.save()
        journaliser(auteur=auteur, action="statut_disponibilite.creer", objet=statut, details=apres)
    elif changements:
        if statut.declarations.exists() and confirmer is not True:
            raise ValidationError("Confirmez l’application des modifications aux déclarations existantes.")
        statut.version = uuid4()
        statut.save()
        journaliser(
            auteur=auteur, action="statut_disponibilite.modifier", objet=statut,
            details={"changements": changements},
        )
    return statut


@transaction.atomic
def appliquer_operation_statut(*, auteur_id, statut_id, version, operation, confirmer=False):
    auteur = charger_auteur(auteur_id)
    exiger_gestion_statuts(auteur, OPERATIONS_STATUT[operation])
    statut = charger_statut_a_modifier(statut_id, version)
    if statut.est_systeme:
        raise ValidationError(MESSAGE_IND)
    if confirmer is not True:
        raise ValidationError("Confirmez cette opération.")

    if operation == "supprimer":
        if statut.deja_utilise is not False or statut.declarations.exists():
            raise ValidationError("L’absence d’utilisation de ce statut n’est pas établie. Vous pouvez l’archiver.")
        journaliser(
            auteur=auteur, action="statut_disponibilite.supprimer", objet=statut,
            details=etat_statut(statut),
        )
        statut.delete()
        return

    actif = operation == "reactiver"
    if statut.actif != actif:
        statut.actif = actif
        statut.version = uuid4()
        statut.save(update_fields=["actif", "version"])
        journaliser(
            auteur=auteur, action=f"statut_disponibilite.{operation}", objet=statut,
            details={"code": statut.code, "actif": actif},
        )
