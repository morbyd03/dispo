from django.conf import settings
from django.urls import reverse

from . import catalogue_habilitations as cat
from .autorisations import (
    ADMINISTRATION,
    habilitations_requete,
    peut_consulter_annuaire,
    peut_consulter_planning,
    utilisateur_actif,
)

from .models import ProfilAgent
from .services.demandes_profil import compter_demandes, droits_demandes


LIENS_REFERENTIELS = (
    ("statuts", "Statuts de disponibilité", "statutdisponibilite"),
    ("grades", "Grades", "grade"),
    ("fonctions", "Fonctions", "fonctionagent"),
    ("qualifications", "Qualifications", "competence"),
    ("categories-qualifications", "Catégories de qualifications", "categoriequalification"),
)


def personnalisation(request):
    utilisateur = getattr(request, "user", None)

    route = getattr(request, "resolver_match", None)
    catalogue_courant = None
    if route and route.url_name:
        if route.url_name.endswith(("statut_disponibilite", "statuts_disponibilite")):
            catalogue_courant = "statuts"
        elif route.url_name.endswith("referentiel_agents"):
            catalogue_courant = route.kwargs.get("catalogue")
    liens = []
    habilitations = habilitations_requete(request)
    for catalogue, titre, modele in LIENS_REFERENTIELS:
        if cat.REFERENTIELS[modele] in habilitations:
            liens.append({
                "titre": titre, "actif": catalogue == catalogue_courant,
                "url": reverse("liste_statuts_disponibilite") if catalogue == "statuts"
                else reverse("liste_referentiel_agents", args=[catalogue]),
            })

    droits = droits_demandes(utilisateur, droits=habilitations)
    profil_present = utilisateur_actif(utilisateur) and ProfilAgent.objects.filter(utilisateur=utilisateur).exists()
    return {
        "dispo_acces_demandes": any(droits),
        "dispo_compteur_demandes": compter_demandes(utilisateur, droits),
        "dispo_acces_fonctions": bool({cat.FONCTION_AJOUT, cat.FONCTION_RETRAIT}.intersection(habilitations)),
        "dispo_profil_operationnel": profil_present,
        "dispo_acces_planning_collectif": peut_consulter_planning(utilisateur, profil_present=profil_present, droits=habilitations),
        "dispo_acces_annuaire": peut_consulter_annuaire(
            utilisateur, profil_present=profil_present, droits=habilitations,
        ),
        "dispo_acces_qualifications": bool(set(cat.PERMISSIONS_QUALIFICATIONS).intersection(habilitations)),
        "dispo_referentiels": liens,
        "dispo_referentiel_courant": catalogue_courant is not None,
        "dispo_acces_import": cat.IMPORT in habilitations,
        "dispo_acces_export": cat.EXPORT in habilitations,
        "dispo_acces_habilitations": ADMINISTRATION in habilitations,
        "dispo_preproduction": settings.DISPO_PREPRODUCTION,
        "dispo_name": settings.DISPO_NAME,
        "dispo_centre": settings.DISPO_CENTRE,
        "dispo_logo": settings.DISPO_LOGO_STATIC,
    }
