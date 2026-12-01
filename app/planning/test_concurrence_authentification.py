from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event
from unittest import skipUnless

from django.contrib.auth import SESSION_KEY, get_user_model
from django.db import connection, connections, transaction
from django.test import Client, TransactionTestCase, override_settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from .models import CompteurSecurite, DemandeRecuperation, ProfilAgent, SecuriteCompte
from .securite_jetons import generateur_jetons_compte
from .test_authentification import MOT_DE_PASSE, NOUVEAU, TEMPORAIRE, connexion


@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3",
            "Nécessite SQLite sur disque et config.settings_concurrence.")
class ConcurrenceAuthentificationTests(TransactionTestCase):
    def setUp(self):
        self.agent = get_user_model().objects.create_user(
            username="00045", email="concurrence@example.test", password=MOT_DE_PASSE,
        )

    def realiser_concurremment(self, premier, second):
        barriere = Barrier(2)

        def operation(action):
            try:
                barriere.wait(timeout=10)
                return action()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executant:
            actions = [executant.submit(operation, action) for action in (premier, second)]
            return [action.result(timeout=30) for action in actions]

    @override_settings(DISPO_CONNEXION_SEUIL_COMPTE=2)
    def test_echecs_concurrents_par_matricule_et_email(self):
        reponses = self.realiser_concurremment(
            lambda: connexion(Client(), "45", "errone"),
            lambda: connexion(Client(), self.agent.email, "errone"),
        )
        self.assertEqual([reponse.status_code for reponse in reponses], [200, 200])
        self.assertEqual(CompteurSecurite.objects.get(pk=f"connexion:compte:{self.agent.pk}").nombre, 2)
        client = Client()
        self.assertEqual(connexion(client, self.agent.username).status_code, 200)
        self.assertNotIn(SESSION_KEY, client.session)

    @override_settings(DISPO_COURRIEL_SEUIL_DESTINATAIRE=1)
    def test_quota_courriels_concurrents(self):
        def poster(email):
            return Client().post(reverse("password_reset"), {"email": email}, secure=True)

        reponses = self.realiser_concurremment(
            lambda: poster(self.agent.email), lambda: poster(self.agent.email.upper()),
        )
        self.assertEqual([reponse.status_code for reponse in reponses], [302, 302])
        self.assertEqual(DemandeRecuperation.objects.filter(utilisateur=self.agent).count(), 1)

    def test_definition_administrative_rend_le_formulaire_personnel_concurrent_obsolete(self):
        admin = get_user_model().objects.create_superuser(username="admin-test", email="admin@example.test")
        profil = ProfilAgent.objects.create(utilisateur=self.agent)
        client_admin = Client()
        client_admin.force_login(admin)
        route = reverse("definir_mot_de_passe", args=[profil.pk])
        confirmation = client_admin.get(route, secure=True).context["form"]["confirmation"].value()
        client_agent = Client()
        lien = reverse("password_reset_confirm", kwargs={
            "uidb64": urlsafe_base64_encode(force_bytes(self.agent.pk)),
            "token": generateur_jetons_compte.make_token(self.agent),
        })
        destination = client_agent.get(lien, secure=True)["Location"]

        apercu = client_admin.post(route, {
            "confirmation": confirmation, "new_password1": TEMPORAIRE,
            "new_password2": TEMPORAIRE, "exiger_changement": "on",
        }, secure=True)
        url_confirmation = reverse("confirmer_habilitations", args=[apercu.context["identifiant"]])

        verrou = Event()
        en_attente = Event()

        def definir():
            with transaction.atomic():
                verrou.set()
                self.assertTrue(en_attente.wait(10))
                return client_admin.post(url_confirmation, secure=True)

        def observer_debut(execute, sql, params, many, context):
            if sql.startswith("BEGIN"):
                en_attente.set()
            return execute(sql, params, many, context)

        def reinitialiser():
            self.assertTrue(verrou.wait(10))
            with connection.execute_wrapper(observer_debut):
                return client_agent.post(destination, {
                    "new_password1": NOUVEAU, "new_password2": NOUVEAU,
                }, secure=True)

        admin_reponse, agent_reponse = self.realiser_concurremment(definir, reinitialiser)
        self.assertEqual(admin_reponse.status_code, 302)
        self.assertEqual(agent_reponse.status_code, 200)
        self.assertFalse(agent_reponse.context["validlink"])
        self.agent.refresh_from_db()
        self.assertTrue(self.agent.check_password(TEMPORAIRE))
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=self.agent).changement_mot_de_passe_requis)
