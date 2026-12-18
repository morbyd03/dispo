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

# Colonnes d'identification facultatives : visibilité par défaut des maquettes C6.2-F.
IDENTIFICATION_AGENT = {"matricule": False, "grade": False, "statut": False}
IDENTIFICATION = {
    "fonctions": IDENTIFICATION_AGENT,
    "qualifications": {**IDENTIFICATION_AGENT, "archives": True},
    "profils": IDENTIFICATION_AGENT,
    "individuelles": IDENTIFICATION_AGENT,
    "gestion": {"titulaires": False},
}
LIBELLES_IDENTIFICATION = {
    "matricule": "Matricule", "grade": "Grade", "statut": "Statut",
    "titulaires": "Titulaires", "archives": "Qualifications archivées",
}
# L'identification principale se redimensionne mais ne se masque pas.
IDENTITE = "identite"
CHOIX_AFFICHAGE = {
    "commandes": ("auto", "developpe", "compact"),
    "presentation": ("auto", "grille", "fiche"),
}
LARGEUR_MIN, LARGEUR_MAX = 40, 380
# Largeurs relatives au support : compacte (défaut depuis C6.3b-6) ou développée.
LARGEURS_RELATIVES = {"compacte", "developpee"}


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


def colonnes_connues(mode, officiel):
    """Colonnes existantes, y compris les qualifications archivées absentes de la matrice."""
    if mode != "qualifications":
        return officiel
    connues = {}
    for pk, cat_id in Competence.objects.values_list("pk", "categorie_id"):
        connues.setdefault(groupe_qualification(cat_id), []).append(str(pk))
    return connues


def ordre_complet(officiel, memorise):
    existants = {groupe: colonnes for groupe, colonnes in memorise if groupe in officiel}
    ordre = dict.fromkeys([*existants, *officiel])
    resultat = []
    for groupe in ordre:
        autorises = set(officiel[groupe])
        choisis = dict.fromkeys(c for c in existants.get(groupe, ()) if c in autorises)
        resultat.append([groupe, list(dict.fromkeys([*choisis, *officiel[groupe]]))])
    return resultat


def conserver_absents(courant, precedent, absents):
    """Garder chaque élément absent de la matrice devant son ancien voisin."""
    courant = list(courant)
    presents = set(courant)
    avant, en_attente = {}, []
    for element in precedent:
        if element in presents:
            avant[element], en_attente = en_attente, []
        elif element in absents:
            en_attente.append(element)
    return [e for element in courant for e in (*avant.get(element, ()), element)] + en_attente


def ordre_a_enregistrer(ordre, precedent, officiel, connues):
    if not ordre:
        return []  # Retour explicite à l'ordre officiel, éléments archivés compris.
    precedent = dict(precedent)
    complet = dict(ordre_complet(officiel, ordre))
    groupes = conserver_absents(complet, precedent, connues.keys() - officiel.keys())
    return [[groupe, conserver_absents(
        complet.get(groupe, ()), precedent.get(groupe, ()),
        set(connues[groupe]).difference(officiel.get(groupe, ())),
    )] for groupe in groupes]


def affichage_visible(mode, officiel, memorise):
    """Réglages explicites des seules colonnes autorisées et présentes."""
    metier = {colonne for colonnes in officiel.values() for colonne in colonnes}
    masquables = metier | IDENTIFICATION[mode].keys()
    return {
        "visibilite": {c: v for c, v in memorise.get("visibilite", {}).items() if c in masquables},
        "largeurs": {c: v for c, v in memorise.get("largeurs", {}).items() if c in masquables or c == IDENTITE},
        **{cle: memorise.get(cle, choix[0]) for cle, choix in CHOIX_AFFICHAGE.items()},
    }


def largeur_valide(valeur):
    return valeur in LARGEURS_RELATIVES if isinstance(valeur, str) else (
        type(valeur) is int and LARGEUR_MIN <= valeur <= LARGEUR_MAX
    )


def lire_changement(changement, mode, officiel):
    """Valider un changement partiel. « null » rétablit la valeur par défaut d'un réglage ou d'une rubrique."""
    if not isinstance(changement, dict) or not changement:
        raise ValueError
    masquables = {c for colonnes in officiel.values() for c in colonnes} | IDENTIFICATION[mode].keys()
    rubriques = {
        "visibilite": (masquables, lambda valeur: isinstance(valeur, bool)),
        "largeurs": (masquables | {IDENTITE}, largeur_valide),
    }
    for cle, valeur in changement.items():
        if cle in CHOIX_AFFICHAGE:
            if valeur is not None and valeur not in CHOIX_AFFICHAGE[cle]:
                raise ValueError
        elif cle not in rubriques:
            raise ValueError
        elif valeur is not None:
            autorisees, valide = rubriques[cle]
            if (not isinstance(valeur, dict) or not valeur or len(valeur) > LIMITE_IDENTIFIANTS
                    or not valeur.keys() <= autorisees
                    or not all(v is None or valide(v) for v in valeur.values())):
                raise ValueError
    return changement


def fusionner_affichage(memorise, changement, mode, connues):
    """Appliquer le seul changement demandé, sans toucher aux autres réglages enregistrés."""
    existantes = {c for colonnes in connues.values() for c in colonnes} | IDENTIFICATION[mode].keys() | {IDENTITE}
    resultat = {cle: memorise[cle] for cle in CHOIX_AFFICHAGE if cle in memorise}
    for rubrique in ("visibilite", "largeurs"):
        reglages = {c: v for c, v in memorise.get(rubrique, {}).items() if c in existantes}
        if rubrique in changement:
            # Une rubrique entière rétablie oublie aussi les éléments archivés.
            reglages = {} if changement[rubrique] is None else {**reglages, **changement[rubrique]}
        resultat[rubrique] = {c: v for c, v in reglages.items() if v is not None}
    for cle in CHOIX_AFFICHAGE.keys() & changement.keys():
        resultat.pop(cle, None)
        if changement[cle] is not None:
            resultat[cle] = changement[cle]
    return {cle: valeur for cle, valeur in resultat.items() if valeur}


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


def presenter(mode, officiel, *, ordre=(), affichage=None, revision=""):
    return {
        "ordre": ordre_complet(officiel, ordre),
        "affichage": affichage_visible(mode, officiel, affichage or {}),
        "identification": IDENTIFICATION[mode],
        "revision": str(revision),
    }


def contexte_affichage(request, mode, groupes):
    """Préférence et catalogue complet, fournis à la page pour son premier affichage.

    « groupes » liste les colonnes métier autorisées, quels que soient les filtres :
    (clé du groupe, libellé, [(identifiant, nom)]).
    """
    groupes = [(cle, libelle, [(str(colonne), nom) for colonne, nom in colonnes]) for cle, libelle, colonnes in groupes]
    officiel = {cle: [colonne for colonne, _ in colonnes] for cle, _, colonnes in groupes}
    preference = PreferenceOrdreMatrice.objects.filter(utilisateur=request.user, matrice=mode).first()
    identification = [(colonne, LIBELLES_IDENTIFICATION[colonne]) for colonne in IDENTIFICATION[mode]]
    return {
        "type_matrice": mode,
        "preference_matrice": presenter(mode, officiel) if preference is None else presenter(
            mode, officiel, ordre=preference.ordre, affichage=preference.affichage, revision=preference.revision,
        ),
        "catalogue_colonnes": [("informations", "Informations complémentaires", identification), *groupes],
    }


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def preference_matrice(request, mode):
    filtres = {"utilisateur": request.user, "matrice": mode}
    try:
        if request.method == "GET":
            officiel = colonnes_officielles(request, mode)
            preference = PreferenceOrdreMatrice.objects.filter(**filtres).first()
            if preference is None:
                return JsonResponse(presenter(mode, officiel))
            return JsonResponse(presenter(mode, officiel, ordre=preference.ordre, affichage=preference.affichage,
                                          revision=preference.revision))

        if request.content_type != "application/json" or len(request.body) > LIMITE_OCTETS:
            return JsonResponse({"erreur": "Format de préférence invalide."}, status=400)
        try:
            donnees = json.loads(request.body)
            # Une écriture porte soit sur l'ordre complet, soit sur un changement d'affichage.
            if (not isinstance(donnees, dict) or set(donnees) not in ({"ordre", "revision"}, {"affichage", "revision"})
                    or not isinstance(donnees["revision"], str) or len(donnees["revision"]) > 36):
                raise ValueError
        except (ValueError, RecursionError):
            return JsonResponse({"erreur": "Format de préférence invalide."}, status=400)

        with transaction.atomic():
            officiel = colonnes_officielles(request, mode)
            try:
                if "ordre" in donnees:
                    ordre = lire_ordre(donnees["ordre"], officiel)
                else:
                    changement = lire_changement(donnees["affichage"], mode, officiel)
            except (TypeError, ValueError):
                return JsonResponse({"erreur": "Colonnes invalides ou catalogue modifié. Rechargez la matrice."}, status=400)
            preference = PreferenceOrdreMatrice.objects.filter(**filtres).first() or PreferenceOrdreMatrice(**filtres)
            if donnees["revision"] != ("" if preference._state.adding else str(preference.revision)):
                return JsonResponse({"erreur": "Un autre appareil a modifié ces préférences. Relisez l’ordre enregistré."},
                                    status=409)
            connues = colonnes_connues(mode, officiel)
            if "ordre" in donnees:
                preference.ordre = ordre_a_enregistrer(ordre, preference.ordre, officiel, connues)
            else:
                preference.affichage = fusionner_affichage(preference.affichage, changement, mode, connues)
            preference.revision = uuid4()
            preference.save()
        return JsonResponse(presenter(mode, officiel, ordre=preference.ordre, affichage=preference.affichage,
                                      revision=preference.revision))
    except OperationalError:
        return JsonResponse({"erreur": "Le stockage des préférences est indisponible."}, status=503)
