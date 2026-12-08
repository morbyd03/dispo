from pathlib import Path
from xml.etree import ElementTree

from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.test import SimpleTestCase
from django.urls import reverse

from planning.erreurs import afficher_erreur


class SocleGraphiqueTests(SimpleTestCase):
    def test_entree_commune_et_selecteur_de_theme_local(self):
        reponse = self.client.get(reverse("login"), secure=True)
        for ressource in ("js/theme.js", "css/theme.css", "vendor/lucide/lucide.svg"):
            self.assertContains(reponse, static(f"planning/{ressource}"))
        self.assertContains(reponse, 'href="' + static("planning/vendor/lucide/lucide.svg") + '#monitor"')
        self.assertContains(reponse, 'aria-hidden="true" focusable="false"')
        for mode in ("light", "dark", "system"):
            self.assertContains(reponse, f'value="{mode}"')
        self.assertContains(reponse, "<noscript>")

    def test_page_erreur_sans_contexte_de_requete(self):
        reponse = afficher_erreur(500, "Erreur de test", "Description fictive")
        self.assertContains(reponse, static("planning/css/theme.css"), status_code=500)
        self.assertContains(reponse, reverse("login"), status_code=500)

    def test_ressources_tierces_et_licences(self):
        for ressource in (
            "inter/Inter.ttf",
            "inter/Inter-OFL.txt",
            "lucide/lucide.svg",
            "lucide/Lucide-LICENSE.txt",
        ):
            fichier = finders.find(f"planning/vendor/{ressource}")
            self.assertIsNotNone(fichier)
            self.assertGreater(Path(fichier).stat().st_size, 0)
        sprite = ElementTree.parse(finders.find("planning/vendor/lucide/lucide.svg"))
        symboles = {symbole.get("id") for symbole in sprite.getroot()}
        self.assertTrue({"menu", "monitor", "x"}.issubset(symboles))
