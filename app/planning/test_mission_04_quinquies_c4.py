from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import OperationalError, connection
from django.test import Client, TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from . import catalogue_habilitations as cat
from .models import Competence, DemandeProfil, FonctionAgent, Grade, JournalAction, ProfilAgent
from .services.demandes_profil import creer_demande


@override_settings(DEBUG=False)
class DemandesC4Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.agent = utilisateurs.create(username="00801", first_name="Iris", last_name="Fictive")
        cls.responsable = utilisateurs.create(username="00802", first_name="Émile", last_name="Fictif")
        cls.technique = utilisateurs.create(username="fictif-tech", is_staff=True, is_superuser=True)
        cls.profil = ProfilAgent.objects.create(utilisateur=cls.agent)
        ProfilAgent.objects.create(utilisateur=cls.responsable)
        cls.grade = Grade.objects.create(nom="Grade demandé", code="GD")
        cls.permettre(cls.responsable, cat.CONSULTER, cat.MODIFIER, cat.DEMANDE_GRADE)

    @staticmethod
    def permettre(utilisateur, *droits):
        utilisateur.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning", codename__in=[code.split(".")[1] for code in droits],
        ))

    def creer(self, **kwargs):
        return creer_demande(auteur_id=self.agent.pk, nature="grade", operation="modifier", valeur=self.grade.pk, **kwargs)

    @staticmethod
    def ligne(reponse):
        return reponse.context["cartes_agents"][0]["dossiers"][0].elements_presentes[0]

    def preparer(self, demande, choix):
        """Préparation depuis la liste (C6.6-O02) : la réponse reste la liste."""
        element = demande.elements.get()
        preuve = self.ligne(self.client.get(reverse("demandes_a_traiter"), secure=True)).preuve
        return self.client.post(reverse("demandes_a_traiter"), {
            "action": "preparer", "demande": demande.pk, "element": element.pk, "decision": choix, "preuve": preuve,
        }, secure=True)

    def confirmer(self, demande, apercu, *, motif="", personnelle=False, **options):
        return self.client.post(reverse("demandes_a_traiter"), {
            "action": "confirmer", "demande": demande.pk, "element": demande.elements.get().pk,
            "confirmation": "oui", "preuve": self.ligne(apercu).confirmation["preuve"], "motif": motif,
            **({"confirmer_personnel": "on"} if personnelle else {}),
        }, secure=True, **options)

    def test_decision_dans_la_liste_erreur_reprise_et_compteur(self):
        demande = self.creer(commentaire="Rectification fictive")
        element = demande.elements.get()
        self.client.force_login(self.responsable)
        liste = reverse("demandes_a_traiter")
        page = self.client.get(liste, secure=True)
        self.assertContains(page, f'action="{liste}#element-{element.pk}"')
        self.assertContains(page, "Des demandes sont en attente de traitement")
        refus = self.preparer(demande, "refuse")
        self.assertTemplateUsed(refus, "planning/demandes_a_traiter.html")
        self.assertIsNone(refus.context["demande_selectionnee"])
        self.assertContains(self.confirmer(demande, refus, motif=" "), "Indiquez le motif du refus", status_code=409)
        apercu = self.preparer(demande, "refuse")
        with patch("planning.services.demandes_profil.journaliser", side_effect=OperationalError):
            erreur = self.confirmer(demande, apercu, motif="Saisie à conserver")
        self.assertContains(erreur, "Saisie à conserver", status_code=409)
        demande.refresh_from_db()
        self.agent.refresh_from_db()
        self.assertEqual(demande.etat, DemandeProfil.Etat.ATTENTE)
        self.assertEqual(self.agent.last_name, "Fictive")
        succes = self.confirmer(demande, self.preparer(demande, "refuse"), motif="Motif fictif")
        self.assertRedirects(succes, f"{liste}#en-attente", fetch_redirect_response=False)
        succes = self.client.get(liste, secure=True)
        self.assertContains(succes, "Motif fictif")
        self.assertNotContains(succes, "Des demandes sont en attente de traitement")
        self.assertEqual(self.confirmer(demande, apercu, motif="Rejeu").status_code, 409)

    def test_fragment_demande_filtre_et_reste_prive(self):
        demande = self.creer(commentaire="Saisie fictive autorisée")
        url = reverse("demandes_a_traiter")
        self.client.force_login(self.responsable)
        parametres = {"agent": "fictive iris", "nature": "grade", "etat": "attente"}
        fragment = self.client.get(url, parametres, secure=True, HTTP_X_DISPO_RESULTATS="1")
        self.assertEqual(fragment.headers["X-Dispo-Resultats"], "1")
        self.assertIn("X-Dispo-Resultats", fragment.headers["Vary"])
        self.assertContains(fragment, demande.commentaire)
        self.assertNotContains(fragment, "<html")
        self.assertContains(self.client.get(url, parametres, secure=True), demande.commentaire)
        parametres["etat"] = "refusee"
        self.assertNotContains(self.client.get(url, parametres, secure=True, HTTP_X_DISPO_RESULTATS="1"),
                               demande.commentaire)
        self.client.force_login(self.agent)
        interdit = self.client.get(url, secure=True, HTTP_X_DISPO_RESULTATS="1")
        self.assertNotContains(interdit, demande.commentaire, status_code=403)

    def test_fragment_de_creation_et_secours_html(self):
        url = reverse("demander_profil", args=["grade"])
        self.client.force_login(self.agent)
        fragment = self.client.get(url, secure=True, HTTP_X_DISPO_FORMULAIRE_DEMANDE="1")
        self.assertEqual(fragment.headers["X-Dispo-Formulaire-Demande"], "1")
        self.assertIn("X-Dispo-Formulaire-Demande", fragment.headers["Vary"])
        self.assertContains(fragment, "Grade proposé")
        self.assertContains(fragment, 'name="csrfmiddlewaretoken"')
        self.assertNotContains(fragment, "<form ")
        incomplet = self.client.post(url, {"justification": "À conserver"}, secure=True,
                                      HTTP_X_DISPO_FORMULAIRE_DEMANDE="1")
        self.assertTemplateUsed(incomplet, "planning/fiche_agent.html")
        self.assertContains(incomplet, "À conserver")
        self.assertContains(incomplet, '<option value="grade"')
        self.assertNotIn("X-Dispo-Formulaire-Demande", incomplet.headers)

    def test_libelles_et_couleurs_de_l_historique(self):
        demande = self.creer()
        self.client.force_login(self.responsable)
        self.confirmer(demande, self.preparer(demande, "accepte"))
        for etat, attendu in (("acceptee", 'etat-demande-acceptee">Acceptée'),
                             ("refusee", 'etat-demande-refusee">Refusée'),
                             ("annulee", 'etat-demande-annulee">Annulée')):
            with self.subTest(etat=etat):
                DemandeProfil.objects.filter(pk=demande.pk).update(etat=etat)
                # C6-O06 : l'historique du gestionnaire présente la décision de chaque élément.
                self.client.force_login(self.responsable)
                self.assertContains(self.client.get(reverse("demandes_a_traiter"), secure=True),
                                    'etat-element-accepte">Accepté')
                self.client.force_login(self.agent)
                self.assertContains(self.client.get(reverse("mon_profil"), secure=True), attendu)

    def test_auto_traitement_exige_deux_droits_et_confirmation(self):
        demande = self.creer()
        liste = reverse("demandes_a_traiter")
        decision = reverse("traiter_demande_profil", args=[demande.pk])
        self.client.force_login(self.agent)
        self.permettre(self.agent, cat.CONSULTER, cat.MODIFIER)
        self.assertEqual(self.client.get(liste, secure=True).status_code, 403)
        self.permettre(self.agent, cat.DEMANDE_GRADE)
        self.assertEqual(self.client.get(liste, secure=True).status_code, 200)
        apercu = self.preparer(demande, "accepte")
        self.assertContains(apercu, "Je confirme la décision sur ma propre demande")
        self.assertContains(self.confirmer(demande, apercu), "La décision n’a pas été enregistrée.", status_code=409)
        client_csrf = Client(enforce_csrf_checks=True)
        client_csrf.force_login(self.agent)
        self.assertEqual(client_csrf.post(decision, {"decision": "acceptee", "confirmer_personnel": "on"},
                                          secure=True).status_code, 403)
        self.assertEqual(self.confirmer(demande, self.preparer(demande, "accepte"), personnelle=True).status_code, 302)
        self.assertTrue(JournalAction.objects.get(action="demande_profil.acceptee").details["auto_traitement"])

    def test_trois_formulaires_integres(self):
        self.client.force_login(self.agent)
        qualification = Competence.objects.create(nom="Radio fictive", code="fictive")
        fonction = FonctionAgent.objects.create(nom="Fonction fictive")
        grade = Grade.objects.filter(active=True).first()
        for nature, saisie in (
            ("grade", {"valeur": grade.pk}),
            ("fonction", {f"operation_{fonction.pk}": "attribuer"}),
            ("qualification", {f"operation_{qualification.pk}": "attribuer"}),
        ):
            with self.subTest(nature=nature):
                url = reverse("demander_profil", args=[nature])
                page = self.client.get(url, secure=True)
                self.assertTemplateUsed(page, "planning/fiche_agent.html")
                self.assertContains(page, 'id="mes-demandes" class="profil-card fiche-rubrique" data-rubrique-fiche open')
                self.assertEqual(self.client.post(url, saisie, secure=True).status_code, 302)
        self.assertCountEqual(DemandeProfil.objects.values_list("nature", flat=True),
                              ["grade", "fonction", "qualification"])
        self.client.force_login(self.technique)
        liste = self.client.get(reverse("demandes_a_traiter"), secure=True)
        self.assertEqual(sum(len(carte["dossiers"]) for carte in liste.context["cartes_agents"]), 3)
        self.assertEqual(len(liste.context["cartes_agents"]), 1)
        self.assertContains(liste, "Radio fictive")
        self.assertContains(liste, "Fonction fictive")



@override_settings(DEBUG=False)
class JournalC4Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.technique = utilisateurs.create(username="technique-fictif", is_staff=True, is_superuser=True)
        cls.agent = utilisateurs.create(username="0001", first_name="Iris", last_name="Fictive")
        cls.profil = ProfilAgent.objects.create(utilisateur=cls.agent)

    def test_protection_et_confidentialite_des_fragments(self):
        url = reverse("journal_actions")
        self.client.force_login(self.agent)
        self.assertEqual(self.client.get(url, secure=True, HTTP_X_DISPO_RESULTATS="1").status_code, 403)
        self.client.force_login(self.technique)
        JournalAction.objects.create(auteur=self.technique, action="inconnue-cle-fictive", type_objet="ancien",
                                     objet_id=12345678, details={"secret": "trace-confidentielle-fictive"})
        page = self.client.get(url, secure=True, HTTP_X_DISPO_RESULTATS="1")
        self.assertEqual(page.headers["X-Dispo-Resultats"], "1")
        self.assertContains(page, "Action historique non répertoriée")
        self.assertNotContains(page, "trace-confidentielle-fictive")
        self.assertNotContains(page, "inconnue-cle-fictive")
        self.assertNotContains(page, "12345678")
        self.assertContains(self.client.get(url, {"recherche": "trace-confidentielle-fictive"}, secure=True),
                            "Aucun événement")

    def test_tri_filtre_et_pagination_sans_n_plus_un(self):
        self.client.force_login(self.technique)
        url = reverse("journal_actions")
        def ajouter(nombre, action):
            return JournalAction.objects.bulk_create(
                JournalAction(auteur=self.technique, action=action, type_objet="planning.profilagent",
                              objet_id=self.profil.pk) for _ in range(nombre)
            )
        ajouter(3, "agent.modifier")
        with CaptureQueriesContext(connection) as petit:
            self.client.get(url, secure=True, HTTP_X_DISPO_RESULTATS="1")
        ajouter(100, "agent.modifier")
        fonctions = ajouter(20, "fonction.retirer")
        JournalAction.objects.update(date_action=timezone.now() - timedelta(days=1))
        with CaptureQueriesContext(connection) as grand:
            page = self.client.get(url, secure=True, HTTP_X_DISPO_RESULTATS="1")
        self.assertEqual(len(petit), len(grand))
        self.assertEqual(len(page.context["page"].object_list), 25)
        self.assertEqual(page.context["page"].object_list[0].pk, fonctions[-1].pk)
        page = self.client.get(url, {
            "tri": "action", "ordre": "desc", "page": 2, "agent": "Iris", "auteur": "technique",
        }, secure=True)
        self.assertEqual(page.context["page"].paginator.count, 123)
        self.assertEqual(page.context["page"].object_list[0].action, "agent.modifier")
        self.assertContains(page, 'aria-sort="descending"')
        filtre = self.client.get(url, {"categorie": "fonctions", "agent": "Iris"}, secure=True)
        self.assertEqual(filtre.context["page"].paginator.count, 20)
        self.assertContains(filtre, "Retirer une fonction")
        self.assertNotContains(filtre, "journal-resultat-refuse")

    def test_pages_erreur_sans_contexte_metier(self):
        from .erreurs import erreur_interne

        self.client.force_login(self.agent)
        self.assertContains(self.client.get(reverse("journal_actions"), secure=True), "Accès interdit", status_code=403)
        self.assertContains(self.client.get("/page-fictive/", secure=True), "Page introuvable", status_code=404)
        with patch("planning.context_processors.habilitations_requete", side_effect=OperationalError):
            erreur = erreur_interne(None)
        self.assertContains(erreur, "vérifiez son état avant de recommencer", status_code=500)
