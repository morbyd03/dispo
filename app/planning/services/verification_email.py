from datetime import timedelta
from pathlib import Path
from secrets import token_urlsafe

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import get_connection, send_mail
from django.core.mail.backends.console import EmailBackend as CourrielConsole
from django.core.mail.backends.filebased import EmailBackend as CourrielFichier
from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.views.decorators.debug import sensitive_variables

from ..limitations_securite import (
    atteint, cle_bornee, empreinte, enregistrer_tentative, lire_compteur, reserver_courriel,
)
from ..models import DemandeProfil, SecuriteCompte
from .journal import journaliser
from .profil import charger_profil_personnel


DUREE_PREUVE = timedelta(minutes=30)
ETATS = DemandeProfil.Etat


def contexte_email(auteur):
    securite = SecuriteCompte.objects.filter(utilisateur=auteur).first()
    return empreinte("contexte-email-profil", (
        auteur.pk, auteur.email, auteur.username, auteur.is_active,
        securite.version if securite else None, securite.generation_import if securite else None,
    ))


def empreinte_preuve(demande, code):
    return empreinte("preuve-email-profil", (
        demande.pk, demande.demandeur_id, demande.proposee, demande.contexte_email, code,
    ))


def obtenir_demande_email(auteur, profil, identifiant):
    demande = DemandeProfil.objects.filter(
        pk=identifiant, demandeur=auteur, nature=DemandeProfil.Nature.EMAIL,
        profil_origine=profil.pk, etat=ETATS.VERIFICATION,
    ).first()
    if demande is None or demande.contexte_email != contexte_email(auteur):
        raise ValidationError("Cette vérification est indisponible. Consultez vos demandes.")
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
        demande.preuve_expire_le = maintenant + DUREE_PREUVE
        demande.save(update_fields=["preuve_email", "preuve_expire_le"])

    lien = settings.DISPO_ORIGINE + reverse("verifier_email_profil", args=[demande.pk])
    try:
        # Le code reste dans le courriel et le corps du POST, hors des URL et des journaux HTTP.
        envoi = send_mail(
            "Vérifiez votre nouvelle adresse e-mail diSPo",
            f"Ouvrez {lien}\n\n"
            f"Saisissez ce code dans les 30 minutes : {code}\n\n"
            "Vous pouvez ignorer ce message si vous n’avez pas demandé ce changement.",
            settings.DEFAULT_FROM_EMAIL, [demande.proposee], connection=connexion_verification(),
        )
    except Exception:
        envoi = 0
    if envoi != 1:
        raise ValidationError("Le courriel n’a pas pu être envoyé. Vous pouvez renouveler l’envoi.")


@transaction.atomic
@sensitive_variables("code")
def verifier_preuve(*, auteur_id, identifiant, code):
    auteur, profil = charger_profil_personnel(auteur_id)
    demande = obtenir_demande_email(auteur, profil, identifiant)
    if (
        not demande.preuve_email
        or demande.preuve_expire_le is None
        or demande.preuve_expire_le <= timezone.now()
        or not constant_time_compare(demande.preuve_email, empreinte_preuve(demande, code))
    ):
        raise ValidationError("Le code est invalide ou expiré.")
    demande.etat = ETATS.ATTENTE
    demande.preuve_email = ""
    demande.preuve_expire_le = None
    demande.save(update_fields=["etat", "preuve_email", "preuve_expire_le"])
    journaliser(auteur=auteur, action="demande_profil.email_verifie", objet=demande)
