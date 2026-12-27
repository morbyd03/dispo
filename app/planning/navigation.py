"""Catalogue des destinations visibles et rattachement des routes de diSPo."""
from urllib.parse import urlsplit

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from . import catalogue_habilitations as cat
from .models import DemandeProfil

REFERENTIELS = (
    ("statuts", "Statuts de disponibilité", "statutdisponibilite"),
    ("grades", "Grades", "grade"),
    ("fonctions", "Fonctions", "fonctionagent"),
    ("qualifications", "Qualifications", "competence"),
    ("categories-qualifications", "Catégories de qualifications", "categoriequalification"),
)

FAMILLES = (
    ("quotidien", "Quotidien", ("mes_disponibilites", "planning_hebdomadaire")),
    ("centre", "Centre", ("liste_agents", "mon_profil")),
    ("gestion", "Gestion", (
        "demandes_a_traiter", "referentiels", "matrices", "liste_habilitations",
        "import_agents", "export_agents", "journal_actions",
    )),
)

# Le prochain accueil et la couverture prendront leur place ici une fois leurs vues disponibles.
BARRE_MOBILE = ("planning_hebdomadaire", "mes_disponibilites", "menu_mobile")

PAGES_SECONDAIRES = {
    "ajouter_disponibilite": ("mes_disponibilites", "Ajouter une disponibilité"),
    "modifier_disponibilite": ("mes_disponibilites", "Modifier la disponibilité"),
    "supprimer_disponibilite": ("mes_disponibilites", "Supprimer la disponibilité"),
    "copier_journee": ("mes_disponibilites", "Copier une journée"),
    "selection_dates_recette": ("mes_disponibilites", "Sélection de dates (recette)"),
    "confirmer_disponibilite": ("mes_disponibilites", "Vérifier les disponibilités"),
    "ajouter_agent": ("liste_agents", "Ajouter un agent"),
    "modifier_agent": ("liste_agents", "Fiche agent"),
    "qualifications_agent": ("liste_agents", "Qualifications de l’agent"),
    "securite_agent": ("liste_agents", "Sécurité de l’agent"),
    "reinitialiser_agent": ("liste_agents", "Récupération du compte"),
    "definir_mot_de_passe": ("liste_agents", "Définir le mot de passe"),
    "telephone_personnel": ("mon_profil", "Téléphone"),
    "photo_personnelle": ("mon_profil", "Photo"),
    "changer_email_profil": ("mon_profil", "Adresse e-mail"),
    "verifier_email_profil": ("mon_profil", "Vérifier l’adresse e-mail"),
    "renvoyer_verification_profil": ("mon_profil", "Vérification de l’adresse e-mail"),
    "changer_mot_de_passe": ("mon_profil", "Changer le mot de passe"),
    "nouvelle_demande_profil": ("mon_profil", "Nouvelle demande"),
    "demander_profil": ("mon_profil", "Nouvelle demande"),
    "annuler_demande_profil": ("mon_profil", "Annuler la demande"),
    "traiter_demande_profil": ("demandes_a_traiter", "Détail de la demande"),
    "confirmer_import_agents": ("import_agents", "Confirmation de l’import"),
    "annuler_import_agents": ("import_agents", "Annulation de l’import"),
    "telecharger_export_agents": ("export_agents", "Export CSV"),
    "qualifications_collectives": ("matrices", "Qualifications collectives"),
    "fonctions_collectives": ("matrices", "Fonctions collectives"),
    "confirmer_qualifications_collectives": ("matrices", "Confirmation des qualifications"),
    "reprendre_qualifications_collectives": ("matrices", "Reprise des qualifications"),
    "annuler_qualifications_collectives": ("matrices", "Annulation des qualifications"),
    "confirmer_fonctions_collectives": ("matrices", "Confirmation des fonctions"),
    "reprendre_fonctions_collectives": ("matrices", "Reprise des fonctions"),
    "annuler_fonctions_collectives": ("matrices", "Annulation des fonctions"),
    "matrice_habilitations": ("liste_habilitations", "Matrices d’habilitations"),
    "profil_administrateur_reserve": ("liste_habilitations", "Profil administrateur"),
    "ajouter_profil_habilitation": ("liste_habilitations", "Ajouter un profil"),
    "profil_habilitation": ("liste_habilitations", "Profil d’habilitation"),
    "titulaires_profil": ("liste_habilitations", "Titulaires du profil"),
    "confirmer_habilitations": ("liste_habilitations", "Confirmation des habilitations"),
    "droits_agent": ("liste_habilitations", "Habilitations de l’agent"),
    "preparer_fonctions_profils": ("liste_habilitations", "Profils proposés"),
}

ROUTES_STATUTS = {
    "liste_statuts_disponibilite", "ajouter_statut_disponibilite",
    "modifier_statut_disponibilite", "operation_statut_disponibilite",
}
ROUTES_REFERENTIELS = {
    "liste_referentiel_agents", "ajouter_referentiel_agents",
    "modifier_referentiel_agents", "operation_referentiel_agents",
}

EDITIONS_REFERENTIELS = {
    "ajouter_referentiel_agents": "Ajouter un élément",
    "modifier_referentiel_agents": "Modifier l’élément",
    "operation_referentiel_agents": "Confirmer l’opération",
    "ajouter_statut_disponibilite": "Ajouter un statut",
    "modifier_statut_disponibilite": "Modifier le statut",
    "operation_statut_disponibilite": "Confirmer l’opération",
}


@login_required
@never_cache
@require_safe
def menu_mobile(request):
    return render(request, "planning/menu_mobile.html")


def destination(cle, titre, icone, *, route=None, url=None, attention=0, titre_mobile=None):
    return {
        "cle": cle, "titre": titre, "icone": icone, "url": url or reverse(route or cle),
        "attention": attention, "titre_mobile": titre_mobile or titre,
    }


def navigation(request, droits, acces, compteur):
    resolution = request.resolver_match
    route = resolution.view_name if resolution else ""
    parametres = resolution.kwargs if resolution else {}
    changement_requis = getattr(request, "_dispo_changement_requis", False)
    profil = acces["dispo_profil_operationnel"]
    donnees = {
        "titre": "Changer le mot de passe" if changement_requis else "",
        "changement_requis": changement_requis,
    }
    if changement_requis:
        return donnees

    destinations = {}

    def ajouter(autorise, cle, titre, icone, **options):
        if autorise:
            destinations[cle] = destination(cle, titre, icone, **options)

    ajouter(profil or cat.DISPONIBILITES_AUTRUI in droits, "mes_disponibilites",
            "Mes disponibilités", "clock-3", titre_mobile="Mes dispos")
    ajouter(acces["dispo_acces_planning_collectif"], "planning_hebdomadaire", "Planning de l’équipe",
            "calendar-days", titre_mobile="Planning")
    ajouter(acces["dispo_acces_annuaire"], "liste_agents", "Annuaire", "users")
    ajouter(True, "mon_profil", "Mon profil", "user-round")
    ajouter(acces["dispo_acces_demandes"], "demandes_a_traiter", "Demandes à traiter", "clipboard-list",
            attention=compteur)
    ajouter(acces["dispo_acces_qualifications"] or acces["dispo_acces_fonctions"],
            "matrices", "Fonctions et qualifications", "layout-grid",
            route="qualifications_collectives" if acces["dispo_acces_qualifications"] else "fonctions_collectives")
    ajouter(acces["dispo_acces_habilitations"], "liste_habilitations", "Habilitations", "shield-check")
    ajouter(cat.IMPORT in droits, "import_agents", "Importer les agents", "file-up")
    ajouter(cat.EXPORT in droits, "export_agents", "Exporter les agents", "archive")
    ajouter(cat.JOURNAL in droits, "journal_actions", "Journal des actions", "history")
    ajouter(True, "menu_mobile", "Menu", "menu", attention=compteur)

    catalogue_actif = "statuts" if route in ROUTES_STATUTS else parametres.get("catalogue")
    onglets = []
    for catalogue, titre, modele in REFERENTIELS:
        if cat.REFERENTIELS[modele] not in droits:
            continue
        url = (reverse("liste_statuts_disponibilite") if catalogue == "statuts"
               else reverse("liste_referentiel_agents", args=[catalogue]))
        onglets.append({"url": url, "titre": titre, "actif": catalogue == catalogue_actif})
    if onglets:
        ajouter(True, "referentiels", "Référentiels", "notebook-tabs", url=onglets[0]["url"])

    cle, titre = PAGES_SECONDAIRES.get(route, (route, ""))
    parent_catalogue = None
    if route in ROUTES_STATUTS | ROUTES_REFERENTIELS:
        cle = "referentiels"
        catalogue = next((onglet for onglet in onglets if onglet["actif"]), {})
        titre = EDITIONS_REFERENTIELS.get(route, catalogue.get("titre", ""))
        if route in EDITIONS_REFERENTIELS:
            parent_catalogue = catalogue
    if route == "mon_profil":
        titre = {"mes-demandes": "Mes demandes", "compte-securite": "Compte et sécurité"}.get(
            request.GET.get("rubrique"), "",
        )
    mobile = [destinations[cle] for cle in BARRE_MOBILE if cle in destinations]
    groupes = []
    for identifiant, libelle, cles in FAMILLES:
        liens = [destinations[cle] for cle in cles if cle in destinations]
        if liens:
            groupes.append({"cle": identifiant, "titre": libelle, "liens": liens})
    demandes_personnelles = profil or DemandeProfil.objects.filter(demandeur=request.user).exclude(
        nature=DemandeProfil.Nature.EMAIL, etat=DemandeProfil.Etat.VERIFICATION,
    ).exists()

    return {
        **donnees,
        "groupes": groupes, "mobile": mobile, "onglets_referentiels": onglets,
        "destinations": destinations, "cle": cle, "titre": titre,
        "arrivee": route == "mes_disponibilites", "parent_catalogue": parent_catalogue,
        "demandes_personnelles": demandes_personnelles,
    }


def contexte_navigation(navigation, *, retour_matrice="", retour_annuaire="", retour_compte="", retour=""):
    """Utilise les retours déjà résolus par les vues quand le parcours en fournit."""
    if not navigation:
        return {}
    destinations = navigation.get("destinations", {})
    cle, titre = navigation.get("cle"), navigation["titre"]
    url = ""
    if retour_matrice:
        chemin = urlsplit(retour_matrice).path
        if chemin in {reverse("fonctions_collectives"), reverse("qualifications_collectives")}:
            cle = "matrices"
        else:
            cle = "liste_habilitations"
        url = retour_matrice
    elif retour_annuaire:
        cle, url = "liste_agents", retour_annuaire
    elif retour_compte:
        url = retour_compte
    elif retour and cle in {"demandes_a_traiter", "liste_habilitations", "mes_disponibilites"}:
        url = retour
    entree = destinations.get(cle, {})
    parent = navigation.get("parent_catalogue") or entree
    return {
        "actif": cle if entree else "",
        "mobile_actif": cle if cle in BARRE_MOBILE else "menu_mobile",
        "titre": titre or entree.get("titre", ""),
        "parent": parent if titre or url else None,
        "retour": url or (parent.get("url") if titre else None),
    }
