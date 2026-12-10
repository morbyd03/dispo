import fcntl
from datetime import timedelta
from io import StringIO
from ipaddress import ip_network
from logging import LogRecord
from pathlib import Path
from smtplib import SMTPServerDisconnected
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import SESSION_KEY, get_user_model
from django.contrib.auth.models import Group, Permission
from django.core import mail
from django.core.management import call_command
from django.db import connection
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from .autorisations import GROUPE_ADMINISTRATEURS
from .migrations import _declencheurs_matricules_0023 as protection_matricules
from .journalisation_securite import MasquerLiensRecuperation
from .limitations_securite import adresse_client
from .models import (
    CompteurSecurite, Competence, CompetenceAgent, DemandeRecuperation, Disponibilite,
    JournalAction, ProfilAgent, SecuriteCompte, StatutDisponibilite,
)
from .recuperation_compte import traiter_demandes_recuperation
from .securite_jetons import generateur_jetons_compte
from .securite_sessions import CLE_EXPIRATION_SESSION
from .services.securite import revoquer_acces_compte


MOT_DE_PASSE = "Exemple-Agent!8542"
TEMPORAIRE = "Exemple-Provisoire!9863"
NOUVEAU = "Exemple-Personnel!3691"


def connexion(client, identifiant, mot_de_passe=MOT_DE_PASSE, technique=False, **extra):
    donnees = {"username": identifiant, "password": mot_de_passe}
    if extra.pop("persistante", False):
        donnees["rester_connecte"] = "on"
    return client.post(reverse("admin:login" if technique else "login"), donnees, secure=True, **extra)


class ConnexionDispoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.agent = get_user_model().objects.create_user(
            username="00073", email="Exemple.Agent@example.test", password=MOT_DE_PASSE,
        )

    def test_matricule_et_email_insensible_a_la_casse(self):
        for identifiant in ("00073", "073", "73", "0000073", "EXEMPLE.agent@EXAMPLE.TEST"):
            with self.subTest(identifiant=identifiant):
                client = Client()
                self.assertEqual(connexion(client, identifiant).status_code, 302)
                self.assertEqual(client.session[SESSION_KEY], str(self.agent.pk))
        self.agent.refresh_from_db()
        self.assertEqual(self.agent.username, "00073")

    def test_matricules_longs_et_uniquement_composes_de_zeros(self):
        for variantes in (("0" * 60 + "9" * 90, "9" * 90), ("0" * 150, "000", "0")):
            compte = get_user_model().objects.create_user(
                username=variantes[0], password=MOT_DE_PASSE,
            )
            for identifiant in variantes:
                with self.subTest(identifiant=identifiant):
                    client = Client()
                    self.assertEqual(connexion(client, identifiant).status_code, 302)
                    self.assertEqual(client.session[SESSION_KEY], str(compte.pk))

    @override_settings(DISPO_CONNEXION_SEUIL_IP=10)
    def test_collision_historique_refusee_meme_sur_saisie_exacte(self):
        # Simule des comptes présents avant la migration 0023.
        with connection.cursor() as curseur:
            protection_matricules.retirer(curseur.execute)
            technique = get_user_model().objects.create_superuser(
                username="73", email="numerique@example.test", password=MOT_DE_PASSE,
            )
            protection_matricules.creer(curseur.execute)

        for actif in (True, False):
            technique.is_active = actif
            technique.save()
            for identifiant in ("00073", "73", "073"):
                with self.subTest(actif=actif, identifiant=identifiant):
                    client = Client()
                    self.assertContains(connexion(client, identifiant), "Identifiant ou mot de passe incorrect.")
                    self.assertNotIn(SESSION_KEY, client.session)

        self.assertEqual(CompteurSecurite.objects.count(), 1)
        self.assertEqual(connexion(Client(), self.agent.email).status_code, 302)

    def test_connexion_technique_numerique_exacte(self):
        compte = get_user_model().objects.create_superuser(
            username="00074", email="numerique@example.test", password=MOT_DE_PASSE,
        )
        self.assertEqual(connexion(Client(), "74").status_code, 302)
        self.assertEqual(connexion(Client(), "74", technique=True).status_code, 200)
        self.assertEqual(connexion(Client(), compte.username, technique=True).status_code, 302)

    def test_identifiants_historiques_et_admin_technique(self):
        admin = get_user_model().objects.create_superuser(
            username="Admin.Historique", email="tech@example.test", password=MOT_DE_PASSE,
        )
        self.assertEqual(connexion(Client(), admin.username).status_code, 302)
        self.assertEqual(connexion(Client(), admin.email).status_code, 302)
        self.assertEqual(connexion(Client(), admin.email, technique=True).status_code, 200)
        self.assertEqual(connexion(Client(), admin.username, technique=True).status_code, 302)
        get_user_model().objects.create_user(username="Rustique-A", password=MOT_DE_PASSE)
        self.assertEqual(connexion(Client(), "Rustique-A").status_code, 302)
        get_user_model().objects.create_user(username="00073-A", password=MOT_DE_PASSE)
        self.assertEqual(connexion(Client(), "00073-A").status_code, 302)
        self.assertEqual(connexion(Client(), "73-A").status_code, 200)

    def test_collision_inter_comptes_mais_pas_sur_le_meme_compte(self):
        get_user_model().objects.create_user(username=self.agent.email, password=MOT_DE_PASSE)
        self.assertEqual(connexion(self.client, self.agent.email).status_code, 200)
        self.assertNotIn(SESSION_KEY, self.client.session)
        compte = get_user_model().objects.create_user(
            username="meme@example.test", email="meme@example.test", password=MOT_DE_PASSE,
        )
        self.assertEqual(connexion(self.client, compte.email).status_code, 302)

    def test_doublons_historiques_unicode(self):
        for identifiant, email in (("chene1", "CHÊNE@example.test"), ("chene2", "chêne@example.test")):
            get_user_model().objects.create_user(username=identifiant, email=email, password=MOT_DE_PASSE)
        self.assertEqual(connexion(self.client, "chêne@example.test").status_code, 200)
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_messages_generiques_pour_refus(self):
        self.agent.is_active = False
        self.agent.save(update_fields=["is_active"])
        for identifiant, mot_de_passe in ((self.agent.email, MOT_DE_PASSE), ("absent", "errone")):
            reponse = connexion(self.client, identifiant, mot_de_passe)
            self.assertContains(reponse, "Identifiant ou mot de passe incorrect.")
            self.assertNotIn(SESSION_KEY, self.client.session)

    @override_settings(DISPO_CONNEXION_SEUIL_COMPTE=3, DISPO_CONNEXION_BLOCAGE=30)
    def test_blocage_partage_et_expiration_fixe(self):
        for identifiant in (self.agent.username, "73", self.agent.email):
            self.assertEqual(connexion(Client(), identifiant, "errone").status_code, 200)
        cle = f"connexion:compte:{self.agent.pk}"
        compteur = CompteurSecurite.objects.get(pk=cle)
        self.assertEqual(compteur.nombre, 3)
        expiration = compteur.expire_le

        self.assertEqual(connexion(Client(), "073").status_code, 200)
        self.assertEqual(CompteurSecurite.objects.get(pk=cle).expire_le, expiration)
        with patch("django.utils.timezone.now", return_value=expiration + timedelta(seconds=1)):
            self.assertEqual(connexion(Client(), self.agent.username).status_code, 302)
            self.assertEqual(CompteurSecurite.objects.get(pk=cle).expire_le, expiration)

    def test_seuil_par_defaut_et_nouvelle_fenetre_sans_purge(self):
        debut = timezone.now()
        cle = f"connexion:compte:{self.agent.pk}"
        with patch("django.utils.timezone.now", return_value=debut):
            for i in range(10):
                identifiant = ("73", self.agent.email)[i % 2]
                self.assertEqual(connexion(Client(), identifiant, "errone").status_code, 200)
        expiration = debut + timedelta(minutes=5)
        self.assertEqual(CompteurSecurite.objects.get(pk=cle).expire_le, expiration)
        with patch("django.utils.timezone.now", return_value=expiration - timedelta(seconds=1)):
            self.assertEqual(connexion(Client(), self.agent.email).status_code, 200)
        with patch("django.utils.timezone.now", return_value=expiration):
            self.assertEqual(connexion(Client(), "73", "errone").status_code, 200)
            compteur = CompteurSecurite.objects.get(pk=cle)
            self.assertEqual((compteur.nombre, compteur.expire_le), (1, expiration + timedelta(minutes=15)))
            self.assertEqual(connexion(Client(), self.agent.email).status_code, 302)

    def test_sessions_persistantes_glissantes_ordinaires_et_administrateur_dispo(self):
        groupe, _ = Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS)
        route = reverse("mon_profil")
        debut = timezone.now()
        for administrateur in (False, True):
            with self.subTest(administrateur=administrateur):
                if administrateur:
                    self.agent.groups.add(groupe)
                client = Client()
                with patch("django.utils.timezone.now", return_value=debut):
                    self.assertEqual(connexion(client, self.agent.email, persistante=True).status_code, 302)
                for jours in (29, 58):
                    with patch("django.utils.timezone.now", return_value=debut + timedelta(days=jours)):
                        expiration = client.session[CLE_EXPIRATION_SESSION]
                        for entetes in (
                            {"HTTP_SEC_FETCH_MODE": "cors", "HTTP_ACCEPT": "text/html"},
                            {"HTTP_SEC_FETCH_MODE": "navigate", "HTTP_SEC_PURPOSE": "prefetch"},
                        ):
                            reponse = client.get(route, secure=True, **entetes)
                            self.assertNotIn(settings.SESSION_COOKIE_NAME, reponse.cookies)
                        self.assertEqual(client.session[CLE_EXPIRATION_SESSION], expiration)
                        reponse = client.get(route, secure=True, HTTP_SEC_FETCH_MODE="navigate")
                        expiration = int((debut + timedelta(days=jours + 30)).timestamp())
                        self.assertEqual(client.session[CLE_EXPIRATION_SESSION], expiration)
                        self.assertIn(settings.SESSION_COOKIE_NAME, reponse.cookies)
                with patch("django.utils.timezone.now", return_value=debut + timedelta(days=88)):
                    self.assertEqual(client.get(route, secure=True, HTTP_SEC_FETCH_MODE="navigate").status_code, 302)
                    self.assertNotIn(SESSION_KEY, client.session)

    @override_settings(DISPO_CONNEXION_SEUIL_COMPTE=1)
    def test_compteur_partage_avec_admin_technique(self):
        self.agent.is_staff = self.agent.is_superuser = True
        self.agent.save(update_fields=["is_staff", "is_superuser"])
        self.assertEqual(connexion(Client(), self.agent.email, "errone").status_code, 200)
        self.assertEqual(connexion(Client(), self.agent.username, technique=True).status_code, 200)

    @override_settings(DISPO_CONNEXION_SEUIL_IP=2)
    def test_identifiants_inconnus_bornes_et_en_tetes_directs_ignores(self):
        for adresse in ("203.0.113.1", "203.0.113.2"):
            self.assertEqual(connexion(
                Client(), adresse, HTTP_X_FORWARDED_FOR=adresse, HTTP_X_REAL_IP=adresse,
            ).status_code, 200)
        self.assertEqual(CompteurSecurite.objects.count(), 1)
        self.assertEqual(connexion(Client(), self.agent.email, HTTP_X_FORWARDED_FOR="2001:db8::2").status_code, 200)
        self.assertEqual(connexion(Client(), self.agent.email, REMOTE_ADDR="2001:db8::2").status_code, 302)

    @override_settings(DISPO_PROXYS_IP=(ip_network("192.0.2.6/32"), ip_network("2001:db8:1::1/128")))
    def test_frontiere_proxy_ipv4_ipv6_et_donnees_invalides(self):
        usine = RequestFactory()
        entetes = "203.0.113.123, 2001:db8:2::8, 2001:db8:1::1"
        proxifiee = usine.get("/", REMOTE_ADDR="::ffff:192.0.2.6", HTTP_X_FORWARDED_FOR=entetes)
        directe = usine.get("/", REMOTE_ADDR="192.0.2.7", HTTP_X_FORWARDED_FOR=entetes)
        invalide = usine.get("/", REMOTE_ADDR="192.0.2.6", HTTP_X_FORWARDED_FOR="203.0.113.123, invalide")
        self.assertEqual(adresse_client(proxifiee), "2001:db8:2::8")
        self.assertEqual(adresse_client(directe), "192.0.2.7")
        self.assertEqual(adresse_client(invalide), "192.0.2.6")

    @override_settings(SESSION_COOKIE_SECURE=True)
    def test_sessions_navigateur_persistante_et_technique(self):
        reponse = connexion(self.client, self.agent.username)
        self.assertTrue(reponse.cookies[settings.SESSION_COOKIE_NAME]["httponly"])
        self.assertTrue(reponse.cookies[settings.SESSION_COOKIE_NAME]["secure"])
        self.assertEqual(reponse.cookies[settings.SESSION_COOKIE_NAME]["samesite"], "Lax")
        self.assertFalse(reponse.cookies[settings.SESSION_COOKIE_NAME]["max-age"])
        ordinaire = self.client.session[CLE_EXPIRATION_SESSION]

        client = Client()
        reponse = connexion(client, self.agent.email, persistante=True)
        self.assertTrue(reponse.cookies[settings.SESSION_COOKIE_NAME]["max-age"])
        limite = client.session[CLE_EXPIRATION_SESSION]
        self.assertAlmostEqual(limite - ordinaire, settings.DISPO_SESSION_PERSISTANTE - settings.DISPO_SESSION_NAVIGATEUR, delta=3)
        self.assertEqual(client.get(reverse("mon_profil"), secure=True).status_code, 200)
        self.assertEqual(client.session[CLE_EXPIRATION_SESSION], limite)
        with patch("django.utils.timezone.now", return_value=timezone.now() + timedelta(days=31)):
            self.assertEqual(client.get(reverse("mon_profil"), secure=True).status_code, 302)
            self.assertNotIn(SESSION_KEY, client.session)

        self.agent.is_staff = self.agent.is_superuser = True
        self.agent.save(update_fields=["is_staff", "is_superuser"])
        debut = timezone.now()
        with patch("django.utils.timezone.now", return_value=debut):
            for technique in (False, True):
                client = Client()
                reponse = connexion(client, self.agent.username, technique=technique, persistante=True)
                self.assertFalse(reponse.cookies[settings.SESSION_COOKIE_NAME]["max-age"])
                self.assertEqual(client.session[CLE_EXPIRATION_SESSION],
                                 int(debut.timestamp()) + settings.DISPO_SESSION_PRIVILEGIEE)

    def test_deconnexion_locale_puis_globale_et_journal(self):
        client_a = Client()
        client_b = Client()
        connexion(client_a, self.agent.email, persistante=True)
        connexion(client_b, self.agent.username, persistante=True)
        client_a.post(reverse("logout"), secure=True)
        self.assertEqual(client_b.get(reverse("mon_profil"), secure=True).status_code, 200)
        connexion(client_a, self.agent.email)
        route = reverse("deconnecter_toutes_sessions")
        self.assertEqual(client_a.get(route, secure=True).status_code, 405)
        self.assertEqual(client_a.post(route, secure=True).status_code, 302)
        for client in (client_a, client_b):
            self.assertEqual(client.get(reverse("mon_profil"), secure=True).status_code, 302)
            self.assertNotIn(SESSION_KEY, client.session)
        self.assertTrue(JournalAction.objects.filter(
            auteur=self.agent, objet_id=self.agent.pk, action="compte.deconnecter_sessions",
        ).exists())


class MotsDePasseAgentsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateur = get_user_model()
        cls.admin = utilisateur.objects.create_superuser(username="technique", email="tech@example.test")
        cls.agent = utilisateur.objects.create_user(username="00070", email="agent@example.test")
        cls.profil = ProfilAgent.objects.create(utilisateur=cls.agent, telephone="0123456789")
        cls.route = reverse("definir_mot_de_passe", args=[cls.profil.pk])

    def setUp(self):
        self.client.force_login(self.admin)

    def formulaire(self, client=None):
        reponse = (client or self.client).get(self.route, secure=True)
        self.assertEqual(reponse.status_code, 200)
        self.assertIn("no-store", reponse["Cache-Control"])
        self.assertNotIn("exiger_changement", reponse.context["form"].fields)
        return reponse.context["form"]["confirmation"].value()

    def definir(self, confirmation, *, mot_de_passe=TEMPORAIRE, second=None, obliger=True, client=None):
        donnees = {
            "confirmation": confirmation, "new_password1": mot_de_passe,
            "new_password2": mot_de_passe if second is None else second,
        }
        if obliger:
            donnees["exiger_changement"] = "on"
        navigateur = client or self.client
        reponse = navigateur.post(self.route, donnees, secure=True)
        if reponse.context and reponse.context.get("identifiant"):
            url = reverse("confirmer_habilitations", args=[reponse.context["identifiant"]])
            return navigateur.post(url, secure=True)
        return reponse

    def test_premiere_connexion_et_changement_obligatoire(self):
        jeton = generateur_jetons_compte.make_token(self.agent)
        self.assertEqual(self.definir(self.formulaire()).status_code, 302)
        self.agent.refresh_from_db()
        self.assertFalse(generateur_jetons_compte.check_token(self.agent, jeton))
        client = Client()
        changer = reverse("changer_mot_de_passe")
        self.assertRedirects(connexion(client, self.agent.email, TEMPORAIRE), changer, fetch_redirect_response=False)
        for route in ("mon_profil", "admin:index", "couverture_ssuap_calendrier", "liste_agents", "ajouter_disponibilite"):
            self.assertRedirects(client.get(reverse(route), secure=True), changer, fetch_redirect_response=False)
        self.assertRedirects(client.post(
            reverse("ajouter_disponibilite"), {"debut": "date fictive"}, secure=True,
        ), changer, fetch_redirect_response=False)
        self.assertEqual(client.get(changer, secure=True).status_code, 200)

        def changer_mot_de_passe(nouveau):
            return client.post(changer, {
                "old_password": TEMPORAIRE, "new_password1": nouveau, "new_password2": nouveau,
            }, secure=True)

        self.assertContains(changer_mot_de_passe(TEMPORAIRE), "Choisissez un mot de passe différent")
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=self.agent).changement_mot_de_passe_requis)
        cle_session = client.session.session_key
        self.assertEqual(changer_mot_de_passe(NOUVEAU).status_code, 302)
        self.assertNotEqual(client.session.session_key, cle_session)
        self.assertFalse(SecuriteCompte.objects.get(utilisateur=self.agent).changement_mot_de_passe_requis)
        self.assertEqual(client.get(reverse("mon_profil"), secure=True).status_code, 200)

    def test_mot_de_passe_non_conforme_ou_confirmation_incorrecte(self):
        confirmation = self.formulaire()
        donnees = ({"mot_de_passe": "court"}, {"second": "Incompatible!2654"})
        for tentative in donnees:
            reponse = self.definir(confirmation, **tentative)
            self.assertEqual(reponse.status_code, 200)
            self.assertTrue(reponse.context["form"].errors)
            self.assertNotContains(reponse, TEMPORAIRE)
        self.agent.refresh_from_db()
        self.assertFalse(self.agent.has_usable_password())

    def test_cible_inactive_et_formulaire_obsolete(self):
        self.agent.is_active = False
        self.agent.save(update_fields=["is_active"])
        confirmation = self.formulaire()
        self.assertEqual(self.definir(confirmation, obliger=False).status_code, 302)
        self.agent.refresh_from_db()
        self.assertFalse(self.agent.is_active)
        self.assertTrue(self.agent.check_password(TEMPORAIRE))
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=self.agent).changement_mot_de_passe_requis)
        reponse = self.definir(confirmation, mot_de_passe=NOUVEAU)
        self.assertContains(reponse, "le compte a changé")

    def test_remplacement_preserve_profil_et_revoque_sessions_et_jetons(self):
        self.agent.set_password(MOT_DE_PASSE)
        self.agent.save(update_fields=["password"])
        autre = Client()
        connexion(autre, self.agent.username)
        self.agent.refresh_from_db()
        ancien_jeton = generateur_jetons_compte.make_token(self.agent)
        debut = timezone.now()
        Disponibilite.objects.create(
            profil=self.profil, statut=StatutDisponibilite.objects.get(code="A1"),
            debut=debut, fin=debut + timedelta(hours=1),
        )
        competence = Competence.objects.create(code="fictive", nom="Compétence fictive")
        CompetenceAgent.objects.create(profil=self.profil, competence=competence)

        self.assertEqual(self.definir(self.formulaire(), obliger=False).status_code, 302)
        self.agent.refresh_from_db()
        self.profil.refresh_from_db()
        self.assertEqual(self.profil.telephone, "0123456789")
        self.assertTrue(Disponibilite.objects.filter(profil=self.profil).exists())
        self.assertTrue(CompetenceAgent.objects.filter(profil=self.profil).exists())
        self.assertFalse(generateur_jetons_compte.check_token(self.agent, ancien_jeton))
        self.assertEqual(autre.get(reverse("mon_profil"), secure=True).status_code, 302)
        journal = JournalAction.objects.get(action="agent.definir_mot_de_passe", auteur=self.admin)
        self.assertEqual(journal.details, {
            "utilisateur_id": self.agent.pk, "changement_requis": True,
            "sessions_revoquees": True, "reconnexion_requise": True,
        })

    def test_refus_techniques_autoadministration_delegation_et_csrf(self):
        Qualifier = get_user_model()
        delegataire = Qualifier.objects.create_user(username="qualifications")
        delegataire.user_permissions.add(Permission.objects.get(codename="change_competenceagent"))
        client = Client()
        client.force_login(delegataire)
        self.assertEqual(client.get(self.route, secure=True).status_code, 403)
        profil_admin = ProfilAgent.objects.create(utilisateur=self.admin)
        self.assertEqual(self.client.get(reverse("definir_mot_de_passe", args=[profil_admin.pk]), secure=True).status_code, 403)
        self.agent.is_staff = True
        self.agent.save(update_fields=["is_staff"])
        self.assertEqual(self.client.get(self.route, secure=True).status_code, 403)
        self.agent.is_staff = False
        self.agent.save(update_fields=["is_staff"])
        client_csrf = Client(enforce_csrf_checks=True)
        client_csrf.force_login(self.admin)
        self.assertEqual(self.definir(self.formulaire(client_csrf), client=client_csrf).status_code, 403)

    def test_reinitialisation_personnelle_leve_obligation(self):
        self.assertEqual(self.definir(self.formulaire()).status_code, 302)
        self.agent.refresh_from_db()
        lien = reverse("password_reset_confirm", kwargs={
            "uidb64": urlsafe_base64_encode(force_bytes(self.agent.pk)),
            "token": generateur_jetons_compte.make_token(self.agent),
        })
        client = Client()
        destination = client.get(lien, secure=True)["Location"]
        self.assertEqual(client.post(destination, {
            "new_password1": NOUVEAU, "new_password2": NOUVEAU,
        }, secure=True).status_code, 302)
        self.assertFalse(SecuriteCompte.objects.get(utilisateur=self.agent).changement_mot_de_passe_requis)
        self.assertEqual(connexion(client, self.agent.username, NOUVEAU).status_code, 302)

    def test_secret_administre_facultatif_ancien_ne_peut_pas_etre_reutilise(self):
        self.agent.set_password(TEMPORAIRE)
        self.agent.save(update_fields=["password"])
        securite = SecuriteCompte.objects.create(utilisateur=self.agent, mot_de_passe_administre=True)
        client = Client()
        connexion(client, self.agent.username, TEMPORAIRE)
        changer = reverse("changer_mot_de_passe")
        donnees = {"new_password1": TEMPORAIRE, "new_password2": TEMPORAIRE}
        self.assertContains(client.post(changer, {"old_password": TEMPORAIRE, **donnees}, secure=True),
                            "Choisissez un mot de passe différent")
        self.agent.refresh_from_db()
        lien = reverse("password_reset_confirm", kwargs={
            "uidb64": urlsafe_base64_encode(force_bytes(self.agent.pk)),
            "token": generateur_jetons_compte.make_token(self.agent),
        })
        recuperation = Client()
        destination = recuperation.get(lien, secure=True)["Location"]
        self.assertContains(recuperation.post(destination, donnees, secure=True),
                            "Choisissez un mot de passe différent")
        securite.refresh_from_db()
        self.assertTrue(securite.mot_de_passe_administre)
        self.assertFalse(securite.changement_mot_de_passe_requis)
        self.assertEqual(recuperation.post(destination, {
            "new_password1": NOUVEAU, "new_password2": NOUVEAU,
        }, secure=True).status_code, 302)
        securite.refresh_from_db()
        self.assertFalse(securite.mot_de_passe_administre or securite.changement_mot_de_passe_requis)
        self.assertEqual(client.get(reverse("mon_profil"), secure=True).status_code, 302)

    def test_administrateur_fonctionnel_restreint_aux_comptes_ordinaires(self):
        administrateur = get_user_model().objects.create_user(username="administrateur-dispo")
        groupe, _ = Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS)
        groupe.permissions.add(Permission.objects.get(codename="change_user"))
        administrateur.groups.add(groupe)
        self.client.force_login(administrateur)
        confirmation = self.formulaire()
        permission = Permission.objects.get(codename="change_competenceagent")
        consultation = Permission.objects.get(codename="consulter_qualifications_agents")
        self.agent.user_permissions.add(consultation)
        self.assertEqual(self.client.get(self.route, secure=True).status_code, 200)
        self.agent.user_permissions.add(permission)
        self.assertEqual(self.definir(confirmation).status_code, 403)
        self.agent.user_permissions.remove(permission)
        self.assertEqual(self.definir(self.formulaire()).status_code, 302)

    def test_revocation_apres_ouverture_refuse_definition(self):
        confirmation = self.formulaire()
        revoquer_acces_compte(self.agent.pk)
        self.assertContains(self.definir(confirmation), "le compte a changé")
        self.agent.refresh_from_db()
        self.assertFalse(self.agent.has_usable_password())

    def test_definition_administrative_conserve_une_obligation_existante(self):
        self.assertEqual(self.definir(self.formulaire()).status_code, 302)
        self.assertEqual(self.definir(self.formulaire(), mot_de_passe=NOUVEAU, obliger=False).status_code, 302)
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=self.agent).changement_mot_de_passe_requis)


class CourrielsComptesTests(TestCase):
    def envoyer_lien(self, route, **entetes):
        apercu = self.client.post(route, secure=True, **entetes)
        self.assertEqual(apercu.status_code, 200)
        confirmation = reverse("confirmer_habilitations", args=[apercu.context["identifiant"]])
        return self.client.post(confirmation, secure=True, **entetes)

    @classmethod
    def setUpTestData(cls):
        utilisateur = get_user_model()
        cls.agent = utilisateur.objects.create_user(
            username="00060", email="recuperer@example.test", password=MOT_DE_PASSE,
        )
        cls.inactive = utilisateur.objects.create_user(
            username="00061", email="inactive@example.test", password=MOT_DE_PASSE, is_active=False,
        )
        cls.profil = ProfilAgent.objects.create(utilisateur=cls.agent)
        cls.admin = utilisateur.objects.create_superuser(username="technique", email="tech@example.test")

    def demander(self, adresse, **extra):
        return self.client.post(reverse("password_reset"), {"email": adresse}, secure=True, **extra)

    @override_settings(DISPO_COURRIEL_SEUIL_DESTINATAIRE=2, DISPO_COURRIEL_SEUIL_IP=4)
    def test_reponse_identique_quotas_et_envoi_differe(self):
        attendue = reverse("password_reset_done")
        cas = (self.agent.email, self.agent.email.upper(), self.agent.email,
               self.inactive.email, "absent@example.test", "autre@example.test")
        for adresse in cas:
            reponse = self.demander(adresse)
            self.assertEqual((reponse.status_code, reponse["Location"], reponse.content), (302, attendue, b""))
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(DemandeRecuperation.objects.count(), 4)
        traiter_demandes_recuperation()
        self.assertEqual([message.to for message in mail.outbox], [[self.agent.email]] * 2)
        self.assertFalse(DemandeRecuperation.objects.exists())

    def test_demande_revoquee_avant_envoi(self):
        self.demander(self.agent.email)
        revoquer_acces_compte(self.agent.pk)
        traiter_demandes_recuperation()
        self.assertEqual(len(mail.outbox), 0)

    @override_settings(
        ALLOWED_HOSTS=["testserver", "alias.example.test"],
        DISPO_DOMAIN="auth.example.test:8443", DISPO_SCHEME="https",
        DISPO_ORIGINE="https://auth.example.test:8443", DISPO_HTTPS=True,
        SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"), SECURE_SSL_REDIRECT=False,
    )
    def test_origine_configuree_pour_les_liens_publics_et_administratifs(self):
        self.assertEqual(self.demander(self.agent.email, HTTP_HOST="externe.example.test").status_code, 400)
        self.assertFalse(DemandeRecuperation.objects.exists())
        entetes = {
            "HTTP_HOST": "alias.example.test", "HTTP_X_FORWARDED_PROTO": "http",
            "HTTP_X_FORWARDED_HOST": "externe.example.test",
        }
        self.assertEqual(self.demander(self.agent.email, **entetes).status_code, 302)
        DemandeRecuperation.objects.update(domaine="ancien-hote.example.test", https=False)
        traiter_demandes_recuperation()

        self.client.force_login(self.admin)
        route = reverse("reinitialiser_agent", args=[self.profil.pk])
        self.assertEqual(self.envoyer_lien(route, **entetes).status_code, 302)
        self.agent.set_unusable_password()
        self.agent.save(update_fields=["password"])
        self.assertEqual(self.envoyer_lien(route, **entetes).status_code, 302)
        self.assertEqual(len(mail.outbox), 3)
        for message in mail.outbox:
            self.assertIn("https://auth.example.test:8443/reinitialisation/", message.body)
            self.assertNotIn("alias.example.test", message.body)
            self.assertNotIn("ancien-hote.example.test", message.body)
            self.assertNotIn("externe.example.test", message.body)

    def test_purge_independante_et_verrou_exclusif_de_la_commande(self):
        self.demander(self.agent.email)
        sort = StringIO()
        call_command("purger_imports_temporaires", stdout=sort)
        self.assertEqual(DemandeRecuperation.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 0)
        with TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "recuperation.lock"
            with patch("planning.management.commands.traiter_demandes_recuperation.chemin_verrou", return_value=chemin):
                with chemin.open("wb") as verrou:
                    fcntl.flock(verrou, fcntl.LOCK_EX)
                    call_command("traiter_demandes_recuperation")
                    self.assertEqual(DemandeRecuperation.objects.count(), 1)
                call_command("traiter_demandes_recuperation")
        self.assertFalse(DemandeRecuperation.objects.exists())
        self.assertEqual(len(mail.outbox), 1)

    def test_echec_smtp_sans_secret_et_poursuite_du_lot(self):
        self.demander(self.agent.email)
        self.demander(self.agent.email)
        echec = SMTPServerDisconnected("exception avec un jeton-fictif et un lien confidentiel")
        with patch("planning.recuperation_compte.send_mail", side_effect=[echec, 1]) as envoi:
            with self.assertLogs("planning.recuperation_compte", level="ERROR") as journal:
                traiter_demandes_recuperation()
        self.assertEqual(envoi.call_count, 2)
        self.assertEqual(journal.output, [
            "ERROR:planning.recuperation_compte:Échec du traitement d’un courriel de récupération.",
        ])
        self.assertFalse(DemandeRecuperation.objects.exists())

    def test_arret_apres_le_courriel_en_cours(self):
        self.demander(self.agent.email)
        self.demander(self.agent.email)
        arret = False

        def envoyer(*args, **kwargs):
            nonlocal arret
            arret = True
            return 1

        with patch("planning.recuperation_compte.send_mail", side_effect=envoyer) as envoi:
            traiter_demandes_recuperation(arret_demande=lambda: arret)
        self.assertEqual(envoi.call_count, 1)
        self.assertEqual(DemandeRecuperation.objects.count(), 1)

    def test_lien_reinitialisation_masque_dans_les_journaux_django(self):
        chemin = "/reinitialisation/compte-fictif/jeton-fictif/"
        journal = LogRecord("django.request", 40, __file__, 1, "%s", (chemin,), None)
        journal.status_code = 503
        journal.request = RequestFactory().get(chemin)
        self.assertTrue(MasquerLiensRecuperation().filter(journal))
        self.assertNotIn("jeton-fictif", journal.getMessage())
        self.assertIn("503", journal.getMessage())
        self.assertFalse(hasattr(journal, "request"))

    def test_envois_hors_transaction_de_gestion_du_compte(self):
        niveau_initial = len(connection.atomic_blocks)
        niveaux = []

        def envoyer(*args, **kwargs):
            niveaux.append(len(connection.atomic_blocks))
            return 1

        with patch("planning.recuperation_compte.send_mail", side_effect=envoyer) as envoi:
            self.demander(self.agent.email)
            envoi.assert_not_called()
            traiter_demandes_recuperation()
            envoi.assert_called_once()

        self.client.force_login(self.admin)
        route = reverse("reinitialiser_agent", args=[self.profil.pk])
        with patch("planning.activation_agents.send_mail", side_effect=envoyer) as envoi:
            self.assertEqual(self.envoyer_lien(route).status_code, 302)
            envoi.assert_called_once()
        self.assertEqual(niveaux, [niveau_initial, niveau_initial])

    @override_settings(DISPO_COURRIEL_SEUIL_ADMIN=1)
    def test_quota_administratif_et_echec_epure(self):
        self.client.force_login(self.admin)
        route = reverse("reinitialiser_agent", args=[self.profil.pk])
        with patch("planning.activation_agents.send_mail", side_effect=RuntimeError("contenu-confidentiel")) as envoi:
            with self.assertLogs("planning.gestion_agents", level="ERROR") as journal:
                for _ in range(2):
                    self.assertEqual(self.envoyer_lien(route).status_code, 302)
            envoi.assert_called_once()
        self.assertNotIn("contenu-confidentiel", str(journal.output))


class RevocationAdminTechniqueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.admin = User.objects.create_superuser(username="root-test", email="root@example.test")
        cls.compte = User.objects.create_user(
            username="technique", email="ancien@example.test", password=MOT_DE_PASSE, is_staff=True,
        )
        cls.route = reverse("admin:auth_user_change", args=[cls.compte.pk])

    def setUp(self):
        self.client.force_login(self.admin)

    def modifier(self, *, actif=True, email=None, identifiant=None):
        self.compte.refresh_from_db()
        date_creation = timezone.localtime(self.compte.date_joined)
        donnees = {
            "username": identifiant or self.compte.username,
            "email": email or self.compte.email, "is_staff": "on",
            "date_joined_0": date_creation.date().isoformat(), "date_joined_1": date_creation.strftime("%H:%M:%S"),
            "_save": "Enregistrer",
        }
        if actif:
            donnees["is_active"] = "on"
        return self.client.post(self.route, donnees, secure=True)

    def test_desactivation_puis_reactivation_revoque_session_et_lien(self):
        client = Client()
        self.assertEqual(connexion(client, self.compte.username).status_code, 302)
        self.compte.refresh_from_db()
        jeton = generateur_jetons_compte.make_token(self.compte)
        self.assertEqual(self.modifier(actif=False).status_code, 302)
        self.assertEqual(self.modifier().status_code, 302)
        self.compte.refresh_from_db()
        self.assertTrue(self.compte.is_active)
        self.assertEqual(SecuriteCompte.objects.get(utilisateur=self.compte).version, 2)
        self.assertFalse(generateur_jetons_compte.check_token(self.compte, jeton))
        self.assertEqual(client.get(reverse("mon_profil"), secure=True).status_code, 302)

    def test_changement_adresse_refuse_collision_et_revoque_si_valide(self):
        get_user_model().objects.create_user(username="ADRESSE@example.test")
        self.assertContains(self.modifier(email="adresse@example.test"), "Cette adresse correspond déjà")
        self.assertFalse(SecuriteCompte.objects.filter(utilisateur=self.compte).exists())
        ancien_jeton = generateur_jetons_compte.make_token(self.compte)
        self.assertEqual(self.modifier(email="nouveau@example.test").status_code, 302)
        self.compte.refresh_from_db()
        self.assertEqual(self.compte.email, "nouveau@example.test")
        self.assertFalse(generateur_jetons_compte.check_token(self.compte, ancien_jeton))

    def test_creation_et_modification_techniques_refusent_la_variante(self):
        get_user_model().objects.create_user(username="00012", is_active=False)
        reponse = self.client.post(reverse("admin:auth_user_add"), {
            "username": "012", "usable_password": "false", "_save": "Enregistrer",
        }, secure=True)
        self.assertIn("avec ou sans ses zéros initiaux", reponse.context["adminform"].form.errors["username"][0])
        self.assertFalse(get_user_model().objects.filter(username="012").exists())
        self.assertContains(self.modifier(identifiant="12"), "avec ou sans ses zéros initiaux")
        self.compte.refresh_from_db()
        self.assertEqual(self.compte.username, "technique")

    def test_modification_technique_sans_collision_revoque_la_session(self):
        client = Client()
        self.assertEqual(connexion(client, self.compte.username).status_code, 302)
        self.assertEqual(self.modifier(identifiant="00012").status_code, 302)
        self.compte.refresh_from_db()
        self.assertEqual(self.compte.username, "00012")
        self.assertEqual(client.get(reverse("mon_profil"), secure=True).status_code, 302)
        self.assertEqual(connexion(Client(), "12").status_code, 302)
