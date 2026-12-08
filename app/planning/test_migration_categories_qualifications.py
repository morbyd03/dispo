from datetime import date

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

from . import catalogue_habilitations as cat
from .autorisations import GROUPE_ADMINISTRATEURS, a_habilitation
from .migrations import _declencheurs_import_0020, _declencheurs_matricules_0023
from .models import (
    CategorieQualification, Competence, CompetenceAgent, DemandeProfil, JournalAction, ProfilAgent,
    ProfilHabilitation,
)


MIGRATION_0028 = ("planning", "0028_habilitations_dispo")
MIGRATION_0029 = ("planning", "0029_categories_qualifications")


def lire_protections_sql():
    with connection.cursor() as curseur:
        curseur.execute(
            "SELECT name, sql FROM sqlite_schema WHERE type = 'trigger' OR name = 'dispo_unique_email'"
        )
        return dict(curseur.fetchall())


class MigrationCategoriesQualificationsTests(TransactionTestCase):
    def test_migration_depuis_0028_preserve_donnees_et_protections(self):
        executant = MigrationExecutor(connection)
        executant.migrate([MIGRATION_0028])
        applications = executant.loader.project_state([MIGRATION_0028]).apps
        try:
            protections = lire_protections_sql()
            Qualification = applications.get_model("planning", "Competence")
            Attribution = applications.get_model("planning", "CompetenceAgent")
            Demande = applications.get_model("planning", "DemandeProfil")
            Journal = applications.get_model("planning", "JournalAction")
            Comptes = applications.get_model("auth", "User").objects
            Groupes = applications.get_model("auth", "Group").objects
            admin = Comptes.create(username="admin-fictif", email="admin@example.test")
            agent = Comptes.create(username="00142", email="agent@example.test")
            groupe_admin, _ = Groupes.get_or_create(name=GROUPE_ADMINISTRATEURS)
            groupe_admin.user_set.add(admin)
            profil = applications.get_model("planning", "ProfilAgent").objects.create(
                utilisateur=agent, telephone="0102030405",
            )
            type_profil, _ = applications.get_model("contenttypes", "ContentType").objects.get_or_create(
                app_label="planning", model="profilhabilitation",
            )
            droits, _ = applications.get_model("auth", "Permission").objects.get_or_create(
                content_type=type_profil, codename="administrer_qualifications",
                defaults={"name": "Administrer les qualifications"},
            )
            groupe = Groupes.create(name="Référentiel fictif")
            groupe.permissions.add(droits)
            groupe.user_set.add(agent)
            profil_droits = applications.get_model("planning", "ProfilHabilitation").objects.create(
                groupe=groupe, nom="Référentiel fictif",
            )
            donnees = (
                ("hist-a", "  Équipe   mobile ", True),
                ("hist-b", "éQUIPE\u00a0MOBILE", False),
                ("hist-c", "Equipe mobile", True),
                ("hist-d", "Équipe mobile terrain", False),
                ("hist-e", "  \t\n ", True),
                ("hist-f", "", False),
            )
            anciennes = [
                Qualification.objects.create(
                    code=code, nom=f"Qualification {code}", categorie=texte, active=active, description="Description",
                )
                for code, texte, active in donnees
            ]
            attributions = [
                Attribution.objects.create(
                    competence=qualification, profil=profil, valide_par=admin,
                    date_validation=date(2025, 1, 1), date_expiration=date(2027, 1, 1),
                )
                for qualification in anciennes
            ]
            demandes = [
                Demande.objects.create(
                    demandeur=agent, profil_origine=profil.pk, nature="qualification", operation="modifier",
                    reference=qualification.pk, libelle_reference=qualification.nom,
                    officielle=["2025-01-01", "2027-01-01"], proposee=[None, None],
                    etat=etat, validateur=admin if etat == "acceptee" else None,
                )
                for qualification, etat in zip(anciennes, ("attente", "acceptee"))
            ]
            details = {"changements": {"categorie": {"avant": "Historique", "apres": "  Équipe   mobile "}}}
            trace = Journal.objects.create(
                auteur=admin, action="referentiel.qualifications.modifier",
                type_objet="planning.competence", objet_id=anciennes[0].pk, details=details,
            )
            MigrationExecutor(connection).migrate([MIGRATION_0029])

            categorie = CategorieQualification.objects.get(nom="Équipe mobile")
            self.assertEqual((categorie.ordre, categorie.active), (0, True))
            self.assertEqual(categorie.qualifications.count(), 2)
            for ancienne, libelle in zip(
                anciennes, ("Équipe mobile", "Équipe mobile", "Equipe mobile", "Équipe mobile terrain", None, None),
            ):
                with self.subTest(qualification=ancienne.code):
                    nouvelle = Competence.objects.select_related("categorie").get(pk=ancienne.pk)
                    self.assertEqual(
                        (nouvelle.code, nouvelle.nom, nouvelle.description, nouvelle.active, nouvelle.version),
                        (ancienne.code, ancienne.nom, ancienne.description, ancienne.active, ancienne.version),
                    )
                    self.assertEqual(nouvelle.categorie.nom if nouvelle.categorie else None, libelle)

            for ancienne in attributions:
                nouvelle = CompetenceAgent.objects.get(pk=ancienne.pk)
                self.assertEqual(
                    (nouvelle.competence_id, nouvelle.profil_id, nouvelle.valide_par_id,
                     nouvelle.date_validation, nouvelle.date_expiration),
                    (ancienne.competence_id, ancienne.profil_id, ancienne.valide_par_id,
                     ancienne.date_validation, ancienne.date_expiration),
                )
            for ancienne in demandes:
                nouvelle = DemandeProfil.objects.get(pk=ancienne.pk)
                self.assertEqual(
                    (nouvelle.reference, nouvelle.libelle_reference, nouvelle.etat, nouvelle.validateur_id,
                     nouvelle.officielle, nouvelle.proposee),
                    (ancienne.reference, ancienne.libelle_reference, ancienne.etat, ancienne.validateur_id,
                     ancienne.officielle, ancienne.proposee),
                )

            profil_courant = ProfilAgent.objects.get(pk=profil.pk)
            self.assertEqual((profil_courant.utilisateur.username, profil_courant.telephone), ("00142", "0102030405"))
            self.assertEqual(JournalAction.objects.get(pk=trace.pk).details, details)
            self.assertEqual(ProfilHabilitation.objects.get(pk=profil_droits.pk).revision, profil_droits.revision)
            self.assertTrue(a_habilitation(profil_courant.utilisateur, "planning.administrer_qualifications"))
            self.assertFalse(a_habilitation(profil_courant.utilisateur, cat.REFERENTIELS["categoriequalification"]))
            self.assertTrue(a_habilitation(
                type(profil_courant.utilisateur).objects.get(pk=admin.pk), cat.REFERENTIELS["categoriequalification"],
            ))

            self.assertEqual(lire_protections_sql(), protections)
            self.assertIn("dispo_unique_email", protections)
            declencheurs = _declencheurs_import_0020.lire_declencheurs(connection)
            matricules = _declencheurs_matricules_0023.lire_declencheurs(connection)
            self.assertEqual(len(declencheurs) + len(matricules), 9)
            self.assertFalse(_declencheurs_import_0020.controles(declencheurs))
            self.assertFalse(_declencheurs_matricules_0023.anomalies(matricules))
            with connection.cursor() as curseur:
                curseur.execute("PRAGMA integrity_check")
                self.assertEqual(curseur.fetchall(), [("ok",)])
                curseur.execute("PRAGMA foreign_key_check")
                self.assertEqual(curseur.fetchall(), [])
        finally:
            # L’attente doit survivre à 0029. La transition 0032 exige
            # qu’elle soit clôturée, même dans cette base de test.
            Demande = applications.get_model("planning", "DemandeProfil")
            Demande.objects.filter(demandeur__username="00142", etat="attente").update(etat="annulee")
            executant = MigrationExecutor(connection)
            executant.migrate(executant.loader.graph.leaf_nodes("planning"))
