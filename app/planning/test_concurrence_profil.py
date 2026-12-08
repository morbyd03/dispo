from unittest import skipUnless

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TransactionTestCase

from .models import DemandeProfil, FonctionAgent, Grade, JournalAction, ProfilAgent
from .services import fonctions_collectives
from .services.demandes_profil import (
    annuler_demande, charger_situations_demandes, contexte_decision, creer_demande, creer_demande_groupee,
    decider_demande, demandes_avec_elements, droits_demandes,
)
from .test_concurrence_qualifications_collectives import CoursesSQLite


@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3",
            "Nécessite deux connexions à la base SQLite fictive sur disque.")
class ConcurrenceDemandesProfilTests(CoursesSQLite, TransactionTestCase):
    def setUp(self):
        utilisateurs = get_user_model().objects
        self.auteur = utilisateurs.create(username="validateur", is_superuser=True)
        self.agent = utilisateurs.create(username="0001")
        self.profil = ProfilAgent.objects.create(utilisateur=self.agent)
        self.grade = Grade.objects.create(code="G1", nom="Grade demandé")
        self.autre_grade = Grade.objects.create(code="G2", nom="Autre grade fictif")
        demande = creer_demande(
            auteur_id=self.agent.pk, nature="grade", operation="modifier", valeur=self.grade.pk,
        )
        self.demande = demandes_avec_elements(DemandeProfil.objects).get(pk=demande.pk)
        self.revision = contexte_decision(
            self.demande, droits_demandes(self.auteur), charger_situations_demandes([self.demande]),
        )
        self.decisions = {self.demande.elements.all()[0].pk: ("accepte", "")}

    def confirmer(self, auteur=None):
        return decider_demande(
            auteur_id=(auteur or self.auteur).pk, identifiant=self.demande.pk,
            decisions=self.decisions, revision=self.revision,
        )

    def test_deux_decisions(self):
        confirmer = self.confirmer
        seconde = get_user_model().objects.create(username="second-validateur", is_superuser=True)
        self.confirmer = lambda: confirmer(seconde)
        self.courses(confirmer)
        self.demande.refresh_from_db()
        self.assertEqual(self.demande.etat, DemandeProfil.Etat.ACCEPTEE)
        self.assertEqual(self.demande.validateur, self.auteur)
        self.assertEqual(JournalAction.objects.filter(action="demande_profil.acceptee").count(), 1)

    def test_changement_officiel_concurrent(self):
        self.courses(lambda: ProfilAgent.objects.filter(pk=self.profil.pk).update(grade=self.autre_grade))
        self.demande.refresh_from_db()
        self.profil.refresh_from_db()
        self.assertEqual(self.demande.etat, DemandeProfil.Etat.ATTENTE)
        self.assertEqual(self.profil.grade, self.autre_grade)

    def test_annulation_gagne_sur_traitement(self):
        self.courses(lambda: annuler_demande(auteur_id=self.agent.pk, identifiant=self.demande.pk))
        self.demande.refresh_from_db()
        self.profil.refresh_from_db()
        self.assertEqual(self.demande.etat, DemandeProfil.Etat.ANNULEE)
        self.assertIsNone(self.profil.grade)
        self.assertFalse(JournalAction.objects.filter(action="agent.identite_validee").exists())

    def test_depots_concurrents_cible_commune(self):
        cible = FonctionAgent.objects.create(nom="Cible commune")
        autres = [FonctionAgent.objects.create(nom=f"Cible distincte {index}") for index in range(2)]

        def deposer(index):
            return creer_demande_groupee(
                auteur_id=self.agent.pk, nature="fonction",
                propositions=[{"operation": "attribuer", "valeur": f.pk} for f in (cible, autres[index])],
            )

        self.confirmer = lambda: deposer(1)
        gagnante = self.courses(lambda: deposer(0))
        self.assertEqual(DemandeProfil.objects.filter(nature="fonction").count(), 1)
        self.assertCountEqual(gagnante.elements.values_list("reference", flat=True), [cible.pk, autres[0].pk])
        self.assertEqual(JournalAction.objects.filter(action="demande_profil.creer").count(), 2)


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
