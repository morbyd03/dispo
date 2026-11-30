from unittest import skipUnless

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TransactionTestCase

from .models import DemandeProfil, FonctionAgent, JournalAction, ProfilAgent
from .services import fonctions_collectives
from .services.demandes_profil import creer_demande, decider_demande
from .test_concurrence_qualifications_collectives import CoursesSQLite


@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3",
            "Nécessite deux connexions à la base SQLite fictive sur disque.")
class ConcurrenceDemandesProfilTests(CoursesSQLite, TransactionTestCase):
    def setUp(self):
        utilisateurs = get_user_model().objects
        self.auteur = utilisateurs.create(username="validateur", is_superuser=True)
        self.agent = utilisateurs.create(username="0001")
        ProfilAgent.objects.create(utilisateur=self.agent)
        self.demande = creer_demande(
            auteur_id=self.agent.pk, nature="nom", operation="modifier", valeur="Nom demandé",
        )

    def confirmer(self):
        return decider_demande(
            auteur_id=self.auteur.pk, identifiant=self.demande.pk, decision="acceptee",
        )

    def test_deux_decisions(self):
        self.courses(self.confirmer)
        self.demande.refresh_from_db()
        self.assertEqual(self.demande.etat, DemandeProfil.Etat.ACCEPTEE)
        self.assertEqual(JournalAction.objects.filter(action="demande_profil.acceptee").count(), 1)

    def test_changement_officiel_concurrent(self):
        self.courses(lambda: get_user_model().objects.filter(pk=self.agent.pk).update(last_name="Conflit"))
        self.demande.refresh_from_db()
        self.agent.refresh_from_db()
        self.assertEqual(self.demande.etat, DemandeProfil.Etat.ATTENTE)
        self.assertEqual(self.agent.last_name, "Conflit")


@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3",
            "Nécessite deux connexions à la base SQLite fictive sur disque.")
class ConcurrenceFonctionsCollectivesTests(CoursesSQLite, TransactionTestCase):
    def setUp(self):
        utilisateurs = get_user_model().objects
        self.auteur = utilisateurs.create(username="validateur", is_superuser=True)
        self.profil = ProfilAgent.objects.create(utilisateur=utilisateurs.create(username="0001"))
        self.fonction = FonctionAgent.objects.create(nom="Fonction fictive")
        self.identifiant, _ = fonctions_collectives.preparer_lot(
            auteur_id=self.auteur.pk, operations=[
                {"profil_id": self.profil.pk, "competence_id": self.fonction.pk, "action": "attribuer"},
            ],
        )

    def confirmer(self):
        return fonctions_collectives.confirmer_previsualisation(
            auteur_id=self.auteur.pk, identifiant=self.identifiant,
            confirmation=True, confirmation_retraits=False,
        )

    def test_deux_confirmations(self):
        self.courses(self.confirmer)
        self.assertEqual(list(self.profil.fonctions.all()), [self.fonction])
        self.assertEqual(JournalAction.objects.filter(action="fonction.attribuer").count(), 1)

    def test_annulation_concurrente(self):
        self.courses(lambda: fonctions_collectives.annuler_previsualisation(
            auteur_id=self.auteur.pk, identifiant=self.identifiant,
        ))
        self.assertFalse(self.profil.fonctions.exists())
        self.assertFalse(JournalAction.objects.filter(action="fonction.attribuer").exists())
