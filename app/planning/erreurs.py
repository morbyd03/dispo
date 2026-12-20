from django.conf import settings
from django.shortcuts import render
from django.urls import reverse
from django.utils.cache import add_never_cache_headers

from .brouillon_http import est_vue_brouillon, reponse_erreur


def afficher_erreur(code, titre, description, *, authentifie=False, compte=None, cible_brouillon=None):
    # Le rendu fonctionne sans requête, session ni processeur de contexte.
    reponse = render(None, "planning/erreur.html", {
        "code": code, "titre": titre, "description": description,
        "dispo_name": settings.DISPO_MARQUE,
        "retour": reverse("mon_profil" if authentifie else "login"),
        "libelle_retour": "Retour à mon profil" if authentifie else "Revenir à la connexion",
        "compte": compte, "cible_brouillon": cible_brouillon,
    }, status=code)
    add_never_cache_headers(reponse)
    return reponse


def acces_interdit(request, exception):
    cible = None
    if request.user.is_authenticated and request.resolver_match and request.resolver_match.view_name == "mes_disponibilites":
        agent = request.GET.get("agent", "")
        if len(agent) <= 19 and agent.isascii() and agent.isdecimal() and int(agent) > 0:
            cible = str(int(agent))
    return afficher_erreur(
        403, "Accès interdit", "Votre compte ne permet pas d’accéder à cette page ou d’effectuer cette action.",
        authentifie=request.user.is_authenticated,
        compte=request.user.pk if cible else None, cible_brouillon=cible,
    )


def page_introuvable(request, exception):
    return afficher_erreur(
        404, "Page introuvable", "Cette page est indisponible. Vérifiez le lien ou reprenez votre navigation.",
        authentifie=request.user.is_authenticated,
    )


def erreur_interne(request):
    return afficher_erreur(
        500, "Une erreur est survenue",
        "Le serveur n’a pas pu confirmer le résultat. Si vous venez d’enregistrer une modification, vérifiez son état avant de recommencer.",
    )


def formulaire_interdit(request, reason=""):
    if request.resolver_match and est_vue_brouillon(request.resolver_match.func):
        return reponse_erreur("csrf_invalide", 403)
    return afficher_erreur(
        403, "Formulaire à rouvrir", "La vérification de sécurité du formulaire a échoué. Rouvrez la page avant de réessayer.",
        authentifie=request.user.is_authenticated,
    )


def service_indisponible():
    reponse = afficher_erreur(
        503, "Service temporairement indisponible",
        "Le serveur n’a pas pu confirmer le résultat. Rechargez la page et vérifiez l’état de l’opération avant de recommencer.",
    )
    reponse["Retry-After"] = "5"
    return reponse
