from concurrent.futures import ThreadPoolExecutor
from datetime import date
from threading import Barrier
from unittest import skipIf
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, close_old_connections, connection, transaction
from django.db.models import ProtectedError
from django.test import Client, TestCase, TransactionTestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from . import catalogue_habilitations as cat
from .autorisations import GROUPE_ADMINISTRATEURS, a_habilitation, permissions_catalogue
from .couverture import calculer_couverture_ssuap
from .incendie import calculer_couverture_inc
from .models import (
    CategorieQualification, Competence, CompetenceAgent, DemandeProfil, Grade,
    JournalAction, ProfilAgent, ProfilHabilitation,
)
from .services.competences import empreinte_qualifications, verifier_empreinte_qualifications
from .services.demandes_profil import creer_demande, decider_demande
from .services.droits import confirmer_operation, etat_droits_agent, preparer_operation
from .services.import_agents import executer_import_agents, preparer_confirmation_import
from .services.qualifications_collectives import confirmer_previsualisation, preparer_lot
from .services.referentiels_agents import ConflitReferentiel, appliquer_operation, enregistrer_element


CATALOGUE_CATEGORIES = "categories-qualifications"
DROIT_CATEGORIES = cat.REFERENTIELS["categoriequalification"]


class CategoriesQualificationsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        comptes = get_user_model().objects
        cls.racine = comptes.create_superuser(username="racine")
        cls.admin = comptes.create_user(username="admin-dispo")
        groupe, _ = Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS)
        cls.admin.groups.add(groupe)
        agent = comptes.create_user(username="000128", email="agent@example.test")
        cls.profil = ProfilAgent.objects.create(utilisateur=agent, grade=Grade.objects.get(code="SAP1"))

    def setUp(self):
        self.client.force_login(self.admin)

    def enregistrer(self, nom, **donnees):
        return enregistrer_element(
            auteur_id=self.admin.pk, catalogue=CATALOGUE_CATEGORIES, donnees={"nom": nom, **donnees},
        )

    def operation(self, categorie, operation, confirmer=True):
        return appliquer_operation(
            auteur_id=self.admin.pk, catalogue=CATALOGUE_CATEGORIES,
            pk=categorie.pk, version=categorie.version, operation=operation, confirmer=confirmer,
        )

    def test_creation_modification_renommage_et_journal(self):
        ajouter = reverse("ajouter_referentiel_agents", args=[CATALOGUE_CATEGORIES])
        reponse = self.client.post(ajouter, {
            "nom": "  Relevés   techniques\t ", "ordre": 42, "description": "Pour le centre",
        }, secure=True)
        self.assertRedirects(
            reponse, reverse("liste_referentiel_agents", args=[CATALOGUE_CATEGORIES]), fetch_redirect_response=False,
        )
        categorie = CategorieQualification.objects.get(nom="Relevés techniques")
        self.assertEqual((categorie.description, categorie.ordre, categorie.active), ("Pour le centre", 42, True))
        qualification = Competence.objects.create(code="releve", nom="Relevé", categorie=categorie)
        modifier = reverse("modifier_referentiel_agents", args=[CATALOGUE_CATEGORIES, categorie.pk])
        donnees = {
            "nom": "Mesures", "ordre": 9, "description": "Autre description", "version": categorie.version,
        }
        self.assertContains(self.client.post(modifier, donnees, secure=True), "Confirmez l’application")
        self.assertEqual(self.client.post(modifier, {**donnees, "confirmer": "on"}, secure=True).status_code, 302)
        self.assertContains(
            self.client.post(modifier, {**donnees, "confirmer": "on"}, secure=True),
            "Cet élément a changé", status_code=409,
        )
        with self.assertRaises(ConflitReferentiel):
            self.operation(categorie, "archiver")
        qualification.refresh_from_db()
        self.assertEqual(qualification.categorie_id, categorie.pk)
        self.assertEqual((qualification.categorie.nom, qualification.categorie.ordre), ("Mesures", 9))
        self.assertEqual(qualification.categorie.description, "Autre description")
        self.assertNotEqual(qualification.categorie.version, categorie.version)

        creation, modification = JournalAction.objects.filter(type_objet="planning.categoriequalification").order_by("pk")
        self.assertEqual(creation.action, "referentiel.categories-qualifications.creer")
        self.assertEqual(creation.details["nom"], "Relevés techniques")
        self.assertEqual(modification.action, "referentiel.categories-qualifications.modifier")
        self.assertEqual((modification.auteur_id, modification.objet_id), (self.admin.pk, categorie.pk))
        self.assertEqual(modification.details["changements"]["nom"], {"avant": "Relevés techniques", "apres": "Mesures"})

    def test_noms_vides_doublons_unicode_et_contrainte_sql(self):
        url = reverse("ajouter_referentiel_agents", args=[CATALOGUE_CATEGORIES])
        categorie = self.enregistrer("Équipe mobile")
        for nom in ("", " \t \u00a0", "éQUIPE     MOBILE", "  Équipe\u00a0mobile  "):
            with self.subTest(nom=nom):
                with self.assertRaises(ValidationError):
                    self.enregistrer(nom)
                reponse = self.client.post(url, {"nom": nom, "ordre": 0}, secure=True)
                self.assertIn("nom", reponse.context["formulaire"].errors)
        categorie_sans_accent = self.enregistrer("Equipe mobile")
        self.assertNotEqual(categorie.pk, categorie_sans_accent.pk)
        for nom in ("équipe MOBILE", "   "):
            with self.subTest(constrainte=nom), self.assertRaises(IntegrityError), transaction.atomic():
                CategorieQualification.objects.create(nom=nom)

    def test_archivage_reactivation_et_suppression_protegee(self):
        categorie = self.enregistrer("Recherche")
        active = Competence.objects.create(code="q-active", nom="Une qualification active", categorie=categorie)
        archivee = Competence.objects.create(
            code="q-archivee", nom="Une qualification archivée", categorie=categorie, active=False,
        )
        url = reverse("liste_referentiel_agents", args=[CATALOGUE_CATEGORIES])
        reponse = self.client.get(url, secure=True)
        self.assertEqual(next(objet for objet in reponse.context["objets"] if objet == categorie).nombre_qualifications, 2)
        with self.assertRaisesMessage(ValidationError, "Confirmez"):
            self.operation(categorie, "archiver", confirmer=False)
        confirmation = reverse("operation_referentiel_agents", args=[CATALOGUE_CATEGORIES, categorie.pk, "archiver"])
        self.assertContains(self.client.get(confirmation, secure=True), "leur rôle dans la couverture")
        self.assertEqual(self.client.post(
            confirmation, {"version": categorie.version, "confirmer": "on"}, secure=True,
        ).status_code, 302)
        categorie.refresh_from_db()
        self.assertFalse(categorie.active)
        self.assertContains(self.client.get(url, {"etat": "archives"}, secure=True), "Des qualifications actives ou archivées")
        active.refresh_from_db()
        archivee.refresh_from_db()
        self.assertTrue(active.active)
        self.assertFalse(archivee.active)
        self.assertEqual([active.categorie_id, archivee.categorie_id], [categorie.pk] * 2)
        active.delete()
        with self.assertRaises(ProtectedError):
            categorie.delete()
        with self.assertRaisesMessage(ValidationError, "qualifications actives ou archivées"):
            self.operation(categorie, "supprimer")

        archivee.delete()
        self.operation(categorie, "reactiver")
        categorie.refresh_from_db()
        self.assertTrue(categorie.active)
        with self.assertRaisesMessage(ValidationError, "Archivez cette catégorie"):
            self.operation(categorie, "supprimer")
        self.operation(categorie, "archiver")
        categorie.refresh_from_db()
        identifiant = categorie.pk
        self.operation(categorie, "supprimer")
        self.assertFalse(CategorieQualification.objects.filter(pk=identifiant).exists())
        actions = JournalAction.objects.filter(
            type_objet="planning.categoriequalification", objet_id=identifiant,
        ).order_by("pk").values_list("action", flat=True)
        self.assertEqual(
            list(actions), [f"referentiel.categories-qualifications.{op}"
                            for op in ("creer", "archiver", "reactiver", "archiver", "supprimer")],
        )

    def test_formulaire_et_service_refusent_toute_nouvelle_association_archivee(self):
        categorie = self.enregistrer("Atelier")
        autre_archivee = CategorieQualification.objects.create(nom="Atelier II", active=False)
        active = self.enregistrer("Conduite fictive")
        qualification = Competence.objects.create(code="atelier-test", nom="Déjà associée", categorie=categorie)
        self.operation(categorie, "archiver")
        ajouter = reverse("ajouter_referentiel_agents", args=["qualifications"])
        reponse = self.client.get(ajouter, secure=True)
        self.assertContains(reponse, "Sans catégorie")
        self.assertContains(reponse, active.nom)
        self.assertNotContains(reponse, "Atelier (archivée)")
        donnees = {"code": "nouvelle-test", "nom": "Nouvelle"}
        for valeur in (categorie.pk, "Nouvelle catégorie"):
            with self.subTest(valeur=valeur):
                self.assertIn("categorie", self.client.post(
                    ajouter, {**donnees, "categorie": valeur}, secure=True,
                ).context["formulaire"].errors)
        # L’instance reçue par le service provient d’une lecture antérieure à l’archivage.
        with self.assertRaisesMessage(ValidationError, "catégorie active"):
            enregistrer_element(
                auteur_id=self.admin.pk, catalogue="qualifications", donnees={**donnees, "categorie": categorie},
            )
        self.assertEqual(self.client.post(ajouter, donnees, secure=True).status_code, 302)
        self.assertIsNone(Competence.objects.get(code="nouvelle-test").categorie_id)
        modifier = reverse("modifier_referentiel_agents", args=["qualifications", qualification.pk])
        reponse = self.client.get(modifier, secure=True)
        self.assertContains(reponse, "Atelier (archivée)")
        self.assertNotContains(reponse, autre_archivee.libelle)
        for valeur in (categorie.pk, active.pk, ""):
            donnees = {"nom": qualification.nom, "version": qualification.version, "categorie": valeur}
            self.assertEqual(self.client.post(modifier, donnees, secure=True).status_code, 302)
            qualification.refresh_from_db()
            self.assertEqual(qualification.categorie_id, valeur or None)
        self.assertIn("categorie", self.client.post(
            modifier, {**donnees, "version": qualification.version, "categorie": categorie.pk}, secure=True,
        ).context["formulaire"].errors)
        categorie.refresh_from_db()
        self.operation(categorie, "reactiver")
        self.assertEqual(self.client.post(
            modifier, {**donnees, "version": qualification.version, "categorie": categorie.pk}, secure=True,
        ).status_code, 302)

    def test_archivage_conserve_couverture_demandes_droits_et_dates(self):
        codes = (
            ("chef_ssuap", "chef_inc"), ("permis_pl", "cod1", "equipier_ssuap"),
            ("equipier_ssuap", "equipier_inc"), ("equipier_inc",),
        )
        qualifications = {
            c.code: c for c in Competence.objects.select_related("categorie").filter(code__in=set(sum(codes, ())))
        }
        debut, fin, reference = date(2026, 1, 1), date(2027, 1, 1), date(2026, 12, 1)
        profils = [self.profil]
        for index in range(1, len(codes)):
            profils.append(ProfilAgent.objects.create(utilisateur=get_user_model().objects.create_user(
                username=f"equipage-{index}",
            )))
        for profil, codes_agent in zip(profils, codes):
            for code in codes_agent:
                CompetenceAgent.objects.create(
                    profil=profil, competence=qualifications[code], date_validation=debut, date_expiration=fin,
                    valide_par=self.admin,
                )
        competence = qualifications["chef_ssuap"]
        demande = creer_demande(
            auteur_id=self.profil.utilisateur_id, nature="qualification", operation="modifier",
            valeur=competence.pk, debut=debut, fin=date(2027, 2, 1),
        )
        couvertures = (calculer_couverture_ssuap, calculer_couverture_inc)
        avant = [calculer(profils, reference) for calculer in couvertures]
        self.assertTrue(all(resultat["couvert"] for resultat in avant))
        attributions = list(CompetenceAgent.objects.order_by("pk").values())
        self.operation(competence.categorie, "archiver")
        self.assertEqual([calculer(profils, reference) for calculer in couvertures], avant)
        self.assertEqual(list(CompetenceAgent.objects.order_by("pk").values()), attributions)
        self.assertTrue(Competence.objects.get(pk=competence.pk).active)
        self.assertTrue(a_habilitation(self.admin, cat.QUALIFICATION_AJOUT))
        demande.refresh_from_db()
        self.assertEqual(demande.etat, DemandeProfil.Etat.ATTENTE)
        self.assertContains(self.client.get(reverse("traiter_demande_profil", args=[demande.pk]), secure=True), "SSUAP (archivée)")
        decidee = decider_demande(auteur_id=self.admin.pk, identifiant=demande.pk, decision="acceptee", commentaire="")
        self.assertEqual(decidee.etat, DemandeProfil.Etat.ACCEPTEE)
        self.client.force_login(self.profil.utilisateur)
        self.assertContains(self.client.get(reverse("mon_profil"), secure=True), "SSUAP (archivée)")

    def test_ordre_deterministe_et_filtre_identifiant_apres_renommage(self):
        avant = self.enregistrer("Plage", ordre=1)
        milieu = self.enregistrer("Mares", ordre=2)
        fin = self.enregistrer("Sols", ordre=2)
        sans_categorie = Competence.objects.create(code="sans", nom="Aucune catégorie")
        for categorie in (fin, avant, milieu):
            Competence.objects.create(code=categorie.nom.lower(), nom=f"Qualification {categorie.nom}", categorie=categorie)
        catalogue = reverse("liste_referentiel_agents", args=[CATALOGUE_CATEGORIES])
        self.assertEqual(list(self.client.get(catalogue, secure=True).context["objets"])[-3:], [avant, milieu, fin])
        self.assertEqual(
            list(Competence.objects.filter(code__in=("sans", "plage", "mares", "sols")).values_list("categorie_id", flat=True)),
            [avant.pk, milieu.pk, fin.pk, None],
        )
        self.operation(milieu, "archiver")
        url = reverse("qualifications_collectives")
        reponse = self.client.get(url, secure=True)
        noms = list(dict(reponse.context["groupes"]))
        self.assertEqual(noms[-4:], ["Plage", "Mares (archivée)", "Sols", "Sans catégorie"])
        reponse = self.client.get(url, {"categorie": milieu.pk}, secure=True)
        self.assertEqual(list(dict(reponse.context["groupes"])), ["Mares (archivée)"])
        milieu.refresh_from_db()
        enregistrer_element(
            auteur_id=self.admin.pk, catalogue=CATALOGUE_CATEGORIES, donnees={"nom": "Nouvelles mares"},
            pk=milieu.pk, version=milieu.version, confirmer=True,
        )
        reponse = self.client.get(url, {"categorie": milieu.pk}, secure=True)
        self.assertEqual(list(dict(reponse.context["groupes"])), ["Nouvelles mares (archivée)"])
        reponse = self.client.get(url, {"categorie": "sans-categorie"}, secure=True)
        self.assertEqual(reponse.context["groupes"], [("Sans catégorie", [sans_categorie])])
        url_qualifications = reverse("liste_referentiel_agents", args=["qualifications"])
        reponse = self.client.get(url_qualifications, {"recherche": "Nouvelles mares"}, secure=True)
        self.assertEqual([objet.code for objet in reponse.context["objets"]], ["mares"])

    def test_delegation_specifique_navigation_et_acces_directs(self):
        comptes = get_user_model().objects
        categories = comptes.create_user(username="categories")
        qualifications = comptes.create_user(username="qualifications")
        categories.user_permissions.add(permissions_catalogue().get(codename=DROIT_CATEGORIES.split(".")[1]))
        qualifications.user_permissions.add(permissions_catalogue().get(codename="administrer_qualifications"))
        self.assertEqual(permissions_catalogue().count(), 25)
        self.assertTrue(a_habilitation(self.admin, DROIT_CATEGORIES))
        self.assertTrue(a_habilitation(self.racine, DROIT_CATEGORIES))
        self.assertFalse(a_habilitation(categories, cat.REFERENTIELS["competence"]))
        self.assertFalse(a_habilitation(categories, cat.CONSULTER_QUALIFICATIONS))
        self.assertFalse(a_habilitation(qualifications, DROIT_CATEGORIES))
        self.assertFalse(ProfilHabilitation.objects.filter(groupe__permissions__codename=DROIT_CATEGORIES.split(".")[1]).exists())

        categorie = self.enregistrer("Délégation")
        liste = reverse("liste_referentiel_agents", args=[CATALOGUE_CATEGORIES])
        liste_qualifications = reverse("liste_referentiel_agents", args=["qualifications"])
        self.client.force_login(categories)
        self.assertContains(self.client.get(liste, secure=True), "Catégories de qualifications")
        self.assertEqual(self.client.get(liste_qualifications, secure=True).status_code, 403)
        self.client.force_login(qualifications)
        reponse = self.client.get(liste_qualifications, secure=True)
        self.assertNotContains(reponse, liste)
        for compte in (qualifications, self.profil.utilisateur):
            self.client.force_login(compte)
            self.assertEqual(self.client.get(liste, secure=True).status_code, 403)
            for url in (
                reverse("ajouter_referentiel_agents", args=[CATALOGUE_CATEGORIES]),
                reverse("modifier_referentiel_agents", args=[CATALOGUE_CATEGORIES, categorie.pk]),
                reverse("operation_referentiel_agents", args=[CATALOGUE_CATEGORIES, categorie.pk, "archiver"]),
            ):
                self.assertEqual(self.client.get(url, secure=True).status_code, 403)
                self.assertEqual(self.client.post(url, secure=True).status_code, 403)
            with self.assertRaises(PermissionDenied):
                enregistrer_element(auteur_id=compte.pk, catalogue=CATALOGUE_CATEGORIES, donnees={"nom": "Refusée"})
        avec_csrf = Client(enforce_csrf_checks=True)
        avec_csrf.force_login(self.admin)
        self.assertEqual(avec_csrf.post(
            reverse("operation_referentiel_agents", args=[CATALOGUE_CATEGORIES, categorie.pk, "archiver"]),
            {"version": categorie.version, "confirmer": "on"}, secure=True,
        ).status_code, 403)

    def test_anciennes_empreintes_et_changements_de_categorie_refuses(self):
        competence = Competence.objects.select_related("categorie").get(code="cod1")
        lot = [{"action": "attribuer", "profil_id": self.profil.pk, "competence_id": competence.pk}]
        arguments_csv = {
            "utilisateur_id": self.racine.pk,
            "contenu": b"matricule;nom;prenom;grade;email;cod1\n000128;Agent;Fictif;SAP1;agent@example.test;1\n",
        }
        # Reproduit la valeur stockée par les empreintes antérieures à la relation.
        with patch.object(Competence, "etat_categorie", new=competence.categorie.nom):
            identifiant, _ = preparer_lot(auteur_id=self.admin.pk, operations=lot)
            jeton = preparer_confirmation_import(**arguments_csv)["jeton"]
        self.assertIsNotNone(jeton)
        with self.assertRaisesMessage(ValidationError, "Renouvelez la prévisualisation"):
            confirmer_previsualisation(
                auteur_id=self.admin.pk, identifiant=identifiant, confirmation=True, confirmation_retraits=False,
            )
        with self.assertRaises(ValidationError):
            executer_import_agents(**arguments_csv, jeton=jeton)
        self.assertFalse(self.profil.attributions_competences.exists())

        identifiant, _ = preparer_lot(auteur_id=self.admin.pk, operations=lot)
        jeton = preparer_confirmation_import(**arguments_csv)["jeton"]
        empreinte = empreinte_qualifications(self.profil)
        self.operation(competence.categorie, "archiver")
        with self.assertRaises(ValidationError):
            verifier_empreinte_qualifications(self.profil, empreinte)
        with self.assertRaises(ValidationError):
            confirmer_previsualisation(
                auteur_id=self.admin.pk, identifiant=identifiant, confirmation=True, confirmation_retraits=False,
            )
        with self.assertRaises(ValidationError):
            executer_import_agents(**arguments_csv, jeton=jeton)
        self.assertFalse(self.profil.attributions_competences.exists())
        nouveau_jeton = preparer_confirmation_import(**arguments_csv)["jeton"]
        executer_import_agents(**arguments_csv, jeton=nouveau_jeton)
        self.assertTrue(self.profil.attributions_competences.filter(competence=competence).exists())

    def test_gain_sensible_et_retrait_revoquent_la_session(self):
        agent = self.profil.utilisateur
        agent.set_password("Fictif01-Personnel")
        agent.save(update_fields=["password"])
        navigateur = Client()
        catalogue = reverse("liste_referentiel_agents", args=[CATALOGUE_CATEGORIES])
        for droits, statut in (([DROIT_CATEGORIES], 200), ([], 403)):
            navigateur.force_login(agent)
            operation = {
                "type": "agent", "agent": self.profil.pk, **etat_droits_agent(agent), "delegations": droits,
            }
            brouillon, _ = preparer_operation(auteur_id=self.admin.pk, operation=operation)
            confirmer_operation(auteur_id=self.admin.pk, identifiant=brouillon.identifiant)
            reponse = navigateur.get(catalogue, secure=True)
            self.assertEqual(reponse.status_code, 302)
            self.assertIn("next=", reponse.url)
            navigateur.force_login(agent)
            self.assertEqual(navigateur.get(catalogue, secure=True).status_code, statut)

    def test_requetes_stables_avec_plus_de_categories_de_qualifications_et_d_agents(self):
        url_categorie = reverse("liste_referentiel_agents", args=[CATALOGUE_CATEGORIES])
        url_qualifications = reverse("liste_referentiel_agents", args=["qualifications"])
        with CaptureQueriesContext(connection) as capture:
            self.assertEqual(self.client.get(url_categorie, secure=True).status_code, 200)
        self.assertLessEqual(len(capture), 10)
        pages = (
            url_categorie, url_qualifications, reverse("qualifications_collectives"), reverse("liste_agents"),
            reverse("qualifications_agent", args=[self.profil.pk]), reverse("demandes_a_traiter"),
        )

        def mesurer(debut, fin):
            for index in range(debut, fin):
                categorie = CategorieQualification.objects.create(nom=f"Catégorie {index}")
                qualification = Competence.objects.create(code=f"q-{index}", nom=f"Qualification {index}", categorie=categorie)
                agent = ProfilAgent.objects.create(
                    utilisateur=get_user_model().objects.create_user(username=f"mesure-{index}"),
                )
                CompetenceAgent.objects.create(profil=agent, competence=qualification)
                CompetenceAgent.objects.create(profil=self.profil, competence=qualification)
                creer_demande(
                    auteur_id=agent.utilisateur_id, nature="qualification", operation="modifier",
                    valeur=qualification.pk, debut=date(2026, 1, 1),
                )
            nombres = {}
            for url in pages:
                with CaptureQueriesContext(connection) as capture:
                    self.assertEqual(self.client.get(url, secure=True).status_code, 200)
                nombres[url] = len(capture)
            return nombres

        self.assertEqual(mesurer(0, 3), mesurer(3, 18))


@skipIf(connection.creation.is_in_memory_db(connection.settings_dict["TEST"]["NAME"] or ":memory:"),
        "Ce test nécessite une base SQLite sur disque.")
class ConcurrenceCategoriesQualificationsTests(TransactionTestCase):
    def test_deux_creations_concurrentes_de_variantes(self):
        auteur = get_user_model().objects.create_superuser(username="racine")
        depart = Barrier(2)

        def creer(nom):
            close_old_connections()
            try:
                depart.wait(timeout=10)
                enregistrer_element(auteur_id=auteur.pk, catalogue=CATALOGUE_CATEGORIES, donnees={"nom": nom})
                return "créée"
            except ValidationError:
                return "refusée"
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            resultats = list(pool.map(creer, (" Équipe   mobile ", "équipe MOBILE")))
        self.assertCountEqual(resultats, ["créée", "refusée"])
        self.assertEqual(CategorieQualification.objects.filter(nom_normalise="équipe mobile").count(), 1)
        self.assertEqual(JournalAction.objects.filter(action="referentiel.categories-qualifications.creer").count(), 1)
