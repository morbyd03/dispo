from concurrent.futures import ThreadPoolExecutor
from datetime import date
from io import StringIO
from pathlib import Path
from threading import Event
from unittest import skipUnless
from unittest.mock import patch
from xml.etree import ElementTree

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import IntegrityError, OperationalError, connection, connections, transaction
from django.db.migrations.executor import MigrationExecutor
from django.templatetags.static import static
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse

from .autorisations import GROUPE_ADMINISTRATEURS
from .galons import GALONS
from .models import Competence, CompetenceAgent, FonctionAgent, Grade, JournalAction, ProfilAgent
from .qualifications import possede_competence
from .services.agents import creer_agent, modifier_agent
from .services.import_agents import (
    executer_import_agents, preparer_confirmation_import, previsualiser_import_agents,
)
from .services.qualifications_collectives import (
    confirmer_previsualisation, preparer_lot,
)
from .services.referentiels_agents import appliquer_operation, enregistrer_element


class ReferentielsAgentsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        comptes = get_user_model().objects
        cls.racine = comptes.create_superuser(username="racine", email="racine@example.test")
        cls.admin = comptes.create_user(username="admin-dispo")
        cls.delegue = comptes.create_user(username="delegue")
        cls.agent = comptes.create_user(username="000128", email="agent@example.test")
        cls.grade = Grade.objects.get(code="SAP1")
        cls.profil = ProfilAgent.objects.create(utilisateur=cls.agent, grade=cls.grade)
        call_command("initialiser_dispo", stdout=StringIO())
        cls.admin.groups.add(Group.objects.get(name=GROUPE_ADMINISTRATEURS))
        cls.delegue.user_permissions.add(*Permission.objects.filter(
            codename__in=["consulter_qualifications_agents", "add_competenceagent"],
        ))

    def setUp(self):
        self.client.force_login(self.admin)

    def enregistrer(self, catalogue, donnees, objet=None, confirmer=False):
        return enregistrer_element(
            auteur_id=self.admin.pk, catalogue=catalogue, donnees=donnees, confirmer=confirmer,
            pk=objet.pk if objet else None, version=objet.version if objet else None,
        )

    def operation(self, catalogue, objet, operation, confirmer=True):
        return appliquer_operation(
            auteur_id=self.admin.pk, catalogue=catalogue, pk=objet.pk, version=objet.version,
            operation=operation, confirmer=confirmer,
        )

    def test_creation_modification_validation_et_suppression_des_trois_catalogues(self):
        cas = (
            ("grades", {"code": "TEST", "nom": "Grade fictif", "ordre": 300, "galon": "caporal.svg"}),
            ("fonctions", {"nom": "Référent pharmacie", "description": "Exemple"}),
            ("qualifications", {"code": "test-q", "nom": "Qualification fictive", "categorie": "Test"}),
        )
        for catalogue, donnees in cas:
            with self.subTest(catalogue=catalogue):
                objet = self.enregistrer(catalogue, donnees)
                with self.assertRaises(ValidationError):
                    self.enregistrer(catalogue, donnees)
                if "code" in donnees:
                    with self.assertRaisesMessage(ValidationError, "immuable"):
                        self.enregistrer(catalogue, {"code": "NOUVEAU"}, objet)
                objet = self.enregistrer(catalogue, {"nom": objet.nom + " modifié"}, objet)
                self.operation(catalogue, objet, "supprimer")
                self.assertFalse(type(objet).objects.filter(pk=objet.pk).exists())
        self.assertEqual(JournalAction.objects.count(), 9)

    def test_galon_selection_retrait_et_refus_chemins(self):
        url = reverse("ajouter_referentiel_agents", args=["grades"])
        reponse = self.client.get(url, secure=True)
        self.assertContains(reponse, "caporal")
        self.assertContains(reponse, "/static/planning/galons/")
        donnees = {"code": "VIS", "nom": "Grade visuel", "ordre": 100}
        for valeur in ("../caporal.svg", "https://example.test/galon.svg", "inconnu.svg", "conserver"):
            with self.subTest(valeur=valeur):
                reponse = self.client.post(url, {**donnees, "galon": valeur}, secure=True)
                self.assertIn("galon", reponse.context["formulaire"].errors)
        reponse = self.client.post(url, {**donnees, "galon": "caporal.svg"}, secure=True)
        self.assertEqual(reponse.status_code, 302)
        objet = Grade.objects.get(code="VIS")
        self.assertEqual(objet.galon, "caporal.svg")
        url = reverse("modifier_referentiel_agents", args=["grades", objet.pk])
        reponse = self.client.post(url, {
            "nom": objet.nom, "ordre": objet.ordre, "galon": "", "version": objet.version,
        }, secure=True)
        self.assertEqual(reponse.status_code, 302)
        objet.refresh_from_db()
        self.assertEqual(objet.galon, "")

    def test_grade_et_fonctions_archives_et_permissions_independantes(self):
        fonction = self.enregistrer("fonctions", {"nom": "Référent pharmacie"})
        self.profil.fonctions.add(fonction)
        self.operation("grades", self.grade, "archiver")
        self.operation("fonctions", fonction, "archiver")
        self.grade.refresh_from_db()
        fonction.refresh_from_db()

        self.agent.is_active = False
        self.agent.save(update_fields=["is_active"])
        with self.assertRaisesMessage(ValidationError, "agents utilisent"):
            self.operation("fonctions", fonction, "supprimer")
        with self.assertRaisesMessage(ValidationError, "agents utilisent"):
            self.operation("grades", self.grade, "supprimer")
        profil = modifier_agent(
            auteur_id=self.admin.pk, profil_id=self.profil.pk, nom="Agent", prenom="Fictif",
            grade_id=self.grade.pk, telephone="", fonctions_ids=[fonction.pk],
        )
        self.assertEqual(profil.grade_id, self.grade.pk)
        self.assertEqual(list(profil.fonctions.all()), [fonction])
        self.assertEqual(self.agent.get_all_permissions(), set())
        with self.assertRaisesMessage(ValidationError, "inactives"):
            creer_agent(
                auteur_id=self.admin.pk, matricule="000129", nom="Autre", prenom="Fictif",
                grade_id=Grade.objects.get(code="CPL").pk, email="autre@example.test",
                fonctions_ids=[fonction.pk],
            )
        self.operation("fonctions", fonction, "reactiver")
        fonction.refresh_from_db()
        self.assertTrue(fonction.active)
        self.assertTrue(fonction.agents.filter(pk=profil.pk).exists())

    def test_qualification_archivee_preserve_dates_refuse_nouvelle_attribution_et_protege_code(self):
        competence = Competence.objects.get(code="cod1")
        attribution = CompetenceAgent.objects.create(
            profil=self.profil, competence=competence, date_validation=date(2026, 1, 15),
        )
        self.assertTrue(possede_competence(self.profil, competence.code, date(2026, 9, 1)))
        self.operation("qualifications", competence, "archiver")
        competence.refresh_from_db()
        self.assertFalse(possede_competence(self.profil, competence.code, date(2026, 9, 1)))
        attribution.refresh_from_db()
        self.assertEqual(attribution.date_validation, date(2026, 1, 15))
        attribution.delete()
        with self.assertRaisesMessage(ValidationError, "historiques"):
            self.operation("qualifications", competence, "supprimer")
        fichier = (
            b"matricule;nom;prenom;grade;email;cod1\n"
            b"000128;Agent;Fictif;SAP1;agent@example.test;1\n"
        )
        self.assertFalse(previsualiser_import_agents(fichier)["valide"])

    def test_import_preserve_valeurs_archivees_et_refuse_un_brouillon_perime(self):
        fonction = FonctionAgent.objects.create(nom="Ancienne fonction")
        self.profil.fonctions.add(fonction)
        FonctionAgent.objects.create(nom="Fonction active")
        competence = Competence.objects.get(code="cod1")
        attribution = CompetenceAgent.objects.create(profil=self.profil, competence=competence)
        self.operation("fonctions", fonction, "archiver")
        self.operation("grades", self.grade, "archiver")
        self.operation("qualifications", competence, "archiver")
        fichier = (
            b"matricule;nom;prenom;grade;email;fonction;cod1\n"
            b"000128;Agent;Fictif;SAP1;agent@example.test;Fonction active;1\n"
        )
        arguments = {"contenu": fichier, "utilisateur_id": self.racine.pk}
        jeton = preparer_confirmation_import(**arguments)["jeton"]
        self.assertIsNotNone(jeton)
        competence.refresh_from_db()
        self.operation("qualifications", competence, "reactiver")
        with self.assertRaises(ValidationError):
            executer_import_agents(**arguments, jeton=jeton)
        self.assertEqual(list(self.profil.fonctions.all()), [fonction])
        nouveau = preparer_confirmation_import(**arguments)["jeton"]
        executer_import_agents(**arguments, jeton=nouveau)
        self.assertTrue(self.profil.fonctions.filter(pk=fonction.pk).exists())
        self.assertTrue(CompetenceAgent.objects.filter(pk=attribution.pk).exists())

    def test_lot_collectif_refuse_apres_archivage_et_reactivation(self):
        competence = Competence.objects.get(code="cod1")
        autre = Competence.objects.create(code="test-collectif", nom="Autre qualification")
        lot = [
            {"action": "attribuer", "profil_id": self.profil.pk, "competence_id": qualification.pk}
            for qualification in (autre, competence)
        ]
        identifiant, _ = preparer_lot(auteur_id=self.admin.pk, operations=lot)
        self.operation("qualifications", competence, "archiver")
        competence.refresh_from_db()
        self.operation("qualifications", competence, "reactiver")
        with self.assertRaises(ValidationError):
            confirmer_previsualisation(
                auteur_id=self.admin.pk, identifiant=identifiant, confirmation=True, confirmation_retraits=False,
            )
        self.assertFalse(CompetenceAgent.objects.filter(profil=self.profil).exists())

    def test_navigation_permissions_distinctes_et_csrf(self):
        accueil = reverse("mon_profil")
        route = reverse("liste_referentiel_agents", args=["grades"])
        for personne in (self.agent, self.delegue):
            self.client.force_login(personne)
            reponse = self.client.get(accueil, secure=True)
            self.assertNotContains(reponse, "Configuration")
            self.assertNotContains(reponse, "Importer les agents")
            self.assertEqual(self.client.get(route, secure=True).status_code, 403)
            with self.assertRaises(PermissionDenied):
                enregistrer_element(auteur_id=personne.pk, catalogue="grades", donnees={})
        self.assertContains(reponse, "Qualifications individuelles")
        self.assertContains(reponse, "Fonctions et qualifications")
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(route, secure=True), 'class="active" aria-current="page">Grades')
        self.delegue.user_permissions.add(Permission.objects.get(codename="administrer_fonctions"))
        self.client.force_login(self.delegue)
        self.assertEqual(self.client.get(reverse("ajouter_referentiel_agents", args=["grades"]), secure=True).status_code, 403)
        self.assertEqual(self.client.get(reverse("ajouter_referentiel_agents", args=["fonctions"]), secure=True).status_code, 200)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.racine)
        self.assertEqual(client.post(reverse("ajouter_referentiel_agents", args=["grades"]), {}, secure=True).status_code, 403)
        self.assertContains(Client().get(reverse("login"), secure=True), 'id="dispo-theme-toggle"')

    def test_confirmations_edition_obsolete_et_atomicite(self):
        url = reverse("modifier_referentiel_agents", args=["grades", self.grade.pk])
        donnees = {
            "nom": "Grade renommé", "ordre": self.grade.ordre, "galon": self.grade.galon,
            "version": self.grade.version,
        }
        self.assertContains(self.client.post(url, donnees, secure=True), "Confirmez l’application")
        self.assertEqual(self.client.post(url, {**donnees, "confirmer": "on"}, secure=True).status_code, 302)
        self.assertEqual(self.client.post(url, {**donnees, "confirmer": "on"}, secure=True).status_code, 409)
        with patch("planning.services.referentiels_agents.journaliser", side_effect=IntegrityError):
            with self.assertRaises(ValidationError):
                self.enregistrer("fonctions", {"nom": "Création annulée"})
        self.assertFalse(FonctionAgent.objects.filter(nom="Création annulée").exists())

    def test_catalogue_indisponible_retourne_503_sans_mise_en_cache(self):
        url = reverse("liste_referentiel_agents", args=["grades"])
        with patch("planning.referentiels_agents.filtrer_catalogue", side_effect=OperationalError):
            reponse = self.client.get(url, secure=True)
        self.assertContains(reponse, "temporairement indisponible", status_code=503)
        self.assertEqual(reponse["Retry-After"], "5")
        self.assertIn("no-store", reponse["Cache-Control"])

    def test_galons_svg_originalement_associes_et_sans_elements_actifs(self):
        dossier = Path(__file__).parent / "static" / "planning" / "galons"
        self.assertEqual(set(GALONS), {fichier.name for fichier in dossier.glob("*.svg")})
        self.assertEqual(Grade.objects.get(code="SAP2").galon, "sapeur-deuxieme-classe.svg")
        self.assertEqual(set(Grade.objects.exclude(galon="").values_list("galon", flat=True)), set(GALONS))
        for nom in GALONS:
            racine = ElementTree.parse(dossier / nom).getroot()
            self.assertEqual(racine.attrib["viewBox"], "0 0 64 64")
            self.assertEqual({element.tag.rsplit("}", 1)[-1] for element in racine.iter()} - {"svg", "rect", "path"}, set())
            self.assertFalse(any("href" in attribut or attribut.startswith("on")
                                 for element in racine.iter() for attribut in element.attrib))

        sap2 = ElementTree.parse(dossier / "sapeur-deuxieme-classe.svg").getroot()
        support = ElementTree.parse(dossier / "lieutenant.svg").getroot()[0]
        self.assertEqual(len(sap2), 1)
        self.assertEqual((sap2[0].tag, sap2[0].attrib), (support.tag, support.attrib))

    def test_galon_sap2_affiche_sur_les_quatre_ecrans(self):
        self.profil.grade = Grade.objects.get(code="SAP2")
        self.profil.save(update_fields=["grade"])
        image = f'src="{static("planning/galons/sapeur-deuxieme-classe.svg")}"'
        for vue, args in (
            ("liste_referentiel_agents", ["grades"]),
            ("liste_agents", []),
            ("qualifications_collectives", []),
        ):
            with self.subTest(vue=vue):
                reponse = self.client.get(reverse(vue, args=args), secure=True)
                self.assertContains(reponse, image)
        self.client.force_login(self.agent)
        reponse = self.client.get(reverse("mon_profil"), secure=True)
        self.assertContains(reponse, image)


class MigrationReferentielsAgentsTests(TransactionTestCase):
    def test_0025_vers_0026_complete_seulement_le_galon_sap2_vide(self):
        etape = ("planning", "0025_referentiels_agents")
        for galon in ("", "personnalise.svg"):
            with self.subTest(galon=galon):
                executant = MigrationExecutor(connection)
                executant.migrate([etape])
                grades = executant.loader.project_state([etape]).apps.get_model("planning", "Grade").objects
                try:
                    grades.update_or_create(code="SAP2", defaults={"nom": "Sapeur de 2e classe", "galon": galon})
                    grades.update_or_create(code="CPL", defaults={"nom": "Caporal", "galon": ""})
                    autres_grades = dict(grades.exclude(code="SAP2").values_list("code", "galon"))
                finally:
                    executant = MigrationExecutor(connection)
                    executant.migrate(executant.loader.graph.leaf_nodes("planning"))
                self.assertEqual(Grade.objects.get(code="SAP2").galon, galon or "sapeur-deuxieme-classe.svg")
                self.assertEqual(dict(Grade.objects.exclude(code="SAP2").values_list("code", "galon")), autres_grades)

    def test_0024_vers_0025_preserve_personnalisations_et_relations(self):
        etape = ("planning", "0024_statuts_disponibilite")
        executant = MigrationExecutor(connection)
        executant.migrate([etape])
        apps = executant.loader.project_state([etape]).apps
        try:
            grade, _ = apps.get_model("planning", "Grade").objects.update_or_create(
                code="CPL", defaults={"nom": "Personnalisé", "galon": "existant.svg"},
            )
            fonction = apps.get_model("planning", "FonctionAgent").objects.create(nom="Référent fictif", active=False)
            competence = apps.get_model("planning", "Competence").objects.create(code="test-arch", nom="Historique", active=False)
            u = apps.get_model("auth", "User").objects.create(username="00016")
            profil = apps.get_model("planning", "ProfilAgent").objects.create(utilisateur=u, grade=grade)
            profil.fonctions.add(fonction)
            attribution = apps.get_model("planning", "CompetenceAgent").objects.create(
                profil=profil, competence=competence, date_validation=date(2025, 1, 9),
            )
        finally:
            executant = MigrationExecutor(connection)
            executant.migrate(executant.loader.graph.leaf_nodes("planning"))
        self.assertEqual(Grade.objects.get(pk=grade.pk).galon, "existant.svg")
        self.assertTrue(ProfilAgent.objects.filter(pk=profil.pk, grade_id=grade.pk, fonctions=fonction.pk).exists())
        self.assertEqual(CompetenceAgent.objects.get(pk=attribution.pk).date_validation, date(2025, 1, 9))
        call_command("check", databases=["default"], stdout=StringIO())
        with connection.cursor() as curseur:
            curseur.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='dispo_unique_email'")
            self.assertEqual(curseur.fetchone()[0], 1)


@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3", "SQLite sur disque requis")
class ConcurrenceReferentielsTests(TransactionTestCase):
    def test_attribution_concurrente_empeche_suppression_m2m(self):
        auteur = get_user_model().objects.create_superuser(username="racine")
        fonction = FonctionAgent.objects.create(nom="Concurrente")
        grade = Grade.objects.create(code="TEST", nom="Grade de test")
        attribution_commencee = Event()
        suppression_commencee = Event()

        def attribuer():
            try:
                with transaction.atomic():
                    profil = creer_agent(
                        auteur_id=auteur.pk, matricule="000127", nom="Agent", prenom="Fictif",
                        grade_id=grade.pk, email="agent@example.test", fonctions_ids=[fonction.pk],
                    )
                    attribution_commencee.set()
                    self.assertTrue(suppression_commencee.wait(5))
                    return profil.pk
            finally:
                connections.close_all()

        def observer(execute, sql, params, many, context):
            if sql.startswith("BEGIN"):
                suppression_commencee.set()
            return execute(sql, params, many, context)

        def supprimer():
            try:
                self.assertTrue(attribution_commencee.wait(5))
                with connection.execute_wrapper(observer):
                    with self.assertRaisesMessage(ValidationError, "agents utilisent"):
                        appliquer_operation(
                            auteur_id=auteur.pk, catalogue="fonctions", pk=fonction.pk,
                            version=fonction.version, operation="supprimer", confirmer=True,
                        )
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            attribution = pool.submit(attribuer)
            suppression = pool.submit(supprimer)
            profil_id = attribution.result(timeout=30)
            suppression.result(timeout=30)
        self.assertTrue(fonction.agents.filter(pk=profil_id).exists())
