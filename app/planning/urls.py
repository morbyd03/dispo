from django.urls import path

from . import brouillon_http, views, demandes_profil
from . import gestion_agents, habilitations, matrices_habilitations
from . import import_export_agents
from .journal_actions import consulter_journal
from .navigation import menu_mobile
from .preferences_calendrier import preference_calendrier_mobile
from .preferences_matrices import preference_matrice
from . import profil
from . import qualifications_collectives
from . import referentiels
from . import referentiels_agents
from .securite_vues import deconnecter_toutes_sessions

urlpatterns = [
    path("preferences/matrices/<str:mode>/", preference_matrice, name="preference_matrice"),
    path("preferences/calendrier-mobile/", preference_calendrier_mobile, name="preference_calendrier_mobile"),
    path("menu/", menu_mobile, name="menu_mobile"),
    path("journal/", consulter_journal, name="journal_actions"),
    path("profil/telephone/", profil.telephone_personnel, name="telephone_personnel"),
    path("profil/photo/", profil.photo_personnelle, name="photo_personnelle"),
    path("profil/photo/image/", profil.consulter_photo, name="consulter_photo_personnelle"),
    path("profil/compte/adresse-e-mail/", demandes_profil.changer_email, name="changer_email_profil"),
    path("agents/<int:pk>/photo/", profil.consulter_photo, name="consulter_photo_agent"),
    path("profil/demander/", demandes_profil.nouvelle_demande, name="nouvelle_demande_profil"),
    path("profil/demander/<str:nature>/", demandes_profil.demander_modification, name="demander_profil"),
    path("profil/demandes/<int:identifiant>/annuler/", demandes_profil.annuler, name="annuler_demande_profil"),
    path("profil/demandes/<int:identifiant>/verifier/", demandes_profil.verifier_email, name="verifier_email_profil"),
    path("profil/demandes/<int:identifiant>/renvoyer/", demandes_profil.renvoyer_verification, name="renvoyer_verification_profil"),
    path("agents/demandes/", demandes_profil.demandes_a_traiter, name="demandes_a_traiter"),
    path("agents/demandes/<int:identifiant>/", demandes_profil.traiter_demande, name="traiter_demande_profil"),

    path(
        "referentiels/", referentiels.liste_statuts_disponibilite,
        name="liste_statuts_disponibilite",
    ),
    path(
        "referentiels/statuts/ajouter/", referentiels.formulaire_statut_disponibilite,
        name="ajouter_statut_disponibilite",
    ),
    path(
        "referentiels/statuts/<int:pk>/modifier/", referentiels.formulaire_statut_disponibilite,
        name="modifier_statut_disponibilite",
    ),
    path(
        "referentiels/statuts/<int:pk>/<str:operation>/", referentiels.operation_statut_disponibilite,
        name="operation_statut_disponibilite",
    ),
    path("referentiels/<str:catalogue>/", referentiels_agents.liste, name="liste_referentiel_agents"),
    path("referentiels/<str:catalogue>/ajouter/", referentiels_agents.formulaire, name="ajouter_referentiel_agents"),
    path("referentiels/<str:catalogue>/<int:pk>/modifier/", referentiels_agents.formulaire, name="modifier_referentiel_agents"),
    path("referentiels/<str:catalogue>/<int:pk>/<str:operation>/", referentiels_agents.operation, name="operation_referentiel_agents"),
    path("agents/fonctions/", qualifications_collectives.qualifications_collectives, name="fonctions_collectives"),
    path("agents/fonctions/<uuid:identifiant>/confirmer/", qualifications_collectives.confirmer_qualifications_collectives, name="confirmer_fonctions_collectives"),
    path("agents/fonctions/<uuid:identifiant>/reprendre/", qualifications_collectives.reprendre_qualifications_collectives, name="reprendre_fonctions_collectives"),
    path("agents/fonctions/<uuid:identifiant>/annuler/", qualifications_collectives.annuler_qualifications_collectives, name="annuler_fonctions_collectives"),
    path(
        "agents/qualifications/",
        qualifications_collectives.qualifications_collectives,
        name="qualifications_collectives",
    ),
    path(
        "agents/qualifications/<uuid:identifiant>/confirmer/",
        qualifications_collectives.confirmer_qualifications_collectives,
        name="confirmer_qualifications_collectives",
    ),
    path(
        "agents/qualifications/<uuid:identifiant>/reprendre/",
        qualifications_collectives.reprendre_qualifications_collectives,
        name="reprendre_qualifications_collectives",
    ),
    path(
        "agents/qualifications/<uuid:identifiant>/annuler/",
        qualifications_collectives.annuler_qualifications_collectives,
        name="annuler_qualifications_collectives",
    ),
    path(
        "agents/importer/confirmer/",
        import_export_agents.confirmer_import_agents,
        name="confirmer_import_agents",
    ),
    path(
        "agents/importer/annuler/",
        import_export_agents.annuler_import_agents,
        name="annuler_import_agents",
    ),
    path(
        "agents/importer/",
        import_export_agents.import_agents,
        name="import_agents",
    ),
    path(
        "agents/exporter/",
        import_export_agents.export_agents,
        name="export_agents",
    ),
    path(
        "agents/exporter/telecharger/",
        import_export_agents.telecharger_export_agents,
        name="telecharger_export_agents",
    ),
    path("agents/<int:pk>/securite/<str:action>/", gestion_agents.securite_agent, name="securite_agent"),
    path("habilitation/", habilitations.liste_habilitations, name="liste_habilitations"),
    path("habilitation/fonctions/<uuid:identifiant>/", habilitations.preparer_fonctions_profils, name="preparer_fonctions_profils"),
    path("habilitation/matrice/<str:mode>/", matrices_habilitations.matrice, name="matrice_habilitations"),
    path("habilitation/administrateur/", habilitations.profil_administrateur_reserve, name="profil_administrateur_reserve"),
    path("habilitation/ajouter/", habilitations.profil_habilitation, name="ajouter_profil_habilitation"),
    path("habilitation/<int:pk>/titulaires/", habilitations.titulaires_profil, name="titulaires_profil"),
    path("habilitation/<int:pk>/", habilitations.profil_habilitation, name="profil_habilitation"),
    path("habilitation/confirmer/<uuid:identifiant>/", habilitations.confirmer_habilitations,
         name="confirmer_habilitations"),
    path(
        "agents/<int:pk>/droits/",
        habilitations.droits_agent,
        name="droits_agent",
    ),
    path(
        "agents/<int:pk>/qualifications/",
        gestion_agents.qualifications_agent,
        name="qualifications_agent",
    ),
    path(
        "profil/mot-de-passe/",
        profil.ChangerMotDePasse.as_view(),
        name="changer_mot_de_passe",
    ),

    path(
        "profil/",
        profil.mon_profil,
        name="mon_profil",
    ),

    path(
        "agents/<int:pk>/reinitialiser/",
        gestion_agents.reinitialiser_agent,
        name="reinitialiser_agent",
    ),
    path(
        "profil/deconnecter-toutes-sessions/",
        deconnecter_toutes_sessions,
        name="deconnecter_toutes_sessions",
    ),
    path(
        "agents/<int:pk>/mot-de-passe/",
        gestion_agents.definir_mot_de_passe,
        name="definir_mot_de_passe",
    ),

    path(
        "agents/<int:pk>/modifier/",
        gestion_agents.modifier_agent,
        name="modifier_agent",
    ),

    path(
        "agents/ajouter/",
        gestion_agents.ajouter_agent,
        name="ajouter_agent",
    ),

    path(
        "agents/",
        gestion_agents.liste_agents,
        name="liste_agents",
    ),

    path(
        "",
        views.mes_disponibilites,
        name="mes_disponibilites",
    ),
    path("disponibilites/confirmer/", views.confirmer_disponibilite, name="confirmer_disponibilite"),
    path("api/disponibilites/selection/mois/", views.selection_dates_mois, name="selection_dates_mois"),
    path("api/disponibilites/brouillon/ouvrir/", brouillon_http.ouvrir, name="ouvrir_brouillon"),
    path("api/disponibilites/brouillon/preparer/", brouillon_http.preparer, name="preparer_brouillon"),
    path("api/disponibilites/brouillon/synchroniser/", brouillon_http.synchroniser, name="synchroniser_brouillon"),
    path("api/disponibilites/brouillon/confirmer/", brouillon_http.confirmer, name="confirmer_brouillon"),
    path("api/disponibilites/brouillon/recu/", brouillon_http.consulter_recu, name="consulter_recu_brouillon"),
    path(
        "ajouter/",
        views.ajouter_disponibilite,
        name="ajouter_disponibilite",
    ),
    path(
        "modifier/<int:pk>/",
         views.modifier_disponibilite,
         name="modifier_disponibilite",
    ),
    path(
            "supprimer/<int:pk>/",
            views.supprimer_disponibilite,
            name="supprimer_disponibilite",
    ),

    path(
            "planning/",
            views.planning_hebdomadaire,
            name="planning_hebdomadaire",
    ),

    path(
        "copier-journee/",
        views.copier_journee_disponibilites,
        name="copier_journee",
    ),

    path(
        "supprimer-dates/",
        views.supprimer_dates_disponibilites,
        name="supprimer_dates",
    ),

    path(
        "api/couverture-ssuap/",
        views.couverture_ssuap_calendrier,
        name="couverture_ssuap_calendrier",
    ),

]
