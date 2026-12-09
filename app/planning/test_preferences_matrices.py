import json

from django.contrib.auth.models import Permission
from django.test import Client, TestCase
from django.urls import reverse

from .models import CategorieQualification, Competence, FonctionAgent, Grade, PreferenceOrdreMatrice
from .test_services_droits import BaseHabilitations


class PreferencesMatricesTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.a = FonctionAgent.objects.create(nom="Appui fictif")
        self.b = FonctionAgent.objects.create(nom="Bureau fictif")
        self.categorie = CategorieQualification.objects.create(nom="Équipe fictive")
        self.qualification = Competence.objects.create(nom="Évaluation fictive", code="f-a", categorie=self.categorie)
        self.autre_qualification = Competence.objects.create(nom="Autre qualification", code="f-b")
        self.navigateur = Client(enforce_csrf_checks=True)
        self.navigateur.force_login(self.admin.utilisateur)
        self.navigateur.get(reverse("fonctions_collectives"), secure=True)
        self.jeton = self.navigateur.cookies["csrftoken"].value

    def ouvrir(self, mode, navigateur=None):
        return (navigateur or self.navigateur).get(reverse("preference_matrice", args=[mode]), secure=True)

    def enregistrer(self, mode, ordre, revision="", **champs):
        return self.navigateur.post(
            reverse("preference_matrice", args=[mode]),
            json.dumps({"ordre": ordre, "revision": revision, **champs}), content_type="application/json",
            secure=True, HTTP_ORIGIN="https://testserver", HTTP_X_CSRFTOKEN=self.jeton,
        )

    def test_persistance_conflit_restauration_et_nouvelle_colonne(self):
        depart = self.ouvrir("fonctions").json()
        colonnes = depart["ordre"][0][1]
        inverse = [["fonctions", list(reversed(colonnes))]]
        sauvegarde = self.enregistrer("fonctions", inverse).json()
        appareil = Client()
        appareil.force_login(self.admin.utilisateur)
        self.assertEqual(self.ouvrir("fonctions", appareil).json(), sauvegarde)
        self.assertEqual(self.ouvrir("qualifications", appareil).json()["revision"], "")
        self.assertEqual(self.enregistrer("fonctions", [], depart["revision"]).status_code, 409)
        nouveau = FonctionAgent.objects.create(nom="Aide fictive")
        retrouve = self.ouvrir("fonctions", appareil).json()
        self.assertEqual(retrouve["ordre"][0][1], [*inverse[0][1], str(nouveau.pk)])
        supprime = str(self.a.pk)
        self.a.delete()
        retrouve = self.ouvrir("fonctions", appareil).json()
        self.assertNotIn(supprime, retrouve["ordre"][0][1])
        self.assertEqual(self.enregistrer("fonctions", [], sauvegarde["revision"]).status_code, 200)
        self.assertEqual(self.ouvrir("fonctions", appareil).json()["ordre"][0][1],
                         [str(pk) for pk in FonctionAgent.objects.order_by("nom", "pk").values_list("pk", flat=True)])

    def test_permissions_csrf_et_isolation(self):
        autre = self.autre.utilisateur
        appareil = Client()
        self.assertEqual(self.ouvrir("fonctions", appareil).status_code, 302)
        appareil.force_login(autre)
        for mode in ("profils", "gestion", "individuelles", "fonctions", "qualifications"):
            self.assertEqual(self.ouvrir(mode, appareil).status_code, 403)
        autre.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning", codename__in=["consulter_agents", "attribuer_fonction"],
        ))
        appareil.force_login(autre)
        self.assertEqual(self.ouvrir("fonctions", appareil).status_code, 200)
        self.assertEqual(self.ouvrir("profils", appareil).status_code, 403)
        self.assertEqual(self.enregistrer("fonctions", [["fonctions", [str(self.b.pk)]]]).status_code, 200)
        self.assertEqual(self.ouvrir("fonctions", appareil).json()["revision"], "")
        self.assertEqual(self.enregistrer("fonctions", [], utilisateur=autre.pk).status_code, 400)
        reponse = self.navigateur.post(
            reverse("preference_matrice", args=["fonctions"]), "{}", content_type="application/json",
            secure=True, HTTP_ORIGIN="https://testserver",
        )
        self.assertEqual(reponse.status_code, 403)
        self.assertEqual(PreferenceOrdreMatrice.objects.count(), 1)

    def test_groupes_autorises_et_entrees_invalides(self):
        groupes = self.ouvrir("qualifications").json()["ordre"]
        a = str(self.qualification.pk)
        groupe = f"categorie-{self.categorie.pk}"
        for invalide in (
            [["sans-categorie", [a]]], [[groupe, [a, a]]], [[groupe, [int(a)]]],
            [["inconnue", [a]]], [[groupe, [a]], [groupe, [a]]], [[[], []]],
        ):
            self.assertEqual(self.enregistrer("qualifications", invalide).status_code, 400)
        ordre = self.enregistrer("qualifications", list(reversed(groupes))).json()["ordre"]
        self.assertEqual(ordre, list(reversed(groupes)))
        self.qualification.active = False
        self.qualification.save()
        self.assertNotIn(groupe, dict(self.ouvrir("qualifications").json()["ordre"]))
        for mode in ("profils", "individuelles", "gestion"):
            self.assertEqual(self.ouvrir(mode).status_code, 200)

    def test_recherche_referentiel_insensible_aux_accents(self):
        Grade.objects.create(code="FICTIF", nom="Échelon fictif", ordre=51)
        url = reverse("liste_referentiel_agents", args=["grades"])
        reponse = self.navigateur.get(url, {"recherche": "ECHELON"}, secure=True)
        self.assertContains(reponse, "Échelon fictif")
