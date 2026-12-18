"""Affichage des matrices : préférence fournie à la page et lots sur colonnes masquées (C6.3b-6)."""
import json

from django.test import TestCase
from django.urls import reverse

from . import catalogue_habilitations as cat
from .models import (
    CategorieQualification, Competence, CompetenceAgent, FonctionAgent, PreferenceOrdreMatrice,
)
from .test_services_droits import BaseHabilitations


class AffichageMatricesTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.partage = self.creer_profil("Équipe fictive", cat.CONSULTER)
        self.autre_partage = self.creer_profil("Seconde équipe fictive", cat.CONSULTER)
        self.fonction = FonctionAgent.objects.create(nom="Appui fictif")
        FonctionAgent.objects.create(nom="Ancien appui", active=False)
        self.categorie = CategorieQualification.objects.create(nom="Atelier fictif")
        self.active = Competence.objects.create(code="f-1", nom="Qualification active", categorie=self.categorie)
        self.autre_active = Competence.objects.create(code="f-2", nom="Autre qualification")
        self.archivee = Competence.objects.create(code="f-3", nom="Qualification ancienne", active=False)
        self.client.force_login(self.admin.utilisateur)
        self.urls = {
            "fonctions": reverse("fonctions_collectives"), "qualifications": reverse("qualifications_collectives"),
            **{mode: reverse("matrice_habilitations", args=[mode]) for mode in ("profils", "individuelles", "gestion")},
        }

    def masquer(self, mode, *colonnes):
        PreferenceOrdreMatrice.objects.update_or_create(
            utilisateur=self.admin.utilisateur, matrice=mode,
            defaults={"affichage": {"visibilite": {colonne: False for colonne in colonnes}}},
        )

    def test_page_et_api_fournissent_le_meme_etat(self):
        for mode, url in self.urls.items():
            with self.subTest(mode=mode):
                api = reverse("preference_matrice", args=[mode])
                for _ in range(2):
                    # Un filtre de la page ne change ni les préférences ni le catalogue du panneau.
                    page = self.client.get(url, {"recherche": "introuvable"}, secure=True)
                    etat = self.client.get(api, secure=True).json()
                    self.assertEqual(page.context["preference_matrice"], etat)
                    catalogue = page.context["catalogue_colonnes"]
                    self.assertEqual({colonne for _, _, colonnes in catalogue for colonne, _ in colonnes},
                                     {c for _, colonnes in etat["ordre"] for c in colonnes} | set(etat["identification"]))
                    self.assertContains(page, 'data-visibilite="', count=sum(len(c) for _, _, c in catalogue))
                    self.masquer(mode, etat["ordre"][0][1][0])

    def test_catalogue_complet_malgre_un_filtre_de_colonnes(self):
        page = self.client.get(self.urls["qualifications"], {"categorie": self.categorie.pk}, secure=True)
        noms = [nom for _, _, colonnes in page.context["catalogue_colonnes"] for _, nom in colonnes]
        self.assertIn("Autre qualification", noms)
        self.assertNotIn("Qualification ancienne", noms)
        fonctions = self.client.get(self.urls["fonctions"], secure=True).context["catalogue_colonnes"]
        self.assertIn("Ancien appui (archivée)", [nom for _, _, colonnes in fonctions for _, nom in colonnes])

    def test_fragment_sans_reglages(self):
        for mode, url in self.urls.items():
            with self.subTest(mode=mode):
                fragment = self.client.get(url, secure=True, HTTP_X_DISPO_RESULTATS="1")
                self.assertNotContains(fragment, "data-dialogue")
                self.assertNotIn("preference_matrice", fragment.context)

    def test_lot_sur_colonne_masquee_entierement_apercu_et_confirme(self):
        colonnes = (self.active, self.autre_active)
        self.masquer("qualifications", str(self.active.pk))
        page = self.client.get(self.urls["qualifications"], secure=True)
        # La préférence ne retire aucune cellule de la page.
        self.assertContains(page, f'data-competence="{self.active.pk}"')
        lot = [{"profil_id": self.cible.pk, "competence_id": c.pk, "action": "attribuer",
                "date_validation": "", "date_expiration": ""} for c in colonnes]
        apercu = self.client.post(self.urls["qualifications"], {"lot": json.dumps(lot)}, secure=True)
        self.assertEqual({ligne["competence"] for ligne in apercu.context["lignes"]}, set(colonnes))
        for competence in colonnes:
            self.assertContains(apercu, competence.nom)
        self.assertFalse(CompetenceAgent.objects.filter(profil=self.cible).exists())
        confirmer = reverse("confirmer_qualifications_collectives", args=[apercu.context["identifiant"]])
        self.assertEqual(self.client.post(confirmer, {"confirmation": "oui"}, secure=True).status_code, 302)
        self.assertEqual(
            set(CompetenceAgent.objects.filter(profil=self.cible).values_list("competence_id", flat=True)),
            {c.pk for c in colonnes},
        )

    def test_lot_de_droits_sur_colonne_masquee_entierement_apercu(self):
        self.masquer("profils", str(self.partage.pk))
        page = self.client.get(self.urls["profils"], secure=True)
        voulues = {self.partage.pk, self.autre_partage.pk}
        cellules = [c for ligne in page.context["lignes"] if ligne["id"] == self.cible.pk
                    for c in ligne["cellules"] if c["col"] in voulues]
        lot = {"creations": [], "cellules": [[c["cle"], c["revision"], True] for c in cellules]}
        self.assertEqual(len(lot["cellules"]), 2)
        apercu = self.client.post(self.urls["profils"], {"lot": json.dumps(lot)}, secure=True)
        self.assertContains(apercu, "Équipe fictive")
        self.assertContains(apercu, "Seconde équipe fictive")
        self.assertContains(apercu, "Confirmer la modification")
