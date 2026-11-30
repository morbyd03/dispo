from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event
from unittest import skipUnless

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import connection, connections, transaction
from django.test import TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .models import (
    Competence, CompetenceAgent, ConfirmationImport, Grade, ImportAgentTemporaire,
    JournalAction, ProfilAgent,
)
from .services.agents import creer_agent
from .services.imports_temporaires import (
    annuler_import_temporaire, confirmer_import_temporaire, preparer_import_temporaire,
    purger_imports_temporaires,
)
from .services.securite import revoquer_acces_compte


@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3",
            "Nécessite deux connexions à la base SQLite fictive sur disque.")
class ConcurrenceImportsTests(TransactionTestCase):
    def setUp(self):
        self.auteur = get_user_model().objects.create(username="technique", is_superuser=True)
        Grade.objects.get_or_create(code="G", defaults={"nom": "Grade fictif"})
        Competence.objects.get_or_create(code="essai", defaults={"nom": "Compétence fictive"})
        self.contenu = b"matricule;nom;prenom;grade;email;essai\n001;Martin;Jean;G;j@example.test;1\n"
        self.identifiant = self.preparer()

    def preparer(self):
        return preparer_import_temporaire(utilisateur_id=self.auteur.pk,
                                         contenu=self.contenu)["identifiant"]

    def confirmer(self):
        return confirmer_import_temporaire(utilisateur_id=self.auteur.pk,
                                          identifiant=self.identifiant)

    def annuler(self):
        return annuler_import_temporaire(utilisateur_id=self.auteur.pk,
                                        identifiant=self.identifiant)

    def courses(self, premiere, seconde):
        """La première connexion détient le verrou quand la seconde entre dans BEGIN."""
        verrou = Event()
        en_attente = Event()

        def premier_appel():
            try:
                with transaction.atomic():
                    verrou.set()
                    self.assertTrue(en_attente.wait(5))
                    return premiere()
            finally:
                connections.close_all()

        def observer_begin(execute, sql, params, many, context):
            if sql.startswith("BEGIN"):
                en_attente.set()
            return execute(sql, params, many, context)

        def second_appel():
            try:
                self.assertTrue(verrou.wait(5))
                with connection.execute_wrapper(observer_begin):
                    try:
                        return seconde()
                    except ValidationError:
                        return "refus"
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            a = pool.submit(premier_appel)
            b = pool.submit(second_appel)
            return a.result(timeout=30), b.result(timeout=30)

    def verifier_integrite(self, executions, temporaires):
        self.assertEqual(get_user_model().objects.filter(username="001").count(), executions)
        self.assertEqual(ProfilAgent.objects.count(), executions)
        self.assertEqual(CompetenceAgent.objects.count(), executions)
        self.assertEqual(ConfirmationImport.objects.count(), executions)
        self.assertEqual(ImportAgentTemporaire.objects.count(), temporaires)
        self.assertCountEqual(JournalAction.objects.values_list("action", flat=True),
                              ["agent.creer", "agent.importer", "competence.attribuer"] * executions)

    def test_double_confirmation(self):
        _, second = self.courses(self.confirmer, self.confirmer)
        self.assertEqual(second, "refus")
        self.verifier_integrite(1, 0)

    def test_creation_concurrente_d_une_variante_invalide_la_confirmation(self):
        def creer_variante():
            return creer_agent(
                auteur_id=self.auteur.pk, matricule="1", nom="Agent", prenom="Fictif",
                email="autre@example.test", grade_id=Grade.objects.get(code="G").pk,
            )

        profil, resultat = self.courses(creer_variante, self.confirmer)
        self.assertEqual(resultat, "refus")
        self.assertEqual(profil.utilisateur.username, "1")
        self.assertEqual(ProfilAgent.objects.count(), 1)
        self.assertFalse(get_user_model().objects.filter(username="001").exists())
        self.assertFalse(ConfirmationImport.objects.exists())
        self.assertTrue(ImportAgentTemporaire.objects.filter(identifiant=self.identifiant).exists())

    def test_double_preparation(self):
        premier, second = self.courses(self.preparer, self.preparer)
        self.assertNotEqual(premier, second)
        self.assertEqual(ImportAgentTemporaire.objects.get().identifiant, second)
        self.verifier_integrite(0, 1)

    def test_remplacement_et_confirmation(self):
        nouveau, resultat = self.courses(self.preparer, self.confirmer)
        self.assertEqual(resultat, "refus")
        self.assertEqual(ImportAgentTemporaire.objects.get().identifiant, nouveau)
        self.verifier_integrite(0, 1)

    def test_annulation_et_confirmation(self):
        self.assertEqual(self.courses(self.annuler, self.confirmer), (True, "refus"))
        self.verifier_integrite(0, 0)

    def test_confirmation_et_annulation(self):
        _, annule = self.courses(self.confirmer, self.annuler)
        self.assertFalse(annule)
        self.verifier_integrite(1, 0)

    def test_purge_et_confirmation(self):
        ImportAgentTemporaire.objects.update(expire_le=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.courses(purger_imports_temporaires, self.confirmer), (1, "refus"))
        self.verifier_integrite(0, 0)

    def test_purge_preserve_confirmation_valide(self):
        nombre, _ = self.courses(purger_imports_temporaires, self.confirmer)
        self.assertEqual(nombre, 0)
        self.verifier_integrite(1, 0)

    def test_revocation_et_confirmation(self):
        _, resultat = self.courses(lambda: revoquer_acces_compte(self.auteur.pk), self.confirmer)
        self.assertEqual(resultat, "refus")
        self.verifier_integrite(0, 1)
        self.assertEqual(purger_imports_temporaires(), 1)

    def test_verrou_http_et_reprise(self):
        self.client.force_login(self.auteur)
        acquis, liberer = Event(), Event()

        def tenir_verrou():
            try:
                with transaction.atomic():
                    acquis.set()
                    self.assertTrue(liberer.wait(35))
            finally:
                connections.close_all()

        url = reverse("confirmer_import_agents")
        donnees = {"identifiant": self.identifiant, "confirmer_import": "on"}
        with ThreadPoolExecutor(max_workers=1) as pool:
            travail = pool.submit(tenir_verrou)
            try:
                self.assertTrue(acquis.wait(5))
                export = self.client.get(reverse("telecharger_export_agents"), secure=True)
                self.assertEqual(export.status_code, 200)
                reponse = self.client.post(url, donnees, secure=True)
                self.assertEqual(reponse.status_code, 503)
                self.assertEqual(reponse["Retry-After"], "5")
                self.verifier_integrite(0, 1)
            finally:
                liberer.set()
                travail.result(timeout=5)
        self.assertEqual(self.client.post(url, donnees, secure=True).status_code, 302)
        self.verifier_integrite(1, 0)
