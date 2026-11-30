from django.contrib.auth.models import AnonymousUser
from django.conf import settings
from django.urls import reverse

from .autorisations import (
    est_administrateur_dispo,
    est_superutilisateur,
    peut_consulter_gestion_agents,
    peut_gerer_qualifications,
    utilisateur_actif,
)

from .models import ProfilAgent
from .services.demandes_profil import compter_demandes, droits_demandes


LIENS_REFERENTIELS = (
    ("statuts", "Statuts de disponibilité", "statutdisponibilite"),
    ("grades", "Grades", "grade"),
    ("fonctions", "Fonctions", "fonctionagent"),
    ("qualifications", "Qualifications", "competence"),
)


def personnalisation(request):
    utilisateur = getattr(request, "user", None)
    if utilisateur is None:
        utilisateur = AnonymousUser()

    route = getattr(request, "resolver_match", None)
    catalogue_courant = None
    if route and route.url_name:
        if route.url_name.endswith(("statut_disponibilite", "statuts_disponibilite")):
            catalogue_courant = "statuts"
        elif route.url_name.endswith("referentiel_agents"):
            catalogue_courant = route.kwargs.get("catalogue")
    liens = []
    if est_administrateur_dispo(utilisateur):
        for catalogue, titre, modele in LIENS_REFERENTIELS:
            if utilisateur.has_perm(f"planning.view_{modele}"):
                liens.append({
                    "titre": titre, "actif": catalogue == catalogue_courant,
                    "url": reverse("liste_statuts_disponibilite") if catalogue == "statuts"
                    else reverse("liste_referentiel_agents", args=[catalogue]),
                })

    droits = droits_demandes(utilisateur)
    return {
        "dispo_acces_demandes": any(droits),
        "dispo_compteur_demandes": compter_demandes(utilisateur, droits),
        "dispo_acces_fonctions": droits[0],
        "dispo_profil_operationnel": utilisateur_actif(utilisateur) and ProfilAgent.objects.filter(utilisateur=utilisateur).exists(),
        "dispo_acces_gestion_agents": (
            peut_consulter_gestion_agents(utilisateur)
        ),
        "dispo_acces_qualifications": (
            peut_gerer_qualifications(utilisateur)
        ),
        "dispo_referentiels": liens,
        "dispo_referentiel_courant": catalogue_courant is not None,
        "dispo_acces_csv": est_superutilisateur(utilisateur),
        "dispo_preproduction": settings.DISPO_PREPRODUCTION,
        "dispo_name": settings.DISPO_NAME,
        "dispo_centre": settings.DISPO_CENTRE,
        "dispo_logo": settings.DISPO_LOGO_STATIC,
    }
