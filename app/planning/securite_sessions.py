from datetime import datetime, timezone as fuseau

from django.conf import settings
from django.contrib.auth import logout, get_user_model
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.shortcuts import redirect
from django.utils import timezone
from django.utils.cache import add_never_cache_headers

from .autorisations import habilitations_requete
from .brouillon_http import est_vue_brouillon, reponse_erreur
from .models import SecuriteCompte
from .services.securite import version_securite_compte


CLE_VERSION_SESSION = "dispo_version_securite"
CLE_EXPIRATION_SESSION = "dispo_expiration_absolue"
CLE_PERSISTANCE_SESSION = "dispo_session_persistante"


def configurer_duree_session(request, user, rester_connecte=False):
    persistante = rester_connecte and not user.is_superuser
    if user.is_superuser:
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


def session_securite_valide(request, *, etat=None):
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

    return not (utilisateur.is_superuser and request.session.get(CLE_PERSISTANCE_SESSION))


def navigation_utilisateur(request):
    """Les requêtes de fond et les préchargements ne prolongent pas la session."""
    if request.method not in {"GET", "POST"} or request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return False
    if any(request.headers.get(nom) for nom in ("Sec-Purpose", "Purpose")):
        return False
    if (request.method == "GET" and request.resolver_match
            and request.resolver_match.view_name == "mes_disponibilites"
            and request.GET.get("reconcilier_brouillon") == "1"):
        return False
    mode = request.headers.get("Sec-Fetch-Mode")
    if mode is not None:
        return mode == "navigate"
    # Les navigateurs anciens ne fournissent pas toujours Fetch Metadata.
    return "text/html" in request.headers.get("Accept", "")


def interaction_brouillon(request):
    return (
        request.headers.get("X-Dispo-Activite") == "utilisateur"
        and request.headers.get("Sec-Fetch-Site", "same-origin") == "same-origin"
        and request.headers.get("Sec-Fetch-Mode") in {None, "same-origin", "cors"}
        and not any(request.headers.get(nom) for nom in ("Sec-Purpose", "Purpose"))
    )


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
            if session_securite_valide(request, etat=etat):
                request._dispo_changement_requis = etat[1]
            else:
                logout(request)

        elif "_auth_user_id" in request.session:
            logout(request)

        reponse = self.get_response(request)
        if (
            reponse.status_code < 400
            and getattr(request, "_dispo_navigation_utilisateur", False)
            and request.user.is_authenticated
            and not request.user.is_superuser
            and request.session.get(CLE_PERSISTANCE_SESSION)
        ):
            expiration = int(timezone.now().timestamp()) + settings.DISPO_SESSION_PERSISTANTE
            if expiration > request.session[CLE_EXPIRATION_SESSION]:
                request.session[CLE_EXPIRATION_SESSION] = expiration
                request.session.set_expiry(datetime.fromtimestamp(expiration, fuseau.utc))
        return reponse

    def process_view(self, request, view_func, view_args, view_kwargs):
        exceptions = {
            "changer_mot_de_passe", "logout", "admin:logout", "password_reset",
            "password_reset_done", "password_reset_confirm", "password_reset_complete",
        }
        vue_brouillon = est_vue_brouillon(view_func)
        if (
            request.user.is_authenticated
            and request.resolver_match.view_name not in exceptions
            and getattr(request, "_dispo_changement_requis", False)
        ):
            if vue_brouillon:
                return reponse_erreur("changement_mot_de_passe_requis", 403)
            reponse = redirect("changer_mot_de_passe")
            add_never_cache_headers(reponse)
            return reponse
        if request.user.is_authenticated and request.session.get(CLE_PERSISTANCE_SESSION):
            request._dispo_navigation_utilisateur = (
                interaction_brouillon(request) if vue_brouillon else navigation_utilisateur(request)
            )
        return None
