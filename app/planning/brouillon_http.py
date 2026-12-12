"""Adaptation HTTP des services du brouillon hebdomadaire."""

import json
import logging
import re
from functools import wraps
from sqlite3 import SQLITE_BUSY, SQLITE_LOCKED

from django.core.exceptions import PermissionDenied
from django.db import OperationalError
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.utils.cache import add_never_cache_headers

from .services.confirmation_brouillon import (
    TAILLE_CONTEXTE, TAILLE_PREUVE, ConflitBrouillon, ErreurBrouillonTechnique,
    ExpirationBrouillon, confirmer_brouillon, consulter_recu_brouillon,
    ouvrir_brouillon, preparer_brouillon, synchroniser_brouillon,
)
from .services.ecritures_disponibilites import ResultatDisponibilitesIncertain
from .services.transport_brouillon import (
    TAILLE_INTENTIONS, ErreurBrouillonServeur, identifiant, lire_json,
)

TAILLE_CORPS = TAILLE_CONTEXTE + TAILLE_INTENTIONS + TAILLE_PREUVE + 1024
TAILLE_REQUETE_GET = 256
PERIMETRE = {"profil_id", "lundi"}
COMMANDE = PERIMETRE | {"contexte", "intentions", "operation_id"}
SYNCHRONISATION = PERIMETRE | {"contexte", "intentions", "index", "mode"}
LIMITES_METIER = {
    "intentions_trop_volumineuses", "trop_d_intentions", "instantane_trop_volumineux",
    "contexte_trop_volumineux", "catalogue_trop_volumineux",
}


class ErreurRequete(ValueError):
    def __init__(self, code="requete_invalide", statut=400):
        self.code = code
        self.statut = statut


def reponse_json(donnees, statut=200):
    reponse = JsonResponse(donnees, status=statut)
    add_never_cache_headers(reponse)
    return reponse


def reponse_erreur(code, statut, *, index=None, jour=None):
    erreur = {"code": code}
    if index is not None:
        erreur["index"] = index
    if jour is not None:
        erreur["jour"] = jour.isoformat()
    reponse = reponse_json({"erreur": erreur}, statut)
    if statut == 503:
        reponse["Retry-After"] = "5"
    return reponse


def est_vue_brouillon(fonction):
    return getattr(fonction, "methode_brouillon", None) is not None


def _lire_longueur(request):
    longueur = request.META.get("CONTENT_LENGTH", "")
    if not longueur:
        return None
    if re.fullmatch(r"[0-9]+", longueur) is None:
        raise ErreurRequete()
    chiffres = longueur.lstrip("0") or "0"
    if len(chiffres) > len(str(TAILLE_CORPS)) or int(chiffres) > TAILLE_CORPS:
        raise ErreurRequete("corps_trop_volumineux", 413)
    return int(chiffres)


class ReceptionBrouillonMiddleware:
    """Contrôle le transport avant que Django tente de lire un formulaire POST."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        if not est_vue_brouillon(view_func):
            return None
        methode = view_func.methode_brouillon
        if request.method != methode:
            reponse = reponse_erreur("methode_interdite", 405)
            reponse["Allow"] = methode
            return reponse
        if not request.user.is_authenticated:
            return reponse_erreur("authentification_requise", 401)
        try:
            longueur = _lire_longueur(request)
            if methode == "GET":
                if longueur or request.headers.get("Transfer-Encoding"):
                    raise ErreurRequete()
            elif (
                request.content_type != "application/json"
                or set(request.content_params) - {"charset"}
                or request.content_params.get("charset", "utf-8").lower() != "utf-8"
                or request.headers.get("Content-Encoding", "identity").lower() != "identity"
            ):
                raise ErreurRequete("format_non_pris_en_charge", 415)
        except ErreurRequete as erreur:
            return reponse_erreur(erreur.code, erreur.statut)
        return None

    def process_exception(self, request, exception):
        if not est_vue_brouillon(request.resolver_match.func):
            return None
        logging.getLogger(__name__).error(
            "Erreur pendant le raccordement du brouillon (%s, %s)",
            request.resolver_match.url_name, type(exception).__name__,
        )
        return reponse_erreur("erreur_interne", 500)


def _identifiant_decimal(valeur):
    if not isinstance(valeur, str) or re.fullmatch(r"[1-9][0-9]{0,18}", valeur) is None:
        raise ValueError
    return identifiant(int(valeur))


def _lire_intentions(intentions):
    if not isinstance(intentions, list):
        raise ErreurRequete("intentions_invalides")
    for index, intention in enumerate(intentions):
        if not isinstance(intention, dict):
            continue
        cible = intention.get("cible")
        try:
            if "statut" in intention:
                intention["statut"] = _identifiant_decimal(intention["statut"])
            if isinstance(cible, dict):
                if "statut" in cible:
                    cible["statut"] = _identifiant_decimal(cible["statut"])
                source = cible.get("source")
                if isinstance(source, str) and len(source) != 36:
                    cible["source"] = _identifiant_decimal(source)
                elif not isinstance(source, str):
                    raise ValueError
        except ValueError as erreur:
            raise ErreurBrouillonServeur("intention_invalide", index=index) from erreur
    try:
        return json.dumps(
            intentions, separators=(",", ":"), ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (ValueError, RecursionError) as erreur:
        raise ErreurRequete("intentions_invalides") from erreur


def _lire_corps(request):
    if request.META.get("QUERY_STRING"):
        raise ErreurRequete()
    longueur = _lire_longueur(request)
    # Gunicorn délimite lui-même le flux en transfert segmenté. WSGI ordinaire
    # passe par le flux Django limité à Content-Length.
    flux = request.META["wsgi.input"] if longueur is None and request.META.get(
        "wsgi.input_terminated",
    ) else request
    try:
        corps = flux.read(TAILLE_CORPS + 1)
    except OSError as erreur:
        raise ErreurRequete() from erreur
    if len(corps) > TAILLE_CORPS:
        raise ErreurRequete("corps_trop_volumineux", 413)
    if longueur is not None and len(corps) != longueur:
        raise ErreurRequete()
    try:
        return lire_json(corps)
    except (ValueError, RecursionError) as erreur:
        raise ErreurRequete() from erreur


def _parametres(request, champs):
    if request.method == "GET":
        if len(request.META.get("QUERY_STRING", "")) > TAILLE_REQUETE_GET:
            raise ErreurRequete("parametres_trop_volumineux", 414)
        if any(len(valeurs) != 1 for _, valeurs in request.GET.lists()):
            raise ErreurRequete()
        donnees = request.GET.dict()
    else:
        donnees = _lire_corps(request)
    if not isinstance(donnees, dict) or donnees.keys() != champs:
        raise ErreurRequete()
    try:
        donnees["profil_id"] = _identifiant_decimal(donnees["profil_id"])
    except ValueError as erreur:
        raise ErreurRequete("profil_invalide") from erreur
    for champ, limite in (("contexte", TAILLE_CONTEXTE), ("preuve", TAILLE_PREUVE)):
        if champ in donnees:
            jeton = donnees[champ]
            if not isinstance(jeton, str) or not jeton or not jeton.isascii():
                raise ErreurRequete(f"{champ}_invalide")
            if len(jeton) > limite:
                raise ErreurRequete(f"{champ}_trop_volumineux", 413)
    if "intentions" in donnees:
        donnees["intentions"] = _lire_intentions(donnees["intentions"])
    if "mode" in donnees and (
        donnees["mode"] not in ("consulter", "reprendre") or type(donnees["index"]) is not int
    ):
        raise ErreurRequete()
    return donnees


def _contention(erreur):
    if isinstance(erreur, ErreurBrouillonTechnique):
        erreur = erreur.__cause__
    code = getattr(getattr(erreur, "__cause__", None), "sqlite_errorcode", None)
    return isinstance(code, int) and (code & 0xFF) in {SQLITE_BUSY, SQLITE_LOCKED}


def _erreur_service(erreur):
    if isinstance(erreur, PermissionDenied):
        return reponse_erreur("acces_refuse", 403)
    if isinstance(erreur, ResultatDisponibilitesIncertain):
        return reponse_erreur("resultat_incertain", 503)
    if isinstance(erreur, (ErreurBrouillonTechnique, OperationalError)):
        if _contention(erreur):
            return reponse_erreur("contention", 503)
        return reponse_erreur(getattr(erreur, "code", "etat_indisponible"), 503)
    statut = 400
    if isinstance(erreur, (ConflitBrouillon, ExpirationBrouillon)):
        statut = 409
    elif erreur.code in LIMITES_METIER:
        statut = 413
    return reponse_erreur(erreur.code, statut, index=erreur.index, jour=erreur.jour)


def _serialiser_resultat(resultat):
    if "profil_id" in resultat:
        return {**resultat, "profil_id": str(resultat["profil_id"])}
    for jour in resultat["jours"]:
        jour["fragments"] = [
            {**fragment, "source": str(fragment["source"]), "statut": str(fragment["statut"])}
            for fragment in jour["fragments"]
        ]
    if "reprise" in resultat:
        _serialiser_resultat(resultat["reprise"])
    return resultat


def _point_entree(methode, champs, service):
    @wraps(service)
    def vue(request):
        try:
            donnees = _parametres(request, champs)
            resultat = service(auteur_id=request.user.pk, **donnees)
        except ErreurRequete as erreur:
            return reponse_erreur(erreur.code, erreur.statut)
        except (PermissionDenied, ResultatDisponibilitesIncertain, ErreurBrouillonServeur, OperationalError) as erreur:
            return _erreur_service(erreur)
        if resultat is None:
            return reponse_erreur("recu_introuvable", 404)
        if service is ouvrir_brouillon:
            get_token(request)
        return reponse_json(_serialiser_resultat(resultat))

    vue.methode_brouillon = methode
    return vue


ouvrir = _point_entree("GET", PERIMETRE, ouvrir_brouillon)
preparer = _point_entree("POST", COMMANDE, preparer_brouillon)
confirmer = _point_entree("POST", COMMANDE | {"preuve"}, confirmer_brouillon)
consulter_recu = _point_entree("GET", PERIMETRE | {"operation_id"}, consulter_recu_brouillon)
synchroniser = _point_entree("POST", SYNCHRONISATION, synchroniser_brouillon)
