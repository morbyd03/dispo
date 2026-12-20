"""C6-O03, C6-O04 et G7 : préférences et commandes du calendrier mobile (C6.4c)."""
import re
from datetime import date
from html import unescape
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from . import catalogue_habilitations as cat
from .models import PreferenceCalendrierMobile, ProfilAgent
from .preferences_calendrier import DEFAUTS, lire_preferences
from .test_calcul_disponibilites import utc


def parametres(url):
    return {cle: valeurs[0] for cle, valeurs in parse_qs(urlsplit(unescape(url)).query).items()}


class PreferencesCalendrierMobileTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.auteur = utilisateurs.create_user("001")
        cls.soi = ProfilAgent.objects.create(utilisateur=cls.auteur)
        cls.voisin = utilisateurs.create_user("002")
        ProfilAgent.objects.create(utilisateur=cls.voisin)
        cls.autre = ProfilAgent.objects.create(utilisateur=utilisateurs.create_user(
            "00042", first_name="Émile", last_name="Dûpré",
        ))

    def setUp(self):
        self.enterContext(patch("django.utils.timezone.now", return_value=utc("2026-12-16T09:00")))
        self.enterContext(timezone.override(ZoneInfo("Europe/Paris")))
        self.url = reverse("mes_disponibilites")
        self.url_preference = reverse("preference_calendrier_mobile")
        self.client.force_login(self.auteur)

    def ouvrir(self, **params):
        reponse = self.client.get(self.url, params, secure=True)
        self.assertEqual(reponse.status_code, 200)
        return reponse

    def regler(self, reglage, client=None, **retour):
        return (client or self.client).post(self.url_preference, {"reglage": reglage, **retour}, secure=True)

    def liens_journee(self, page, vue):
        """Destinations des journées touchables sur mobile, dans l'ordre du document."""
        html = page.content.decode()
        if vue == "mois":
            liens = re.findall(r'class="calendrier-mois-lien calendrier-mois-lien-mobile" href="([^"]+)"', html)
        else:
            bloc = re.search(r'<nav class="calendrier-bandeau[^>]*>(.*?)</nav>', html, re.S).group(1)
            liens = re.findall(r'<a href="([^"]+)"', bloc)
        return [parametres(lien) for lien in liens]

    def test_defauts_egaux_aux_comportements_anterieurs(self):
        self.assertEqual(lire_preferences(self.auteur), DEFAUTS)
        for vue, attendue in (("jour", "jour"), ("semaine", "jour"), ("mois", "jour")):
            with self.subTest(vue=vue):
                liens = self.liens_journee(self.ouvrir(vue=vue, date="2026-12-17"), vue)
                self.assertTrue(liens)
                self.assertEqual({lien["vue"] for lien in liens}, {attendue})
        page = self.ouvrir(vue="semaine", date="2026-12-17")
        self.assertContains(page, 'class="calendrier-vues-mobile"')
        self.assertRegex(page.content.decode(), r'value="destination_semaine:jour"\s+aria-pressed="true"')
        self.assertRegex(page.content.decode(), r'value="destination_semaine:actuelle"\s+aria-pressed="false"')

    def test_destination_par_vue_conserve_la_date_et_l_agent(self):
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        cas = (("semaine", "mois", "mois"), ("semaine", "actuelle", "semaine"), ("mois", "semaine", "semaine"),
               ("mois", "actuelle", "mois"), ("jour", "mois", "mois"), ("jour", "semaine", "semaine"))
        for vue, choix, attendue in cas:
            with self.subTest(vue=vue, choix=choix):
                reponse = self.regler(f"destination_{vue}:{choix}", date="2026-12-17", vue=vue, agent=str(self.autre.pk))
                self.assertEqual(reponse.status_code, 302)
                self.assertEqual(parametres(reponse["Location"]),
                                 {"date": "2026-12-17", "vue": vue, "agent": str(self.autre.pk)})
                page = self.ouvrir(vue=vue, date="2026-12-17", agent=self.autre.pk)
                liens = self.liens_journee(page, vue)
                self.assertEqual({lien["vue"] for lien in liens}, {attendue})
                self.assertEqual({lien["agent"] for lien in liens}, {str(self.autre.pk)})
                self.assertIn("2026-12-18", {lien["date"] for lien in liens})
        # Les préférences des autres vues ne sont pas touchées par un réglage.
        self.assertEqual(lire_preferences(self.auteur)["selecteur_vues"], "visible")

    def test_pc_pistes_et_creneaux_inchanges(self):
        self.regler("destination_mois:semaine")
        self.regler("destination_semaine:mois")
        mois = self.ouvrir(vue="mois", date="2026-12-17").content.decode()
        pc = re.findall(r'class="calendrier-mois-lien calendrier-mois-lien-pc" href="([^"]+)"', mois)
        self.assertEqual({parametres(lien)["vue"] for lien in pc}, {"semaine"})
        semaine = self.ouvrir(vue="semaine", date="2026-12-17")
        # Toucher un horaire libre ouvre toujours la déclaration préremplie (pistes inchangées).
        self.assertContains(semaine, 'data-date-frise="2026-12-17"')
        self.assertTrue(semaine.context["url_ajout_frise"])
        self.assertContains(semaine, 'data-url-ajout="')

    def test_masquage_du_selecteur_de_vues_et_acces_par_le_menu(self):
        page = self.ouvrir(vue="mois", date="2026-12-17")
        self.assertNotContains(page, 'id="calendrier-menu-vues"')
        self.assertContains(page, "Masquer le sélecteur de vues")
        self.regler("selecteur_vues:masque", vue="mois", date="2026-12-17")
        for vue in ("jour", "semaine", "mois"):
            with self.subTest(vue=vue):
                page = self.ouvrir(vue=vue, date="2026-12-17")
                self.assertNotContains(page, 'class="calendrier-vues-mobile"')
                self.assertContains(page, "Afficher le sélecteur de vues")
                html = page.content.decode()
                menu = re.search(r'id="calendrier-menu-vues">Vue</li>(.*?)</ul>', html, re.S).group(1)
                vues = [parametres(lien)["vue"] for lien in re.findall(r'href="([^"]+)" data-lien-vue', menu)]
                self.assertEqual(vues, ["jour", "semaine", "mois"])
                self.assertIn(f'data-lien-vue="{vue}" aria-describedby="calendrier-menu-vues" aria-current="page"', menu)
        self.regler("selecteur_vues:visible")
        self.assertContains(self.ouvrir(vue="jour"), 'class="calendrier-vues-mobile"')

    def test_enregistrement_groupe_depuis_le_profil(self):
        reponse = self.client.post(self.url_preference, {"retour": "profil", "reglage": [
            "destination_jour:semaine", "destination_semaine:actuelle", "destination_mois:jour", "selecteur_vues:masque",
        ]}, secure=True)
        self.assertEqual(reponse.status_code, 302)
        self.assertEqual(lire_preferences(self.auteur), {
            "destination_jour": "semaine", "destination_semaine": "actuelle",
            "destination_mois": "jour", "selecteur_vues": "masque",
        })
        # Tout ou rien : une clé répétée ou invalide fait refuser l'ensemble.
        for reglages in (["destination_jour:mois", "destination_jour:jour"], ["destination_jour:mois", "inconnue:x"],
                         ["selecteur_vues:visible"] * 5):
            with self.subTest(reglages=reglages):
                self.assertEqual(self.client.post(self.url_preference, {"reglage": reglages}, secure=True).status_code, 400)
        self.assertEqual(lire_preferences(self.auteur)["destination_jour"], "semaine")

    def test_validation_stricte_des_cles_et_valeurs(self):
        for reglage in ("", "destination_jour", "destination_jour:jour", "destination_mois:mois", "selecteur_vues:oui",
                        "densite:compacte", "destination_semaine:jour:x", "theme:sombre", "x" * 300):
            with self.subTest(reglage=reglage):
                self.assertEqual(self.regler(reglage).status_code, 400)
        self.assertFalse(PreferenceCalendrierMobile.objects.exists())
        # Des valeurs inconnues déjà en base sont ignorées et écartées à la prochaine écriture.
        PreferenceCalendrierMobile.objects.create(utilisateur=self.auteur, reglages={
            "destination_jour": "planning", "inconnue": 1, "destination_mois": "semaine",
        })
        self.assertEqual(lire_preferences(self.auteur), {**DEFAUTS, "destination_mois": "semaine"})
        self.regler("destination_jour:mois")
        self.assertEqual(PreferenceCalendrierMobile.objects.get(utilisateur=self.auteur).reglages,
                         {"destination_mois": "semaine", "destination_jour": "mois"})

    def test_ecriture_protegee_et_propre_au_compte(self):
        self.assertEqual(self.client.get(self.url_preference, secure=True).status_code, 405)
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.auteur)
        self.assertEqual(self.regler("destination_mois:semaine", client=csrf).status_code, 403)
        anonyme = Client()
        reponse = self.regler("destination_mois:semaine", client=anonyme)
        self.assertEqual(reponse.status_code, 302)
        self.assertIn(reverse("login"), reponse["Location"])
        self.assertFalse(PreferenceCalendrierMobile.objects.exists())
        self.regler("destination_mois:semaine")
        self.assertEqual(lire_preferences(self.voisin), DEFAUTS)
        voisin = Client()
        voisin.force_login(self.voisin)
        self.regler("selecteur_vues:masque", client=voisin)
        self.assertEqual(lire_preferences(self.auteur), {**DEFAUTS, "destination_mois": "semaine"})
        self.assertEqual(PreferenceCalendrierMobile.objects.count(), 2)

    def test_adresse_de_retour_reconstruite(self):
        cas = (
            ({"date": "2026-12-17", "vue": "semaine"}, {"date": "2026-12-17", "vue": "semaine"}),
            ({"date": "//exemple.invalid", "vue": "planning", "agent": "1 OR 1"}, {}),
            ({"date": "2026-02-30", "vue": "mois", "agent": "٣"}, {"vue": "mois"}),
            ({"retour": "profil"}, None),
        )
        for donnees, attendu in cas:
            with self.subTest(donnees=donnees):
                reponse = self.regler("destination_mois:jour", **donnees)
                self.assertEqual(reponse.status_code, 302)
                destination = urlsplit(reponse["Location"])
                self.assertFalse(destination.netloc)
                if attendu is None:
                    self.assertEqual(destination.path, reverse("mon_profil"))
                else:
                    self.assertEqual(destination.path, self.url)
                    self.assertEqual(parametres(reponse["Location"]), attendu)

    def test_menu_compact_sans_legende_ni_detail_general(self):
        page = self.ouvrir(vue="semaine", date="2026-12-17")
        for absent in ("Légende", "Détail des créneaux", "calendrier-details-mobile", "Copier une journée"):
            self.assertNotContains(page, absent)
        self.assertContains(page, "Copie dates")
        self.assertContains(page, "Toucher une journée ouvre")
        self.assertContains(page, 'class="calendrier-declaration-mobile"')
        self.assertContains(page, 'name="csrfmiddlewaretoken"')
        mois = self.ouvrir(vue="mois", date="2026-12-17")
        self.assertContains(mois, 'class="calendrier-declaration-mobile"')
        self.assertNotContains(mois, "data-basculer-densite")

    def test_consultation_d_autrui_sans_actions_d_ecriture(self):
        self.autoriser(cat.HISTORIQUE_DISPONIBILITES)
        page = self.ouvrir(vue="semaine", date="2026-12-17", agent=self.autre.pk)
        self.assertFalse(page.context["peut_modifier"])
        self.assertNotContains(page, "Copie dates")
        self.assertNotContains(page, 'class="calendrier-declaration-mobile"')
        # Le réglage de navigation reste personnel et disponible en consultation.
        self.assertContains(page, "Toucher une journée ouvre")
        self.assertContains(page, 'data-puce-agent')
        self.assertContains(page, "Consultation d’autrui · ")

    def test_puce_agent_absente_sans_selecteur_ni_autrui(self):
        page = self.ouvrir(vue="semaine", date="2026-12-17")
        self.assertNotContains(page, "data-puce-agent")
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        page = self.ouvrir(vue="semaine", date="2026-12-17")
        self.assertContains(page, "data-puce-agent")
        self.assertContains(page, 'aria-label="Mon calendrier · Changer d’agent"')

    def test_reglages_depuis_mon_profil(self):
        profil = self.client.get(reverse("mon_profil"), {"rubrique": "preferences"}, secure=True)
        self.assertEqual(profil.status_code, 200)
        self.assertContains(profil, "Calendrier sur smartphone")
        self.assertContains(profil, 'name="retour" value="profil"')
        reponse = self.regler("destination_semaine:mois", retour="profil")
        self.assertEqual(urlsplit(reponse["Location"]).path, reverse("mon_profil"))
        profil = self.client.get(reverse("mon_profil"), {"rubrique": "preferences"}, secure=True)
        self.assertEqual(profil.context["rubrique"], "preferences")
        self.assertContains(profil, '<option value="destination_semaine:mois" selected>')
        self.assertContains(profil, '<option value="destination_mois:jour" selected>')

    def test_persistance_lue_avec_le_profil_sans_requete_dediee(self):
        table = PreferenceCalendrierMobile._meta.db_table

        def lectures_dediees(route, **params):
            with CaptureQueriesContext(connection) as capture:
                reponse = self.client.get(reverse(route), params, secure=True)
            self.assertEqual(reponse.status_code, 200)
            dediees = [q["sql"] for q in capture.captured_queries
                       if re.search(rf'FROM "{table}"', q["sql"])]
            return reponse, dediees

        # Sans réglage enregistré : défauts, aucune requête propre aux préférences.
        page, dediees = lectures_dediees("mes_disponibilites", vue="semaine", date="2026-12-16")
        self.assertEqual(dediees, [])
        self.assertContains(page, "calendrier-vues-mobile")
        self.assertEqual(self.regler("selecteur_vues:masque").status_code, 302)
        self.assertEqual(self.regler("destination_mois:semaine").status_code, 302)
        PreferenceCalendrierMobile.objects.get(utilisateur=self.auteur)
        # Réglages persistés, relus par la jointure du profil sur les deux pages.
        page, dediees = lectures_dediees("mes_disponibilites", vue="mois", date="2026-12-16")
        self.assertEqual(dediees, [])
        self.assertNotContains(page, "calendrier-vues-mobile")
        self.assertEqual({lien["vue"] for lien in self.liens_journee(page, "mois")}, {"semaine"})
        profil, dediees = lectures_dediees("mon_profil", rubrique="preferences")
        self.assertEqual(dediees, [])
        self.assertContains(profil, '<option value="selecteur_vues:masque" selected>')
        self.assertContains(profil, '<option value="destination_mois:semaine" selected>')
        # Calendrier d'autrui : les préférences restent celles du compte connecté.
        self.autoriser(cat.DISPONIBILITES_AUTRUI)
        page = self.ouvrir(vue="mois", date="2026-12-16", agent=self.autre.pk)
        self.assertNotContains(page, "calendrier-vues-mobile")
        self.assertEqual({lien["vue"] for lien in self.liens_journee(page, "mois")}, {"semaine"})

    def autoriser(self, *droits):
        self.auteur.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning", codename__in=[d.split(".")[1] for d in droits],
        ))
