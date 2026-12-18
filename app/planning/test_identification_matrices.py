"""Structure commune des matrices : identification, archives et colonnes (C6.3b-5)."""
import re
from datetime import date

from django.test import SimpleTestCase, TestCase
from django.test.utils import CaptureQueriesContext
from django.db import connection
from django.urls import reverse

from . import catalogue_habilitations as cat
from .identites_matrices import cle_nom, homonymes
from .models import CategorieQualification, Competence, CompetenceAgent, FonctionAgent
from .test_services_droits import BaseHabilitations


class CleNomTests(SimpleTestCase):
    def test_accents_casse_espaces_et_tirets_se_confondent(self):
        self.assertEqual(cle_nom("Évrard", "Jean-Luc"), cle_nom(" EVRARD ", "jean  luc"))
        self.assertNotEqual(cle_nom("Martin", "Paul"), cle_nom("Martin", "Paule"))


class IdentificationMatricesTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()
        for profil, prenom, nom in (
            (self.admin, "Iris", "Évrard"), (self.cible, "IRIS", "evrard"), (self.autre, "Alex", "Benard"),
        ):
            profil.utilisateur.first_name, profil.utilisateur.last_name = prenom, nom
            profil.utilisateur.save()
        self.partage = self.creer_profil("Équipe fictive", cat.CONSULTER)
        self.fonction = FonctionAgent.objects.create(nom="Appui fictif")
        self.categorie = CategorieQualification.objects.create(nom="Atelier fictif")
        self.autre_categorie = CategorieQualification.objects.create(nom="Conduite fictive")
        self.active = Competence.objects.create(code="f-1", nom="Qualification active", categorie=self.categorie)
        self.client.force_login(self.admin.utilisateur)
        self.urls = {
            "fonctions": reverse("fonctions_collectives"), "qualifications": reverse("qualifications_collectives"),
            **{mode: reverse("matrice_habilitations", args=[mode]) for mode in ("profils", "individuelles", "gestion")},
        }

    def ouvrir(self, mode, **filtres):
        reponse = self.client.get(self.urls[mode], filtres, secure=True)
        self.assertEqual(reponse.status_code, 200)
        return reponse

    def identites(self, reponse):
        profils = {ligne["profil"].pk if "profil" in ligne else ligne["id"]: ligne["identite"]
                   for ligne in reponse.context["lignes"]}
        return profils

    def test_homonymes_signales_meme_si_un_seul_est_affiche(self):
        self.assertEqual(homonymes(), {cle_nom("Évrard", "Iris")})
        for mode in ("fonctions", "qualifications", "profils", "individuelles"):
            with self.subTest(mode=mode):
                identites = self.identites(self.ouvrir(mode))
                self.assertTrue(identites[self.admin.pk]["repere_necessaire"])
                self.assertTrue(identites[self.cible.pk]["repere_necessaire"])
                self.assertFalse(identites[self.autre.pk]["repere_necessaire"])
                seul = self.ouvrir(mode, recherche=self.cible.utilisateur.username)
                self.assertEqual(list(self.identites(seul)), [self.cible.pk])
                self.assertContains(seul, '<small>agent</small>', html=True)
                self.assertContains(seul, 'aria-label="Sélectionner')
                self.assertTrue(self.identites(seul)[self.cible.pk]["repere_necessaire"])

    def test_identite_incomplete_et_compte_desactive(self):
        utilisateur = self.autre.utilisateur
        for prenom, nom, parties, repere in (
            ("", "Benard", ["Benard"], "autre"), ("Alex", "", ["Alex"], "autre"), ("", "", ["autre"], ""),
        ):
            utilisateur.first_name, utilisateur.last_name, utilisateur.is_active = prenom, nom, False
            utilisateur.save()
            for mode in ("fonctions", "profils"):
                identite = self.identites(self.ouvrir(mode, desactives="on"))[self.autre.pk]
                self.assertEqual((identite["parties"], identite["repere"]), (parties, repere))
                self.assertTrue(identite["repere_necessaire"])
                self.assertIn("Désactivé", identite["marques"])
                self.assertTrue(identite["libelle"].endswith("autre · Désactivé"))

    def test_identite_longue_complete_et_echappee(self):
        long = "Référent véhicules et matériels du centre de secours principal & annexes"
        self.partage.nom = long
        self.partage.archive = True
        self.partage.save()
        reponse = self.ouvrir("gestion", archives="on")
        self.assertContains(reponse, long.replace("&", "&amp;") + " · Archivé")
        self.assertEqual(self.identites(reponse)[self.partage.pk]["marques"], ["Archivé"])

    def test_structure_commune_des_cinq_matrices(self):
        attendues = {
            "fonctions": ["matricule", "grade", "statut"],
            "qualifications": ["matricule", "grade", "statut", "archives"],
            "profils": ["matricule", "grade", "statut"], "individuelles": ["matricule", "grade", "statut"],
            "gestion": ["titulaires"],
        }
        for mode, secondaires in attendues.items():
            with self.subTest(mode=mode):
                contenu = self.ouvrir(mode).content.decode()
                table = contenu[contenu.index("<table"):contenu.index("</table>")]
                entete = table[:table.index("</thead>")]
                colonnes = re.findall(r'<col data-(?:col|ordre-colonne)="([^"]+)">', entete)
                metier = re.findall(r'<th [^>]*data-ordre-colonne="([^"]+)"', entete)
                archives = ["archives"] if "archives" in secondaires else []
                avant = [c for c in secondaires if c != "archives"]
                self.assertEqual(colonnes, ["selection", "identite", *avant, *metier, *archives])
                corps = table[table.index("<tbody"):]
                for ligne in re.findall(r"<tr id=.*?</tr>", corps, re.S):
                    self.assertEqual(len(re.findall(r"<t[hd][ >]", ligne)), len(colonnes))
                    self.assertEqual(ligne.count('class="identite-matrice"'), 1)
                tris = ["nom", "nombre"] if mode == "gestion" else ["nom", "prenom", "matricule", "grade", "statut"]
                self.assertEqual(re.findall(r'data-tri="(\w+)"', entete), tris)

    def test_tris_nom_et_prenom_dans_la_meme_colonne(self):
        for critere in ("nom", "prenom"):
            for ordre, sens in (("asc", "ascending"), ("desc", "descending")):
                reponse = self.ouvrir("qualifications", tri=critere, ordre=ordre)
                self.assertContains(reponse, f'aria-sort="{sens}"', count=1)
                noms = [ligne["profil"].utilisateur.username for ligne in reponse.context["lignes"]]
                self.assertEqual(noms.index("autre"), 0 if ordre == "asc" else 2)

    def test_archives_compactes_avec_detail_complet_en_lecture_seule(self):
        for rang in range(5):
            archivee = Competence.objects.create(
                code=f"arch-{rang}", nom=f"Archive {rang} & suite", active=False,
                categorie=self.categorie if rang else self.autre_categorie,
            )
            CompetenceAgent.objects.create(
                profil=self.cible, competence=archivee, date_validation=date(2020, 1, 1 + rang),
                date_expiration=date(2024, 2, 1 + rang) if rang else None,
            )
        contenu = self.ouvrir("qualifications").content.decode()
        self.assertEqual(contenu.count("data-archives>"), 1)
        detail = contenu[contenu.index('<details class="archives-agent"'):]
        detail = detail[:detail.index("</details>")]
        self.assertIn('aria-label="5 qualifications archivées · evrard IRIS · agent"', detail)
        self.assertEqual(detail.count('class="qualification-archivee"'), 5)
        self.assertIn("Archive 0 &amp; suite · Archivée", detail)
        self.assertIn("Conduite fictive", detail)
        self.assertIn("Début 01/01/2020 · Fin —", detail)
        self.assertIn("Début 05/01/2020 · Fin 05/02/2024", detail)
        for commande in ("<button", "<input", "<a ", "data-basculer", "data-dates"):
            self.assertNotIn(commande, detail)
        filtree = self.ouvrir("qualifications", categorie=self.autre_categorie.pk).content.decode()
        self.assertIn('aria-label="1 qualification archivée · evrard IRIS · agent"', filtree)

    def test_nombre_de_requetes_independant_des_homonymes(self):
        def mesurer():
            nombres = []
            for mode in self.urls:
                with CaptureQueriesContext(connection) as capture:
                    self.ouvrir(mode)
                nombres.append(len(capture))
            return nombres

        mesurer()
        avant = mesurer()
        for rang in range(8):
            agent = self.creer_agent(f"h{rang}")
            agent.utilisateur.first_name, agent.utilisateur.last_name = "Iris", "Évrard"
            agent.utilisateur.save()
        self.assertEqual(mesurer(), avant)
