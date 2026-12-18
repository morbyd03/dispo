import re
from io import StringIO
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.urls import reverse

from .autorisations import administrateurs_actifs
from .management.commands.reparer_compte_dispo import Command
from .models import DemandeProfil, JournalAction, ProfilAgent, SecuriteCompte
from .securite_jetons import generateur_jetons_compte
from .services.securite import revoquer_acces_compte, version_securite_compte
from .services.verification_email import DUREE_PREUVE, empreinte_preuve, preparer_changement_email, verifier_preuve
from .test_authentification import connexion
from .test_concurrence_qualifications_collectives import CoursesSQLite
from .test_services_droits import BaseHabilitations


ANCIEN = "Test-fictif-acces-2468!"
TECHNIQUE = "Test-fictif-operateur-7359!"
PROVISOIRE = "Test-fictif-secours-8642!"
NOUVEAU = "Test-fictif-personnel-9753!"
ADRESSE = "nouvelle@example.test"
COMMANDE = "planning.management.commands.reparer_compte_dispo"


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class ChangementEmailAutonomeTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.cible.utilisateur.set_password(ANCIEN)
        self.cible.utilisateur.save(update_fields=["password"])
        self.client.force_login(self.cible.utilisateur)
        self.route = reverse("changer_email_profil")

    def soumettre(self, *, mot_de_passe=ANCIEN, valeur=ADRESSE):
        return self.client.post(self.route, {"valeur": valeur, "mot_de_passe": mot_de_passe}, secure=True)

    def preparer_email(self, *, valeur=ADRESSE):
        self.assertEqual(self.soumettre(valeur=valeur).status_code, 302)
        demande = DemandeProfil.objects.get(proposee=valeur, etat="verification")
        code = re.search(r": ([A-Za-z0-9_-]{43})", mail.outbox[-1].body)[1]
        return demande, code

    def verifier(self, demande, code):
        return self.client.post(reverse("verifier_email_profil", args=[demande.pk]), {"code": code}, secure=True)

    def test_administrateur_unique_modifie_son_adresse_et_conserve_son_statut(self):
        auteur = self.admin.utilisateur
        auteur.set_password(ANCIEN)
        auteur.save(update_fields=["password"])
        self.client.force_login(auteur)
        autre_session = Client()
        autre_session.force_login(auteur)
        auteur.refresh_from_db()
        ancien_jeton = generateur_jetons_compte.make_token(auteur)
        demande, code = self.preparer_email()
        version = version_securite_compte(auteur.pk)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertContains(self.verifier(demande, code), "Adresse e-mail modifiée")
        auteur.refresh_from_db()
        self.assertEqual(auteur.email, ADRESSE)
        self.assertEqual(list(administrateurs_actifs()), [auteur])
        self.assertGreater(version_securite_compte(auteur.pk), version)
        self.assertFalse(generateur_jetons_compte.check_token(auteur, ancien_jeton))
        self.assertEqual(autre_session.get(reverse("liste_habilitations"), secure=True).status_code, 302)
        self.assertEqual(connexion(self.client, ADRESSE, ANCIEN).status_code, 302)
        self.assertEqual(self.client.get(reverse("liste_habilitations"), secure=True).status_code, 200)

    @override_settings(DISPO_CONNEXION_SEUIL_COMPTE=2)
    def test_mot_de_passe_actuel_incorrect_et_limite_de_tentatives(self):
        for valeur in ("erreur", "erreur", ANCIEN):
            reponse = self.soumettre(mot_de_passe=valeur)
            self.assertContains(reponse, "Mot de passe actuel incorrect ou limite de tentatives atteinte.")
        self.assertFalse(DemandeProfil.objects.exists())
        self.assertEqual(mail.outbox, [])
        self.assertFalse(JournalAction.objects.exists())

    def test_adresse_absente_renseignee_par_le_parcours_existant(self):
        auteur = self.cible.utilisateur
        auteur.email = ""
        auteur.save(update_fields=["email"])
        page = self.client.get(reverse("mon_profil"), secure=True)
        self.assertContains(page, f'href="{self.route}#compte-securite"', count=1)
        self.assertContains(page, "<small>Non renseignée</small>", html=True)
        demande, code = self.preparer_email()
        self.assertEqual(mail.outbox[-1].to, [ADRESSE])
        envois = len(mail.outbox)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.verifier(demande, code).status_code, 200)
        auteur.refresh_from_db()
        self.assertEqual(auteur.email, ADRESSE)
        # Aucune ancienne adresse à prévenir.
        self.assertEqual(len(mail.outbox), envois)

    def test_adresse_deja_utilisee_avec_casse_differente(self):
        reponse = self.soumettre(valeur=self.autre.utilisateur.email.upper())
        self.assertContains(reponse, "déjà utilisée")
        self.assertFalse(DemandeProfil.objects.exists())
        self.assertEqual(mail.outbox, [])

    def test_formulaires_email_et_mot_de_passe_dans_compte_et_securite(self):
        contexte = "?retour=recherche%3DFictif"
        fragment = "#compte-securite"
        mot_de_passe = reverse("changer_mot_de_passe") + contexte
        retour = reverse("mon_profil") + contexte + "&rubrique=compte-securite" + fragment

        for url, ouvert in ((retour, None), (self.route + contexte, "email"), (mot_de_passe, "mot-de-passe")):
            with self.subTest(url=url):
                page = self.client.get(url, secure=True)
                self.assertTemplateUsed(page, "planning/fiche_agent.html")
                self.assertEqual(page.context["rubrique"], "compte-securite")
                self.assertEqual(page.context["compte"].get("actif"), ouvert)
                self.assertContains(page, 'name="securite-personnelle" open', count=int(ouvert is not None))
                self.assertEqual(page.context["retour_compte"], retour)

        donnees = {"old_password": "Invalide-fictif-6421!", "new_password1": NOUVEAU, "new_password2": NOUVEAU}
        erreur = self.client.post(mot_de_passe, donnees, secure=True)
        self.assertEqual(erreur.context["compte"]["actif"], "mot-de-passe")
        self.assertTrue(erreur.context["compte"]["mot_de_passe"].has_error("old_password"))
        for secret in donnees.values():
            self.assertNotContains(erreur, secret)
        succes = self.client.post(mot_de_passe, {**donnees, "old_password": ANCIEN}, secure=True)
        self.assertRedirects(succes, retour, fetch_redirect_response=False)
        self.assertContains(self.client.get(retour, secure=True), "Votre mot de passe a été modifié avec succès.")

    def test_verification_dans_compte_et_securite_et_lien_direct(self):
        contexte = "?retour=recherche%3DFictif"
        erreur = self.client.post(self.route + contexte, {"valeur": ADRESSE, "mot_de_passe": "Fictif-invalide-4362"},
                                  secure=True)
        self.assertEqual(erreur.context["compte"]["actif"], "email")
        self.assertTrue(erreur.context["compte"]["email"].has_error("mot_de_passe"))
        self.assertContains(erreur, ADRESSE)
        self.assertNotContains(erreur, "Fictif-invalide-4362")

        preparation = self.client.post(self.route + contexte, {"valeur": ADRESSE, "mot_de_passe": ANCIEN}, secure=True)
        demande = DemandeProfil.objects.get(proposee=ADRESSE, etat="verification")
        lien = reverse("verifier_email_profil", args=[demande.pk])
        self.assertRedirects(preparation, lien + contexte + "#compte-securite", fetch_redirect_response=False)
        page = self.client.get(lien + contexte, secure=True)
        self.assertTemplateUsed(page, "planning/fiche_agent.html")
        self.assertEqual(page.context["rubrique"], "compte-securite")
        self.assertContains(page, 'name="securite-personnelle" open', count=1)
        self.assertContains(page, "Un code a été envoyé à la nouvelle adresse.")
        self.assertContains(page, "Vérifier la nouvelle adresse e-mail")
        self.assertEqual(self.client.get(lien, secure=True).context["compte"]["demande"], demande)
        autre = Client()
        autre.force_login(self.autre.utilisateur)
        self.assertEqual(autre.get(lien, secure=True).status_code, 404)

    @override_settings(DISPO_CONNEXION_SEUIL_COMPTE=2)
    def test_codes_incorrects_declenchent_un_blocage_meme_apres_renvoi(self):
        demande, _ = self.preparer_email()
        for _ in range(2):
            self.assertContains(self.verifier(demande, "x" * 43), "Le code est invalide")
        url = reverse("renvoyer_verification_profil", args=[demande.pk])
        self.assertEqual(self.client.post(url, secure=True).status_code, 302)
        code = re.search(r": ([A-Za-z0-9_-]{43})", mail.outbox[-1].body)[1]
        with self.captureOnCommitCallbacks(execute=True) as rappels:
            self.assertContains(self.verifier(demande, code), "Le code est invalide")
        self.assertFalse(rappels)
        self.cible.utilisateur.refresh_from_db()
        self.assertNotEqual(self.cible.utilisateur.email, ADRESSE)

    def test_preparation_expiree_demande_une_nouvelle_saisie_du_mot_de_passe(self):
        demande, code = self.preparer_email()
        DemandeProfil.objects.filter(pk=demande.pk).update(cree_le=demande.cree_le - DUREE_PREUVE)
        self.assertContains(self.verifier(demande, code), "Recommencez depuis votre profil")
        self.assertEqual(self.soumettre().status_code, 302)
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "obsolete")
        self.assertFalse(demande.preuve_email)

    def test_mot_de_passe_change_ou_revocation_ou_desactivation_invalide_la_preuve(self):
        compte = self.cible.utilisateur
        for invalidation in ("mot de passe", "révocation", "désactivation"):
            with self.subTest(invalidation=invalidation):
                demande, code = self.preparer_email()
                if invalidation == "mot de passe":
                    compte.set_password(NOUVEAU)
                    compte.save(update_fields=["password"])
                    compte.set_password(ANCIEN)
                    compte.save(update_fields=["password"])
                elif invalidation == "révocation":
                    revoquer_acces_compte(compte.pk)
                else:
                    for actif in (False, True):
                        type(compte).objects.filter(pk=compte.pk).update(is_active=actif)
                compte.refresh_from_db()
                self.client.force_login(compte)
                self.assertContains(self.verifier(demande, code), "Cette vérification est indisponible")
                compte.refresh_from_db()
                self.assertNotEqual(compte.email, ADRESSE)
                self.assertEqual(DemandeProfil.objects.filter(pk=demande.pk, etat="verification").count(), 1)

    def test_absence_dans_le_circuit_administratif_et_csrf(self):
        demande, _ = self.preparer_email()
        admin = Client()
        admin.force_login(self.admin.utilisateur)
        liste = admin.get(reverse("demandes_a_traiter"), secure=True)
        self.assertNotContains(liste, ADRESSE)
        self.assertEqual(liste.context["dispo_compteur_demandes"], 0)
        url = reverse("traiter_demande_profil", args=[demande.pk])
        self.assertEqual(admin.get(url, secure=True).status_code, 404)
        self.assertEqual(admin.post(url, {"decision": "acceptee"}, secure=True).status_code, 404)
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.cible.utilisateur)
        for route in (self.route, reverse("verifier_email_profil", args=[demande.pk]),
                      reverse("renvoyer_verification_profil", args=[demande.pk])):
            self.assertEqual(csrf.post(route, secure=True).status_code, 403)

    def test_echec_notification_n_annule_pas_le_changement(self):
        demande, code = self.preparer_email()
        with patch("planning.services.verification_email.send_mail", side_effect=OSError("SMTP indisponible")) as envoi:
            with self.assertLogs("planning.services.verification_email", level="WARNING") as journal:
                with self.captureOnCommitCallbacks(execute=True):
                    self.assertContains(self.verifier(demande, code), "Adresse e-mail modifiée")
        self.assertEqual(envoi.call_args.args[3], ["agent@example.test"])
        self.assertNotIn("agent@example.test", str(journal.output))
        self.cible.utilisateur.refresh_from_db()
        self.assertEqual(self.cible.utilisateur.email, ADRESSE)

    def test_ancienne_demande_obsolete_explique_comment_recommencer(self):
        demande = DemandeProfil.objects.create(
            demandeur=self.cible.utilisateur, profil_origine=self.cible.pk,
            nature="email", operation="modifier", etat="obsolete", proposee=ADRESSE,
            commentaire_decision="L’ancien parcours a été remplacé. Recommencez depuis Mon profil.",
        )
        self.assertContains(self.client.get(reverse("mon_profil"), secure=True), "L’ancien parcours a été remplacé")
        lien = reverse("verifier_email_profil", args=[demande.pk])
        self.assertContains(self.client.get(lien, secure=True), "Recommencer la vérification")


class RecuperationTechniqueHorsSMTPTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()
        for compte, mot_de_passe in ((self.technique, TECHNIQUE), (self.admin.utilisateur, ANCIEN)):
            compte.set_password(mot_de_passe)
            compte.save(update_fields=["password"])

    def executer_commande(self, *, auteur=TECHNIQUE, provisoire=PROVISOIRE, confirmation=None, compte=None):
        compte = compte or self.admin.utilisateur.username
        with patch(f"{COMMANDE}.sys.stdin.isatty", return_value=True), patch(
            f"{COMMANDE}.getpass", side_effect=[auteur, provisoire, confirmation or provisoire],
        ), patch("builtins.input", return_value=compte):
            sortie = StringIO()
            call_command("reparer_compte_dispo", mode="mot-de-passe", auteur=self.technique.username,
                         compte=compte, stdout=sortie)
        return sortie.getvalue()

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend")
    def test_restaure_administrateur_unique_hors_smtp_et_impose_changement(self):
        cible = self.admin.utilisateur
        self.client.force_login(cible)
        cible.refresh_from_db()
        ancien_jeton = generateur_jetons_compte.make_token(cible)
        with patch("smtplib.SMTP.connect", side_effect=OSError("SMTP en panne")) as smtp:
            self.assertIn("changement est obligatoire", self.executer_commande())
        smtp.assert_not_called()
        cible.refresh_from_db()
        self.assertTrue(cible.check_password(PROVISOIRE))
        self.assertNotEqual(cible.password, PROVISOIRE)
        self.assertEqual(cible.email, "admin@example.test")
        self.assertEqual(list(administrateurs_actifs()), [cible])
        self.assertTrue(ProfilAgent.objects.filter(pk=self.admin.pk, utilisateur=cible).exists())
        self.assertFalse(generateur_jetons_compte.check_token(cible, ancien_jeton))
        self.assertEqual(self.client.get(reverse("liste_habilitations"), secure=True).status_code, 302)
        nouveau = Client()
        changer = reverse("changer_mot_de_passe")
        self.assertRedirects(connexion(nouveau, cible.username, PROVISOIRE), changer, fetch_redirect_response=False)
        self.assertRedirects(nouveau.get(reverse("liste_habilitations"), secure=True), changer,
                             fetch_redirect_response=False)
        self.assertEqual(nouveau.post(changer, {
            "old_password": PROVISOIRE, "new_password1": NOUVEAU, "new_password2": NOUVEAU,
        }, secure=True).status_code, 302)
        self.assertEqual(nouveau.get(reverse("liste_habilitations"), secure=True).status_code, 200)
        journal = JournalAction.objects.get(action="compte.recuperation_technique", auteur=self.technique)
        self.assertEqual((journal.objet_id, journal.details), (cible.pk, {"mode": "mot-de-passe"}))

    def test_authentification_confirmation_validateur_et_terminal(self):
        for options, message in (
            ({"auteur": "incorrect"}, "Authentification technique refusée"),
            ({"provisoire": "court"}, "trop court"),
            ({"confirmation": "different"}, "provisoires diffèrent"),
            ({"compte": self.technique.username}, "Compte opérationnel introuvable"),
        ):
            with self.subTest(options=options), self.assertRaisesMessage(CommandError, message):
                self.executer_commande(**options)
        with patch(f"{COMMANDE}.sys.stdin.isatty", return_value=False), self.assertRaisesMessage(
            CommandError, "terminal interactive",
        ):
            call_command("reparer_compte_dispo", mode="mot-de-passe", auteur=self.technique.username,
                         compte=self.admin.utilisateur.username)
        self.admin.utilisateur.refresh_from_db()
        self.assertTrue(self.admin.utilisateur.check_password(ANCIEN))
        self.assertFalse(JournalAction.objects.exists())

    def test_compte_inactif_reste_inactif(self):
        cible = self.cible.utilisateur
        get_user_model().objects.filter(pk=cible.pk).update(is_active=False)
        Command().reparer(self.technique.username, cible.username, TECHNIQUE, mot_de_passe_provisoire=PROVISOIRE)
        cible.refresh_from_db()
        self.assertFalse(cible.is_active)
        self.assertEqual(cible.email, "agent@example.test")
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=cible).changement_mot_de_passe_requis)


@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3",
            "Nécessite deux connexions à la base SQLite fictive sur disque.")
@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class ConcurrenceEmailTests(CoursesSQLite, TransactionTestCase):
    def test_deux_agents_verifient_la_meme_adresse_concurremment(self):
        from django.utils import timezone

        arguments = []
        for nom, code in (("iris", "x" * 43), ("jade", "y" * 43)):
            compte = get_user_model().objects.create_user(username=nom, email=f"{nom}@example.test", password=ANCIEN)
            ProfilAgent.objects.create(utilisateur=compte)
            demande = preparer_changement_email(auteur_id=compte.pk, valeur=ADRESSE, mot_de_passe=ANCIEN)
            demande.preuve_email = empreinte_preuve(demande, code)
            demande.preuve_expire_le = timezone.now() + DUREE_PREUVE
            demande.save(update_fields=["preuve_email", "preuve_expire_le"])
            arguments.append({"auteur_id": compte.pk, "identifiant": demande.pk, "code": code})
        self.confirmer = lambda: verifier_preuve(**arguments[1])
        self.assertTrue(self.courses(lambda: verifier_preuve(**arguments[0])))
        self.assertEqual(get_user_model().objects.get(email=ADRESSE).username, "iris")
        self.assertEqual(DemandeProfil.objects.filter(etat="acceptee").count(), 1)
