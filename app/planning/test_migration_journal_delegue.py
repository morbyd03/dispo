from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

from .autorisations import GROUPE_ADMINISTRATEURS
from .migrations import _declencheurs_demandes_0032, _declencheurs_import_0020, _declencheurs_matricules_0023


class MigrationJournalDelegueTests(TransactionTestCase):
    ancien = ("planning", "0032_demandes_groupees")
    nouveau = ("planning", "0033_consulter_journal_actions")

    def test_migration_additive_sans_attribution_ni_modification_du_journal(self):
        executant = MigrationExecutor(connection)
        executant.migrate([self.ancien])
        # Retour au dernier schéma, pour les tests suivants sur la même base.
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(
            MigrationExecutor(connection).loader.graph.leaf_nodes("planning")))
        apps = executant.loader.project_state([self.ancien]).apps
        User = apps.get_model("auth", "User")
        Groupe = apps.get_model("auth", "Group")
        Permission = apps.get_model("auth", "Permission")
        ContentType = apps.get_model("contenttypes", "ContentType")
        Journal = apps.get_model("planning", "JournalAction")
        Securite = apps.get_model("planning", "SecuriteCompte")
        agent = User.objects.create(username="000104")
        reserve, _ = Groupe.objects.get_or_create(name=GROUPE_ADMINISTRATEURS)
        agent.groups.add(reserve)
        type_contenu, _ = ContentType.objects.get_or_create(app_label="planning", model="profilhabilitation")
        autre_droit, _ = Permission.objects.get_or_create(content_type=type_contenu, codename="modifier_agent",
                                                           defaults={"name": "Modifier"})
        agent.user_permissions.add(autre_droit)
        securite = Securite.objects.create(utilisateur=agent)
        trace = Journal.objects.create(auteur=agent, action="agent.modifier", type_objet="auth.user",
                                       objet_id=agent.pk, details={"champs": ["grade"]})
        nombre_permissions = Permission.objects.count()
        MigrationExecutor(connection).migrate([self.nouveau])

        droit = Permission.objects.get(content_type=type_contenu, codename="consulter_journal_actions")
        self.assertEqual(Permission.objects.count(), nombre_permissions + 1)
        self.assertEqual(list(agent.user_permissions.all()), [autre_droit])
        self.assertFalse(droit.group_set.exists() or droit.user_set.exists())
        self.assertFalse(reserve.permissions.exists())
        self.assertEqual(Securite.objects.get(pk=securite.pk).generation_import, securite.generation_import)
        self.assertEqual(Journal.objects.get(pk=trace.pk).details, trace.details)
        self.assertFalse(_declencheurs_demandes_0032.anomalies(connection))
        self.assertFalse(_declencheurs_import_0020.controles(_declencheurs_import_0020.lire_declencheurs(connection)))
        self.assertFalse(_declencheurs_matricules_0023.anomalies(_declencheurs_matricules_0023.lire_declencheurs(connection)))
        with connection.cursor() as curseur:
            self.assertEqual(curseur.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(curseur.execute("PRAGMA foreign_key_check").fetchall(), [])
