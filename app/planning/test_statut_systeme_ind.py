from uuid import uuid4

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from .forms import DisponibiliteForm
from .migrations import _declencheurs_disponibilites_0035 as protection_dispo
from .migrations import _protection_ind_0036 as protection_ind
from .models import Disponibilite, JournalAction, StatutDisponibilite
from .services.statuts_disponibilite import appliquer_operation_statut, enregistrer_statut
from .test_ecritures_disponibilites import creer_profil
from .test_statuts_disponibilite import instant


class SystemeIndTests(TestCase):
    def setUp(self):
        self.ind = StatutDisponibilite.objects.get(code="IND")
        self.autre = StatutDisponibilite.objects.create(code="EXEMPL", libelle="Exemple", couleur="#123456")

    def test_installation_et_formulaire_classique(self):
        self.assertEqual(StatutDisponibilite.objects.filter(code__iexact="ind").count(), 1)
        self.assertEqual(self.ind.libelle, "Indisponible")
        self.assertTrue(self.ind.est_systeme)
        self.assertTrue(self.ind.actif)
        self.assertFalse(self.ind.mobilisable)
        champ = DisponibiliteForm()["statut"]
        self.assertIsNone(champ.value())
        self.assertIn(self.ind, champ.field.queryset)

    def test_sql_immuable_y_compris_remplacements_et_ecritures_groupees(self):
        table = protection_ind.TABLE
        base = StatutDisponibilite.objects.filter(pk=self.ind.pk)
        for modification in (
            {"code": "ind"}, {"libelle": "Autre"}, {"actif": False}, {"mobilisable": True},
            {"description": "Autre"}, {"priorite": 2}, {"id": 9999}, {"couleur": "#224466"},
            {"couleur": "invalide", "version": uuid4()},
        ):
            with self.subTest(modification=modification), self.assertRaises(IntegrityError), transaction.atomic():
                base.update(**modification)
        with self.assertRaises(IntegrityError), transaction.atomic():
            StatutDisponibilite.objects.filter(pk__in=[self.ind.pk, self.autre.pk]).update(actif=False)
        self.autre.refresh_from_db()
        self.assertTrue(self.autre.actif)

        remplacements = (
            (f"DELETE FROM {table} WHERE id = %s", [self.ind.pk]),
            (f"UPDATE OR REPLACE {table} SET code = 'iNd' WHERE id = %s", [self.autre.pk]),
            (f"UPDATE OR REPLACE {table} SET rowid = %s WHERE id = %s", [self.ind.pk, self.autre.pk]),
            (f"INSERT OR REPLACE INTO {table} SELECT * FROM {table} WHERE id = %s", [self.ind.pk]),
            (f"""INSERT OR REPLACE INTO {table}
                (code, libelle, description, couleur, mobilisable, actif, version)
                VALUES ('ind', 'Autre', '', '#808080', 0, 1, %s)""", [uuid4().hex]),
        )
        for sql, params in remplacements:
            with self.subTest(sql=sql), self.assertRaises(IntegrityError), transaction.atomic():
                with connection.cursor() as curseur:
                    curseur.execute(sql, params)
        self.ind.refresh_from_db()
        self.assertTrue(self.ind.est_systeme)
        self.assertEqual(StatutDisponibilite.objects.filter(code__iexact="IND").get().pk, self.ind.pk)
        self.assertTrue(StatutDisponibilite.objects.filter(pk=self.autre.pk).exists())


class CatalogueIndTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.administrateur = get_user_model().objects.create_superuser(username="admin-ind")
        cls.profil = creer_profil("agent-ind")
        cls.agent = cls.profil.utilisateur

    def test_catalogue_protege_et_couleur_versionnee_journalisee(self):
        self.client.force_login(self.administrateur)
        ind = StatutDisponibilite.objects.get(code="IND")
        url = reverse("modifier_statut_disponibilite", args=[ind.pk])
        version = ind.version
        champs = {"version": version, "couleur": "#224466"}
        self.assertContains(self.client.get(url, secure=True), "Modifier la couleur · IND")
        liste = self.client.get(reverse("liste_statuts_disponibilite"), secure=True)
        for operation in ("archiver", "reactiver", "supprimer"):
            action = reverse("operation_statut_disponibilite", args=[ind.pk, operation])
            self.assertNotContains(liste, action)
            self.assertEqual(self.client.get(action, secure=True).status_code, 403)
            self.assertEqual(self.client.post(action, {"version": version, "confirmer": True}, secure=True).status_code, 403)
            with self.assertRaises(ValidationError):
                appliquer_operation_statut(auteur_id=self.administrateur.pk, statut_id=ind.pk,
                                          version=version, operation=operation, confirmer=True)
        self.assertContains(self.client.post(url, {**champs, "actif": "0"}, secure=True), "Seule la couleur")
        with self.assertRaises(ValidationError):
            enregistrer_statut(auteur_id=self.administrateur.pk, statut_id=ind.pk, version=version,
                               donnees={"couleur": "#224466", "mobilisable": True})
        Disponibilite.objects.create(profil=self.profil, statut=ind, debut=instant(5), fin=instant(5, 1))
        self.assertContains(self.client.post(url, champs, secure=True), "Confirmez l’application")
        self.assertEqual(self.client.post(url, {**champs, "confirmer": True}, secure=True).status_code, 302)
        ind.refresh_from_db()
        self.assertEqual(ind.couleur, "#224466")
        self.assertNotEqual(ind.version, version)
        self.assertTrue(ind.deja_utilise)
        journal = JournalAction.objects.get(action="statut_disponibilite.modifier")
        self.assertEqual(set(journal.details["changements"]), {"couleur"})
        self.assertEqual(self.client.post(url, {**champs, "confirmer": True}, secure=True).status_code, 409)

    def test_calendrier_ind_explicite_et_jour_non_renseigne(self):
        ind = StatutDisponibilite.objects.get(code="IND")
        Disponibilite.objects.create(profil=self.profil, statut=ind, debut=instant(5), fin=instant(5, 2))
        self.client.force_login(self.agent)
        page = self.client.get(reverse("mes_disponibilites"), {"date": "2027-01-05", "vue": "mois"}, secure=True)
        self.assertContains(page, "IND, Indisponible")
        self.assertContains(page, "Partiellement renseigné")
        self.assertContains(page, "Non renseigné")


class MigrationIndTests(TransactionTestCase):
    ancienne = [("planning", "0035_ecritures_disponibilites")]
    nouvelle = [("planning", "0036_statut_systeme_ind")]

    def setUp(self):
        executant = MigrationExecutor(connection)
        executant.migrate(self.ancienne)
        self.statuts = executant.loader.project_state(self.ancienne).apps.get_model("planning", "StatutDisponibilite").objects
        def restaurer_schema():
            courant = MigrationExecutor(connection)
            courant.migrate(courant.loader.graph.leaf_nodes("planning"))

        self.addCleanup(restaurer_schema)

    def test_reduction_de_longueur_conserve_les_donnees_et_les_declencheurs(self):
        MigrationExecutor(connection).migrate(self.nouvelle)
        # Ce code long représente une ligne existante avant 0037.
        historique = self.statuts.create(code="INDISPO", libelle="Historique", couleur="#808080", mobilisable=False)
        profil = creer_profil("recette-code-statut")
        declaration = Disponibilite.objects.create(
            profil=profil, statut_id=historique.pk, debut=instant(5), fin=instant(5, 2),
        )
        ind = self.statuts.get(code="IND")
        cible = [("planning", "0037_longueur_code_statut_disponibilite")]
        MigrationExecutor(connection).migrate(cible)
        declaration.refresh_from_db()
        self.assertEqual(declaration.statut_id, historique.pk)
        self.assertEqual(declaration.statut.code, historique.code)
        self.assertEqual(StatutDisponibilite.objects.get(code="IND").pk, ind.pk)
        with connection.cursor() as curseur:
            curseur.execute("PRAGMA table_info(planning_statutdisponibilite)")
            self.assertEqual({colonne[1]: colonne[2] for colonne in curseur.fetchall()}["code"], "varchar(6)")
            self.assertEqual(curseur.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(curseur.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertEqual(protection_dispo.lire_declencheurs(connection), set(protection_dispo.NOMS))
        self.assertEqual(protection_ind.lire_declencheurs(connection), set(protection_ind.NOMS))
        with self.assertRaisesRegex(IntegrityError, "IND est protege"), transaction.atomic():
            StatutDisponibilite.objects.filter(pk=ind.pk).update(actif=False)
        with self.assertRaisesRegex(IntegrityError, "IND est protege"), transaction.atomic():
            StatutDisponibilite.objects.filter(pk=ind.pk).delete()
        with self.assertRaisesRegex(IntegrityError, "Chevauchement"), transaction.atomic():
            Disponibilite.objects.create(profil=profil, statut_id=ind.pk, debut=instant(5, 1), fin=instant(5, 3))

    def test_reprise_preserve_statuts_declarations_et_declencheurs(self):
        profil = creer_profil("recette-ind")
        historiques = [
            self.statuts.update_or_create(code=code, defaults={
                "libelle": "Historique", "couleur": "#315390", "actif": actif, "mobilisable": False,
            })[0] for code, actif in (("INDISPO", True), ("INDISP", False))
        ]
        for n, statut in enumerate(historiques, start=1):
            Disponibilite.objects.create(profil=profil, statut_id=statut.pk, debut=instant(n), fin=instant(n, 2))
        statuts_avant = list(self.statuts.order_by("pk").values())
        declarations = list(Disponibilite.objects.order_by("pk").values())
        MigrationExecutor(connection).migrate(self.nouvelle)
        with connection.schema_editor() as editeur:
            editeur._remake_table(StatutDisponibilite)
        self.assertEqual(list(StatutDisponibilite.objects.exclude(code="IND").order_by("pk").values()), statuts_avant)
        self.assertEqual(list(Disponibilite.objects.order_by("pk").values()), declarations)
        self.assertEqual(protection_dispo.lire_declencheurs(connection), set(protection_dispo.NOMS))
        self.assertEqual(protection_ind.lire_declencheurs(connection), set(protection_ind.NOMS))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Disponibilite.objects.create(
                profil=profil, statut_id=historiques[0].pk, debut=instant(1, 1), fin=instant(1, 3),
            )

    def test_collision_sans_reprise_partielle(self):
        profil = creer_profil("collision-ind")
        for code in ("IND", "ind", "InD"):
            with self.subTest(code=code):
                collision = self.statuts.create(code=code, libelle="Indisponible", couleur="#808080", mobilisable=False)
                declaration = Disponibilite.objects.create(
                    profil=profil, statut_id=collision.pk, debut=instant(1), fin=instant(1, 1),
                )
                avant = self.statuts.values().get(pk=collision.pk)
                with self.assertRaisesRegex(RuntimeError, "occupe le code réservé IND"):
                    MigrationExecutor(connection).migrate(self.nouvelle)
                self.assertEqual(self.statuts.values().get(pk=collision.pk), avant)
                self.assertTrue(Disponibilite.objects.filter(pk=declaration.pk, statut_id=collision.pk).exists())
                self.assertFalse(protection_ind.lire_declencheurs(connection))
                self.assertEqual(protection_dispo.lire_declencheurs(connection), set(protection_dispo.NOMS))
                self.assertNotIn(self.nouvelle[0], MigrationExecutor(connection).loader.applied_migrations)
                declaration.delete()
                collision.delete()
