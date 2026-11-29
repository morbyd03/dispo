import json

from django.test import SimpleTestCase, override_settings
from django.urls import reverse


class TestsPWA(SimpleTestCase):

    def test_manifest_public(self):
        reponse = self.client.get(reverse("pwa_manifest"), secure=True)

        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(
            reponse["Content-Type"],
            "application/manifest+json",
        )
        self.assertIn("no-store", reponse["Cache-Control"])

    def test_configuration_manifest(self):
        donnees = json.loads(self.client.get(reverse("pwa_manifest"), secure=True).content)

        self.assertEqual(donnees["id"], "/")
        self.assertEqual(donnees["start_url"], "/")
        self.assertEqual(donnees["scope"], "/")
        self.assertEqual(donnees["display"], "standalone")
        self.assertEqual(donnees["short_name"], "diSPo")

    @override_settings(DISPO_NAME="Centre de test")
    def test_personnalisation_nom(self):
        donnees = json.loads(self.client.get(reverse("pwa_manifest"), secure=True).content)

        self.assertEqual(donnees["name"], "Centre de test")

    def test_variantes_icones(self):
        for variante in ("or", "bleu-acier", "historique"):
            with self.subTest(variante=variante):
                with override_settings(
                    DISPO_LOGO_VARIANT=variante
                ):
                    donnees = json.loads(self.client.get(reverse("pwa_manifest"), secure=True).content)

                    icones = donnees["icons"]

                    self.assertEqual(len(icones), 3)

                    for icone in icones:
                        self.assertIn(
                            f"icon-{variante}-",
                            icone["src"],
                        )

                    self.assertEqual(
                        icones[-1]["purpose"], "maskable"
                    )
                    self.assertEqual(
                        icones[-1]["sizes"], "512x512"
                    )

    def test_service_worker_public(self):
        reponse = self.client.get(reverse("pwa_service_worker"), secure=True)

        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(
            reponse["Content-Type"],
            "application/javascript",
        )
        self.assertEqual(
            reponse["Service-Worker-Allowed"], "/"
        )
        self.assertIn("no-store", reponse["Cache-Control"])
        self.assertEqual(
            reponse["X-Content-Type-Options"], "nosniff"
        )

        contenu = b"".join(reponse.streaming_content)
        self.assertIn(b"addEventListener", contenu)

    def test_icone_apple(self):
        for variante in ("or", "bleu-acier", "historique"):
            with self.subTest(variante=variante):
                with override_settings(
                    DISPO_LOGO_VARIANT=variante
                ):
                    reponse = self.client.get(reverse("pwa_apple_icon"), secure=True)

                    self.assertEqual(reponse.status_code, 302)
                    self.assertIn(
                        f"icon-{variante}-180",
                        reponse["Location"],
                    )

    def test_refus_post(self):
        for nom in (
            "pwa_manifest",
            "pwa_service_worker",
            "pwa_apple_icon",
        ):
            with self.subTest(route=nom):
                reponse = self.client.post(reverse(nom), secure=True)
                self.assertEqual(reponse.status_code, 405)
