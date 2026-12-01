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
