"""Calendrier de sélection de dates du lot E (EA) : lecture mensuelle et droits."""
from datetime import date
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import catalogue_habilitations as cat
from .models import Disponibilite, ProfilAgent, StatutDisponibilite
from .selection_dates import bornes_selection
from .test_calcul_disponibilites import utc


class BornesSelectionTests(SimpleTestCase):
    def test_bornes_par_usage(self):
        jour = date(2027, 1, 3)
        self.assertEqual(bornes_selection("cible", jour, historique=True, actif=True), (date(2027, 1, 4), None))
        self.assertEqual(bornes_selection("suppression", jour, historique=True, actif=True), (jour, None))
        self.assertEqual(bornes_selection("source", jour, historique=True, actif=True), (None, None))
        self.assertEqual(bornes_selection("source", jour, historique=False, actif=True), (jour, None))
        self.assertEqual(bornes_selection("source", jour, historique=True, actif=False), (None, jour))


class SelectionDatesMoisTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.auteur = utilisateurs.create_user("001")
        cls.soi = ProfilAgent.objects.create(utilisateur=cls.auteur)
        cls.autre = ProfilAgent.objects.create(utilisateur=utilisateurs.create_user(
            "00042", first_name="Émile", last_name="Dûpré",
        ))
        cls.inactif = ProfilAgent.objects.create(utilisateur=utilisateurs.create_user(
            "00043", last_name="Désactivé", is_active=False,
        ))
        cls.statut = StatutDisponibilite.objects.get(code="A1")
        cls.archive = StatutDisponibilite.objects.create(
            code="ARCS1", libelle="Archive fictive", couleur="#557799", actif=False,
        )

    def setUp(self):
        self.enterContext(patch("django.utils.timezone.now", return_value=utc("2027-01-03T11:00")))
        self.enterContext(timezone.override(ZoneInfo("Europe/Paris")))
        self.url = reverse("selection_dates_mois")
        self.client.force_login(self.auteur)

    def autoriser(self, *droits):
        self.auteur.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning", codename__in=[d.split(".")[1] for d in droits],
        ))

    def creer(self, debut, fin, *, profil=None, statut=None):
        return Disponibilite.objects.create(profil=profil or self.soi, statut=statut or self.statut,
                                            debut=utc(debut), fin=utc(fin))

    def lire(self, mois="2027-01", usage="source", **params):
        return self.client.get(self.url, {"mois": mois, "usage": usage, **params}, secure=True)

    def jours(self, reponse):
        self.assertEqual(reponse.status_code, 200, reponse.content)
        return {j["date"]: j for s in reponse.json()["semaines"] for j in s["jours"]}

    def test_grille_iso_mini_frises_et_absence_identifiants(self):
        self.creer("2027-01-04T07:00", "2027-01-04T11:00")
        self.creer("2027-01-05T07:00", "2027-01-05T08:00", statut=self.archive)
        reponse = self.lire()
        donnees = reponse.json()
        self.assertIn("no-store", reponse["Cache-Control"])
        self.assertEqual(donnees["mois"], "2027-01")
        self.assertEqual(donnees["aujourd_hui"], "2027-01-03")
        semaines = donnees["semaines"]
        self.assertEqual((semaines[0]["numero"], semaines[0]["annee"], semaines[0]["lundi"]), (53, 2026, "2026-12-28"))
        self.assertTrue(all(len(s["jours"]) == 7 for s in semaines))
        jours = self.jours(reponse)
        self.assertTrue(jours["2026-12-28"]["hors_mois"])
        self.assertFalse(jours["2027-01-04"]["hors_mois"])
        lundi = jours["2027-01-04"]
        self.assertEqual(lundi["etat"], "Partiellement renseigné")
        self.assertEqual([s["code"] for s in lundi["statuts"]], ["A1"])
        self.assertEqual(len(lundi["mini_frise"]["segments"]), 1)
        self.assertTrue(jours["2027-01-05"]["mini_frise"]["segments"][0]["archive"])
        self.assertEqual(jours["2027-01-06"]["etat"], "Non renseigné")
        texte = reponse.content.decode()
        self.assertNotIn("creneau_id", texte)
        self.assertNotIn('"utc"', texte)

    def test_contraintes_par_usage(self):
        jours = self.jours(self.lire(usage="cible"))
        self.assertFalse(jours["2027-01-03"]["selectionnable"])
        self.assertEqual(jours["2027-01-03"]["raison"], "hors_bornes")
        self.assertTrue(jours["2027-01-04"]["selectionnable"])
        jours = self.jours(self.lire(usage="suppression"))
        self.assertFalse(jours["2027-01-02"]["selectionnable"])
        self.assertTrue(jours["2027-01-03"]["selectionnable"])
        jours = self.jours(self.lire(mois="2026-06", usage="source"))
        self.assertTrue(jours["2026-06-15"]["selectionnable"])

    def test_changement_heure_signale_dans_la_mini_frise(self):
        jours = self.jours(self.lire(mois="2027-03", usage="cible"))
        self.assertEqual(jours["2027-03-28"]["mini_frise"]["zone"]["type"], "saut")
        jours = self.jours(self.lire(mois="2027-10", usage="cible"))
        self.assertEqual(jours["2027-10-31"]["mini_frise"]["zone"]["type"], "repetition")

    def test_autrui_exige_le_droit_de_gestion(self):
        self.assertEqual(self.lire(agent=self.autre.pk).status_code, 403)
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        jours = self.jours(self.lire(agent=self.autre.pk, mois="2026-12"))
        # Sans droit d'historique, le passé d'autrui n'est ni lu ni sélectionnable comme source.
        self.assertFalse(jours["2026-12-15"]["selectionnable"])
        self.assertEqual(jours["2026-12-15"]["etat"], "Consultation non autorisée")
        self.assertTrue(jours["2027-01-03"]["selectionnable"])
        self.assertEqual(self.lire(agent=self.autre.pk, mois="2026-12").json()["bornes"]["debut"], "2027-01-03")

    def test_historique_autrui_avec_droit(self):
        self.creer("2026-12-15T07:00", "2026-12-15T08:00", profil=self.autre)
        self.autoriser(cat.DISPONIBILITES_AUTRUI, cat.HISTORIQUE_DISPONIBILITES)
        jours = self.jours(self.lire(agent=self.autre.pk, mois="2026-12"))
        self.assertTrue(jours["2026-12-15"]["selectionnable"])
        self.assertEqual(len(jours["2026-12-15"]["mini_frise"]["segments"]), 1)

    def test_agent_desactive_refuse_en_gestion(self):
        self.autoriser(cat.DISPONIBILITES_AUTRUI, cat.HISTORIQUE_DISPONIBILITES)
        self.assertEqual(self.lire(agent=self.inactif.pk).status_code, 403)

    def test_parametres_invalides_et_bornage(self):
        for mois in ("2027-13", "2027-1", "27-01", "2027/01", "", "２０２７-01", "9999-12"):
            with self.subTest(mois=mois):
                self.assertEqual(self.lire(mois=mois).status_code, 400)
        self.assertEqual(self.lire(usage="tout").status_code, 400)
        self.assertEqual(self.client.post(self.url, {"mois": "2027-01", "usage": "source"}, secure=True).status_code, 405)
        # Une seule lecture couvre au plus six semaines ISO.
        self.assertLessEqual(len(self.lire(mois="2027-05").json()["semaines"]), 6)

    def test_authentification_requise(self):
        self.client.logout()
        self.assertEqual(self.lire().status_code, 302)


class SelectionDatesRecetteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.auteur = get_user_model().objects.create_user("001")
        ProfilAgent.objects.create(utilisateur=cls.auteur)

    def setUp(self):
        self.client.force_login(self.auteur)
        self.url = reverse("selection_dates_recette")

    def test_page_absente_hors_preproduction(self):
        self.assertEqual(self.client.get(self.url, secure=True).status_code, 404)

    @override_settings(DISPO_PREPRODUCTION=True)
    def test_page_de_recette_en_preproduction(self):
        reponse = self.client.get(self.url, {"usage": "cible", "ancre": "2027-03-14", "vue": "semaine"}, secure=True)
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, 'data-selection-dates')
        self.assertContains(reponse, 'data-usage="cible"')
        # Q2 : ouverture sur le mois du contexte, sans présélection.
        self.assertContains(reponse, 'data-mois="2027-03"')
        self.assertNotContains(reponse, 'aria-pressed="true"')
