"""C6.5 · Identité visuelle (G13 b, G14 b, D1, D3)."""
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from config.identite import forme_logo, objet_courriel

from .activation_agents import envoyer_activation_agent, envoyer_reinitialisation_agent
from .erreurs import afficher_erreur
from .recuperation_compte import traiter_demandes_recuperation
from .test_services_droits import BaseHabilitations

# Stockage sans manifeste : le logo fictif n'est pas collecté dans les tests.
STATIQUES_SIMPLES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
EMBLEME = "planning/identite/embleme.svg"
MENTION = "planning/identite/embleme-16.svg"


def logo(forme):
    return override_settings(
        STORAGES=STATIQUES_SIMPLES, DISPO_LOGO_STATIC="branding/logo-fictif.png", DISPO_LOGO_FORME=forme)


class FormeLogoTests(TestCase):
    def test_forme_deduite_des_proportions(self):
        with TemporaryDirectory() as dossier:
            for dimensions, attendue in (((256, 256), "carre"), ((300, 256), "carre"), ((384, 256), "carre"),
                                         ((385, 256), "horizontal"), ((1024, 256), "horizontal"), ((200, 400), "carre")):
                with self.subTest(dimensions=dimensions):
                    chemin = Path(dossier) / "logo.png"
                    Image.new("RGBA", dimensions).save(chemin)
                    self.assertEqual(forme_logo(chemin), attendue)

    def test_objet_courriel_avec_ou_sans_centre(self):
        self.assertEqual(objet_courriel("diSPo", "Centre fictif"), "diSPo · Centre fictif")
        self.assertEqual(objet_courriel("diSPo", ""), "diSPo")

    def test_logo_de_centre_sans_fond_impose(self):
        # Arbitrage C6.7 : transparence d'origine respectée dans les deux thèmes.
        css = (Path(__file__).parent / "static/planning/css/theme.css").read_text()
        debut = css.index(".dispo-logo-centre, .dispo-marque-logo {")
        regle = css[debut:css.index("}", debut)]
        self.assertIn("background: none;", regle)
        self.assertNotIn("light-dark", regle)
        self.assertNotIn("#fff", regle)
        self.assertIn("padding: 3px;", regle)

    def test_image_illisible_sans_blocage(self):
        with TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "logo.png"
            chemin.write_bytes(b"pas une image")
            self.assertEqual(forme_logo(chemin), "carre")
            self.assertEqual(forme_logo(Path(dossier) / "absent.png"), "carre")


@override_settings(STORAGES=STATIQUES_SIMPLES, SECURE_SSL_REDIRECT=False, DISPO_NAME="Dispo CIS Démo",
                   DISPO_CENTRE="Centre fictif des Hautes-Combes", DISPO_LOGO_STATIC="", DISPO_LOGO_FORME="")
class IdentiteAfficheeTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()

    def page(self, route="mes_disponibilites"):
        self.client.force_login(self.cible.utilisateur)
        reponse = self.client.get(reverse(route))
        self.assertEqual(reponse.status_code, 200)
        return reponse

    def test_marque_sans_logo_emblème_diSPo_et_DISPO_NAME_sans_effet(self):
        page = self.page()
        self.assertContains(page, "<title>Mes disponibilités · diSPo</title>", html=False)
        self.assertNotContains(page, "Dispo CIS Démo")
        self.assertContains(page, 'data-forme="embleme"', count=2)  # Menu latéral et en-tête mobile.
        self.assertContains(page, EMBLEME)
        self.assertContains(page, "planning/identite/embleme-petit.svg")
        self.assertNotContains(page, MENTION + '" width="16"')
        self.assertContains(page, 'aria-label="diSPo · Centre fictif des Hautes-Combes · Mes disponibilités"')
        self.assertContains(page, 'title="Centre fictif des Hautes-Combes"')
        self.assertNotContains(page, "logo_dispo.svg")

    def test_logo_carre_remplace_l_emblème_avec_la_mention_diSPo(self):
        with logo("carre"):
            page = self.page()
        self.assertContains(page, 'data-forme="carre"', count=2)
        self.assertContains(page, 'class="dispo-marque-logo" src="/static/branding/logo-fictif.png" alt=""', count=2)
        self.assertContains(page, f'class="dispo-marque-mention" src="/static/{MENTION}" width="16" height="16" alt=""', count=2)
        self.assertNotContains(page, "dispo-marque-repli")

    def test_logo_horizontal_garde_l_emblème_pour_le_menu_reduit(self):
        with logo("horizontal"):
            page = self.page()
        self.assertContains(page, 'data-forme="horizontal"', count=2)
        self.assertContains(page, "dispo-marque-embleme dispo-marque-repli", count=2)

    def test_page_menu_nom_complet_et_logo_facultatif(self):
        page = self.page("menu_mobile")
        self.assertContains(page, '<p class="dispo-menu-centre">', html=False)
        self.assertContains(page, "<span>Centre fictif des Hautes-Combes</span>", html=True)
        self.assertNotContains(page, 'class="dispo-logo-centre"')
        with logo("horizontal"):
            page = self.page("menu_mobile")
        self.assertContains(page, 'class="dispo-logo-centre" data-forme="horizontal"')
        self.assertContains(page, 'alt="Logo · Centre fictif des Hautes-Combes"')

    def test_connexion_sans_et_avec_logo(self):
        page = self.client.get(reverse("login"))
        self.assertContains(page, "<title>Connexion — diSPo</title>", html=False)
        self.assertContains(page, '<h1 class="dispo-logotype">', html=False)
        self.assertContains(page, EMBLEME + '" width="56" height="56" alt=""')
        self.assertNotContains(page, "Dispo CIS Démo")
        self.assertNotContains(page, "class=\"dispo-logo-centre\"")
        with logo("carre"):
            page = self.client.get(reverse("login"))
        self.assertContains(page, 'class="dispo-logo-centre" data-forme="carre" src="/static/branding/logo-fictif.png"')
        self.assertContains(page, '<h1 class="dispo-logotype dispo-logotype-secondaire">', html=False)
        self.assertContains(page, 'embleme-petit.svg" width="28" height="28" alt=""')
        # Les autres pages de compte gardent leur propre titre.
        with logo("carre"):
            page = self.client.get(reverse("password_reset"))
        self.assertContains(page, '<p class="dispo-logotype dispo-logotype-secondaire">', html=False)
        self.assertContains(page, "<h1>Mot de passe oublié</h1>", html=False)

    def test_favicon_toujours_diSPo(self):
        with logo("carre"):
            page = self.client.get(reverse("login"))
        self.assertContains(page, 'rel="icon" href="/static/planning/identite/favicon.ico"')
        self.assertContains(page, 'rel="icon" href="/static/planning/identite/embleme-16.svg" type="image/svg+xml"')
        racine = self.client.get("/favicon.ico")
        self.assertEqual(racine.status_code, 302)
        self.assertEqual(racine["Location"], "/static/planning/identite/favicon.ico")

    def test_erreur_sans_contexte(self):
        reponse = afficher_erreur(404, "Page introuvable", "Description fictive.")
        self.assertContains(reponse, "diSPo · 404", status_code=404)
        self.assertContains(reponse, "favicon.ico", status_code=404)


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", ALLOWED_HOSTS=["testserver"],
                   SECURE_SSL_REDIRECT=False, DISPO_NAME="Dispo CIS Démo")
class CourrielsTests(TestCase):
    def setUp(self):
        self.agent = get_user_model().objects.create_user(
            username="agent_fictif", first_name="Léa", email="lea@example.com", password="Fictif-Test!4826")

    def objets(self):
        envoyer_activation_agent(self.agent)
        envoyer_reinitialisation_agent(self.agent)
        self.client.post(reverse("password_reset"), {"email": self.agent.email})
        traiter_demandes_recuperation()
        return [message.subject for message in mail.outbox], [message.body for message in mail.outbox]

    @override_settings(DISPO_OBJET_COURRIEL="diSPo · Centre d'Hautes-Combes & Val")
    def test_objet_avec_nom_du_centre_sans_echappement(self):
        objets, corps = self.objets()
        self.assertEqual(objets, [
            "diSPo · Centre d'Hautes-Combes & Val - Activation de votre compte",
            "diSPo · Centre d'Hautes-Combes & Val - Réinitialisation de votre mot de passe",
            "diSPo · Centre d'Hautes-Combes & Val - Réinitialisation de ton mot de passe",
        ])
        for texte in corps:
            self.assertIn("diSPo", texte)
            self.assertNotIn("Dispo CIS Démo", texte)

    @override_settings(DISPO_OBJET_COURRIEL="diSPo")
    def test_objet_sans_nom_du_centre(self):
        objets, _ = self.objets()
        self.assertTrue(all(objet.startswith("diSPo - ") for objet in objets), objets)
