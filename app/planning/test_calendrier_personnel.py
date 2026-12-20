import re
from datetime import date
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import connection
from django.test import SimpleTestCase, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from . import catalogue_habilitations as cat
from .calendrier_personnel import ContexteCalendrier
from .models import Disponibilite, ProfilAgent, StatutDisponibilite
from .test_calcul_disponibilites import utc


class PeriodesCalendrierTests(SimpleTestCase):
    def test_semaine_iso_et_decalage_au_changement_annee(self):
        contexte = ContexteCalendrier(date(2027, 1, 1), "semaine")
        self.assertEqual(contexte.ancre.isocalendar(), (2026, 53, 5))
        self.assertEqual(contexte.limites(), (date(2026, 12, 28), date(2027, 1, 4)))
        self.assertEqual(contexte.decaler(1), date(2027, 1, 8))
        self.assertEqual(ContexteCalendrier(date(2027, 1, 1), "jour").decaler(-1), date(2026, 12, 31))

    def test_mois_bissextiles_et_semaines_adjacentes(self):
        for annee, attendu in ((2023, 28), (2024, 29)):
            with self.subTest(annee=annee):
                janvier = ContexteCalendrier(date(annee, 1, 31), "mois")
                self.assertEqual(janvier.decaler(1), date(annee, 2, attendu))
                debut, fin = ContexteCalendrier(janvier.decaler(1), "mois").limites()
                self.assertEqual(debut.weekday(), 0)
                self.assertEqual(fin.weekday(), 0)
                self.assertIn((fin - debut).days, (28, 35, 42))
        self.assertEqual(ContexteCalendrier(date(2026, 2, 1), "mois").decaler(-2), date(2025, 12, 1))
        self.assertEqual((ContexteCalendrier(date(2026, 8, 1), "mois").limites()),
                         (date(2026, 7, 27), date(2026, 9, 7)))


class CalendrierPersonnelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.auteur = utilisateurs.create_user("001")
        cls.soi = ProfilAgent.objects.create(utilisateur=cls.auteur)
        cls.autre = ProfilAgent.objects.create(utilisateur=utilisateurs.create_user(
            "00042", first_name="Émile", last_name="Dûpré",
        ))
        cls.inactif = ProfilAgent.objects.create(utilisateur=utilisateurs.create_user(
            "00043", first_name="Émile", last_name="Test désactivé", is_active=False,
        ))
        cls.statut = StatutDisponibilite.objects.get(code="A1")
        cls.archive = StatutDisponibilite.objects.create(
            code="ARCC1", libelle="Archive fictive", couleur="#557799", actif=False,
        )

    def setUp(self):
        self.horloge = self.enterContext(patch("django.utils.timezone.now", return_value=utc("2027-01-03T11:00")))
        self.enterContext(timezone.override(ZoneInfo("Europe/Paris")))
        self.url = reverse("mes_disponibilites")
        self.client.force_login(self.auteur)

    def autoriser(self, *droits, utilisateur=None):
        (utilisateur or self.auteur).user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning", codename__in=[d.split(".")[1] for d in droits],
        ))

    def creer(self, debut, fin, *, profil=None, statut=None):
        return Disponibilite.objects.create(profil=profil or self.soi, statut=statut or self.statut,
                                            debut=utc(debut), fin=utc(fin))

    def ouvrir(self, **params):
        return self.client.get(self.url, params, secure=True)

    def donnees(self, **params):
        reponse = self.ouvrir(**params)
        self.assertEqual(reponse.status_code, 200)
        return reponse.context["calendrier"]

    def test_editeur_reserve_a_la_semaine_editable_et_statuts_configures(self):
        autre_archive = StatutDisponibilite.objects.create(
            code="ARCC2", libelle="Archive non projetée", couleur="#445566", actif=False,
        )
        self.creer("2027-01-04T08:00", "2027-01-04T10:00", statut=self.archive)
        params = {"date": "2027-01-04"}
        page = self.ouvrir(vue="semaine", **params)
        self.assertContains(page, 'data-editeur-hebdomadaire')
        self.assertContains(page, 'class="calendrier-disposition calendrier-disposition-editeur"')
        # G6 · « Copie dates » et « Déclarer » libellé dans la barre, édition comprise ; G8 · sans légende.
        self.assertContains(page, 'calendrier-actions-secondaires')
        # Barre PC et menu « … » mobile (G7 : même libellé sur mobile depuis C6.4c).
        self.assertContains(page, "Copie dates", count=2)
        self.assertContains(page, 'class="dispo-bouton dispo-bouton-principal calendrier-declarer"', count=1)
        self.assertNotContains(page, "calendrier-legende")
        self.assertContains(page, 'data-editeur-abandonner-saisie')
        self.assertContains(page, 'data-editeur-inserer')
        self.assertContains(page, f'data-preparation="{reverse("preparer_brouillon")}"')
        self.assertContains(page, f'data-ouverture="{reverse("ouvrir_brouillon")}"')
        self.assertContains(page, f'data-profil="{self.soi.pk}"')
        self.assertContains(page, 'data-lundi="2027-01-04"')
        self.assertContains(page, f'data-editeur-statut="{self.archive.pk}" data-actif="false"')
        self.assertNotContains(page, f'data-editeur-statut="{autre_archive.pk}"')
        self.assertContains(page, 'data-statut-systeme')
        self.assertContains(page, reverse("ajouter_disponibilite"))
        for vue in ("jour", "mois"):
            autre_vue = self.ouvrir(vue=vue, **params)
            self.assertNotContains(autre_vue, 'data-editeur-hebdomadaire')
            self.assertNotContains(autre_vue, "calendrier-legende")
            if vue == "mois":
                self.assertContains(autre_vue, "Copie dates", count=2)
                self.assertContains(autre_vue, 'calendrier-declarer', count=1)
        self.autoriser(cat.HISTORIQUE_DISPONIBILITES)
        self.assertNotContains(self.ouvrir(vue="semaine", agent=self.autre.pk, **params), 'data-editeur-hebdomadaire')
        self.assertNotContains(self.ouvrir(vue="semaine", agent=self.inactif.pk, **params), 'data-editeur-hebdomadaire')
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        page = self.ouvrir(vue="semaine", agent=self.autre.pk, **params)
        self.assertContains(page, f'data-profil="{self.autre.pk}"')
        self.assertContains(page, "Gestion d’autrui")

    def test_editeur_conserve_portion_complete_et_bornes_exactes_sur_heure_repetee(self):
        self.horloge.return_value = utc("2026-10-24T11:00")
        Disponibilite.objects.create(
            pk=2**53 + 1, profil=self.soi, statut=self.statut,
            debut=utc("2026-10-25T00:15:00.123456"), fin=utc("2026-10-25T01:45:00.654321"),
        )
        page = self.ouvrir(vue="semaine", date="2026-10-25")
        self.assertContains(page, f'data-creneau="{2**53 + 1}"')
        self.assertContains(page, 'data-portion-debut="2026-10-25T00:15:00.123456+00:00"', count=2)
        self.assertContains(page, 'data-portion-fin="2026-10-25T01:45:00.654321+00:00"', count=2)
        self.assertContains(page, 'data-occurrence-segment="1"')
        self.assertContains(page, 'data-occurrence-segment="2"')
        self.assertContains(page, '25 h')
        self.assertNotContains(page, 'data-contexte=')

    def test_lecture_jour_bornee_indicateurs_sans_details_des_jours_voisins(self):
        visible = self.creer("2027-01-03T07:00", "2027-01-03T09:00")
        self.creer("2027-01-02T07:00", "2027-01-02T09:00", statut=self.archive)
        hors = self.creer("2025-01-01T07:00", "2025-01-01T09:00", statut=self.archive)
        with CaptureQueriesContext(connection) as requetes:
            donnees = self.donnees(vue="jour", date="2027-01-03")
        requetes_dispos = [q["sql"] for q in requetes if 'FROM "planning_disponibilite"' in q["sql"]]
        self.assertEqual(len(requetes_dispos), 1)
        self.assertIn('"planning_disponibilite"."fin" >', requetes_dispos[0])
        self.assertIn('"planning_disponibilite"."debut" <', requetes_dispos[0])
        self.assertEqual([j["date"] for j in donnees["jours"]], ["2027-01-03"])
        self.assertEqual([p["creneau_id"] for p in donnees["jours"][0]["portions"]], [visible.pk])
        samedi = donnees["bandeau"][5]
        self.assertEqual(samedi["statuts"][0]["code"], self.archive.code)
        self.assertEqual(set(samedi), {"date", "inexistante", "lecture_autorisee", "statuts", "mini_frise"})
        segment, = samedi["mini_frise"]["segments"]
        self.assertEqual(set(segment), {"gauche", "largeur", "couleur", "niveau"})
        self.assertEqual(segment["couleur"], self.archive.couleur_affichage)
        self.assertAlmostEqual(float(segment["largeur"].removesuffix("%")), 100 * 2 / 24)
        self.assertNotContains(self.ouvrir(vue="jour", date="2027-01-03"), hors.debut.isoformat())

    def test_mois_borne_aux_semaines_affichees(self):
        visible = self.creer("2026-07-26T23:00", "2026-07-27T01:00")
        self.creer("2026-07-26T07:00", "2026-07-26T10:00")
        self.creer("2026-09-06T22:00", "2026-09-07T01:00")
        donnees = self.donnees(vue="mois", date="2026-08-31")
        self.assertEqual(len(donnees["jours"]), 42)
        self.assertEqual(donnees["jours"][0]["date"], "2026-07-27")
        self.assertEqual(donnees["jours"][-1]["date"], "2026-09-06")
        self.assertEqual([p["creneau_id"] for j in donnees["jours"] for p in j["portions"]], [visible.pk])

    def test_grille_mensuelle_et_liens_iso_conservent_exactement_la_cible(self):
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        for ancre, lignes in (("2021-02-20", 4), ("2028-02-29", 5), ("2026-08-31", 6)):
            with self.subTest(ancre=ancre):
                page = self.ouvrir(vue="mois", date=ancre, agent=self.autre.pk)
                semaines = page.context["mois_personnel"]["semaines"]
                self.assertEqual(len(semaines), lignes)
                self.assertTrue(all(len(s["jours"]) == 7 for s in semaines))
                self.assertContains(page, 'role="rowheader"', count=lignes)
                self.assertContains(page, 'data-jour-mois=', count=7 * lignes)
                self.assertNotContains(page, 'vendor/fullcalendar')

        page = self.ouvrir(vue="mois", date="2027-01-03", agent=self.autre.pk)
        premiere, suivante, *_ = page.context["mois_personnel"]["semaines"]
        self.assertContains(page, "Semaine ISO 53 de 2026")
        self.assertContains(page, "Semaine ISO 1 de 2027")
        self.assertEqual((premiere["numero"], premiere["annee"]), (53, 2026))
        cible = [str(self.autre.pk)]
        for url, ancre, vue in (
            (premiere["url"], "2027-01-03", "semaine"),
            (suivante["url"], "2027-01-04", "semaine"),
            (premiere["jours"][0]["url_semaine"], "2026-12-28", "semaine"),
            (premiere["jours"][0]["url_jour"], "2026-12-28", "jour"),
        ):
            self.assertEqual(parse_qs(urlsplit(url).query), {"date": [ancre], "vue": [vue], "agent": cible})
            self.assertContains(page, url.replace("&", "&amp;"))
        detail = self.client.get(premiere["url"], secure=True)
        self.assertEqual(detail.context["contexte"].ancre, date(2027, 1, 3))
        self.assertEqual(self.ouvrir().context["calendrier"]["agent_id"], self.soi.pk)

    def test_mois_etats_civils_et_absence_de_fuite_hors_mois(self):
        self.creer("2026-12-28T07:08", "2026-12-28T08:13", profil=self.autre, statut=self.archive)
        self.creer("2027-01-02T23:00", "2027-01-03T23:00", profil=self.autre)
        self.creer("2027-01-04T06:00", "2027-01-04T07:00", profil=self.autre)
        self.assertEqual(self.ouvrir(vue="mois", agent=self.autre.pk).status_code, 403)
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        page = self.ouvrir(vue="mois", date="2027-01-04", agent=self.autre.pk)
        jours = {j["date"].isoformat(): j for j in page.context["mois_personnel"]["jours"]}
        self.assertTrue(jours["2026-12-28"]["hors_mois"])
        self.assertEqual(jours["2026-12-28"]["etat"], "Consultation non autorisée")
        self.assertEqual(jours["2026-12-28"]["mini_frise"]["segments"], [])
        self.assertEqual(jours["2027-01-03"]["etat"], "Entièrement renseigné")
        self.assertTrue(jours["2027-01-03"]["aujourd_hui"])
        self.assertEqual(jours["2027-01-04"]["etat"], "Partiellement renseigné")
        self.assertEqual(jours["2027-01-05"]["etat"], "Non renseigné")
        self.assertContains(page, "calendrier-mois-selection")
        self.assertNotContains(page, self.archive.code)
        self.assertNotContains(page, "2026-12-28T07:08")
        self.autoriser(cat.HISTORIQUE_DISPONIBILITES)
        historique = self.ouvrir(vue="mois", date="2027-01-04", agent=self.autre.pk)
        self.assertContains(historique, f"{self.archive.code}, {self.archive.libelle}, archivé")
        # G8 et C6-O04 : plus de détail général des créneaux dans le Mois ; chaque créneau garde
        # son détail individuel (horaires et décalage) dans les vues Jour et Semaine.
        self.assertNotContains(historique, "Détail des créneaux")
        self.assertNotContains(historique, "08:08 (UTC+01:00)")
        jour = self.ouvrir(vue="jour", date="2026-12-28", agent=self.autre.pk)
        self.assertContains(jour, "08:08 (UTC+01:00)")
        formulaire = self.client.get(historique.context["url_declarer"], secure=True)
        self.assertContains(formulaire, "Agent concerné")
        self.assertEqual(formulaire.context["formulaire"].initial["debut"], [date(2027, 1, 4), ""])

    def test_mini_frises_mensuelles_changements_heure_et_frontieres(self):
        for jour in ("2026-10-25", "2027-10-31"):
            self.creer(f"{jour}T00:15", f"{jour}T00:30")
            self.creer(f"{jour}T00:30", f"{jour}T01:45", statut=self.archive)
        self.creer("2027-03-27T23:00", "2027-03-28T22:00")
        for jour, type_zone in (("2026-10-25", "repetition"), ("2027-03-28", "saut"), ("2027-10-31", "repetition")):
            with self.subTest(jour=jour):
                page = self.ouvrir(vue="mois", date=jour)
                donnees = next(j for j in page.context["mois_personnel"]["jours"] if j["date"].isoformat() == jour)
                mini = donnees["mini_frise"]
                self.assertEqual(mini["zone"]["type"], type_zone)
                self.assertAlmostEqual(float(mini["zone"]["largeur"].removesuffix("%")), 100 / 24)
                if type_zone == "repetition":
                    self.assertEqual([s["niveau"] for s in mini["segments"]], [1, 1, 2])
                    self.assertTrue(mini["segments"][1]["frontiere"])
                    self.assertContains(page, "mini-frise-frontiere")
                    self.assertContains(self.ouvrir(vue="jour", date=jour), "2ᵉ occurrence, UTC+01:00")
                else:
                    self.assertEqual(donnees["etat"], "Entièrement renseigné")
                    self.assertEqual(len(mini["segments"]), 2)
                    self.assertContains(page, "02:00–03:00 · Heure inexistante")

    def test_budget_de_lecture_mensuelle_a_15_et_100_agents(self):
        util = get_user_model()
        for total in (15, 100):
            with self.subTest(total=total):
                manque = total - ProfilAgent.objects.count()
                comptes = util.objects.bulk_create([util(username=f"fictif-{total}-{i}") for i in range(manque)])
                ProfilAgent.objects.bulk_create([ProfilAgent(utilisateur=u) for u in comptes])
                self.ouvrir(vue="mois", date="2026-08-31")
                with CaptureQueriesContext(connection) as requetes:
                    self.ouvrir(vue="mois", date="2026-08-31")
                sql = [q["sql"] for q in requetes.captured_queries if 'FROM "planning_disponibilite"' in q["sql"]]
                self.assertEqual(len(sql), 1)
                self.assertIn('"planning_disponibilite"."fin" >', sql[0])
                self.assertIn('"planning_disponibilite"."debut" <', sql[0])
                self.assertLessEqual(len(requetes), 10)

    def test_changements_heure_bornes_exactes_et_occurrences(self):
        donnees = self.donnees(vue="jour", date="2026-03-29")
        self.assertEqual(donnees["jours"][0]["duree_secondes"], 23 * 3600)
        printemps, = donnees["jours"][0]["transitions"]
        self.assertEqual(printemps["instant_utc"], "2026-03-29T01:00:00+00:00")
        self.assertEqual(printemps["apres"], "2026-03-29T03:00:00+02:00")
        self.assertEqual(printemps["saut_secondes"], 3600)
        self.creer("2026-10-25T00:15", "2026-10-25T01:45", statut=self.archive)
        donnees = self.donnees(vue="jour", date="2026-10-25")
        jour = donnees["jours"][0]
        self.assertEqual(jour["duree_secondes"], 25 * 3600)
        automne, = jour["transitions"]
        self.assertEqual(automne["apres"], "2026-10-25T02:00:00+01:00")
        self.assertEqual(automne["saut_secondes"], -3600)
        portion = jour["portions"][0]
        self.assertEqual((portion["debut"]["occurrence"], portion["fin"]["occurrence"]), (1, 2))
        self.assertEqual(portion["debut"]["utc"], "2026-10-25T00:15:00+00:00")
        self.assertTrue(portion["statut"]["archive"])

    def test_decoupage_multijour_et_contigus_conservent_identite(self):
        premier = self.creer("2027-01-03T21:00", "2027-01-05T07:00")
        second = self.creer("2027-01-05T07:00", "2027-01-05T08:00")
        jours = self.donnees(vue="semaine", date="2027-01-05")["jours"]
        self.assertEqual([p["creneau_id"] for p in jours[0]["portions"]], [premier.pk])
        self.assertEqual([p["creneau_id"] for p in jours[1]["portions"]], [premier.pk, second.pk])
        self.assertEqual(jours[0]["portions"][0]["debut"]["utc"], "2027-01-03T23:00:00+00:00")
        self.assertIsNone(jours[0]["portions"][0]["originale"])
        original = jours[1]["portions"][1]["originale"]
        self.assertEqual(original["debut"]["utc"], "2027-01-05T07:00:00+00:00")

    def test_droits_distincts_redaction_historique_et_desactivation(self):
        ancien = self.creer("2027-01-02T07:00", "2027-01-03T13:00", profil=self.autre)
        self.assertEqual(self.ouvrir(agent=self.autre.pk).status_code, 403)
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        donnees = self.donnees(agent=self.autre.pk, vue="jour", date="2027-01-03")
        portion = donnees["jours"][0]["portions"][0]
        self.assertEqual(portion["debut"]["utc"], "2027-01-02T23:00:00+00:00")
        self.assertIsNone(portion["originale"])
        self.assertTrue(portion["modifiable"])
        self.assertNotContains(self.ouvrir(agent=self.autre.pk, vue="jour", date="2027-01-03"),
                               ancien.debut.isoformat())
        self.assertEqual(donnees["bandeau"][5]["mini_frise"]["segments"], [])
        self.assertEqual(self.donnees(agent=self.autre.pk, vue="jour", date="2027-01-02")["jours"][0]["portions"], [])
        self.auteur.user_permissions.clear()
        self.autoriser(cat.HISTORIQUE_DISPONIBILITES)
        reponse = self.ouvrir(agent=self.autre.pk, vue="jour", date="2027-01-02")
        self.assertFalse(reponse.context["selecteur"])
        self.assertEqual(len(reponse.context["evenements"]), 1)
        self.assertIsNone(reponse.context["evenements"][0]["url"])
        self.autre.utilisateur.is_active = False
        self.autre.utilisateur.save(update_fields=["is_active"])
        portion = self.donnees(agent=self.autre.pk, vue="jour", date="2027-01-03")["jours"][0]["portions"][0]
        self.assertEqual(portion["fin"]["utc"], self.horloge.return_value.isoformat())
        self.assertFalse(portion["modifiable"])

    def test_contexte_url_et_nouvelle_entree(self):
        ordinateur = self.client.get(self.url, secure=True, HTTP_SEC_CH_UA_MOBILE="?0")
        self.assertEqual(ordinateur.context["calendrier"]["vue"], "semaine")
        mobile = self.client.get(self.url, secure=True, HTTP_USER_AGENT="Mozilla Mobile")
        self.assertEqual(mobile.context["calendrier"]["vue"], "jour")
        self.assertEqual(mobile.context["calendrier"]["ancre"], "2027-01-03")
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        reponse = self.ouvrir(agent=self.autre.pk, vue="mois", date="2027-04-29")
        self.assertEqual(reponse.context["calendrier"]["agent_id"], self.autre.pk)
        self.assertEqual(reponse.context["calendrier"]["ancre"], "2027-04-29")
        cible_jour = dict((vue, url) for vue, _, url in reponse.context["vues"])["jour"]
        bascule = self.client.get(cible_jour, secure=True)
        self.assertEqual(bascule.context["calendrier"]["ancre"], "2027-04-29")
        self.assertEqual(bascule.context["calendrier"]["agent_id"], self.autre.pk)
        recharge = self.client.get(cible_jour, secure=True)
        self.assertEqual(recharge.context["calendrier"], bascule.context["calendrier"])
        nouvelle = self.donnees()
        self.assertEqual(nouvelle["agent_id"], self.soi.pk)
        self.assertEqual(nouvelle["ancre"], "2027-04-29")

    def test_repli_du_jour_vers_la_semaine_revalide_cible_et_droits(self):
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        hors_historique = self.creer("2026-12-30T06:00", "2026-12-30T07:00", profil=self.autre)
        page = self.ouvrir(agent=self.autre.pk, vue="jour", date="2027-01-03")
        self.assertContains(page, 'class="calendrier-cadre calendrier-jour-mobile"')
        self.assertContains(page, "Afficher la semaine correspondante")
        url_semaine = page.context["url_semaine_depuis_jour"]
        self.assertEqual(parse_qs(urlsplit(url_semaine).query), {
            "agent": [str(self.autre.pk)], "date": ["2027-01-03"], "vue": ["semaine"],
        })
        semaine = self.client.get(url_semaine, secure=True)
        self.assertEqual(semaine.status_code, 200)
        self.assertFalse(semaine.context["url_semaine_depuis_jour"])
        self.assertEqual(semaine.context["calendrier"]["agent_id"], self.autre.pk)
        self.assertNotContains(semaine, hors_historique.debut.isoformat())
        self.auteur.user_permissions.clear()
        self.assertEqual(self.client.get(url_semaine, secure=True).status_code, 403)

    def test_mini_calendrier_transmet_ancre_semaine_et_secours_autorise(self):
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        page = self.ouvrir(agent=self.autre.pk, vue="semaine", date="2027-01-02")
        self.assertContains(page, 'data-ancre="2027-01-02"')
        self.assertContains(page, 'data-aujourd-hui="2027-01-03"')
        self.assertContains(page, 'data-semaine="2026-12-28"')
        self.assertContains(page, 'id="mini-calendrier-personnel-secours"')
        self.assertNotContains(page, 'id="mini-calendrier-personnel-panneau"')
        # G6 · la période affichée est l'accès à une date, avec ou sans JavaScript.
        self.assertContains(page, 'class="dispo-bouton calendrier-mini-bouton calendrier-periode-bouton" id="mini-calendrier-personnel-bouton"')
        self.assertContains(page, 'class="dispo-bouton calendrier-periode-bouton" title="Aller à une date"')
        self.assertContains(page, "<small>Semaine 53 · 2026</small>", count=2)
        self.assertContains(page, 'aria-controls="mini-calendrier-personnel-choix-mois"')
        self.assertContains(page, 'aria-controls="mini-calendrier-personnel-choix-annee"')
        self.assertContains(page, 'class="mini-calendrier-annees" role="group"')
        self.assertNotContains(page, 'name="annee"')
        self.assertContains(page, "frise-weekend frise-selectionnee", count=1)
        choix = self.ouvrir(agent=self.autre.pk, vue="mois", date="2028-02-29")
        self.assertContains(choix, 'data-ancre="2028-02-29"')
        self.assertContains(choix, 'data-semaine=""')
        self.assertEqual(choix.context["calendrier"]["agent_id"], self.autre.pk)
        self.auteur.user_permissions.clear()
        self.assertEqual(self.ouvrir(agent=self.autre.pk, vue="mois", date="2028-02-29").status_code, 403)

    def test_mobile_semaine_ouvre_jour_avec_ancre_et_cible(self):
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        reponse = self.ouvrir(agent=self.autre.pk, vue="semaine", date="2027-01-03")
        self.assertContains(reponse, 'data-calendrier-mobile')
        self.assertNotContains(reponse, 'vendor/fullcalendar')
        dimanche = reponse.context["frise_mobile"]["jours"][-1]
        self.assertEqual(parse_qs(urlsplit(dimanche["url_jour"]).query), {
            "agent": [str(self.autre.pk)], "date": ["2027-01-03"], "vue": ["jour"],
        })
        jour = self.client.get(dimanche["url_jour"], secure=True)
        self.assertContains(jour, 'data-densite="detaillee"')
        self.assertContains(jour, 'mini-frise-personnelle')
        self.assertNotContains(jour, 'vendor/fullcalendar')

    def test_selection_retrait_droit_et_compte_sans_profil(self):
        delegue = get_user_model().objects.create_user("delegue-c1")
        self.autoriser(cat.DISPONIBILITES_AUTRUI, utilisateur=delegue)
        self.client.force_login(delegue)
        self.assertIsNone(self.ouvrir().context["calendrier"])
        reponse = self.ouvrir()
        self.assertEqual(list(reponse.context["candidats"]), [self.soi, self.autre])
        self.assertContains(reponse, 'data-matricule="00042"')
        self.assertNotContains(reponse, "00043")
        self.assertEqual(self.ouvrir(agent=self.inactif.pk).status_code, 403)
        delegue.user_permissions.clear()
        self.assertEqual(self.ouvrir(agent=self.autre.pk).status_code, 403)

    def test_retour_formulaire_et_confirmation_conserve_agent_date_et_vue(self):
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        for vue in ("mois", "jour"):
            with self.subTest(vue=vue):
                page = self.ouvrir(agent=self.autre.pk, vue=vue, date="2027-02-11")
                url = page.context["url_ajouter"]
                donnees = {"debut_0": "2027-02-11", "debut_1": "08:00",
                           "fin_0": "2027-02-11", "fin_1": "09:00", "statut": self.statut.pk}
                formulaire = self.client.get(url, secure=True)
                self.assertContains(formulaire, "Agent concerné")
                url_retour = re.escape(formulaire.context["retour"].replace("&", "&amp;"))
                self.assertRegex(formulaire.content.decode(),
                                 rf'href="{url_retour}"\s+aria-label="Retour · Mes disponibilités"')
                apercu = self.client.post(url, donnees, secure=True)
                confirmation = self.client.post(apercu.context["url_confirmer"], {"preuve": apercu.context["preuve"]}, secure=True)
                self.assertEqual(confirmation.status_code, 302)
                self.assertEqual(parse_qs(urlsplit(confirmation["Location"]).query), {
                    "agent": [str(self.autre.pk)], "date": ["2027-02-11"], "vue": [vue],
                })
                retour = self.client.get(confirmation["Location"], secure=True)
                self.assertEqual(retour.context["calendrier"]["agent_id"], self.autre.pk)
                if vue == "jour":
                    self.assertEqual(parse_qs(urlsplit(retour.context["url_semaine_depuis_jour"]).query), {
                        "agent": [str(self.autre.pk)], "date": ["2027-02-11"], "vue": ["semaine"],
                    })

    def test_demandes_invalides_rejetees_sans_lecture_avant_la_periode(self):
        for params in ({"vue": "annee"}, {"date": "invalid"}, {"date": "9999-12-31"}, {"date": "0001-01-01"}):
            self.assertEqual(self.ouvrir(**params).status_code, 400)
