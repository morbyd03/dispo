from django.contrib.auth.hashers import make_password
from django.core import signing
from django.db import transaction
from django.core.exceptions import ValidationError
from django.utils.crypto import constant_time_compare
from django.views.decorators.debug import sensitive_variables

from .. import catalogue_habilitations as cat
from ..autorisations import exiger_gestion_compte
from ..limitations_securite import empreinte
from ..models import SecuriteCompte
from .droits import empreinte_droits_agent, etat_securite, empreinte as empreinte_droits
from .agents import charger_auteur
from .journal import journaliser
from .securite import changement_mot_de_passe_requis, revoquer_acces_compte


SIGNATURE = "planning.definition_mot_de_passe"


def etat_definition_mot_de_passe(auteur, profil):
    cible = profil.utilisateur
    securite = SecuriteCompte.objects.filter(utilisateur=cible).first()
    return empreinte(SIGNATURE, (
        empreinte_droits(etat_securite(auteur)), profil.pk, cible.pk, cible.password, empreinte_droits_agent(profil),
        cible.username, cible.email,
        securite.generation_import.hex if securite else None,
    ))


def preparer_definition_mot_de_passe(auteur, profil):
    return signing.dumps(etat_definition_mot_de_passe(auteur, profil), salt=SIGNATURE)


@sensitive_variables("donnees")
@transaction.atomic
def preparer_mot_de_passe_agent(auteur, profil, donnees):
    """Applique la définition validée dans la transaction de gestion du compte."""
    auteur = charger_auteur(auteur.pk)
    profil.refresh_from_db()
    exiger_gestion_compte(auteur, profil.utilisateur, cat.MOT_DE_PASSE)
    try:
        etat = signing.loads(donnees["confirmation"], salt=SIGNATURE, max_age=1800)
    except signing.BadSignature:
        etat = ""
    if not constant_time_compare(etat, etat_definition_mot_de_passe(auteur, profil)):
        raise ValidationError("Ce formulaire a expiré ou le compte a changé. Rechargez la fiche.")

    from .droits import preparer_operation

    return preparer_operation(auteur_id=auteur.pk, operation={
        "type": "mot_de_passe", "agent": profil.pk,
        "mot_de_passe_hache": make_password(donnees["new_password1"]),
        "changement_requis": donnees["exiger_changement"] or changement_mot_de_passe_requis(profil.utilisateur_id),
    })


@sensitive_variables("operation")
def appliquer_mot_de_passe(auteur, profil, operation):
    cible = profil.utilisateur
    exiger_gestion_compte(auteur, cible, cat.MOT_DE_PASSE)
    changement_requis = operation["changement_requis"]
    cible.password = operation["mot_de_passe_hache"]
    cible.save(update_fields=["password"])
    revoquer_acces_compte(cible.pk, changement_requis=changement_requis, mot_de_passe_administre=True)
    journaliser(auteur=auteur, action="agent.definir_mot_de_passe", objet=profil, details={
        "utilisateur_id": cible.pk, "changement_requis": changement_requis,
    })
    return [], None, {
        "compte": cible.get_full_name() or cible.username,
        "mot de passe": "Remplacé",
        "changement à la connexion": "Obligatoire" if changement_requis else "Facultatif",
        "sessions": "Révoquées",
    }
