import csv
import io

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Competence, Grade
from .services.import_agents import (
    lire_csv_agents, preparer_confirmation_import, verifier_confirmation_import,
)
from .services.securite import revoquer_acces_compte


class FinalisationImportTests(TestCase):
    def setUp(self):
        self.auteur = get_user_model().objects.create(username="admin", is_superuser=True)
        self.contenu = (
            b"matricule;nom;prenom;grade;email;cod1\n"
            b"000123;Martin;Jean;SAP1;jean@example.test;1\n"
        )

    def preparer(self):
        return preparer_confirmation_import(contenu=self.contenu, utilisateur_id=self.auteur.pk)

    def verifier(self, jeton):
        return verifier_confirmation_import(
            contenu=self.contenu, utilisateur_id=self.auteur.pk, jeton=jeton,
        )

    def test_csv_guillemets_et_multiligne(self):
        for separateur in (";", ","):
            fichier = io.StringIO(newline="")
            redacteur = csv.writer(fichier, delimiter=separateur)
            redacteur.writerow(["matricule", "nom", "prenom", "grade", "email"])
            nom = 'Du "Lac"\nMartin'
            redacteur.writerow(["001", nom, "Jean", "SAP1", "jean@example.test"])
            self.assertEqual(lire_csv_agents(fichier.getvalue().encode())["lignes"][0]["donnees"]["nom"], nom)

    def test_retrait_et_retablissement(self):
        for champ in ("is_active", "is_superuser"):
            jeton = self.preparer()["jeton"]
            for valeur in (False, True):
                get_user_model().objects.filter(pk=self.auteur.pk).update(**{champ: valeur})
            with self.assertRaises(ValidationError):
                self.verifier(jeton)

    def test_revocation_directe(self):
        jeton = self.preparer()["jeton"]
        revoquer_acces_compte(self.auteur.pk)
        with self.assertRaises(ValidationError):
            self.verifier(jeton)

    def test_mot_de_passe_et_delegation(self):
        from django.contrib.auth.models import Permission
        jeton = self.preparer()["jeton"]
        self.auteur.set_password("Mot-fictif-123")
        self.auteur.save(update_fields=["password"])
        with self.assertRaises(ValidationError):
            self.verifier(jeton)
        jeton = self.preparer()["jeton"]
        droit = Permission.objects.get(codename="add_competenceagent")
        self.auteur.user_permissions.add(droit)
        self.auteur.user_permissions.remove(droit)
        with self.assertRaises(ValidationError):
            self.verifier(jeton)

    def test_referentiels_presentes(self):
        for modele, code in ((Grade, "SAP1"), (Competence, "cod1")):
            jeton = self.preparer()["jeton"]
            modele.objects.filter(code=code).update(nom="Libellé corrigé")
            with self.assertRaises(ValidationError):
                self.verifier(jeton)

    def test_renommage_independant(self):
        jeton = self.preparer()["jeton"]
        autre = Grade.objects.create(code="ESSAI", nom="Initial")
        Grade.objects.filter(pk=autre.pk).update(nom="Modifié")
        self.verifier(jeton)

    def test_historique_incomplet(self):
        get_user_model().objects.create(username="000123", email="jean@example.test")
        resultat = self.preparer()
        self.assertIsNone(resultat["jeton"])
        self.assertEqual(resultat["previsualisation"]["erreurs"][0]["ligne"], 2)

    def test_droits_de_groupe_modifies_et_retablis(self):
        from django.contrib.auth.models import Group, Permission
        groupe = Group.objects.create(name="Groupe de test")
        self.auteur.groups.add(groupe)
        jeton = self.preparer()["jeton"]
        droit = Permission.objects.get(codename="add_competenceagent")
        groupe.permissions.add(droit)
        groupe.permissions.remove(droit)
        with self.assertRaises(ValidationError):
            self.verifier(jeton)

    def test_annulation_interdit_aussi_le_service_direct(self):
        from .models import ImportAgentTemporaire
        from .services.imports_temporaires import annuler_import_temporaire, preparer_import_temporaire
        resultat = preparer_import_temporaire(contenu=self.contenu, utilisateur_id=self.auteur.pk)
        jeton = ImportAgentTemporaire.objects.get().jeton
        annuler_import_temporaire(utilisateur_id=self.auteur.pk, identifiant=resultat["identifiant"])
        with self.assertRaises(ValidationError):
            self.verifier(jeton)

    def test_journal_import_minimise(self):
        from .models import JournalAction
        from .services.import_agents import executer_import_agents
        for nom in (b"Martin", b"MARQUEUR-PERSONNEL"):
            self.contenu = self.contenu.replace(b"Martin", nom)
            executer_import_agents(contenu=self.contenu, utilisateur_id=self.auteur.pk,
                                  jeton=self.preparer()["jeton"])
        for action in ("agent.modifier", "agent.importer"):
            details = JournalAction.objects.filter(action=action).first().details
            self.assertEqual(details["changements"], ["nom"])
            self.assertNotIn("MARQUEUR", str(details))

    def test_changement_dans_administration_technique(self):
        from django.urls import reverse
        operateur = get_user_model().objects.create_user(
            username="operateur", is_superuser=True, is_staff=True,
        )
        self.client.force_login(operateur)
        jeton = self.preparer()["jeton"]
        url = reverse("admin:auth_user_change", args=[self.auteur.pk])
        formulaire = self.client.get(url, secure=True).context["adminform"].form
        donnees = {
            "username": self.auteur.username, "is_active": "on",
            "date_joined_0": formulaire.instance.date_joined.strftime("%Y-%m-%d"),
            "date_joined_1": "12:00:00", "_save": "Enregistrer",
        }
        for champ in ({}, {"is_superuser": "on"}):
            reponse = self.client.post(url, {**donnees, **champ}, secure=True)
            self.assertEqual(reponse.status_code, 302)
        self.auteur.refresh_from_db()
        self.assertTrue(self.auteur.is_superuser)
        with self.assertRaises(ValidationError):
            self.verifier(jeton)
