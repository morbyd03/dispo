from django.core.exceptions import ValidationError
from django.db import connection, transaction
from django.db.models import F
from django.utils import timezone

from ..migrations import _declencheurs_import_0020 as protection
from ..models import SecuriteCompte


def version_securite_compte(utilisateur_id):
    version = (
        SecuriteCompte.objects
        .filter(utilisateur_id=utilisateur_id)
        .values_list("version", flat=True)
        .first()
    )

    return version if version is not None else 0


@transaction.atomic
def revoquer_acces_compte(utilisateur_id, *, changement_requis=None, mot_de_passe_administre=None):
    securite, _ = SecuriteCompte.objects.get_or_create(
        utilisateur_id=utilisateur_id,
    )

    modifications = {"version": F("version") + 1, "modifie_le": timezone.now()}
    if changement_requis is not None:
        modifications["changement_mot_de_passe_requis"] = changement_requis
    if mot_de_passe_administre is not None:
        modifications["mot_de_passe_administre"] = mot_de_passe_administre
    SecuriteCompte.objects.filter(pk=securite.pk).update(**modifications)

    securite.refresh_from_db()

    return securite.version


def revoquer_acces_comptes(utilisateurs_ids, *, changement_requis_ids=()):
    """Révoque en bloc des comptes dont l’état de sécurité est déjà initialisé."""
    if utilisateurs_ids:
        SecuriteCompte.objects.filter(utilisateur_id__in=utilisateurs_ids).update(
            version=F("version") + 1, modifie_le=timezone.now(),
        )
    if changement_requis_ids:
        SecuriteCompte.objects.filter(utilisateur_id__in=changement_requis_ids).update(
            changement_mot_de_passe_requis=True,
        )


def changement_mot_de_passe_requis(utilisateur_id):
    return SecuriteCompte.objects.filter(
        utilisateur_id=utilisateur_id, changement_mot_de_passe_requis=True,
    ).exists()


def verifier_protection_confirmations():
    if protection.controles(protection.lire_declencheurs(connection)):
        raise ValidationError("Protection des confirmations indisponible. Contactez l’administrateur.")
