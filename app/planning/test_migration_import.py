from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.checks import run_checks
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import DatabaseError, IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

from .migrations import _declencheurs_import_0020 as protection
from .migrations import _declencheurs_matricules_0023 as protection_matricules
from .models import Grade, ImportAgentTemporaire, SecuriteCompte
from .services.import_agents import preparer_confirmation_import, verifier_confirmation_import


class MigrationProtectionImportTests(TransactionTestCase):
    ancien = ("planning", "0019_imports_temporaires")

    def test_aller_retour_migration(self):
        MigrationExecutor(connection).migrate([self.ancien])
        try:
            self.assertFalse(protection.lire_declencheurs(connection))
            with connection.cursor() as curseur:
                champs = connection.introspection.get_table_description(curseur, "planning_securitecompte")
            self.assertNotIn("generation_import", {champ.name for champ in champs})
        finally:
            executant = MigrationExecutor(connection)
            executant.migrate(executant.loader.graph.leaf_nodes("planning"))
        self.assertFalse(protection.controles(protection.lire_declencheurs(connection)))

    def test_reconstruction_et_revocation(self):
        modele = get_user_model()
        auteur = modele.objects.create(username="technique", is_superuser=True)
        Grade.objects.get_or_create(code="G", defaults={"nom": "Grade fictif"})
        arguments = {
            "utilisateur_id": auteur.pk,
            "contenu": b"matricule;nom;prenom;grade;email\n001;Martin;Jean;G;j@example.test\n",
        }
        jeton = preparer_confirmation_import(**arguments)["jeton"]
        # Reconstruire auth_user seul, sans demander à Django de créer ses
        # tables M2M implicites dans le cadre de cette opération de test.
        etat = MigrationExecutor(connection).loader.project_state()
        for champ in ("groups", "user_permissions"):
            etat.remove_field("auth", "user", champ)
        tables = [
            etat.apps.get_model("auth", "User"), modele.groups.through,
            modele.user_permissions.through, Group.permissions.through,
            SecuriteCompte, ImportAgentTemporaire,
        ]
        # Isoler la reconstruction de test, y compris l'index d'e-mail 0015
        # que l'état historique du modèle natif User ne déclare pas.
        with connection.constraint_checks_disabled(), transaction.atomic():
            for table in tables:
                with self.subTest(table=table._meta.db_table), connection.schema_editor() as editeur:
                    editeur._remake_table(table)
                    self.assertFalse(protection.controles(protection.lire_declencheurs(connection)))
                    self.assertFalse(protection_matricules.anomalies(
                        protection_matricules.lire_declencheurs(connection),
                    ))
            verifier_confirmation_import(**arguments, jeton=jeton)
            for actif in (False, True):
                modele.objects.filter(pk=auteur.pk).update(is_active=actif)
            with self.assertRaisesMessage(ValidationError, "révoquée"):
                verifier_confirmation_import(**arguments, jeton=jeton)
            transaction.set_rollback(True)

    def test_detection_et_refus_d_une_protection_alteree(self):
        auteur = get_user_model().objects.create(username="technique", is_superuser=True)
        for remplacer in (False, True):
            with self.subTest(remplacer=remplacer), transaction.atomic():
                with connection.cursor() as curseur:
                    curseur.execute("DROP TRIGGER dispo_import_compte")
                    if remplacer:
                        curseur.execute("CREATE TRIGGER dispo_import_compte AFTER UPDATE ON auth_user "
                                        "BEGIN SELECT 1; END")
                erreurs = run_checks(databases=["default"])
                self.assertIn("planning.E001", {erreur.id for erreur in erreurs})
                with self.assertRaisesMessage(ValidationError, "Protection des confirmations indisponible"):
                    preparer_confirmation_import(contenu=b"", utilisateur_id=auteur.pk)
                transaction.set_rollback(True)

    def test_reconstruction_refuse_la_disparition_totale(self):
        with connection.schema_editor() as editeur:
            protection.retirer(editeur.execute)
            try:
                with self.assertRaisesMessage(DatabaseError, "Déclencheurs de révocation des imports absents"):
                    editeur._remake_table(SecuriteCompte)
            finally:
                protection.creer(editeur.execute)


class MigrationUniciteMatriculesTests(TransactionTestCase):
    def test_migration_preserve_les_collisions_historiques_et_bloque_les_nouvelles(self):
        utilisateur = get_user_model()
        MigrationExecutor(connection).migrate([("planning", "0022_securite_authentification")])
        try:
            premier = utilisateur.objects.create(username="0002")
            second = utilisateur.objects.create(username="2", is_active=False)
        finally:
            executant = MigrationExecutor(connection)
            executant.migrate(executant.loader.graph.leaf_nodes("planning"))

        self.assertCountEqual(
            utilisateur.objects.values_list("pk", "username"),
            [(premier.pk, "0002"), (second.pk, "2")],
        )
        premier.first_name = "Agent"
        premier.save()
        with self.assertRaisesMessage(IntegrityError, "Matricule numérique déjà utilisé"):
            call_command("createsuperuser", username="002", email="technique@example.test", interactive=False)
        with self.assertRaisesMessage(IntegrityError, "Matricule numérique déjà utilisé"):
            utilisateur.objects.filter(pk=second.pk).update(username="02")
        utilisateur.objects.filter(pk=second.pk).update(username="0003")
        self.assertEqual(utilisateur.objects.get(pk=second.pk).username, "0003")
