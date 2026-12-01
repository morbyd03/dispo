from django.test import Client, TestCase
from django.urls import reverse

from . import catalogue_habilitations as cat
from .autorisations import a_habilitation
from .models import ConfirmationHabilitations, ProfilHabilitation
from .test_services_droits import BaseHabilitations


class InterfacesDroitsTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.client.force_login(self.admin.utilisateur)
        self.url = reverse("droits_agent", args=[self.cible.pk])

    def test_apercu_et_confirmation_ne_reprennent_pas_le_post(self):
        profil = self.creer_profil("Profil de recette", cat.CONSULTER)
        self.assertContains(self.client.get(self.url, secure=True), profil.nom)
        reponse = self.client.post(self.url, {"profils": [profil.pk], "delegations": [cat.MODIFIER]}, secure=True)
        self.assertContains(reponse, "Habilitations gagnées")
        self.assertFalse(a_habilitation(self.cible.utilisateur, cat.MODIFIER))
        url = reverse("confirmer_habilitations", args=[reponse.context["identifiant"]])
        self.assertEqual(self.client.get(url, secure=True).status_code, 405)
        self.assertEqual(self.client.post(url, {
            "administrateur_dispo": "on", "is_staff": "on", "delegations": [cat.EXPORT],
        }, secure=True).status_code, 302)
        self.assertTrue(a_habilitation(self.cible.utilisateur, cat.MODIFIER))
        self.assertFalse(a_habilitation(self.cible.utilisateur, cat.EXPORT))
        self.cible.utilisateur.refresh_from_db()
        self.assertFalse(self.cible.utilisateur.is_staff)
        self.assertEqual(self.client.post(url, secure=True).status_code, 404)

    def test_csrf_et_acces_direct_agents(self):
        protege = Client(enforce_csrf_checks=True)
        protege.force_login(self.admin.utilisateur)
        self.assertEqual(protege.post(self.url, secure=True).status_code, 403)
        self.client.force_login(self.cible.utilisateur)
        for nom, args in (
            ("droits_agent", [self.cible.pk]), ("liste_habilitations", []), ("ajouter_profil_habilitation", []),
        ):
            url = reverse(nom, args=args)
            self.assertEqual(self.client.get(url, secure=True).status_code, 403)
            self.assertEqual(self.client.post(url, secure=True).status_code, 405 if nom == "liste_habilitations" else 403)

    def test_permission_hors_catalogue_et_cible_technique(self):
        self.assertContains(self.client.post(self.url, {"delegations": ["auth.change_user"]}, secure=True),
                            "Sélectionnez un choix valide")
        self.assertFalse(ConfirmationHabilitations.objects.exists())
        profil = self.creer_agent("technique-cible")
        profil.utilisateur.is_staff = True
        profil.utilisateur.save(update_fields=["is_staff"])
        url = reverse("droits_agent", args=[profil.pk])
        self.assertEqual(self.client.get(url, secure=True).status_code, 403)
        self.assertEqual(self.client.post(url, secure=True).status_code, 403)

    def test_stockage_serveur_creation_et_affichage(self):
        url = reverse("ajouter_profil_habilitation")
        reponse = self.client.post(url, {"nom": "Permanence", "droits": [cat.CONSULTER]}, secure=True)
        self.assertContains(reponse, "Permanence")
        self.assertFalse(ProfilHabilitation.objects.filter(nom="Permanence").exists())
        confirmer = reverse("confirmer_habilitations", args=[reponse.context["identifiant"]])
        self.assertEqual(self.client.post(confirmer, {"nom": "Autre"}, secure=True).status_code, 302)
        self.assertTrue(ProfilHabilitation.objects.filter(nom="Permanence").exists())
        self.assertContains(self.client.get(reverse("liste_habilitations"), secure=True), "Permanence")
