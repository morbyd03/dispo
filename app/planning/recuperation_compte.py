import logging
from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.views.decorators.debug import sensitive_variables

from .identites import comptes_par_email
from .limitations_securite import empreinte, reserver_courriel
from .models import DemandeRecuperation, SecuriteCompte
from .securite_jetons import generateur_jetons_compte
from .services.securite import version_securite_compte


logger = logging.getLogger(__name__)
CAPACITE_FILE = 250
TAILLE_LOT = 30
DUREE_FILE = timedelta(minutes=15)


def empreinte_compte(compte):
    return empreinte("recuperation", (
        compte.pk, compte.password, compte.email, compte.is_active, compte.last_login,
        version_securite_compte(compte.pk),
    ))


def enregistrer_demande_recuperation(request, email):
    request.get_host()
    maintenant = timezone.now()
    if not reserver_courriel(request, email.casefold(), maintenant=maintenant):
        return
    if DemandeRecuperation.objects.count() >= CAPACITE_FILE:
        return

    comptes = list(comptes_par_email(email).order_by("pk")[:2])
    compte = comptes[0] if len(comptes) == 1 else None
    if compte and (
        not compte.is_active or (
            not compte.has_usable_password() and not SecuriteCompte.objects.filter(
                utilisateur=compte, mot_de_passe_administre=True,
            ).exists()
        )
    ):
        compte = None
    DemandeRecuperation.objects.create(
        utilisateur=compte, empreinte=empreinte_compte(compte) if compte else "",
        domaine=settings.DISPO_DOMAIN, https=settings.DISPO_HTTPS,
        expire_le=maintenant + DUREE_FILE,
    )


@transaction.atomic
@sensitive_variables()
def prendre_prochaine_demande():
    demande = (
        DemandeRecuperation.objects.select_related("utilisateur")
        .filter(expire_le__gt=timezone.now()).order_by("pk").first()
    )
    if demande is None:
        return None
    demande.delete()
    compte = demande.utilisateur
    if compte is None or not constant_time_compare(demande.empreinte, empreinte_compte(compte)):
        return ()
    if list(comptes_par_email(compte.email).values_list("pk", flat=True)[:2]) != [compte.pk]:
        return ()
    return compte, {
        "uid": urlsafe_base64_encode(force_bytes(compte.pk)),
        "user": compte,
        "token": generateur_jetons_compte.make_token(compte),
        "protocol": settings.DISPO_SCHEME,
        "domain": settings.DISPO_DOMAIN,
        "dispo_name": settings.DISPO_MARQUE,
        "dispo_objet_courriel": settings.DISPO_OBJET_COURRIEL,
    }


@sensitive_variables()
def traiter_demandes_recuperation(*, arret_demande=lambda: False):
    if arret_demande():
        return
    DemandeRecuperation.objects.filter(expire_le__lte=timezone.now()).delete()
    for _ in range(TAILLE_LOT):
        if arret_demande():
            break
        element = prendre_prochaine_demande()
        if element is None:
            break
        if not element:
            continue
        compte, contexte = element
        try:
            sujet = render_to_string("registration/password_reset_subject.txt", contexte)
            message = render_to_string("registration/password_reset_email.html", contexte)
            if send_mail(" ".join(sujet.splitlines()), message, settings.DEFAULT_FROM_EMAIL, [compte.email]) != 1:
                logger.error("Courriel de récupération non remis au transport.")
        except Exception:
            logger.error("Échec du traitement d’un courriel de récupération.")
