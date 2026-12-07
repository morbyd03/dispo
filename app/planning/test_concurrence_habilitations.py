from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import skipIf

from django.core.exceptions import ValidationError
from django.db import close_old_connections, connection
from django.test import TransactionTestCase

from .autorisations import administrateurs_actifs
from .models import JournalAction
from .services.agents import modifier_statut_agent
from .test_services_droits import BaseHabilitations


@skipIf(connection.creation.is_in_memory_db(connection.settings_dict["TEST"]["NAME"] or ":memory:"),
        "Ce test nécessite une base SQLite sur disque.")
class ConcurrenceHabilitationsTests(BaseHabilitations, TransactionTestCase):
    def setUp(self):
        self.preparer_agents()

    def realiser_concurremment(self, *operations):
        depart = Barrier(len(operations))

        def executer(operation):
            close_old_connections()
            try:
                depart.wait(timeout=10)
                operation()
                return "applique"
            except ValidationError:
                return "refuse"
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=len(operations)) as pool:
            return [f.result(timeout=30) for f in [pool.submit(executer, op) for op in operations]]

    def test_deux_desactivations_concurrentes_preservent_un_administrateur(self):
        self.cible.utilisateur.groups.add(self.groupe)

        def desactiver(agent):
            modifier_statut_agent(auteur_id=self.technique.pk, profil_id=agent.pk, actif=False)

        self.assertCountEqual(
            self.realiser_concurremment(lambda: desactiver(self.admin), lambda: desactiver(self.cible)),
            ["refuse", "applique"],
        )
        self.assertEqual(administrateurs_actifs().count(), 1)
        self.assertEqual(JournalAction.objects.filter(action="agent.desactiver").count(), 1)

    def test_deux_confirmations_concurrentes_consommees_une_seule_fois(self):
        brouillon, _ = self.preparer(self.operation_agent(administrateur_dispo=True))
        self.assertCountEqual(
            self.realiser_concurremment(lambda: self.confirmer(brouillon), lambda: self.confirmer(brouillon)),
            ["refuse", "applique"],
        )
        self.assertEqual(JournalAction.objects.filter(action="agent.modifier_droits").count(), 1)
        self.assertEqual(administrateurs_actifs().count(), 2)

    def test_retrait_et_desactivation_concurrents_ne_perdent_pas_le_dernier_admin(self):
        self.cible.utilisateur.groups.add(self.groupe)
        brouillon, _ = self.preparer(self.operation_agent(administrateur_dispo=False), auteur=self.technique)
        resultats = self.realiser_concurremment(
            lambda: self.confirmer(brouillon, auteur=self.technique),
            lambda: modifier_statut_agent(auteur_id=self.technique.pk, profil_id=self.admin.pk, actif=False),
        )
        self.assertCountEqual(resultats, ["refuse", "applique"])
        self.assertEqual(administrateurs_actifs().count(), 1)

    def test_deux_administrateurs_confirment_le_meme_lot_combine(self):
        from . import catalogue_habilitations as cat
        from django.contrib.auth.models import Permission
        from django.contrib.contenttypes.models import ContentType
        from .models import FonctionAgent, ProfilHabilitation
        from .services.lots_habilitations import normaliser
        self.autre.utilisateur.groups.add(self.groupe)
        # Le flush des TransactionTestCase efface les permissions créées par migration de données.
        Permission.objects.get_or_create(content_type=ContentType.objects.get_for_model(ProfilHabilitation),
                                         codename="consulter_agents", defaults={"name": "Consulter les fiches agents"})
        profil = self.creer_profil("Astreinte fictive", cat.CONSULTER)
        fonction = FonctionAgent.objects.create(nom="Responsabilité fictive", profil_habilitation=profil)
        lot = normaliser("combine", [[self.cible.pk, profil.pk, True]], [])
        lot["fonctions"] = [{"action": "attribuer", "profil_id": self.cible.pk, "competence_id": fonction.pk}]
        premier, _ = self.preparer(lot)
        second, _ = self.preparer(lot, auteur=self.autre.utilisateur)
        self.assertCountEqual(self.realiser_concurremment(
            lambda: self.confirmer(premier), lambda: self.confirmer(second, auteur=self.autre.utilisateur),
        ), ["applique", "refuse"])
        self.assertTrue(self.cible.fonctions.filter(pk=fonction.pk).exists())
        self.assertTrue(self.cible.utilisateur.groups.filter(pk=profil.groupe_id).exists())
        for action in ("fonction.attribuer", "agent.modifier_droits"):
            self.assertEqual(JournalAction.objects.filter(action=action).count(), 1)
