"""Entrées du menu latéral, communes aux deux présentations du menu."""
from django.urls import reverse

from . import catalogue_habilitations as cat
from .journal_actions import peut_consulter_journal

REFERENTIELS = (
    ("statuts", "Statuts de disponibilité", "statutdisponibilite"),
    ("grades", "Grades", "grade"),
    ("fonctions", "Fonctions", "fonctionagent"),
    ("qualifications", "Qualifications", "competence"),
    ("categories-qualifications", "Catégories de qualifications", "categoriequalification"),
)

# Destination, libellé, icône, contexte actif, indicateur éventuel.
MENU = (
    ("espace", "Mon espace", "", (
        ("mes_disponibilites", "Mon planning", "▦", ("ajouter_disponibilite", "modifier_disponibilite", "supprimer_disponibilite", "journee_disponibilite"), ""),
        ("planning_hebdomadaire", "Planning de l'équipe", "▤", (), ""),
        ("liste_agents", "Annuaire", "≡", ("modifier_agent", "qualifications_agent", "ajouter_agent"), ""),
        ("mon_profil", "Mon profil", "○", ("_profil", "personnel"), ""),
    )),
    ("personnel", "Gestion du personnel", "≡", (
        ("matrice", "Fonctions et qualifications", "▦", ("qualifications_collectives", "fonctions_collectives"), ""),
        ("demandes_a_traiter", "Demandes à traiter", "✓", ("traiter_demande_profil",), "attente"),
    )),
    ("administration", "Administration", "◇", (
        ("liste_habilitations", "Habilitations", "◇", ("habilitation", "droits_agent", "preparer_fonctions_profils"), ""),
        ("import_agents", "Importer les agents", "↓", (), ""),
        ("export_agents", "Exporter les agents", "↑", ("telecharger_export_agents",), ""),
        ("journal_actions", "Journal des actions", "≡", (), ""),
    )),
)


def navigation(request, droits, acces, compteur):
    resolution = request.resolver_match
    route = (resolution.url_name or "") if resolution else ""
    matrice = "qualifications_collectives" if acces["dispo_acces_qualifications"] else "fonctions_collectives"
    autorisations = {
        "mes_disponibilites": acces["dispo_profil_operationnel"],
        "planning_hebdomadaire": acces["dispo_acces_planning_collectif"],
        "liste_agents": acces["dispo_acces_annuaire"],
        "mon_profil": request.user.is_authenticated,
        "matrice": acces["dispo_acces_fonctions"] or acces["dispo_acces_qualifications"],
        "demandes_a_traiter": acces["dispo_acces_demandes"],
        "liste_habilitations": acces["dispo_acces_habilitations"],
        "import_agents": cat.IMPORT in droits,
        "export_agents": cat.EXPORT in droits,
        "journal_actions": peut_consulter_journal(request.user),
    }
    groupes = []
    for cle, titre, icone, definitions in MENU:
        liens = []
        for destination, libelle, symbole, routes, indicateur in definitions:
            if autorisations[destination]:
                url = matrice if destination == "matrice" else destination
                liens.append({
                    "titre": libelle, "icone": symbole, "url": reverse(url),
                    "actif": route == url or any(fragment in route for fragment in routes),
                    "indicateur": indicateur if compteur else "",
                })
        groupes.append(groupe(cle, titre, icone, liens))
    liens = []
    for catalogue, titre, modele in REFERENTIELS:
        if cat.REFERENTIELS[modele] not in droits:
            continue
        if catalogue == "statuts":
            url = reverse("liste_statuts_disponibilite")
            actif = route.endswith(("statut_disponibilite", "statuts_disponibilite"))
        else:
            url = reverse("liste_referentiel_agents", args=[catalogue])
            actif = route.endswith("referentiel_agents") and resolution.kwargs.get("catalogue") == catalogue
        liens.append({"titre": titre, "icone": "◦", "url": url, "actif": actif})
    groupes.append(groupe("configuration", "Référentiels", "⚙", liens))
    return [ensemble for ensemble in groupes if ensemble["liens"]]


def groupe(cle, titre, icone, liens):
    return {
        "cle": cle, "titre": titre, "icone": icone, "liens": liens,
        "indicateur": next((lien["indicateur"] for lien in liens if lien.get("indicateur")), ""),
        "lien_actif": next((lien for lien in liens if lien["actif"]), None),
        "repliable": cle != "espace",
    }
