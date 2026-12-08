from django.core.exceptions import ValidationError

from .. import catalogue_habilitations as cat
from ..autorisations import exiger_cible_operationnelle, exiger_permission
from .journal import journaliser


def verifier_attribution_fonctions(auteur, profil, attribuer, *, droits=None):
    exiger_cible_operationnelle(profil.utilisateur)
    exiger_permission(auteur, cat.FONCTION_AJOUT if attribuer else cat.FONCTION_RETRAIT, droits=droits)


def appliquer_fonction(*, auteur, profil, fonction, attribuer, element_demande_id=None):
    """Applique une opération ciblée dans la transaction du parcours appelant."""
    verifier_attribution_fonctions(auteur, profil, attribuer)
    if attribuer and not fonction.active:
        raise ValidationError("Cette fonction est archivée.")
    presente = profil.fonctions.filter(pk=fonction.pk).exists()
    if presente == attribuer:
        return
    if attribuer:
        profil.fonctions.add(fonction)
    else:
        profil.fonctions.remove(fonction)
    journaliser(
        auteur=auteur, action="fonction.attribuer" if attribuer else "fonction.retirer",
        objet=profil, element_demande_id=element_demande_id, details={
            "fonction_id": fonction.pk,
            **({"modification_personnelle": True} if auteur.pk == profil.utilisateur_id else {}),
        },
    )
