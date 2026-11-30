from django.core.exceptions import ValidationError

from ..autorisations import exiger_gestion_compte, exiger_permission
from .journal import journaliser


def verifier_attribution_fonctions(auteur, profil):
    exiger_gestion_compte(auteur, profil.utilisateur)
    exiger_permission(auteur, "auth.change_user")


def appliquer_fonction(*, auteur, profil, fonction, attribuer):
    """Applique une opération ciblée dans la transaction du parcours appelant."""
    verifier_attribution_fonctions(auteur, profil)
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
        objet=profil, details={"fonction_id": fonction.pk},
    )
