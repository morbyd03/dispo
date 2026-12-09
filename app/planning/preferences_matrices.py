"""Préférences d’affichage indépendantes des attributions et des lots."""
import json
from uuid import uuid4

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import OperationalError, transaction
from django.http import Http404, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from . import catalogue_habilitations as cat
from .autorisations import (
    exiger_administrateur_dispo, habilitations_requete,
    peut_gerer_fonctions, peut_gerer_qualifications,
)
from .models import Competence, FonctionAgent, PreferenceOrdreMatrice, ProfilHabilitation
from .services.lots_habilitations import ADMIN

DOMAINES = {
    "Disponibilités": "disponibilites",
    "Personnel": "personnel", "Fonctions": "fonctions", "Qualifications": "qualifications",
    "Demandes": "demandes", "Assistance aux comptes": "assistance", "CSV": "csv",
    "Journal": "journal", "Référentiels": "referentiels",
}
LIMITE_OCTETS = 256 * 1024
LIMITE_IDENTIFIANTS = 5000


def groupe_qualification(categorie_id):
    return f"categorie-{categorie_id}" if categorie_id is not None else "sans-categorie"


def colonnes_officielles(request, mode):
    droits = habilitations_requete(request)
    groupes = {}
    if mode == "fonctions":
        if not peut_gerer_fonctions(request.user, droits=droits):
            raise PermissionDenied
        groupes["fonctions"] = [str(pk) for pk in FonctionAgent.objects.order_by("nom", "pk").values_list("pk", flat=True)]
    elif mode == "qualifications":
        if not peut_gerer_qualifications(request.user, droits=droits):
            raise PermissionDenied
        for pk, cat_id in Competence.objects.filter(active=True).values_list("pk", "categorie_id"):
            groupes.setdefault(groupe_qualification(cat_id), []).append(str(pk))
    elif mode in {"profils", "individuelles", "gestion"}:
        exiger_administrateur_dispo(request.user, droits=droits)
        if mode == "profils":
            profils = ProfilHabilitation.objects.order_by("pk").values_list("pk", "nom")
            groupes["profils"] = [ADMIN, *(str(pk) for pk, _ in sorted(profils, key=lambda p: p[1].casefold()))]
        else:
            for code, droit in cat.CATALOGUE.items():
                groupes.setdefault(DOMAINES[droit.domaine], []).append(code)
    else:
        raise Http404
    return groupes


def ordre_complet(officiel, memorise):
    existants = {groupe: colonnes for groupe, colonnes in memorise if groupe in officiel}
    ordre = dict.fromkeys([*existants, *officiel])
    resultat = []
    for groupe in ordre:
        autorises = set(officiel[groupe])
        choisis = dict.fromkeys(c for c in existants.get(groupe, ()) if c in autorises)
        resultat.append([groupe, list(dict.fromkeys([*choisis, *officiel[groupe]]))])
    return resultat


def lire_ordre(ordre, officiel):
    if not isinstance(ordre, list) or len(ordre) > len(officiel):
        raise ValueError
    groupes = set()
    nombre = 0
    for entree in ordre:
        if not isinstance(entree, list) or len(entree) != 2:
            raise ValueError
        groupe, colonnes = entree
        if not isinstance(groupe, str) or groupe in groupes or groupe not in officiel or not isinstance(colonnes, list):
            raise ValueError
        groupes.add(groupe)
        nombre += len(colonnes)
        if nombre > LIMITE_IDENTIFIANTS or len(colonnes) > len(officiel[groupe]):
            raise ValueError
        autorises = set(officiel[groupe])
        vues = set()
        for colonne in colonnes:
            if not isinstance(colonne, str) or colonne not in autorises or colonne in vues:
                raise ValueError
            vues.add(colonne)
    return ordre


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def preference_matrice(request, mode):
    filtres = {"utilisateur": request.user, "matrice": mode}
    try:
        if request.method == "GET":
            officiel = colonnes_officielles(request, mode)
            preference = PreferenceOrdreMatrice.objects.filter(**filtres).first()
            return JsonResponse({
                "ordre": ordre_complet(officiel, preference.ordre if preference else []),
                "revision": str(preference.revision) if preference else "",
            })

        if request.content_type != "application/json" or len(request.body) > LIMITE_OCTETS:
            return JsonResponse({"erreur": "Format de préférence invalide."}, status=400)
        try:
            donnees = json.loads(request.body)
            if (not isinstance(donnees, dict) or set(donnees) != {"ordre", "revision"}
                    or not isinstance(donnees["revision"], str) or len(donnees["revision"]) > 36):
                raise ValueError
        except (ValueError, RecursionError):
            return JsonResponse({"erreur": "Format de préférence invalide."}, status=400)

        with transaction.atomic():
            officiel = colonnes_officielles(request, mode)
            try:
                ordre = lire_ordre(donnees["ordre"], officiel)
            except ValueError:
                return JsonResponse({"erreur": "Colonnes invalides ou catalogue modifié. Rechargez la matrice."}, status=400)
            preference = PreferenceOrdreMatrice.objects.filter(**filtres).first()
            revision = str(preference.revision) if preference else ""
            if donnees["revision"] != revision:
                return JsonResponse({"erreur": "Un autre appareil a modifié cet ordre. Relisez l’ordre enregistré."},
                                    status=409)
            revision = uuid4()
            PreferenceOrdreMatrice.objects.update_or_create(**filtres, defaults={"ordre": ordre, "revision": revision})
        return JsonResponse({"ordre": ordre_complet(officiel, ordre), "revision": str(revision)})
    except OperationalError:
        return JsonResponse({"erreur": "Le stockage des préférences est indisponible."}, status=503)
