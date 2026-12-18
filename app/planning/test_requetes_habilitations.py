from django.contrib.auth.models import Permission
from django.core.exceptions import PermissionDenied
from django.db import connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from . import catalogue_habilitations as cat
from .autorisations import habilitations_requete
from .models import Competence, CompetenceAgent, FonctionAgent, Grade, ProfilHabilitation
from .services.export_agents import exporter_agents_csv
from .test_services_droits import BaseHabilitations


class RequetesHabilitationsTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.partage = ProfilHabilitation.objects.get(nom="Gestionnaire qualifications")
        self.partage.groupe.user_set.add(self.autre.utilisateur)
        self.autre.utilisateur.user_permissions.add(*Permission.objects.filter(
            codename__in=("consulter_agents", "revoquer_sessions"),
        ))
        self.responsable = Client()
        self.responsable.force_login(self.admin.utilisateur)
        self.ordinaire = Client()
        self.ordinaire.force_login(self.cible.utilisateur)
        self.delegue = Client()
        self.delegue.force_login(self.autre.utilisateur)

    def ajouter_titulaires(self, premiere, derniere):
        grade = Grade.objects.get(code="SAP1")
        profils = [self.creer_agent(f"fictif{position:03d}") for position in range(premiere, derniere)]
        type(self.cible).objects.filter(pk__in=[profil.pk for profil in profils]).update(grade=grade)
        self.partage.groupe.user_set.add(*(profil.utilisateur_id for profil in profils))
        return profils

    def test_lectures_bornees_independamment_du_nombre_d_agents(self):
        # La première ouverture mémorise la date en session. Mesurer ensuite
        # une lecture courante, sans confondre cette écriture avec le calendrier.
        self.assertEqual(self.ordinaire.get(reverse("mes_disponibilites"), secure=True).status_code, 200)
        pages = (
            (self.ordinaire, "mes_disponibilites", [], 10),
            (self.ordinaire, "mon_profil", [], 11),
            (self.delegue, "mon_profil", [], 12),
            (self.responsable, "liste_agents", [], 13),
            (self.ordinaire, "liste_agents", [], 12),
            (self.ordinaire, "modifier_agent", [self.autre.pk], 12),
            # Les matrices lisent en plus la préférence d'affichage du compte : une requête constante.
            (self.delegue, "qualifications_collectives", [], 16),
            (self.responsable, "liste_habilitations", [], 11),
            (self.responsable, "modifier_agent", [self.cible.pk], 14),
            (self.responsable, "qualifications_agent", [self.cible.pk], 18),
            (self.delegue, "modifier_agent", [self.cible.pk], 14),
            (self.responsable, "demandes_a_traiter", [], 11),
        )
        fonction = FonctionAgent.objects.create(nom="Responsabilité fictive pour la mesure")
        qualification = Competence.objects.get(code="cod1")
        premiers = [self.admin, self.cible, self.autre, *self.ajouter_titulaires(3, 15)]
        mesures = {}
        for taille in (15, 100):
            profils = premiers if taille == 15 else self.ajouter_titulaires(15, 100)
            fonction.agents.add(*profils)
            self.cible.__class__.objects.filter(pk__in=[profil.pk for profil in profils]).update(
                photo="a" * 32 + ".jpg",
            )
            CompetenceAgent.objects.bulk_create([
                CompetenceAgent(profil=profil, competence=qualification) for profil in profils
            ])
            for navigateur, route, args, plafond in pages:
                with self.subTest(taille=taille, route=route):
                    with CaptureQueriesContext(connection) as capture:
                        reponse = navigateur.get(reverse(route, args=args), secure=True)
                    self.assertEqual(reponse.status_code, 200)
                    self.assertLessEqual(len(capture), plafond)
                    cle = (navigateur, route)
                    if taille == 15:
                        mesures[cle] = len(capture)
                    else:
                        self.assertEqual(len(capture), mesures[cle])
                    if route == "liste_agents":
                        sql = " ".join(requete["sql"] for requete in capture.captured_queries)
                        self.assertNotIn("planning_competenceagent", sql)
                        self.assertContains(reponse, 'loading="lazy"', count=taille)

    def test_apercus_collectifs_chargent_les_titulaires_en_bloc(self):
        profils = [self.autre, *self.ajouter_titulaires(3, 15)]
        for taille in (15, 100):
            if taille == 100:
                profils.extend(self.ajouter_titulaires(15, 100))
            for operation in ({
                "type": "profil", "mode": "archiver", "profil": self.partage.pk,
            }, {
                "type": "attributions", "profil": self.partage.pk, "attribuer": False,
                "agents": [p.pk for p in profils],
            }):
                with self.subTest(taille=taille, type_operation=operation["type"]):
                    with CaptureQueriesContext(connection) as capture:
                        _, (consequences, _, _) = self.preparer(operation)
                    self.assertEqual(len(consequences), len(profils))
                    self.assertLessEqual(len(capture), 48)
                    self.assertTrue(all(cat.QUALIFICATION_AJOUT in ligne["perdus"] for ligne in consequences))
                    self.assertFalse(ProfilHabilitation.objects.get(pk=self.partage.pk).archive)
                    self.assertEqual(self.partage.groupe.user_set.count(), len(profils))

    def test_service_relit_les_droits_et_le_get_suivant_aussi(self):
        self.appliquer(self.operation_agent(delegations=[cat.CONSULTER, cat.EXPORT]))
        utilisateur = self.cible.utilisateur
        self.ordinaire.force_login(utilisateur)
        reponse = self.ordinaire.get(reverse("export_agents"), secure=True)
        self.assertIn(cat.EXPORT, habilitations_requete(reponse.wsgi_request))
        self.appliquer(self.operation_agent(delegations=[cat.CONSULTER]))
        with self.assertRaises(PermissionDenied):
            exporter_agents_csv(utilisateur_id=utilisateur.pk)
        self.assertEqual(self.ordinaire.get(reverse("export_agents"), secure=True).status_code, 302)
        self.ordinaire.force_login(utilisateur)
        self.assertEqual(self.ordinaire.get(reverse("export_agents"), secure=True).status_code, 403)

    def test_gain_concurrent_entre_lecture_et_controle_de_session_ne_rouvre_pas_l_acces(self):
        from unittest.mock import patch

        from .securite_sessions import lire_etat_session

        utilisateur = self.cible.utilisateur
        brouillon, _ = self.preparer(self.operation_agent(delegations=[cat.CONSULTER, cat.EXPORT]))

        def attribuer_puis_relire(compte):
            self.confirmer(brouillon)
            return lire_etat_session(compte)

        with patch("planning.securite_sessions.lire_etat_session", side_effect=attribuer_puis_relire):
            reponse = self.ordinaire.get(reverse("export_agents"), secure=True)
        self.assertIn("next=", reponse.url)
        self.ordinaire.force_login(utilisateur)
        self.assertEqual(self.ordinaire.get(reverse("export_agents"), secure=True).status_code, 200)
