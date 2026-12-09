"""Catalogue fonctionnel. Les valeurs sont des identifiants de Permission Django."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Habilitation:
    domaine: str
    libelle: str
    dependances: tuple = ()
    sensible: bool = True
    octroi_explicite: bool = False


CONSULTER = "planning.consulter_agents"
CONSULTER_QUALIFICATIONS = "planning.consulter_qualifications_agents"
CREER = "planning.creer_agent"
MODIFIER = "planning.modifier_agent"
STATUT = "planning.modifier_statut_agent"
FONCTION_AJOUT = "planning.attribuer_fonction"
FONCTION_RETRAIT = "planning.retirer_fonction"
QUALIFICATION_AJOUT = "planning.add_competenceagent"
QUALIFICATION_DATES = "planning.change_competenceagent"
QUALIFICATION_RETRAIT = "planning.delete_competenceagent"
DEMANDE_GRADE = "planning.traiter_demande_grade"
DEMANDE_FONCTION = "planning.traiter_demande_fonction"
DEMANDE_QUALIFICATION = "planning.traiter_demande_qualification"
ACTIVATION = "planning.envoyer_activation"
RECUPERATION = "planning.envoyer_recuperation"
MOT_DE_PASSE = "planning.definir_mot_de_passe"
REVOCATION = "planning.revoquer_sessions"
IMPORT = "planning.importer_agents"
EXPORT = "planning.exporter_agents"
DISPONIBILITES_AUTRUI = "planning.gerer_disponibilites_autrui"
HISTORIQUE_DISPONIBILITES = "planning.consulter_historique_disponibilites"
JOURNAL = "planning.consulter_journal_actions"
REFERENTIELS = {
    "grade": "planning.administrer_grades",
    "fonctionagent": "planning.administrer_fonctions",
    "competence": "planning.administrer_qualifications",
    "categoriequalification": "planning.administrer_categories_qualifications",
    "statutdisponibilite": "planning.administrer_statuts",
}

CATALOGUE = {
    CONSULTER: Habilitation("Personnel", "Consulter les fiches agents", sensible=False),
    CREER: Habilitation("Personnel", "Créer un agent", (CONSULTER,)),
    MODIFIER: Habilitation("Personnel", "Modifier les informations administratives", (CONSULTER,)),
    STATUT: Habilitation("Personnel", "Activer ou désactiver un compte", (CONSULTER,)),
    FONCTION_AJOUT: Habilitation("Fonctions", "Attribuer une fonction", (CONSULTER,)),
    FONCTION_RETRAIT: Habilitation("Fonctions", "Retirer une fonction", (CONSULTER,)),
    CONSULTER_QUALIFICATIONS: Habilitation(
        "Qualifications", "Consulter les informations opérationnelles pour les qualifications", sensible=False,
    ),
    QUALIFICATION_AJOUT: Habilitation("Qualifications", "Attribuer une qualification", (CONSULTER_QUALIFICATIONS,)),
    QUALIFICATION_DATES: Habilitation("Qualifications", "Modifier les dates de validité", (CONSULTER_QUALIFICATIONS,)),
    QUALIFICATION_RETRAIT: Habilitation("Qualifications", "Retirer une qualification", (CONSULTER_QUALIFICATIONS,)),
    DEMANDE_GRADE: Habilitation("Demandes", "Traiter les demandes de changement de grade", (MODIFIER,)),
    DEMANDE_FONCTION: Habilitation("Demandes", "Traiter les demandes de fonctions", (CONSULTER,)),
    DEMANDE_QUALIFICATION: Habilitation("Demandes", "Traiter les demandes de qualifications", (CONSULTER_QUALIFICATIONS,)),
    ACTIVATION: Habilitation("Assistance aux comptes", "Envoyer un lien d’activation", (CONSULTER,)),
    RECUPERATION: Habilitation("Assistance aux comptes", "Envoyer un lien de récupération", (CONSULTER,)),
    MOT_DE_PASSE: Habilitation("Assistance aux comptes", "Définir un mot de passe", (CONSULTER,)),
    REVOCATION: Habilitation("Assistance aux comptes", "Révoquer les sessions", (CONSULTER,)),
    IMPORT: Habilitation("CSV", "Importer les agents", (CONSULTER,)),
    EXPORT: Habilitation("CSV", "Exporter les agents", (CONSULTER,)),
    DISPONIBILITES_AUTRUI: Habilitation(
        "Disponibilités", "Gérer les disponibilités d’autrui", octroi_explicite=True,
    ),
    HISTORIQUE_DISPONIBILITES: Habilitation(
        "Disponibilités", "Consulter l’historique des disponibilités d’autrui", octroi_explicite=True,
    ),
    JOURNAL: Habilitation("Journal", "Consulter le journal des actions"),
    REFERENTIELS["grade"]: Habilitation("Référentiels", "Administrer les grades"),
    REFERENTIELS["fonctionagent"]: Habilitation("Référentiels", "Administrer les fonctions"),
    REFERENTIELS["competence"]: Habilitation("Référentiels", "Administrer les qualifications"),
    REFERENTIELS["categoriequalification"]: Habilitation("Référentiels", "Administrer les catégories de qualifications"),
    REFERENTIELS["statutdisponibilite"]: Habilitation("Référentiels", "Administrer les statuts de disponibilité"),
}

DROITS_COMMUNS = (
    "Disponibilités personnelles", "Planning collectif", "Profil personnel",
    "Demandes personnelles", "Sécurité personnelle",
)
PERMISSIONS_QUALIFICATIONS = (QUALIFICATION_AJOUT, QUALIFICATION_DATES, QUALIFICATION_RETRAIT)
