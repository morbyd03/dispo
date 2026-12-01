from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

from . import catalogue_habilitations as cat
from .autorisations import GROUPE_ADMINISTRATEURS, a_habilitation, provenance_habilitations
from .migrations import _declencheurs_import_0020, _declencheurs_matricules_0023
from .models import DemandeProfil, ProfilAgent, SecuriteCompte


class MigrationHabilitationsTests(TransactionTestCase):
    def test_migration_depuis_0027_conserve_profils_et_delegations_sans_elevation(self):
        ancien = ("planning", "0027_profil_demandes_fonctions")
        executant = MigrationExecutor(connection)
        executant.migrate([ancien])
        applications = executant.loader.project_state([ancien]).apps
        User = applications.get_model("auth", "User")
        Groupe = applications.get_model("auth", "Group")
        Permission = applications.get_model("auth", "Permission")
        Profil = applications.get_model("planning", "ProfilAgent")
        Journal = applications.get_model("planning", "JournalAction")
        Demande = applications.get_model("planning", "DemandeProfil")
        try:
            admin = User.objects.create(username="admin-fictif")
            qual = User.objects.create(username="qualification-fictive")
            inconnu = User.objects.create(username="ancien-staff")
            groupe, _ = Groupe.objects.get_or_create(name=GROUPE_ADMINISTRATEURS)
            groupe.user_set.add(admin)
            mixte = Groupe.objects.create(name="Délégation historique")
            mixte.user_set.add(qual)
            technique = Permission.objects.get(content_type__app_label="auth", codename="change_user")
            direct = Permission.objects.get(content_type__app_label="planning", codename="add_competenceagent")
            collectif = Permission.objects.get(content_type__app_label="planning", codename="change_competenceagent")
            mixte.permissions.add(technique, collectif)
            qual.user_permissions.add(direct)
            inconnu.user_permissions.add(technique)
            profil = Profil.objects.create(utilisateur=qual, photo="photo-test.jpeg", telephone="0123456789")
            demandes = [
                Demande.objects.create(
                    demandeur=qual, profil_origine=profil.pk, nature="email", operation="modifier",
                    reference=index, etat=etat, proposee="fictive@example.test",
                    validateur=admin if etat == "acceptee" else None,
                    preuve_email="preuve-historique" if etat == "verification" else "",
                    contexte_email="contexte-historique" if etat != "acceptee" else "",
                )
                for index, etat in enumerate(("verification", "attente", "acceptee"))
            ]
            Journal.objects.create(
                auteur=admin, action="agent.definir_mot_de_passe",
                type_objet="planning.profilagent", objet_id=profil.pk,
            )
        finally:
            executant = MigrationExecutor(connection)
            executant.migrate(executant.loader.graph.leaf_nodes("planning"))

        qual = ProfilAgent.objects.get(pk=profil.pk).utilisateur
        admin = type(qual).objects.get(pk=admin.pk)
        inconnu = type(qual).objects.get(pk=inconnu.pk)
        self.assertEqual(ProfilAgent.objects.get(pk=profil.pk).photo, "photo-test.jpeg")
        self.assertEqual(provenance_habilitations(qual)[cat.QUALIFICATION_AJOUT], ["Habilitation individuelle"])
        self.assertEqual(provenance_habilitations(qual)[cat.QUALIFICATION_DATES], ["Délégation historique"])
        self.assertTrue(a_habilitation(qual, cat.DEMANDE_QUALIFICATION))
        self.assertFalse(a_habilitation(qual, cat.MODIFIER))
        self.assertTrue(qual.groups.filter(name=mixte.name, permissions=technique.pk).exists())
        self.assertEqual(provenance_habilitations(inconnu), {})
        self.assertTrue(a_habilitation(admin, cat.EXPORT))
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=qual).mot_de_passe_administre)

        for ancienne in demandes[:2]:
            demande = DemandeProfil.objects.get(pk=ancienne.pk)
            self.assertEqual(demande.etat, "obsolete")
            self.assertIn("recommencez depuis Mon profil", demande.commentaire_decision)
            self.assertFalse(demande.preuve_email or demande.contexte_email)
            self.assertIsNone(demande.preuve_expire_le)
        historique = DemandeProfil.objects.get(pk=demandes[-1].pk)
        self.assertEqual((historique.etat, historique.validateur_id), ("acceptee", admin.pk))

        declencheurs = _declencheurs_import_0020.lire_declencheurs(connection)
        matricules = _declencheurs_matricules_0023.lire_declencheurs(connection)
        self.assertFalse(_declencheurs_import_0020.controles(declencheurs))
        self.assertFalse(_declencheurs_matricules_0023.anomalies(matricules))
        self.assertEqual(len(declencheurs) + len(matricules), 9)
        with connection.cursor() as curseur:
            curseur.execute("PRAGMA index_list(auth_user)")
            self.assertIn("dispo_unique_email", {ligne[1] for ligne in curseur.fetchall()})
