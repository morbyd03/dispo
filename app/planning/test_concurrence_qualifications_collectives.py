from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest import skipUnless

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import connection, connections, transaction
from django.test import TransactionTestCase

from .models import Competence, CompetenceAgent, JournalAction, PrevisualisationQualifications, ProfilAgent
from .services.qualifications_collectives import (
    annuler_previsualisation, confirmer_previsualisation, preparer_lot, preparer_previsualisation,
)


class CoursesSQLite:
    def courses(self, premiere):
        verrou = Event()
        seconde_prete = Event()

        def premiere_connexion():
            try:
                with transaction.atomic():
                    verrou.set()
                    self.assertTrue(seconde_prete.wait(5))
                    return premiere()
            finally:
                connections.close_all()

        def signaler_begin(execute, sql, params, many, context):
            if sql.startswith("BEGIN"):
                seconde_prete.set()
            return execute(sql, params, many, context)

        def seconde_connexion():
            try:
                self.assertTrue(verrou.wait(5))
                with connection.execute_wrapper(signaler_begin), self.assertRaises(ValidationError):
                    self.confirmer()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            tache_1 = pool.submit(premiere_connexion)
            tache_2 = pool.submit(seconde_connexion)
            resultat = tache_1.result(timeout=30)
            tache_2.result(timeout=30)
        return resultat

@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3",
            "Nécessite deux connexions à la base SQLite fictive sur disque.")
class ConcurrenceQualificationsCollectivesTests(CoursesSQLite, TransactionTestCase):
    def setUp(self):
        utilisateurs = get_user_model().objects
        self.auteur = utilisateurs.create(username="validateur", is_superuser=True)
        self.profil = ProfilAgent.objects.create(utilisateur=utilisateurs.create(username="0001"))
        self.competence = Competence.objects.create(code="concurrence", nom="Compétence de test")
        self.identifiant, _ = preparer_previsualisation(
            auteur_id=self.auteur.pk, profils=[self.profil.pk], competence_id=self.competence.pk,
            action="attribuer",
        )

    def confirmer(self):
        return confirmer_previsualisation(
            auteur_id=self.auteur.pk, identifiant=self.identifiant,
            confirmation=True, confirmation_retraits=False,
        )

    def test_double_confirmation(self):
        bilan = self.courses(self.confirmer)
        self.assertEqual(bilan["attributions"], 1)
        self.assertEqual(CompetenceAgent.objects.count(), 1)
        self.assertEqual(JournalAction.objects.count(), 1)
        self.assertFalse(PrevisualisationQualifications.objects.exists())

    def test_annulation_concurrente(self):
        self.assertTrue(self.courses(lambda: annuler_previsualisation(
            auteur_id=self.auteur.pk, identifiant=self.identifiant,
        )))
        self.assertFalse(CompetenceAgent.objects.exists())
        self.assertFalse(PrevisualisationQualifications.objects.exists())
        self.assertFalse(JournalAction.objects.exists())

    def test_modification_concurrente_de_la_qualification(self):
        self.courses(lambda: CompetenceAgent.objects.create(profil=self.profil, competence=self.competence))
        self.assertEqual(CompetenceAgent.objects.count(), 1)
        self.assertTrue(PrevisualisationQualifications.objects.exists())
        self.assertFalse(JournalAction.objects.exists())

    def test_conflit_concurrent_sur_une_cellule_du_lot(self):
        autre = Competence.objects.create(code="autre", nom="Autre compétence")
        self.identifiant, _ = preparer_lot(auteur_id=self.auteur.pk, operations=[
            {"profil_id": self.profil.pk, "competence_id": competence.pk, "action": "attribuer"}
            for competence in (self.competence, autre)
        ])
        self.courses(lambda: CompetenceAgent.objects.create(profil=self.profil, competence=autre))
        self.assertEqual(CompetenceAgent.objects.get().competence_id, autre.pk)
        self.assertFalse(JournalAction.objects.exists())
