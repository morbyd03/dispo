import logging
from datetime import timedelta
from functools import partial
from pathlib import Path
from secrets import token_urlsafe

from django.conf import settings
from django.contrib.auth.hashers import check_password
from django.core.exceptions import ValidationError
from django.core.mail import get_connection, send_mail
from django.core.mail.backends.console import EmailBackend as CourrielConsole
from django.core.mail.backends.filebased import EmailBackend as CourrielFichier
from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.views.decorators.debug import sensitive_variables

from ..autorisations import exiger_cible_operationnelle
from ..identites import verifier_email_unique
from ..limitations_securite import (
    atteint, cle_bornee, empreinte, enregistrer_tentative, lire_compteur, reserver_courriel,
)
from ..models import DemandeProfil, SecuriteCompte
from ..securite_sessions import actualiser_utilisateur_session
from .demandes_profil import terminer
from .journal import journaliser
from .securite import revoquer_acces_compte
from .profil import charger_profil_personnel


DUREE_PREUVE = timedelta(minutes=30)
ETATS = DemandeProfil.Etat
logger = logging.getLogger(__name__)


def contexte_email(auteur):
    securite = SecuriteCompte.objects.filter(utilisateur=auteur).first()
    return empreinte("changement-email-personnel", (
        auteur.pk, auteur.email, auteur.username, auteur.is_active, auteur.get_session_auth_hash(),
        securite.version if securite else None, securite.generation_import if securite else None,
    ))


def empreinte_preuve(demande, code):
    return empreinte("preuve-email-profil", (
        demande.pk, demande.demandeur_id, demande.proposee, demande.contexte_email, code,
    ))


def tentative_verification(usage, auteur, maintenant):
    cle = cle_bornee(usage, auteur.pk)
    compteur = lire_compteur(cle, maintenant)
    seuil = settings.DISPO_CONNEXION_SEUIL_COMPTE
    return cle, compteur, seuil


@transaction.atomic
@sensitive_variables("mot_de_passe")
def preparer_changement_email(*, auteur_id, valeur, mot_de_passe):
    auteur, profil = charger_profil_personnel(auteur_id)
    exiger_cible_operationnelle(auteur)
    maintenant = timezone.now()
    cle, compteur, seuil = tentative_verification("email:mot-de-passe", auteur, maintenant)
    if atteint(compteur, seuil):
        return None
    if not check_password(mot_de_passe, auteur.password):
        enregistrer_tentative(cle, compteur, maintenant, seuil, settings.DISPO_CONNEXION_FENETRE,
                               settings.DISPO_CONNEXION_BLOCAGE)
        return None
    if compteur:
        compteur.delete()
    adresse = verifier_email_unique(valeur, auteur.pk)
    if adresse.casefold() == auteur.email.strip().casefold():
        raise ValidationError("Cette adresse est déjà votre adresse officielle.")

    precedentes = DemandeProfil.objects.filter(
        demandeur=auteur, nature=DemandeProfil.Nature.EMAIL, etat__in=DemandeProfil.EN_COURS,
    )
    for demande in precedentes:
        terminer(demande, ETATS.OBSOLETE, auteur=auteur,
                  commentaire="Remplacée par une nouvelle vérification d’adresse e-mail.")
    SecuriteCompte.objects.get_or_create(utilisateur=auteur)
    demande = DemandeProfil.objects.create(
        demandeur=auteur, nature=DemandeProfil.Nature.EMAIL,
        profil_origine=profil.pk, operation=DemandeProfil.Operation.MODIFIER,
        officielle=auteur.email, proposee=adresse, etat=ETATS.VERIFICATION,
        contexte_email=contexte_email(auteur),
    )
    journaliser(auteur=auteur, action="compte.preparer_changement_email", objet=demande)
    return demande


def obtenir_demande_email(auteur, profil, identifiant):
    exiger_cible_operationnelle(auteur)
    demande = DemandeProfil.objects.filter(
        pk=identifiant, demandeur=auteur, nature=DemandeProfil.Nature.EMAIL,
        profil_origine=profil.pk, etat=ETATS.VERIFICATION,
    ).first()
    if (demande is None or demande.contexte_email != contexte_email(auteur)
            or demande.cree_le + DUREE_PREUVE <= timezone.now()):
        raise ValidationError("Cette vérification est indisponible. Recommencez depuis votre profil.")
    return demande


def connexion_verification():
    connexion = get_connection()
    if isinstance(connexion, CourrielConsole) and not isinstance(connexion, CourrielFichier):
        # La simulation locale conserve les codes en dehors des journaux de la console.
        dossier = Path(settings.DISPO_PHOTOS_DIR).parent / "courriels-verification-locaux"
        dossier.mkdir(mode=0o700, parents=True, exist_ok=True)
        return CourrielFichier(file_path=dossier)
    return connexion


@sensitive_variables("code", "lien")
def envoyer_verification(request, identifiant):
    with transaction.atomic():
        if not actualiser_utilisateur_session(request):
            raise ValidationError("Reconnectez-vous pour renouveler la vérification.")
        auteur, profil = charger_profil_personnel(request.user.pk)
        demande = obtenir_demande_email(auteur, profil, identifiant)
        maintenant = timezone.now()
        cle = cle_bornee("courriel:verification-profil", auteur.pk)
        compteur = lire_compteur(cle, maintenant)
        seuil = settings.DISPO_COURRIEL_SEUIL_DESTINATAIRE
        if atteint(compteur, seuil) or not reserver_courriel(request, demande.proposee, maintenant=maintenant):
            raise ValidationError("Limite d’envoi atteinte. Réessayez plus tard.")
        enregistrer_tentative(cle, compteur, maintenant, seuil, settings.DISPO_COURRIEL_FENETRE)
        code = token_urlsafe(32)
        demande.preuve_email = empreinte_preuve(demande, code)
        demande.preuve_expire_le = demande.cree_le + DUREE_PREUVE
        demande.save(update_fields=["preuve_email", "preuve_expire_le"])

    lien = settings.DISPO_ORIGINE + reverse("verifier_email_profil", args=[demande.pk])
    try:
        # Le code reste dans le courriel et le corps du POST, hors des URL et des journaux HTTP.
        envoi = send_mail(
            "Vérifiez votre nouvelle adresse e-mail diSPo",
            f"Ouvrez {lien}\n\n"
            f"Saisissez ce code dans les 30 minutes suivant la préparation du changement : {code}\n\n"
            "Vous pouvez ignorer ce message si vous n’avez pas demandé ce changement.",
            settings.DEFAULT_FROM_EMAIL, [demande.proposee], connection=connexion_verification(),
        )
    except Exception:
        envoi = 0
    if envoi != 1:
        raise ValidationError("Le courriel n’a pas pu être envoyé. Vous pouvez renouveler l’envoi.")


@sensitive_variables("adresse")
def notifier_ancienne_adresse(adresse):
    try:
        envoi = send_mail(
            "Votre adresse e-mail diSPo a changé",
            "L’adresse e-mail officielle de votre compte diSPo a été modifiée. "
            "Si vous n’êtes pas à l’origine du changement, contactez votre responsable.",
            settings.DEFAULT_FROM_EMAIL, [adresse], connection=connexion_verification(),
        )
    except Exception:
        envoi = 0
    if envoi != 1:
        logger.warning("Échec de la notification de changement d’adresse e-mail.")


@transaction.atomic
@sensitive_variables("code")
def verifier_preuve(*, auteur_id, identifiant, code):
    auteur, profil = charger_profil_personnel(auteur_id)
    demande = obtenir_demande_email(auteur, profil, identifiant)
    maintenant = timezone.now()
    cle, compteur, seuil = tentative_verification("email:code", auteur, maintenant)
    if atteint(compteur, seuil):
        return False
    if (
        not demande.preuve_email
        or demande.preuve_expire_le is None
        or demande.preuve_expire_le <= maintenant
        or not constant_time_compare(demande.preuve_email, empreinte_preuve(demande, code))
    ):
        enregistrer_tentative(cle, compteur, maintenant, seuil, settings.DISPO_CONNEXION_FENETRE,
                               settings.DISPO_CONNEXION_BLOCAGE)
        return False

    ancienne_adresse = auteur.email
    auteur.email = verifier_email_unique(demande.proposee, auteur.pk)
    auteur.save(update_fields=["email"])
    terminer(demande, ETATS.ACCEPTEE, auteur=auteur)
    revoquer_acces_compte(auteur.pk)
    if compteur:
        compteur.delete()
    if ancienne_adresse:
        transaction.on_commit(partial(notifier_ancienne_adresse, ancienne_adresse))
    return True
