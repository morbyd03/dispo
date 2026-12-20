"""Préférences du calendrier personnel sur mobile (C6-O03), rattachées au compte.

Elles ne modifient que le comportement mobile : la destination d'un toucher sur une
journée (bandeau des jours, cases du mois) et l'affichage du sélecteur de vues. Le PC,
les pistes horaires et la modification des créneaux ne sont pas concernés. La densité
d'affichage reste mémorisée localement par l'appareil.
"""
from datetime import date
from urllib.parse import urlencode
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import OperationalError, transaction
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .calendrier_personnel import VUES
from .models import PreferenceCalendrierMobile

# Choix permis pour chaque clé ; la première valeur est le défaut (comportements antérieurs).
CHOIX = {
    "destination_jour": ("actuelle", "semaine", "mois"),
    "destination_semaine": ("jour", "actuelle", "mois"),
    "destination_mois": ("jour", "actuelle", "semaine"),
    "selecteur_vues": ("visible", "masque"),
}
DEFAUTS = {cle: valeurs[0] for cle, valeurs in CHOIX.items()}
# Ordre de présentation dans le menu « … » : vue actuelle, puis les deux autres vues.
ORDRE_DESTINATIONS = {
    "jour": ("actuelle", "semaine", "mois"),
    "semaine": ("actuelle", "jour", "mois"),
    "mois": ("actuelle", "jour", "semaine"),
}
LIBELLES_DESTINATIONS = {"actuelle": "Vue actuelle", "jour": "Vue Jour", "semaine": "Vue Semaine", "mois": "Vue Mois"}


def valider(reglages):
    """Ne retient que les clés connues portant une valeur permise."""
    if not isinstance(reglages, dict):
        return {}
    return {cle: valeur for cle, valeur in reglages.items() if cle in CHOIX and valeur in CHOIX[cle]}


# Jointure à ajouter au chargement du compte pour lire ses préférences sans requête dédiée.
JOINTURE_PREFERENCES = "utilisateur__preference_calendrier_mobile"


def lire_preferences(utilisateur):
    """Préférences effectives : défauts complétés par les réglages valides enregistrés.

    Si le compte a été chargé avec ``JOINTURE_PREFERENCES``, la relation déjà jointe est lue ;
    sinon une requête dédiée est faite.
    """
    if not getattr(utilisateur, "is_authenticated", False):
        return dict(DEFAUTS)
    relation = get_user_model().preference_calendrier_mobile
    if relation.is_cached(utilisateur):
        preference = getattr(utilisateur, "preference_calendrier_mobile", None)
        return {**DEFAUTS, **valider(preference.reglages if preference else None)}
    try:
        reglages = PreferenceCalendrierMobile.objects.filter(utilisateur=utilisateur).values_list(
            "reglages", flat=True,
        ).first()
    except OperationalError:
        reglages = None
    return {**DEFAUTS, **valider(reglages)}


def vue_destination(preferences, vue):
    """Vue ouverte par un toucher sur une journée depuis la vue ``vue``."""
    destination = preferences[f"destination_{vue}"]
    return vue if destination == "actuelle" else destination


def destinations_menu(preferences, vue):
    """Entrées du menu « … » : (valeur, libellé, active)."""
    active = preferences[f"destination_{vue}"]
    return [(valeur, LIBELLES_DESTINATIONS[valeur], valeur == active) for valeur in ORDRE_DESTINATIONS[vue]]


def reglages_profil(utilisateur):
    """Réglages présentés dans Mon profil : (clé, intitulé, [(valeur, libellé, active)])."""
    preferences = lire_preferences(utilisateur)
    lignes = [
        (f"destination_{vue}", f"Depuis la vue {libelle}, toucher une journée ouvre",
         [(valeur, texte, active) for valeur, texte, active in destinations_menu(preferences, vue)])
        for vue, libelle in VUES.items()
    ]
    lignes.append(("selecteur_vues", "Sélecteur Jour / Semaine / Mois", [
        ("visible", "Affiché", preferences["selecteur_vues"] == "visible"),
        ("masque", "Masqué, vues dans le menu « … »", preferences["selecteur_vues"] == "masque"),
    ]))
    return lignes


def _retour(donnees):
    """Adresse de retour reconstruite côté serveur, jamais reprise telle quelle du client."""
    if donnees.get("retour") == "profil":
        return f'{reverse("mon_profil")}?rubrique=preferences#preferences'
    parametres = {}
    try:
        if donnees.get("date"):
            parametres["date"] = date.fromisoformat(donnees["date"]).isoformat()
    except (TypeError, ValueError):
        pass
    if donnees.get("vue") in VUES:
        parametres["vue"] = donnees["vue"]
    agent = donnees.get("agent", "")
    if agent.isascii() and agent.isdigit() and len(agent) <= 12:
        parametres["agent"] = agent
    chemin = reverse("mes_disponibilites")
    return f"{chemin}?{urlencode(parametres)}" if parametres else chemin


@login_required
@never_cache
@require_POST
def preference_calendrier_mobile(request):
    # Chaque réglage est transmis sous la forme « clé:valeur » : un bouton du menu « … » en envoie
    # un, le formulaire de Mon profil un par clé. Tout réglage invalide fait refuser l'ensemble.
    changements = {}
    for reglage in request.POST.getlist("reglage")[:len(CHOIX) + 1]:
        cle, _, valeur = reglage.partition(":")
        if cle not in CHOIX or valeur not in CHOIX[cle] or cle in changements:
            return HttpResponseBadRequest("Préférence de calendrier inconnue.")
        changements[cle] = valeur
    if not changements or len(request.POST.getlist("reglage")) > len(CHOIX):
        return HttpResponseBadRequest("Préférence de calendrier inconnue.")
    try:
        with transaction.atomic():
            preference, _ = PreferenceCalendrierMobile.objects.select_for_update().get_or_create(
                utilisateur=request.user,
            )
            # Seules les clés transmises changent : deux appareils réglant des clés différentes ne se gênent pas.
            preference.reglages = {**valider(preference.reglages), **changements}
            preference.revision = uuid4()
            preference.save(update_fields=["reglages", "revision"])
    except OperationalError:
        return HttpResponse("Le stockage des préférences est indisponible.", status=503)
    return redirect(_retour(request.POST), permanent=False)
