from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

from .migrations import _declencheurs_import_0020, _declencheurs_matricules_0023
from .models import DemandeProfil, ElementDemandeProfil, JournalAction, ProfilAgent


class MigrationDemandesGroupeesTests(TransactionTestCase):
    ancien = ("planning", "0031_journal_date_idx")
    nouveau = ("planning", "0032_demandes_groupees")

    def setUp(self):
        executant = MigrationExecutor(connection)
        executant.migrate([self.ancien])
        self.addCleanup(self.retablir_schema)
        self.apps_c4 = executant.loader.project_state([self.ancien]).apps
        User = self.apps_c4.get_model("auth", "User")
        self.agent = User.objects.create(username="000104")
        self.responsable = User.objects.create(username="000105")
        self.profil = self.apps_c4.get_model("planning", "ProfilAgent").objects.create(
            utilisateur=self.agent, telephone="0102030405",
        )
        self.demandes = self.apps_c4.get_model("planning", "DemandeProfil")

    def retablir_schema(self):
        executant = MigrationExecutor(connection)
        if self.nouveau not in executant.loader.applied_migrations:
            self.demandes.objects.filter(etat="attente").delete()
        executant.migrate(executant.loader.graph.leaf_nodes("planning"))

    def migrer(self):
        MigrationExecutor(connection).migrate([self.nouveau])

    def demande(self, **champs):
        return self.demandes.objects.create(**{
            "demandeur": self.agent, "profil_origine": self.profil.pk,
            "nature": "nom", "operation": "modifier", "officielle": "Ancien",
            "proposee": "Fictif", "etat": "acceptee", "validateur": self.responsable,
            "commentaire": "Dépôt fictif", "commentaire_decision": "Traitement fictif",
            **champs,
        })

    def test_attente_bloquante_sans_effet(self):
        demande = self.demande(etat="attente", validateur=None)
        with self.assertRaisesMessage(RuntimeError, "1 demande(s) administrative(s) en attente"):
            self.migrer()
        self.assertEqual(self.demandes.objects.get(pk=demande.pk).etat, "attente")
        self.assertNotIn(ElementDemandeProfil._meta.db_table, connection.introspection.table_names())
        self.assertNotIn(self.nouveau, MigrationExecutor(connection).loader.applied_migrations)

    def test_historiques_et_droits_preserves(self):
        historique = [
            self.demande(),
            self.demande(nature="prenom"),
            self.demande(nature="matricule", officielle="000104", proposee="000106", etat="annulee"),
            self.demande(nature="email", officielle="agent@example.test", proposee="autre@example.test"),
            self.demande(nature="grade", officielle=None, proposee=2, libelle_reference="Grade fictif"),
            self.demande(nature="fonction", operation="retirer", reference=9, etat="refusee",
                         officielle=True, proposee=False, libelle_reference="Fonction historique"),
            self.demande(nature="qualification", operation="attribuer", reference=7, etat="annulee",
                         officielle=None, proposee=["2026-01-01", None], libelle_reference="Qualification fictive"),
        ]
        verification = self.demande(nature="email", etat="verification", validateur=None, preuve_email="preuve")
        Journal = self.apps_c4.get_model("planning", "JournalAction")
        trace = Journal.objects.create(
            auteur=self.responsable, action="demande_profil.acceptee",
            type_objet="planning.demandeprofil", objet_id=historique[0].pk,
        )
        Permission = self.apps_c4.get_model("auth", "Permission")
        ContentType = self.apps_c4.get_model("contenttypes", "ContentType")
        type_habilitation, _ = ContentType.objects.get_or_create(app_label="planning", model="profilhabilitation")
        modification, _ = Permission.objects.get_or_create(
            content_type=type_habilitation, codename="modifier_agent",
            defaults={"name": "Modifier les informations administratives"},
        )
        obsolete, _ = Permission.objects.get_or_create(
            content_type_id=modification.content_type_id, codename="traiter_demande_identite",
            defaults={"name": "Ancienne habilitation"},
        )
        groupe = self.apps_c4.get_model("auth", "Group").objects.create(name="Délégation fictive")
        groupe.permissions.add(modification, obsolete)
        self.responsable.user_permissions.add(modification, obsolete)
        self.responsable.groups.add(groupe)

        self.migrer()

        for ancienne in historique:
            with self.subTest(nature=ancienne.nature):
                demande = DemandeProfil.objects.get(pk=ancienne.pk)
                for champ in ("nature", "reference", "operation", "etat", "cree_le", "traite_le", "demandeur_id",
                              "validateur_id", "officielle", "proposee", "commentaire", "commentaire_decision"):
                    self.assertEqual(getattr(demande, champ), getattr(ancienne, champ))
        self.assertEqual(DemandeProfil.objects.get(pk=verification.pk).preuve_email, "preuve")
        self.assertEqual(JournalAction.objects.get(pk=trace.pk).objet_id, historique[0].pk)
        self.assertEqual(ProfilAgent.objects.get(pk=self.profil.pk).telephone, "0102030405")
        # Colonnes de 0032 seulement : 0040 (C6.6) n'est pas encore appliquée à ce stade.
        elements = list(ElementDemandeProfil.objects.only(
            "demande_id", "decision", "bilan", "reserve_pour", "motif",
        ).order_by("demande_id"))
        self.assertEqual([e.demande_id for e in elements], [d.pk for d in historique[-3:]])
        self.assertEqual([e.decision for e in elements], ["accepte", "refuse", ""])
        self.assertTrue(all(e.bilan is None and e.reserve_pour is None for e in elements))
        self.assertEqual(elements[1].motif, historique[-2].commentaire_decision)
        self.assertEqual(list(groupe.permissions.values_list("pk", flat=True)), [modification.pk])
        self.assertEqual(list(self.responsable.user_permissions.values_list("pk", flat=True)), [modification.pk])
        self.assertTrue(self.responsable.groups.filter(pk=groupe.pk).exists())
        self.assertFalse(Permission.objects.filter(pk=obsolete.pk).exists())
        self.assertGreater(self.demande().pk, verification.pk)

        with connection.cursor() as curseur:
            self.assertEqual(curseur.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(curseur.execute("PRAGMA foreign_key_check").fetchall(), [])
            curseur.execute("SELECT COUNT(*) FROM sqlite_schema WHERE name GLOB 'dispo_demande_revision_*'")
            self.assertEqual(curseur.fetchone()[0], 7)
        self.assertFalse(_declencheurs_import_0020.controles(_declencheurs_import_0020.lire_declencheurs(connection)))
        self.assertFalse(_declencheurs_matricules_0023.anomalies(
            _declencheurs_matricules_0023.lire_declencheurs(connection),
        ))
