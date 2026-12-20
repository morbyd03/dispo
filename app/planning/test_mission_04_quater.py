import re
from datetime import timedelta
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core import mail
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .models import (
    Competence, CompetenceAgent, DemandeProfil, FonctionAgent, Grade, JournalAction,
    PrevisualisationFonctions, ProfilAgent,
)
from .qualifications import possede_competence
from .services import fonctions_collectives
from .services.demandes_profil import creer_demande
from .services.agents import modifier_agent
from .test_demandes_groupees import decision_unitaire
from .services.profil import encoder_photo, modifier_photo
from .services.securite import version_securite_compte


def photo(fichier_format="PNG", dimensions=(40, 20), **options):
    contenu = BytesIO()
    Image.new("RGB", dimensions, "orange").save(contenu, fichier_format, **options)
    return SimpleUploadedFile("nom-prive.png", contenu.getvalue(), content_type="application/octet-stream")


class BaseMissionQuater:
    def preparer_agents(self):
        utilisateurs = get_user_model().objects
        self.agent = utilisateurs.create_user(username="00123", email="iris@example.test", first_name="Iris")
        self.autre = utilisateurs.create_user(username="990", email="autre@example.test")
        self.admin = utilisateurs.create_user(username="technique", is_superuser=True, is_staff=True)
        self.grade = Grade.objects.get(code="SAP1")
        self.profil = ProfilAgent.objects.create(utilisateur=self.agent, grade=self.grade, telephone="0102030405")
        self.autre_profil = ProfilAgent.objects.create(utilisateur=self.autre, telephone="0908070605")
        self.client.force_login(self.agent)

    def ouvrir(self, nom, *args, **kwargs):
        return self.client.get(reverse(nom, args=args), secure=True, **kwargs)

    def poster(self, nom, *args, donnees=None, **kwargs):
        return self.client.post(reverse(nom, args=args), donnees or {}, secure=True, **kwargs)

    def accorder(self, utilisateur, permission):
        utilisateur.user_permissions.add(Permission.objects.get(codename=permission))
        if permission.endswith("_competenceagent"):
            utilisateur.user_permissions.add(*Permission.objects.filter(
                codename__in=("consulter_qualifications_agents", "traiter_demande_qualification"),
            ))


class AutoEditionTests(BaseMissionQuater, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.stockage = TemporaryDirectory()
        self.addCleanup(self.stockage.cleanup)
        self.enterContext(override_settings(DISPO_PHOTOS_DIR=self.stockage.name))

    def test_telephone_propre_conservation_et_suppression(self):
        self.assertRedirects(
            self.poster("telephone_personnel", donnees={"telephone": "+33 1 11", "profil": self.autre_profil.pk,
                                                       "first_name": "Non autorisé", "grade": ""}),
            reverse("mon_profil") + "#identite", fetch_redirect_response=False,
        )
        self.profil.refresh_from_db()
        self.autre_profil.refresh_from_db()
        self.agent.refresh_from_db()
        self.assertEqual(self.profil.telephone, "+33 1 11")
        self.assertEqual(self.autre_profil.telephone, "0908070605")
        self.assertEqual(self.profil.grade, self.grade)
        self.assertEqual(self.agent.first_name, "Iris")
        self.assertEqual(self.poster("telephone_personnel", donnees={"telephone": ""}).status_code, 302)
        self.profil.refresh_from_db()
        self.assertEqual(self.profil.telephone, "")
        self.assertEqual(JournalAction.objects.filter(action="profil.telephone", details={}).count(), 2)

    def test_telephone_invalide_et_compte_technique_sans_profil(self):
        self.assertContains(self.poster("telephone_personnel", donnees={"telephone": "0"*31}), "30 caractères")
        self.client.force_login(self.admin)
        self.assertEqual(self.poster("telephone_personnel", donnees={"telephone": "123"}).status_code, 403)

    def test_post_csrf_et_parcours_securite(self):
        self.client = Client(enforce_csrf_checks=True)
        self.client.force_login(self.agent)
        reponse = self.ouvrir("mon_profil")
        for nom in ("changer_mot_de_passe", "deconnecter_toutes_sessions"):
            self.assertContains(reponse, reverse(nom))
        for nom in ("telephone_personnel", "photo_personnelle"):
            self.assertEqual(self.poster(nom, donnees={"action": "supprimer"}).status_code, 403)

    def test_silhouette_formats_remplacement_et_suppression(self):
        self.assertContains(self.ouvrir("mon_profil"), "planning/avatar")
        attendu = None
        actions = ["ajouter", "remplacer", "remplacer"]
        for format_photo, action in zip(("JPEG", "PNG", "WEBP"), actions):
            with self.subTest(format_photo=format_photo):
                self.assertEqual(self.poster("photo_personnelle", donnees={"photo": photo(format_photo)}).status_code, 302)
                self.profil.refresh_from_db()
                reponse = self.ouvrir("consulter_photo_personnelle")
                self.assertEqual(reponse["Content-Type"], "image/jpeg")
                self.assertIn("no-store", reponse["Cache-Control"])
                self.assertEqual(Image.open(BytesIO(b"".join(reponse.streaming_content))).size, (40, 20))
                self.assertNotEqual(self.profil.photo, attendu)
                self.assertEqual([p.name for p in Path(self.stockage.name).iterdir()], [self.profil.photo])
                self.assertTrue(JournalAction.objects.filter(action=f"profil.photo.{action}", details={}).exists())
                attendu = self.profil.photo
        self.assertEqual(self.poster("photo_personnelle", donnees={"action": "supprimer"}).status_code, 302)
        self.profil.refresh_from_db()
        self.assertEqual(self.profil.photo, "")
        self.assertFalse(list(Path(self.stockage.name).iterdir()))

    def test_photos_refusees(self):
        cas = (
            (SimpleUploadedFile("photo.svg", b"<svg/>"), "photo JPEG"),
            (SimpleUploadedFile("photo.jpg", b"\xff\xd8\xff"), "photo JPEG"),
            (photo("GIF"), "photo JPEG"),
            (SimpleUploadedFile("photo.png", b"a" * (10 * 1024 * 1024 + 1)), "10 Mo"),
        )
        for fichier, libelle in cas:
            with self.subTest(fichier=fichier.name):
                self.assertContains(self.poster("photo_personnelle", donnees={"photo": fichier}), libelle)
        with patch("planning.services.profil.PIXELS_MAX_PHOTO", 799):
            with self.assertRaisesMessage(ValidationError, "trop de pixels"):
                encoder_photo(photo())
        self.assertFalse(list(Path(self.stockage.name).iterdir()))

    def test_orientation_redimension_et_suppression_metadonnees(self):
        exif = Image.Exif()
        exif[274] = 6
        exif[271] = "Fabricant privé"
        image = Image.open(BytesIO(encoder_photo(photo("JPEG", (500, 300), exif=exif))))
        self.assertEqual(image.size, (154, 256))
        self.assertEqual(len(image.getexif()), 0)
        self.assertNotIn("icc_profile", image.info)

    def test_protection_recours_et_aucun_acces_public(self):
        modifier_photo(self.agent.pk, photo())
        self.profil.refresh_from_db()
        self.client.logout()
        self.assertEqual(self.ouvrir("consulter_photo_agent", self.profil.pk).status_code, 302)
        self.client.force_login(self.autre)
        self.assertEqual(self.ouvrir("consulter_photo_agent", self.profil.pk).status_code, 200)
        self.client.force_login(self.admin)
        self.assertEqual(self.ouvrir("consulter_photo_agent", self.profil.pk).status_code, 200)
        for valeur in ("../../db.sqlite3", "0" * 32 + ".jpg"):
            ProfilAgent.objects.filter(pk=self.profil.pk).update(photo=valeur)
            self.assertIn("planning/avatar", self.ouvrir("consulter_photo_agent", self.profil.pk)["Location"])

    def test_photo_ancienne_conservee_si_journal_en_echec(self):
        modifier_photo(self.agent.pk, photo())
        self.profil.refresh_from_db()
        ancienne = self.profil.photo
        with patch("planning.services.profil.journaliser", side_effect=IntegrityError):
            for fichier in (photo("JPEG"), None):
                with self.assertRaises(IntegrityError):
                    modifier_photo(self.agent.pk, fichier)
        self.profil.refresh_from_db()
        self.assertEqual(self.profil.photo, ancienne)
        self.assertEqual([p.name for p in Path(self.stockage.name).iterdir()], [ancienne])

    def test_photo_nettoyee_si_profil_supprime(self):
        modifier_photo(self.agent.pk, photo())
        self.profil.refresh_from_db()
        fichier = Path(self.stockage.name) / self.profil.photo
        with self.captureOnCommitCallbacks(execute=True):
            self.profil.delete()
            self.assertTrue(fichier.exists())
        self.assertFalse(fichier.exists())

    def test_menu_planning_profils_et_retour_qualifications(self):
        self.assertContains(self.ouvrir("mon_profil"), 'data-destination="mes_disponibilites"')
        self.client.force_login(self.admin)
        self.assertNotContains(self.ouvrir("mon_profil"), 'data-destination="mes_disponibilites"')
        self.assertContains(self.ouvrir("mon_profil"), 'data-destination="planning_hebdomadaire"')
        self.assertEqual(self.ouvrir("ajouter_disponibilite").status_code, 403)
        self.assertRedirects(self.ouvrir("mes_disponibilites"), reverse("planning_hebdomadaire"),
                             fetch_redirect_response=False)
        ProfilAgent.objects.create(utilisateur=self.admin)
        self.assertContains(self.ouvrir("mon_profil"), 'data-destination="mes_disponibilites"')
        reponse = self.ouvrir("qualifications_agent", self.profil.pk)
        self.assertContains(reponse, "Retour à l’annuaire")
        self.assertNotContains(reponse, "Retour au planning")
        self.accorder(self.autre, "add_competenceagent")
        self.client.force_login(self.autre)
        self.assertContains(self.ouvrir("qualifications_agent", self.profil.pk), "Retour à l’annuaire")


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
                   DISPO_ORIGINE="https://recette.example.test:8443")
class DemandesProfilTests(BaseMissionQuater, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.grade_propose = Grade.objects.create(code="GDF", nom="Grade demandé fictif")

    def creer(self, nature="grade", valeur=None, operation="modifier", **dates):
        if valeur is None:
            valeur = self.grade_propose.pk
        return creer_demande(auteur_id=self.agent.pk, nature=nature, valeur=valeur, operation=operation, **dates)

    def decider(self, demande, decision="accepte", auteur=None, commentaire=""):
        return decision_unitaire(demande, auteur or self.admin, decision=decision, motif=commentaire)

    def definir_mot_de_passe_email(self):
        mot_de_passe = "Fictif-test-confirmation-Iris!372"
        self.agent.set_password(mot_de_passe)
        self.agent.save(update_fields=["password"])
        self.client.force_login(self.agent)
        return mot_de_passe

    def email(self, valeur="nouvelle@example.test"):
        reponse = self.poster("changer_email_profil", donnees={
            "valeur": valeur, "mot_de_passe": self.definir_mot_de_passe_email(),
        }, HTTP_HOST="testserver")
        self.assertEqual(reponse.status_code, 302)
        demande = DemandeProfil.objects.get(nature="email")
        code = re.search(r": ([A-Za-z0-9_-]{43})", mail.outbox[-1].body)[1]
        lien = "https://recette.example.test:8443" + reverse("verifier_email_profil", args=[demande.pk])
        self.assertIn(lien, mail.outbox[-1].body)
        self.assertNotIn(code, lien)
        return demande, code

    def verifier_email(self, demande, code):
        return self.poster("verifier_email_profil", demande.pk, donnees={"code": code})

    def test_creation_suivi_isolation_annulation_et_rejeu(self):
        self.assertEqual(self.poster("demander_profil", "grade", donnees={"valeur": self.grade_propose.pk}).status_code, 302)
        demande = DemandeProfil.objects.get()
        self.assertContains(self.ouvrir("mon_profil"), self.grade_propose.nom)
        self.assertEqual(self.agent.last_name, "")
        self.assertContains(self.poster("demander_profil", "grade", donnees={"valeur": self.grade_propose.pk}), "déjà ouverte")
        self.client.force_login(self.autre)
        self.assertNotContains(self.ouvrir("mon_profil"), self.grade_propose.nom)
        self.assertEqual(self.poster("annuler_demande_profil", demande.pk, donnees={"confirmation": "oui"}).status_code, 404)
        self.assertEqual(self.ouvrir("demandes_a_traiter").status_code, 403)
        self.client.force_login(self.agent)
        self.assertEqual(self.poster("annuler_demande_profil", demande.pk, donnees={"confirmation": "oui"}).status_code, 302)
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "annulee")
        with self.assertRaises(ValidationError):
            self.decider(demande)
        self.assertEqual(JournalAction.objects.filter(action="demande_profil.annulee").count(), 1)

    def test_decision_motif_et_donnees_sensibles_non_dupliquees(self):
        demande = self.creer()
        with self.assertRaisesMessage(ValidationError, "motif"):
            self.decider(demande, "refuse", commentaire=" ")
        self.decider(demande, "refuse", commentaire="À préciser")
        self.assertContains(self.ouvrir("mon_profil"), "À préciser")
        self.assertFalse(JournalAction.objects.filter(details__icontains="À préciser").exists())
        demande = self.creer()
        self.client.force_login(self.admin)
        reponse = self.ouvrir("demandes_a_traiter")
        self.assertContains(reponse, self.grade_propose.nom)
        self.assertEqual(reponse.context["dispo_compteur_demandes"], 1)
        element = demande.elements.get()
        ligne = self.ouvrir("traiter_demande_profil", demande.pk).context["cartes_agents"][0]["dossiers"][0].elements_presentes[0]
        apercu = self.poster("traiter_demande_profil", demande.pk, donnees={
            "action": "preparer", "element": element.pk, "decision": "accepte", "preuve": ligne.preuve,
        })
        preparee = apercu.context["cartes_agents"][0]["dossiers"][0].elements_presentes[0]
        confirmation = {"action": "confirmer", "element": element.pk, "confirmation": "oui",
                        "preuve": preparee.confirmation["preuve"]}
        self.assertEqual(self.poster("traiter_demande_profil", demande.pk, donnees=confirmation).status_code, 302)
        self.assertEqual(self.poster("traiter_demande_profil", demande.pk, donnees=confirmation).status_code, 409)
        self.profil.refresh_from_db()
        self.assertEqual(self.profil.grade, self.grade_propose)

    def test_modifications_sans_rapport_et_clotures_explicites(self):
        demande = self.creer()
        get_user_model().objects.filter(pk=self.agent.pk).update(first_name="Jeanne")
        self.assertEqual(self.decider(demande).etat, "acceptee")
        demande = self.creer(valeur=self.grade.pk)
        ProfilAgent.objects.filter(pk=self.profil.pk).update(grade=None)
        self.client.force_login(self.admin)
        self.assertContains(self.ouvrir("traiter_demande_profil", demande.pk), "a changé depuis le dépôt")
        self.assertEqual(self.decider(demande).etat, "acceptee")
        demande = self.creer()
        ProfilAgent.objects.filter(pk=self.profil.pk).update(grade=self.grade_propose)
        self.assertEqual(self.decider(demande).etat, "acceptee")
        self.assertEqual(JournalAction.objects.filter(action="agent.identite_validee").count(), 2)

    def test_compte_desactive_et_grade_archive(self):
        grade = Grade.objects.exclude(pk__in=[self.grade.pk, self.grade_propose.pk]).filter(active=True).first()
        demande = self.creer("grade", grade.pk)
        Grade.objects.filter(pk=grade.pk).update(active=False)
        with self.assertRaisesMessage(ValidationError, "archivée"):
            self.decider(demande)
        self.assertEqual(self.decider(demande, "refuse", commentaire="Grade archivé").etat, "refusee")
        demande = self.creer()
        get_user_model().objects.filter(pk=self.agent.pk).update(is_active=False)
        self.client.force_login(self.admin)
        self.assertEqual(self.ouvrir("demandes_a_traiter").context["dispo_compteur_demandes"], 0)
        with self.assertRaisesMessage(ValidationError, "désactivé"):
            self.decider(demande)
        self.assertEqual(self.decider(demande, "refuse", commentaire="Compte désactivé").etat, "refusee")
        self.profil.refresh_from_db()
        self.assertEqual(self.profil.grade, self.grade)

    def test_qualification_renouvellement_correction_retrait_et_perte_droits(self):
        qual = Competence.objects.create(nom="Radio fictive", code="fictive")
        self.accorder(self.autre, "add_competenceagent")
        demande = self.creer("qualification", qual.pk, "attribuer")
        self.assertFalse(possede_competence(self.profil, qual.code))
        autre_demande = self.creer()
        self.client.force_login(self.autre)
        liste = self.ouvrir("demandes_a_traiter")
        self.assertContains(liste, qual.nom)
        self.assertNotContains(liste, self.grade_propose.nom)
        self.assertEqual(liste.context["dispo_compteur_demandes"], 1)
        self.assertEqual(self.ouvrir("traiter_demande_profil", autre_demande.pk).status_code, 404)
        self.autre.user_permissions.clear()
        with self.assertRaises(PermissionDenied):
            self.decider(demande, auteur=self.autre)
        self.accorder(self.autre, "add_competenceagent")
        self.decider(demande, auteur=self.autre)
        self.assertTrue(possede_competence(self.profil, qual.code))
        for action in ("renouveler", "modifier"):
            demande = self.creer("qualification", qual.pk, action,
                                 fin="2099-12-31" if action == "renouveler" else "2099-12-25")
            with self.assertRaises(PermissionDenied):
                self.decider(demande, auteur=self.autre)
            self.decider(demande)
        self.assertEqual(CompetenceAgent.objects.get(profil=self.profil, competence=qual).date_expiration.isoformat(), "2099-12-25")
        demande = self.creer("qualification", qual.pk, "retirer")
        self.decider(demande)
        self.assertFalse(possede_competence(self.profil, qual.code))

    def test_auto_validation_explicite_et_pas_fuite_vers_delegation(self):
        fonction = FonctionAgent.objects.create(nom="Fonction fictive")
        demande = self.creer("fonction", fonction.pk, "attribuer")
        self.accorder(self.agent, "add_competenceagent")
        self.accorder(self.autre, "add_competenceagent")
        with self.assertRaises(PermissionDenied):
            self.decider(demande, auteur=self.autre)
        qual = Competence.objects.create(nom="Radio", code="radio")
        demande_qual = self.creer("qualification", qual.pk, "attribuer")
        with self.assertRaisesMessage(ValidationError, "propre demande"):
            self.decider(demande_qual, auteur=self.agent)
        self.client.force_login(self.autre)
        self.assertEqual(self.ouvrir("traiter_demande_profil", demande.pk).status_code, 404)
        self.assertEqual(self.ouvrir("demandes_a_traiter").context["dispo_compteur_demandes"], 1)
        decision_unitaire(demande_qual, self.agent, confirmer_personnel=True)
        self.assertTrue(CompetenceAgent.objects.filter(profil=self.profil, competence=qual).exists())
        self.decider(demande)
        self.assertTrue(self.profil.fonctions.filter(pk=fonction.pk).exists())

    def test_matricule_normalisation_concurrence_et_revocation(self):
        options = {
            "auteur_id": self.admin.pk, "profil_id": self.profil.pk, "nom": "Fictif", "prenom": "Iris",
            "grade_id": self.grade.pk, "telephone": self.profil.telephone,
        }
        with self.assertRaisesMessage(ValidationError, "déjà utilisé"):
            modifier_agent(matricule="00990", **options)
        get_user_model().objects.create_user(username="888")
        with self.assertRaisesMessage(ValidationError, "déjà utilisé"):
            modifier_agent(matricule=" 00888 ", **options)
        ancienne_version = version_securite_compte(self.agent.pk)
        modifier_agent(matricule="00666", **options)
        self.agent.refresh_from_db()
        self.assertEqual(self.agent.username, "00666")
        self.assertGreater(version_securite_compte(self.agent.pk), ancienne_version)
        self.assertEqual(self.ouvrir("mon_profil").status_code, 302)

    def test_email_changement_autonome_rejeu_et_revocation(self):
        demande, code = self.email()
        self.assertNotEqual(demande.preuve_email, code)
        self.assertFalse(JournalAction.objects.filter(details__icontains=code).exists())
        self.agent.refresh_from_db()
        self.assertEqual(self.agent.email, "iris@example.test")
        with self.assertRaises(PermissionDenied):
            self.decider(demande)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertContains(self.verifier_email(demande, code), "Adresse e-mail modifiée")
        self.assertEqual(mail.outbox[-1].to, ["iris@example.test"])
        self.assertEqual(self.ouvrir("mon_profil").status_code, 302)
        self.agent.refresh_from_db()
        demande.refresh_from_db()
        self.assertEqual(self.agent.email, "nouvelle@example.test")
        self.assertEqual(demande.etat, "acceptee")
        self.assertIsNone(demande.validateur_id)
        self.assertFalse(demande.preuve_email or demande.contexte_email)
        self.client.force_login(self.agent)
        self.assertEqual(self.verifier_email(demande, code).status_code, 404)

    def test_email_expiration_renvoi_quota_et_reservation_tardive(self):
        demande, code = self.email()
        DemandeProfil.objects.filter(pk=demande.pk).update(preuve_expire_le=timezone.now() - timedelta(seconds=1))
        self.assertContains(self.verifier_email(demande, code), "invalide ou expiré")
        for _ in range(3):
            self.assertEqual(self.poster("renvoyer_verification_profil", demande.pk).status_code, 302)
        self.assertEqual(len(mail.outbox), 3)
        nouveau_code = re.search(r": ([A-Za-z0-9_-]{43})", mail.outbox[-1].body)[1]
        self.assertContains(self.verifier_email(demande, code), "invalide ou expiré")
        get_user_model().objects.create_user(username="999", email="nouvelle@example.test")
        self.assertContains(self.verifier_email(demande, nouveau_code), "déjà utilisée")
        self.agent.refresh_from_db()
        self.assertEqual(self.agent.email, "iris@example.test")

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.console.EmailBackend")
    def test_email_simule_sans_code_dans_la_console(self):
        with TemporaryDirectory() as dossier, redirect_stdout(StringIO()) as sortie:
            with override_settings(DISPO_PHOTOS_DIR=Path(dossier) / "photos"):
                reponse = self.poster("changer_email_profil", donnees={
                    "valeur": "nouvelle@example.test", "mot_de_passe": self.definir_mot_de_passe_email(),
                })
                self.assertEqual(reponse.status_code, 302)
            self.assertEqual(sortie.getvalue(), "")
            messages = list((Path(dossier) / "courriels-verification-locaux").glob("*.log"))
            self.assertEqual(len(messages), 1)
            self.assertIn("nouvelle@example.test", messages[0].read_text())

    def test_email_preuve_liee_au_compte_et_a_son_contexte(self):
        demande, code = self.email()
        self.client.force_login(self.autre)
        self.assertEqual(self.verifier_email(demande, code).status_code, 404)
        self.client.force_login(self.agent)
        get_user_model().objects.filter(pk=self.agent.pk).update(email="different@example.test")
        self.assertContains(self.verifier_email(demande, code), "indisponible")

    def test_decision_atomique_si_journal_echoue(self):
        demande = self.creer()
        with patch("planning.services.demandes_profil.journaliser", side_effect=IntegrityError):
            with self.assertRaises(IntegrityError):
                self.decider(demande)
        self.profil.refresh_from_db()
        demande.refresh_from_db()
        self.assertEqual(self.profil.grade, self.grade)
        self.assertEqual(demande.etat, "attente")
        self.assertFalse(JournalAction.objects.filter(action="agent.identite_validee").exists())

    def test_selection_multiple_de_fonctions_atomique(self):
        active = FonctionAgent.objects.create(nom="Active")
        archive = FonctionAgent.objects.create(nom="Archivée", active=False)
        self.profil.fonctions.add(archive)
        self.assertContains(self.ouvrir("demander_profil", "fonction"), "Rechercher")
        reponse = self.poster("demander_profil", "fonction", donnees={
            f"operation_{active.pk}": "attribuer", f"operation_{archive.pk}": "attribuer",
        })
        self.assertContains(reponse, "Sélectionnez un choix valide")
        self.assertFalse(DemandeProfil.objects.exists())
        self.assertEqual(self.ouvrir("demander_profil", "qualification").status_code, 200)


class FonctionsCollectivesTests(BaseMissionQuater, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.client.force_login(self.admin)
        self.a = FonctionAgent.objects.create(nom="Fonction active")
        self.b = FonctionAgent.objects.create(nom="Fonction archivée", active=False)
        self.c = FonctionAgent.objects.create(nom="Autre fonction")
        self.profil.fonctions.add(self.b, self.c)

    def preparer(self, *operations):
        return fonctions_collectives.preparer_lot(auteur_id=self.admin.pk, operations=[
            {"profil_id": self.profil.pk, "competence_id": fonction.pk, "action": action}
            for fonction, action in operations
        ])[0]

    def confirmer(self, identifiant, *, retraits=True):
        return fonctions_collectives.confirmer_previsualisation(
            auteur_id=self.admin.pk, identifiant=identifiant, confirmation=True, confirmation_retraits=retraits,
        )

    def test_lot_mixte_conserve_autres_attributions_confirme_retrait_et_bloque_rejeu(self):
        identifiant = self.preparer((self.a, "attribuer"), (self.b, "retirer"))
        with self.assertRaisesMessage(ValidationError, "spécifiquement"):
            self.confirmer(identifiant, retraits=False)
        bilan = self.confirmer(identifiant)
        self.assertEqual(bilan, {"attributions": 1, "retraits": 1, "inchanges": 0})
        self.assertEqual(set(self.profil.fonctions.values_list("pk", flat=True)), {self.a.pk, self.c.pk})
        self.assertEqual(JournalAction.objects.filter(action__startswith="fonction.").count(), 2)
        with self.assertRaises(ValidationError):
            self.confirmer(identifiant)
        with self.assertRaises(ValidationError):
            self.preparer((self.b, "attribuer"))

    def test_conflit_reference_et_aucune_operation_partielle(self):
        identifiant = self.preparer((self.a, "attribuer"), (self.b, "retirer"))
        self.profil.fonctions.remove(self.b)
        with self.assertRaisesMessage(ValidationError, "données ont changé"):
            self.confirmer(identifiant)
        self.assertFalse(self.profil.fonctions.filter(pk=self.a.pk).exists())
        self.assertTrue(fonctions_collectives.annuler_previsualisation(auteur_id=self.admin.pk, identifiant=identifiant))
        with self.assertRaises(ValidationError):
            self.confirmer(identifiant)

    def test_echec_journal_conserve_le_brouillon_et_le_lot(self):
        identifiant = self.preparer((self.a, "attribuer"), (self.b, "retirer"))
        with patch("planning.services.fonctions.journaliser", side_effect=IntegrityError):
            with self.assertRaises(IntegrityError):
                self.confirmer(identifiant)
        self.assertTrue(PrevisualisationFonctions.objects.filter(identifiant=identifiant).exists())
        self.assertEqual(set(self.profil.fonctions.values_list("pk", flat=True)), {self.b.pk, self.c.pk})

    def test_mode_et_previsualisation_sans_javascript(self):
        page = self.ouvrir("fonctions_collectives")
        self.assertContains(page, self.a.nom)
        self.assertContains(page, self.b.nom)
        self.assertNotContains(page, "data-dates")
        apercu = self.poster("fonctions_collectives", donnees={
            "agents": self.profil.pk, "competence": self.b.pk, "action": "retirer",
        })
        self.assertContains(apercu, "Prévisualisation des fonctions")
        identifiant = apercu.context["identifiant"]
        self.assertEqual(self.poster("confirmer_fonctions_collectives", identifiant, donnees={
            "confirmation": "oui", "confirmation_retraits": "oui",
        }).status_code, 302)
        self.assertFalse(self.profil.fonctions.filter(pk=self.b.pk).exists())

    def test_delegation_qualification_sans_droit_fonctions(self):
        self.accorder(self.autre, "change_competenceagent")
        self.client.force_login(self.autre)
        self.assertEqual(self.ouvrir("qualifications_collectives").status_code, 200)
        reponse = self.ouvrir("qualifications_collectives")
        self.assertNotContains(reponse, reverse("fonctions_collectives"))
        self.assertEqual(self.ouvrir("fonctions_collectives").status_code, 403)
        with self.assertRaises(PermissionDenied):
            fonctions_collectives.preparer_lot(auteur_id=self.autre.pk, operations=[
                {"profil_id": self.profil.pk, "competence_id": self.a.pk, "action": "attribuer"},
            ])
