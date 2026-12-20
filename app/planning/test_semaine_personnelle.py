from datetime import date, datetime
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
from .calendrier_personnel import decrire_borne, transitions_du_jour
from .frise_civile import projeter_frise
from .models import Disponibilite, ProfilAgent, StatutDisponibilite
from .services.temps_disponibilites import intervalle_jour


PARIS = ZoneInfo("Europe/Paris")


def utc(iso):
    return datetime.fromisoformat(iso + "+00:00")


def jour_civil(iso, *intervalles, fuseau=PARIS):
    fenetre = intervalle_jour(date.fromisoformat(iso), fuseau)
    return {
        "date": iso, "lecture_autorisee": True, "debut_utc": fenetre.debut.isoformat(),
        "fin_utc": fenetre.fin.isoformat(), "transitions": transitions_du_jour(fenetre, fuseau),
        "portions": [
            {"creneau_id": pk, "debut": decrire_borne(debut, fuseau), "fin": decrire_borne(fin, fuseau)}
            for pk, (debut, fin) in enumerate(intervalles, start=1)
        ],
    }


def pourcentage(chaine):
    return float(chaine.removesuffix("%"))


class FriseCivileTests(SimpleTestCase):
    def test_journee_entiere_et_frontiere_exacte_des_creneaux_une_et_cinq_minutes(self):
        debut, fin = utc("2026-03-26T23:00"), utc("2026-03-27T23:00")
        frise = projeter_frise(jour_civil("2026-03-27", (debut, fin)), PARIS)
        entier, = frise["segments"]
        self.assertEqual(pourcentage(entier["largeur"]), 100)
        self.assertEqual(entier["horaire"], "00:00–24:00")
        frise = projeter_frise(jour_civil("2026-03-27",
            (utc("2026-03-27T07:00"), utc("2026-03-27T08:00")),
            (utc("2026-03-27T08:00"), utc("2026-03-27T08:01")),
            (utc("2026-03-27T08:01"), utc("2026-03-27T08:06")),
        ), PARIS)
        premier, minute, cinq = frise["segments"]
        self.assertAlmostEqual(pourcentage(minute["largeur"]), 100 / 1440)
        self.assertAlmostEqual(pourcentage(cinq["largeur"]), 500 / 1440)
        self.assertEqual([s["portion"]["creneau_id"] for s in frise["segments"]], [1, 2, 3])
        self.assertTrue(minute["frontiere"])
        self.assertTrue(cinq["frontiere"])
        self.assertEqual(premier["fin_utc"], minute["debut_utc"])
        self.assertEqual(minute["fin_utc"], cinq["debut_utc"])

    def test_printemps_ne_peint_pas_heure_inexistante(self):
        frise = projeter_frise(jour_civil("2026-03-29",
            (utc("2026-03-29T00:55"), utc("2026-03-29T01:05")),
        ), PARIS)
        avant, apres = frise["segments"]
        self.assertEqual((avant["horaire"], apres["horaire"]), ("01:55–02:00", "03:00–03:05"))
        self.assertEqual(frise["zone"]["type"], "saut")
        self.assertAlmostEqual(pourcentage(frise["zone"]["gauche"]), 100 * 2 / 24)
        self.assertAlmostEqual(pourcentage(frise["zone"]["largeur"]), 100 / 24)
        self.assertEqual(avant["fin_utc"], apres["debut_utc"])
        self.assertEqual(avant["largeur"], apres["largeur"])

    def test_automne_separe_occurrences_et_affiche_fin_civile_anterieure(self):
        frise = projeter_frise(jour_civil("2026-10-25",
            (utc("2026-10-25T00:45"), utc("2026-10-25T01:15")),
        ), PARIS)
        premier, second = frise["segments"]
        self.assertEqual(frise["zone"]["type"], "repetition")
        self.assertEqual((premier["niveau"], second["niveau"]), (1, 2))
        self.assertIn("02:45 (1ᵉ occurrence, UTC+02:00) → 02:15 (2ᵉ occurrence, UTC+01:00)", premier["detail"])
        self.assertIn("1ᵉ occurrence, UTC+02:00", premier["precision"])
        self.assertIn("2ᵉ occurrence, UTC+01:00", second["precision"])
        self.assertEqual(premier["horaire"], "02:45–03:00")
        self.assertEqual(second["horaire"], "02:00–02:15")

    def test_occurrences_independantes_sur_alignement_identique(self):
        frise = projeter_frise(jour_civil("2026-10-25",
            (utc("2026-10-25T00:20"), utc("2026-10-25T00:25")),
            (utc("2026-10-25T01:20"), utc("2026-10-25T01:25")),
        ), PARIS)
        premier, second = frise["segments"]
        self.assertEqual(premier["gauche"], second["gauche"])
        self.assertEqual(premier["largeur"], second["largeur"])
        self.assertEqual((premier["niveau"], second["niveau"]), (1, 2))

    def test_repere_actuel_partage_la_position_civile_des_deux_occurrences(self):
        jour = jour_civil("2026-10-25")
        for heure_utc, occurrence in (("00:17", 1), ("01:17", 2)):
            with self.subTest(occurrence=occurrence):
                repere = projeter_frise(jour, PARIS, reference=utc(f"2026-10-25T{heure_utc}"))["maintenant"]
                self.assertAlmostEqual(pourcentage(repere["position"]), 137 / 14.4)
                self.assertEqual(repere["occurrence"], occurrence)
        hors_jour = projeter_frise(jour, PARIS, reference=utc("2026-10-26T00:00"))
        self.assertIsNone(hors_jour["maintenant"])
        restreint = projeter_frise({**jour, "lecture_autorisee": False}, PARIS, reference=utc("2026-10-25T01:17"))
        self.assertIsNone(restreint.get("maintenant"))

    def test_multijour_printemps_et_automne_conservent_durees_reelles(self):
        for iso, total, compte in (("2026-03-29", 23, 2), ("2026-10-25", 25, 4)):
            with self.subTest(iso=iso):
                fenetre = intervalle_jour(date.fromisoformat(iso), PARIS)
                frise = projeter_frise(jour_civil(iso, (fenetre.debut, fenetre.fin)), PARIS)
                self.assertEqual(len(frise["segments"]), compte)
                self.assertAlmostEqual(sum(pourcentage(s["largeur"]) for s in frise["segments"]), total / 24 * 100)
                self.assertEqual(frise["segments"][-1]["horaire"][-5:], "24:00")

    def test_sauts_de_trente_minutes_et_saut_ouverture(self):
        lord_howe = ZoneInfo("Australia/Lord_Howe")
        printemps = projeter_frise(jour_civil("2026-10-04", fuseau=lord_howe), lord_howe)
        automne = projeter_frise(jour_civil("2026-04-05", fuseau=lord_howe), lord_howe)
        self.assertEqual(printemps["zone"]["libelle"], "02:00–02:30 · Heure inexistante")
        self.assertEqual(automne["zone"]["libelle"], "01:30–02:00 · Heure répétée")
        sao_paulo = ZoneInfo("America/Sao_Paulo")
        minuit = projeter_frise(jour_civil("2018-11-04", fuseau=sao_paulo), sao_paulo)
        self.assertEqual(minuit["zone"]["libelle"], "00:00–01:00 · Heure inexistante")

    def test_pas_de_position_inventee_si_repetition_ne_tient_pas_dans_la_date(self):
        havane = ZoneInfo("America/Havana")
        veille = projeter_frise(jour_civil("2025-11-01", fuseau=havane), havane)
        self.assertFalse(veille["axe_indisponible"])
        limites = intervalle_jour(date(2025, 11, 2), havane)
        jour = jour_civil("2025-11-02", (limites.debut, limites.fin), fuseau=havane)
        # Contrat C1 ne garantissant pas plusieurs transitions intrajournalières.
        jour["transitions"] *= 2
        frise = projeter_frise(jour, havane)
        self.assertTrue(frise["axe_indisponible"])
        self.assertEqual(len(frise["details"]), 1)
        self.assertEqual(frise["segments"], [])


class SemainePersonnelleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.auteur = utilisateurs.create_user("C2-recette")
        cls.soi = ProfilAgent.objects.create(utilisateur=cls.auteur)
        cls.autre = ProfilAgent.objects.create(utilisateur=utilisateurs.create_user(
            "00017", first_name="Émilie", last_name="Dûpré",
        ))
        ProfilAgent.objects.create(utilisateur=utilisateurs.create_user("00018", is_active=False))
        cls.statut = StatutDisponibilite.objects.create(
            code="C2TEST", libelle="Exemple de statut archivé", couleur="#ffeeab", actif=False,
        )

    def setUp(self):
        self.enterContext(timezone.override(PARIS))
        self.enterContext(patch("django.utils.timezone.now", return_value=utc("2026-10-22T09:34")))
        self.client.force_login(self.auteur)

    def autoriser(self, droit):
        self.auteur.user_permissions.add(Permission.objects.get(codename=droit.split(".")[1]))

    def ouvrir(self, **params):
        return self.client.get(reverse("mes_disponibilites"), {"vue": "semaine", **params}, secure=True)

    def creer(self, profil, debut, fin):
        return Disponibilite.objects.create(profil=profil, statut=self.statut, debut=utc(debut), fin=utc(fin))

    def test_semaine_reutilise_une_lecture_c1_et_les_liens_existants(self):
        visible = self.creer(self.soi, "2026-10-25T00:45", "2026-10-25T01:15")
        self.creer(self.soi, "2026-10-15T00:45", "2026-10-15T01:15")
        with CaptureQueriesContext(connection) as requetes:
            page = self.ouvrir(date="2026-10-25")
        self.assertEqual(sum('FROM "planning_disponibilite"' in q["sql"] for q in requetes), 1)
        self.assertEqual(len(page.context["semaine_horizontale"]["jours"]), 7)
        # La même transition est rendue avec deux occurrences dans chaque orientation.
        self.assertContains(page, 'class="frise-segment', count=4)
        self.assertContains(page, "C2TEST")
        self.assertContains(page, "#000000")
        lien = page.context["semaine_horizontale"]["jours"][6]["segments"][1]["url"]
        self.assertEqual(urlsplit(lien).path, reverse("modifier_disponibilite", args=[visible.pk]))
        self.assertEqual(parse_qs(urlsplit(lien).query)["jour"], ["2026-10-25"])
        self.assertEqual(self.client.get(lien, secure=True).status_code, 200)

    def test_autrui_lecture_interdite_distincte_puis_historique_seul(self):
        ancienne = self.creer(self.autre, "2026-10-19T13:48", "2026-10-19T14:12")
        self.assertEqual(self.ouvrir(agent=self.autre.pk).status_code, 403)
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        page = self.ouvrir(agent=self.autre.pk)
        self.assertContains(page, "Consultation non autorisée")
        self.assertNotContains(page, ancienne.debut.isoformat())
        self.assertContains(page, "Gestion d’autrui")
        self.assertContains(page, 'data-matricule="00017"')
        self.assertNotContains(page, "00018")
        self.auteur.user_permissions.clear()
        self.autoriser(cat.HISTORIQUE_DISPONIBILITES)
        page = self.ouvrir(agent=self.autre.pk)
        self.assertContains(page, "Consultation d’autrui")
        self.assertNotContains(page, 'role="combobox"')
        self.assertNotContains(page, 'class="dispo-bouton dispo-bouton-principal calendrier-plus"')
        self.assertNotContains(page, "calendrier-declarer")
        self.assertNotContains(page, "Copie dates")
        self.assertContains(page, 'class="frise-heure-actuelle"', count=1)
        self.assertNotContains(page, "data-editeur-maintenant")
        self.assertIsNone(page.context["semaine_horizontale"]["jours"][0]["segments"][0]["url"])

    def test_ancre_du_plus_et_retour_conservent_la_cible(self):
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        for ancre, jour, heure in (("2026-10-21", 22, "11:34"), ("2026-10-22", 22, ""),
                                   ("2026-10-23", 23, "")):
            with self.subTest(ancre=ancre):
                calendrier = self.ouvrir(agent=self.autre.pk, date=ancre)
                page = self.client.get(calendrier.context["url_declarer"], secure=True)
                initial = page.context["formulaire"].initial
                self.assertEqual(initial["debut"], [date(2026, 10, jour), heure])
                self.assertEqual(initial["fin"], [date(2026, 10, jour), ""])
                self.assertEqual(StatutDisponibilite.objects.get(pk=initial["statut"]).code, "IND")
                self.assertEqual(page.context["ancre_passee"], ancre == "2026-10-21")
                self.assertEqual(parse_qs(urlsplit(page.context["retour"]).query), {
                    "agent": [str(self.autre.pk)], "date": [ancre], "vue": ["semaine"],
                })

    def test_actions_directes_mobiles_conservent_la_semaine_et_respectent_les_droits(self):
        passe = self.creer(self.autre, "2026-10-19T13:48", "2026-10-19T14:12")
        futur = self.creer(self.autre, "2026-10-23T06:00", "2026-10-23T07:00")
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        page = self.ouvrir(date="2026-10-21", agent=self.autre.pk)
        self.assertNotContains(page, f'data-creneau="{passe.pk}"')
        self.assertNotContains(page, 'data-date-frise="2026-10-21"')
        self.assertContains(page, 'data-date-frise="2026-10-23"')
        ajout = self.client.get(page.context["url_ajout_frise"] + "&date=2026-10-24&heure=08:17", secure=True)
        self.assertEqual(ajout.context["formulaire"].initial["debut"], [date(2026, 10, 24), "08:17"])
        self.assertEqual(parse_qs(urlsplit(ajout.context["retour"]).query), {
            "agent": [str(self.autre.pk)], "date": ["2026-10-21"], "vue": ["semaine"],
        })
        edition = page.context["frise_mobile"]["jours"][4]["segments"][0]["url"]
        self.assertEqual(urlsplit(edition).path, reverse("modifier_disponibilite", args=[futur.pk]))
        # Frise PC et frise mobile ; le détail général du menu « … » est retiré (G8, C6-O04).
        self.assertContains(page, f'href="{edition.replace("&", "&amp;")}"', count=2)
        self.assertTrue(self.client.get(edition, secure=True).context["modification"])

        self.auteur.user_permissions.clear()
        self.autoriser(cat.HISTORIQUE_DISPONIBILITES)
        lecture = self.ouvrir(date="2026-10-21", agent=self.autre.pk)
        self.assertContains(lecture, '<button type="button" data-detail-frise', count=2)
        self.assertNotContains(lecture, 'data-date-frise=')
        self.assertEqual(self.client.get(edition, secure=True).status_code, 403)

    def test_selecteur_repli_sans_javascript_et_vue_mensuelle(self):
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        page = self.ouvrir(agent="", vue="jour", date="2026-10-22")
        self.assertEqual(page.status_code, 200)
        self.assertEqual(page.context["profil"], self.soi)
        self.assertContains(page, 'class="calendrier-selecteur-secours"')
        self.assertContains(page, 'data-calendrier-mobile')
        self.assertNotContains(page, 'vendor/fullcalendar')
        self.assertIsNone(page.context["semaine_horizontale"])
        suivante = self.ouvrir(agent=self.autre.pk, vue="mois", date="2026-10-22")
        self.assertEqual(suivante.context["calendrier"]["agent_id"], self.autre.pk)
        self.assertIsNone(suivante.context["semaine_horizontale"])
        self.assertContains(suivante, 'class="calendrier-mois-grille"')
