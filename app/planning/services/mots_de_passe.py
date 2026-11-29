from django.core import signing
from django.core.exceptions import ValidationError
from django.utils.crypto import constant_time_compare
from django.views.decorators.debug import sensitive_variables

from ..limitations_securite import empreinte
from ..models import SecuriteCompte
from .droits import empreinte_droits_agent
from .journal import journaliser
from .securite import changement_mot_de_passe_requis, revoquer_acces_compte


SIGNATURE = "planning.definition_mot_de_passe"


def etat_definition_mot_de_passe(auteur, profil):
    cible = profil.utilisateur
    securite = SecuriteCompte.objects.filter(utilisateur=cible).first()
    return empreinte(SIGNATURE, (
        auteur.pk, profil.pk, cible.pk, cible.password, empreinte_droits_agent(profil),
        cible.username, cible.email,
        securite.generation_import.hex if securite else None,
    ))


def preparer_definition_mot_de_passe(auteur, profil):
    return signing.dumps(etat_definition_mot_de_passe(auteur, profil), salt=SIGNATURE)


@sensitive_variables("donnees")
def definir_mot_de_passe_agent(auteur, profil, donnees):
    """Applique la définition validée dans la transaction de gestion du compte."""
    try:
        etat = signing.loads(donnees["confirmation"], salt=SIGNATURE, max_age=1800)
    except signing.BadSignature:
        etat = ""
    if not constant_time_compare(etat, etat_definition_mot_de_passe(auteur, profil)):
        raise ValidationError("Ce formulaire a expiré ou le compte a changé. Rechargez la fiche.")

    cible = profil.utilisateur
    changement_requis = donnees["exiger_changement"] or changement_mot_de_passe_requis(cible.pk)
    cible.set_password(donnees["new_password1"])
    cible.save(update_fields=["password"])
    revoquer_acces_compte(cible.pk, changement_requis=changement_requis)
    journaliser(auteur=auteur, action="agent.definir_mot_de_passe", objet=profil, details={
        "utilisateur_id": cible.pk, "changement_requis": changement_requis,
    })
