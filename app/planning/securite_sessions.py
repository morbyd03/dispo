from datetime import datetime, timezone as fuseau

from django.conf import settings
from django.contrib.auth import logout, get_user_model
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.shortcuts import redirect
from django.utils import timezone
from django.utils.cache import add_never_cache_headers

from .autorisations import compte_privilegie, habilitations_requete
from .models import SecuriteCompte
from .services.securite import version_securite_compte


CLE_VERSION_SESSION = "dispo_version_securite"
CLE_EXPIRATION_SESSION = "dispo_expiration_absolue"
CLE_PERSISTANCE_SESSION = "dispo_session_persistante"


def configurer_duree_session(request, user, rester_connecte=False):
    privilegie = compte_privilegie(user)
    persistante = rester_connecte and not privilegie
    if privilegie:
        duree = settings.DISPO_SESSION_PRIVILEGIEE
    elif persistante:
        duree = settings.DISPO_SESSION_PERSISTANTE
    else:
        duree = settings.DISPO_SESSION_NAVIGATEUR

    expiration = int(timezone.now().timestamp()) + duree
    request.session[CLE_EXPIRATION_SESSION] = expiration
    request.session[CLE_PERSISTANCE_SESSION] = persistante
    request.session.set_expiry(datetime.fromtimestamp(expiration, fuseau.utc) if persistante else 0)


@receiver(
    user_logged_in,
    dispatch_uid="planning.enregistrer_version_securite",
)
def enregistrer_version_securite(sender, request, user, **kwargs):
    if request is not None:
        request.session[CLE_VERSION_SESSION] = (
            version_securite_compte(user.pk)
        )
        configurer_duree_session(request, user)


def lire_etat_session(utilisateur):
    return SecuriteCompte.objects.filter(utilisateur=utilisateur).values_list(
        "version", "changement_mot_de_passe_requis",
    ).first() or (0, False)


def session_securite_valide(request, *, etat=None, lecture_http=False):
    utilisateur = request.user

    if not utilisateur.is_authenticated:
        return False

    version_session = request.session.get(
        CLE_VERSION_SESSION
    )
    expiration = request.session.get(CLE_EXPIRATION_SESSION)

    if etat is None:
        etat = lire_etat_session(utilisateur)
    if not (
        utilisateur.is_active
        and type(expiration) is int
        and expiration > timezone.now().timestamp()
        and type(version_session) is int
        and version_session == etat[0]
    ):
        return False

    if not request.session.get(CLE_PERSISTANCE_SESSION):
        return True
    droits = habilitations_requete(request) if lecture_http else None
    return not compte_privilegie(utilisateur, droits=droits)


def actualiser_utilisateur_session(request):
    from django.utils.crypto import constant_time_compare

    utilisateur = request.user

    if not utilisateur.is_authenticated:
        return False

    utilisateur_actualise = (
        get_user_model().objects
        .filter(pk=utilisateur.pk, is_active=True)
        .first()
    )

    if utilisateur_actualise is None:
        logout(request)
        return False

    empreinte_session = request.session.get(
        "_auth_user_hash", ""
    )

    if not constant_time_compare(
        empreinte_session,
        utilisateur_actualise.get_session_auth_hash(),
    ):
        logout(request)
        return False

    request.user = utilisateur_actualise
    request._cached_user = utilisateur_actualise

    if not session_securite_valide(request):
        logout(request)
        return False

    return True


class VerificationSecuriteSessionMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        utilisateur = request.user

        if utilisateur.is_authenticated:
            # La version est contrôlée après la lecture des droits affichés.
            # Un gain concurrent ne peut pas ouvrir un GET avec l’ancienne session.
            if request.method in {"GET", "HEAD"}:
                habilitations_requete(request)
            etat = lire_etat_session(utilisateur)
            if session_securite_valide(request, etat=etat, lecture_http=True):
                request._dispo_changement_requis = etat[1]
            else:
                logout(request)

        elif "_auth_user_id" in request.session:
            logout(request)

        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        exceptions = {
            "changer_mot_de_passe", "logout", "admin:logout", "password_reset",
            "password_reset_done", "password_reset_confirm", "password_reset_complete",
        }
        if (
            request.user.is_authenticated
            and request.resolver_match.view_name not in exceptions
            and getattr(request, "_dispo_changement_requis", False)
        ):
            reponse = redirect("changer_mot_de_passe")
            add_never_cache_headers(reponse)
            return reponse
        return None
