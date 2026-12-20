from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from . import catalogue_habilitations as cat
from .autorisations import provenance_habilitations
from .models import (
    CategorieQualification, Competence, CompetenceAgent, DemandeProfil, FonctionAgent, JournalAction, ProfilAgent,
)
from .services.demandes_profil import creer_demande_groupee
from .services.lots_habilitations import normaliser
from .test_services_droits import BaseHabilitations


class SelectionCompacteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.agent = get_user_model().objects.create_user("00971", "selection@example.test")
        cls.profil = ProfilAgent.objects.create(utilisateur=cls.agent)
        categorie = CategorieQualification.objects.create(nom="Radio de démonstration")
        cls.a = Competence.objects.create(nom="Liaison alpha", code="liaison-alpha", categorie=categorie)
        cls.b = Competence.objects.create(nom="Liaison bravo", code="liaison-bravo", categorie=categorie)
        cls.c = Competence.objects.create(nom="Liaison charlie", code="liaison-charlie")
        CompetenceAgent.objects.create(profil=cls.profil, competence=cls.b, date_validation="2025-01-01")

    def setUp(self):
        self.client.force_login(self.agent)
        self.url = reverse("demander_profil", args=["qualification"])

    @property
    def saisie(self):
        return {
            f"operation_{self.a.pk}": "attribuer", f"debut_{self.a.pk}": "2026-03-08",
            f"operation_{self.b.pk}": "modifier", f"fin_{self.b.pk}": "2028-01-19",
            # A-3 (C6.6) : justification par élément à la place du commentaire global.
            f"justification_{self.a.pk}": "Brouillon fictif",
        }

    def test_groupes_fermes_et_reservation_sans_commande(self):
        creer_demande_groupee(auteur_id=self.agent.pk, nature="qualification", propositions=[
            {"operation": "attribuer", "valeur": self.c.pk},
        ])
        reponse = self.client.get(self.url, secure=True)
        self.assertContains(reponse, "<h4>Radio de démonstration</h4>", count=1)
        self.assertContains(reponse, "Une demande concernant cet élément est déjà en attente.", count=1)
        self.assertNotContains(reponse, f'name="operation_{self.c.pk}"')
        lignes = reponse.context["nouvelle_demande"]["selection"]["groupes"]
        selection = {ligne["cible"].pk: ligne for groupe in lignes for ligne in groupe["lignes"]}
        self.assertFalse(selection[self.a.pk]["ouverte"])
        self.assertFalse(selection[self.b.pk]["ouverte"])
        self.assertTrue(selection[self.c.pk]["reservee"])

    def test_filtrer_retirer_et_deposer_sans_javascript(self):
        reponse = self.client.post(self.url, {
            **self.saisie, "action": "filtrer", "recherche_elements": self.a.code,
        }, secure=True)
        selection = reponse.context["nouvelle_demande"]["selection"]
        preparees = {ligne["cible"].pk: ligne for ligne in selection["preparees"]}
        self.assertTrue(preparees[self.b.pk]["masquee"])
        self.assertFalse(preparees[self.a.pk]["masquee"])
        self.assertContains(reponse, "2028-01-19")
        self.assertContains(reponse, "Brouillon fictif")
        self.assertFalse(DemandeProfil.objects.exists())
        reponse = self.client.post(self.url, {**self.saisie, "retirer_element": self.b.pk}, secure=True)
        self.assertEqual(len(reponse.context["nouvelle_demande"]["selection"]["preparees"]), 1)
        self.assertFalse(DemandeProfil.objects.exists())
        self.assertEqual(self.client.post(self.url, {**self.saisie, "action": "deposer"}, secure=True).status_code, 302)
        demande = DemandeProfil.objects.get()
        self.assertEqual(demande.elements.count(), 2)
        self.assertEqual(demande.elements.get(reference=self.b.pk).proposee, ["2025-01-01", "2028-01-19"])
        self.assertEqual(self.profil.attributions_competences.count(), 1)

    def test_erreur_revele_la_ligne_filtree_et_preserve_les_autres(self):
        reponse = self.client.post(self.url, {
            **self.saisie, f"fin_{self.b.pk}": "date invalide", "recherche_elements": self.a.code,
        }, secure=True)
        selection = reponse.context["nouvelle_demande"]["selection"]
        preparees = {ligne["cible"].pk: ligne for ligne in selection["preparees"]}
        self.assertTrue(preparees[self.b.pk]["ouverte"])
        self.assertFalse(preparees[self.b.pk]["masquee"])
        self.assertContains(reponse, "Saisissez une date valide.")
        self.assertContains(reponse, "2026-03-08")
        self.assertContains(reponse, "Brouillon fictif")
        self.assertFalse(DemandeProfil.objects.exists())


class JournalDelegueTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.url = reverse("journal_actions")
        self.lecteur = self.cible.utilisateur
        self.direct = Permission.objects.get(content_type__model="profilhabilitation",
                                             codename="consulter_journal_actions")
        fonction = FonctionAgent.objects.create(nom="Fonction fictive")
        self.demande = creer_demande_groupee(
            auteur_id=self.autre.utilisateur_id, nature="fonction", commentaire="Commentaire privé fictif",
            propositions=[{"operation": "attribuer", "valeur": fonction.pk}],
        )
        JournalAction.objects.create(
            auteur=self.admin.utilisateur, action="fonction.attribuer", type_objet="planning.profilagent",
            objet_id=self.autre.pk, details={"fonction_id": fonction.pk,
                                           "element_demande_id": self.demande.elements.get().pk,
                                           "secret": "Détail brut fictif"},
        )
        JournalAction.objects.create(auteur=self.admin.utilisateur, action="compte.revoquer_sessions",
                                     type_objet="auth.user", objet_id=self.autre.utilisateur_id)

    def journal(self, **options):
        return self.client.get(self.url, secure=True, **options)

    def test_portee_du_journal_et_destinations_gardees(self):
        self.lecteur.user_permissions.add(self.direct)
        self.client.force_login(self.lecteur)
        self.assertEqual(set(provenance_habilitations(self.lecteur)), {cat.JOURNAL})
        page = self.journal()
        self.assertContains(page, "Attribuer une fonction")
        self.assertContains(page, "Révoquer les sessions d’un agent")
        for secret in ("Commentaire privé fictif", "Détail brut fictif", "Voir la demande associée"):
            self.assertNotContains(page, secret)
        self.assertContains(self.client.get(reverse("mon_profil"), secure=True), f'href="{self.url}"')
        self.assertEqual(self.journal(HTTP_X_DISPO_RESULTATS="1").headers["X-Dispo-Resultats"], "1")
        self.assertEqual(self.client.get(reverse("traiter_demande_profil", args=[self.demande.pk]),
                                         secure=True).status_code, 403)
        compteur = JournalAction.objects.count()
        for methode in (self.client.post, self.client.patch, self.client.delete):
            self.assertEqual(methode(self.url, secure=True).status_code, 405)
        self.assertEqual(JournalAction.objects.count(), compteur)

    def test_acces_globaux_technique_et_metier(self):
        technique = get_user_model().objects.create_user("tech-fictif", is_superuser=True, is_staff=True)
        for titulaire in (self.admin.utilisateur, technique):
            self.client.force_login(titulaire)
            self.assertContains(self.journal(), "Voir la demande associée")

    def test_sources_cumulees_et_retrait(self):
        self.client.force_login(self.lecteur)
        for entetes in ({}, {"HTTP_X_DISPO_RESULTATS": "1"}):
            self.assertEqual(self.journal(**entetes).status_code, 403)
        self.assertNotContains(self.client.get(reverse("mon_profil"), secure=True), f'href="{self.url}"')
        profil = self.creer_profil("Lecture du journal", cat.JOURNAL)
        profil.groupe.user_set.add(self.lecteur)
        self.lecteur.user_permissions.add(self.direct)
        self.assertEqual(self.journal().status_code, 200)
        self.lecteur.user_permissions.remove(self.direct)
        self.assertEqual(self.journal().status_code, 200)
        profil.groupe.user_set.remove(self.lecteur)
        self.assertEqual(self.journal(HTTP_X_DISPO_RESULTATS="1").status_code, 403)

    def test_matrices_individuelles_et_profil(self):
        self.client.force_login(self.admin.utilisateur)
        for mode in ("individuelles", "gestion"):
            self.assertContains(self.client.get(reverse("matrice_habilitations", args=[mode]), secure=True),
                                "Consulter le journal des actions")
        self.appliquer(normaliser("individuelles", [[self.cible.pk, cat.JOURNAL, True]], []))
        self.assertIn(cat.JOURNAL, provenance_habilitations(self.lecteur))
        profil = self.creer_profil("Lecteurs fictifs")
        self.appliquer(normaliser("gestion", [[profil.pk, cat.JOURNAL, True]], []))
        profil.groupe.user_set.add(self.autre.utilisateur)
        self.assertEqual(provenance_habilitations(self.autre.utilisateur)[cat.JOURNAL], [profil.nom])
        self.assertFalse(self.groupe.permissions.exists())
