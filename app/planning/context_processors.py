from django.conf import settings

from . import catalogue_habilitations as cat
from .autorisations import (
    ADMINISTRATION, habilitations_requete, peut_consulter_annuaire,
    peut_consulter_planning, utilisateur_actif,
)
from .models import ProfilAgent
from .navigation import navigation
from .services.demandes_profil import compter_demandes, droits_demandes


def personnalisation(request):
    utilisateur = getattr(request, "user", None)
    habilitations = habilitations_requete(request)
    droits = droits_demandes(utilisateur, droits=habilitations)
    profil_present = utilisateur_actif(utilisateur) and ProfilAgent.objects.filter(utilisateur=utilisateur).exists()
    compteur = compter_demandes(droits)
    acces = {
        "dispo_acces_demandes": bool(droits),
        "dispo_compteur_demandes": compteur,
        "dispo_acces_fonctions": bool({cat.FONCTION_AJOUT, cat.FONCTION_RETRAIT}.intersection(habilitations)),
        "dispo_profil_operationnel": profil_present,
        "dispo_acces_planning_collectif": peut_consulter_planning(
            utilisateur, profil_present=profil_present, droits=habilitations),
        "dispo_acces_annuaire": peut_consulter_annuaire(
            utilisateur, profil_present=profil_present, droits=habilitations),
        "dispo_acces_qualifications": bool(set(cat.PERMISSIONS_QUALIFICATIONS).intersection(habilitations)),
        "dispo_acces_habilitations": ADMINISTRATION in habilitations,
    }
    return {
        **acces,
        "dispo_navigation": navigation(request, habilitations, acces, compteur) if utilisateur_actif(utilisateur) else {},
        "dispo_preproduction": settings.DISPO_PREPRODUCTION,
        "dispo_name": settings.DISPO_MARQUE,
        "dispo_centre": settings.DISPO_CENTRE,
        "dispo_logo": settings.DISPO_LOGO_STATIC,
        "dispo_logo_forme": settings.DISPO_LOGO_FORME,
    }
