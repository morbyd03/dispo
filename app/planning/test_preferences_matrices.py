import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import skipUnless

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import connection, connections
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, TestCase, TransactionTestCase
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

    def regler(self, mode, affichage, revision=""):
        return self.navigateur.post(
            reverse("preference_matrice", args=[mode]),
            json.dumps({"affichage": affichage, "revision": revision}), content_type="application/json",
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

    def test_affichage_par_defaut_des_cinq_matrices(self):
        agent = {"matricule": False, "grade": False, "statut": False}
        attendus = {
            "fonctions": agent, "profils": agent, "individuelles": agent,
            "qualifications": {**agent, "archives": True}, "gestion": {"titulaires": False},
        }
        for mode, identification in attendus.items():
            etat = self.ouvrir(mode).json()
            self.assertEqual(etat["identification"], identification)
            self.assertEqual(etat["affichage"], {
                "visibilite": {}, "largeurs": {}, "commandes": "auto", "presentation": "auto",
            })
        self.assertFalse(PreferenceOrdreMatrice.objects.exists())

    def test_changements_independants_fusionnes_et_retablis(self):
        a, b = str(self.a.pk), str(self.b.pk)
        ordre = [["fonctions", [b, a]]]
        etat = self.enregistrer("fonctions", ordre).json()
        for changement in (
            {"largeurs": {a: 120}}, {"largeurs": {b: "compacte", "identite": 380}}, {"largeurs": {"grade": "developpee"}},
            {"visibilite": {a: False, "grade": True}}, {"commandes": "compact", "presentation": "fiche"},
        ):
            reponse = self.regler("fonctions", changement, etat["revision"])
            self.assertEqual(reponse.status_code, 200)
            self.assertNotEqual(reponse.json()["revision"], etat["revision"])
            etat = reponse.json()
        self.assertEqual(etat["affichage"], {
            "visibilite": {a: False, "grade": True},
            "largeurs": {a: 120, b: "compacte", "identite": 380, "grade": "developpee"},
            "commandes": "compact", "presentation": "fiche",
        })
        self.assertEqual(etat["ordre"][0][1][:2], [b, a])
        self.assertEqual(self.ouvrir("fonctions").json(), etat)
        etat = self.enregistrer("fonctions", [], etat["revision"]).json()
        self.assertEqual(etat["affichage"]["largeurs"][a], 120)
        etat = self.regler("fonctions", {"largeurs": {a: None}, "commandes": None}, etat["revision"]).json()
        self.assertEqual(etat["affichage"]["largeurs"], {b: "compacte", "identite": 380, "grade": "developpee"})
        self.assertEqual(etat["affichage"]["commandes"], "auto")
        etat = self.regler("fonctions", {"largeurs": None}, etat["revision"]).json()
        self.assertEqual(etat["affichage"]["largeurs"], {})
        self.assertEqual(etat["affichage"]["visibilite"], {a: False, "grade": True})

    def test_affichage_invalide_refuse_sans_ecriture(self):
        a = str(self.a.pk)
        archivee = Competence.objects.create(nom="Archivée fictive", code="f-c", active=False)
        for mode, invalide in (
            ("fonctions", {}), ("fonctions", []), ("fonctions", None), ("fonctions", {"autre": True}),
            ("fonctions", {"visibilite": {}}), ("fonctions", {"visibilite": [a]}),
            ("fonctions", {"visibilite": {a: 0}}), ("fonctions", {"visibilite": {a: "false"}}),
            ("fonctions", {"visibilite": {"identite": False}}), ("fonctions", {"visibilite": {"selection": False}}),
            ("fonctions", {"visibilite": {"999999": False}}), ("fonctions", {"visibilite": {"archives": False}}),
            ("fonctions", {"visibilite": {"titulaires": False}}), ("gestion", {"visibilite": {"matricule": False}}),
            ("qualifications", {"largeurs": {str(archivee.pk): 120}}),
            *(("fonctions", {"largeurs": {a: largeur}}) for largeur in (39, 381, True, 120.5, "120", "large", [120])),
            ("fonctions", {"largeurs": {"selection": 44}}), ("fonctions", {"largeurs": {a: 120, "inconnue": 120}}),
            ("fonctions", {"commandes": "autre"}), ("fonctions", {"commandes": ["auto"]}),
            ("fonctions", {"presentation": True}),
        ):
            with self.subTest(mode=mode, invalide=invalide):
                self.assertEqual(self.regler(mode, invalide).status_code, 400)
        self.assertEqual(self.enregistrer("fonctions", [], affichage={"largeurs": {a: 120}}).status_code, 400)
        self.assertFalse(PreferenceOrdreMatrice.objects.exists())

    def test_isolation_par_compte_et_par_matrice(self):
        modes = ("fonctions", "qualifications", "profils", "individuelles", "gestion")
        for rang, mode in enumerate(modes):
            self.assertEqual(self.regler(mode, {"largeurs": {"identite": 200 + rang}}).status_code, 200)
        for rang, mode in enumerate(modes):
            self.assertEqual(self.ouvrir(mode).json()["affichage"]["largeurs"], {"identite": 200 + rang})
        second = self.cible.utilisateur
        second.groups.add(self.groupe)
        appareil = Client()
        appareil.force_login(second)
        for mode in modes:
            etat = self.ouvrir(mode, appareil).json()
            self.assertEqual((etat["revision"], etat["affichage"]["largeurs"]), ("", {}))

    def test_droit_retire_refuse_la_lecture_et_l_ecriture(self):
        etat = self.regler("profils", {"largeurs": {"identite": 200}}).json()
        self.admin.utilisateur.groups.clear()
        self.assertEqual(self.ouvrir("profils").status_code, 403)
        self.assertEqual(self.regler("profils", {"largeurs": {"identite": 300}}, etat["revision"]).status_code, 403)
        self.assertEqual(self.enregistrer("profils", [], etat["revision"]).status_code, 403)
        preference = PreferenceOrdreMatrice.objects.get()
        self.assertEqual((preference.affichage, str(preference.revision)),
                         ({"largeurs": {"identite": 200}}, etat["revision"]))

    def test_conflit_ne_perd_aucun_changement_independant(self):
        a, b = str(self.a.pk), str(self.b.pk)
        depart = self.enregistrer("fonctions", [["fonctions", [a, b]]]).json()["revision"]
        etat = self.regler("fonctions", {"largeurs": {a: 120}}, depart).json()
        for changement in ({"largeurs": {b: 200}}, {"visibilite": {a: False}}):
            self.assertEqual(self.regler("fonctions", changement, depart).status_code, 409)
            etat = self.regler("fonctions", changement, self.ouvrir("fonctions").json()["revision"]).json()
        self.assertEqual(self.enregistrer("fonctions", [["fonctions", [b, a]]], depart).status_code, 409)
        etat = self.enregistrer("fonctions", [["fonctions", [b, a]]], etat["revision"]).json()
        self.assertEqual(etat["affichage"]["largeurs"], {a: 120, b: 200})
        self.assertEqual(etat["affichage"]["visibilite"], {a: False})
        self.assertEqual(etat["ordre"][0][1][:2], [b, a])

    def test_archivage_et_reactivation_avec_l_ancien_format(self):
        groupe = f"categorie-{self.categorie.pk}"
        b, c = (Competence.objects.create(nom=nom, code=code, categorie=self.categorie)
                for nom, code in (("Bravo fictif", "f-d"), ("Charlie fictif", "f-e")))
        ids = [str(c.pk), str(self.qualification.pk), str(b.pk)]
        archive = ids[1]
        etat = self.enregistrer("qualifications", [[groupe, ids], ["sans-categorie", [str(self.autre_qualification.pk)]]]).json()
        etat = self.regler("qualifications", {"largeurs": {archive: 90}, "visibilite": {archive: False}}, etat["revision"]).json()
        self.qualification.active = False
        self.qualification.save()

        etat = self.ouvrir("qualifications").json()
        self.assertEqual(dict(etat["ordre"])[groupe], [ids[0], ids[2]])
        self.assertEqual((etat["affichage"]["largeurs"], etat["affichage"]["visibilite"]), ({}, {}))
        # Ancien format : l'appareil ne connaît pas l'élément archivé et renvoie l'ordre complet visible.
        etat = self.enregistrer("qualifications", list(reversed(etat["ordre"])), etat["revision"]).json()
        etat = self.regler("qualifications", {"largeurs": {ids[0]: 150}}, etat["revision"]).json()
        self.assertNotIn(archive, dict(etat["ordre"])[groupe])

        self.qualification.active = True
        self.qualification.save()
        etat = self.ouvrir("qualifications").json()
        self.assertEqual([cle for cle, _ in etat["ordre"] if cle in {"sans-categorie", groupe}], ["sans-categorie", groupe])
        self.assertEqual(dict(etat["ordre"])[groupe], ids)
        self.assertEqual(etat["affichage"]["largeurs"], {archive: 90, ids[0]: 150})
        self.assertEqual(etat["affichage"]["visibilite"], {archive: False})

    def test_categorie_entierement_archivee_et_restauration_explicite(self):
        groupe = f"categorie-{self.categorie.pk}"
        archive, autre = str(self.qualification.pk), str(self.autre_qualification.pk)
        etat = self.enregistrer("qualifications", [["sans-categorie", [autre]], [groupe, [archive]]]).json()
        etat = self.regler("qualifications", {"largeurs": {archive: 90}}, etat["revision"]).json()
        Competence.objects.filter(pk=self.qualification.pk).update(active=False)
        etat = self.enregistrer("qualifications", [["sans-categorie", [autre]]], etat["revision"]).json()
        memorise = PreferenceOrdreMatrice.objects.get()
        self.assertIn([groupe, [archive]], memorise.ordre)
        self.assertNotIn(groupe, dict(etat["ordre"]))
        Competence.objects.filter(pk=self.qualification.pk).update(active=True)
        retabli = [cle for cle, _ in self.ouvrir("qualifications").json()["ordre"]]
        self.assertLess(retabli.index("sans-categorie"), retabli.index(groupe))
        Competence.objects.filter(pk=self.qualification.pk).update(active=False)
        etat = self.enregistrer("qualifications", [], etat["revision"]).json()
        self.regler("qualifications", {"largeurs": None}, etat["revision"])
        memorise.refresh_from_db()
        self.assertEqual((memorise.ordre, memorise.affichage), ([], {}))

    def test_ajout_visible_par_defaut_et_suppression_nettoyee(self):
        a, b = str(self.a.pk), str(self.b.pk)
        etat = self.regler("fonctions", {"visibilite": {a: False}, "largeurs": {a: 100, b: 110}}).json()
        nouvelle = str(FonctionAgent.objects.create(nom="Nouvelle fictive").pk)
        etat = self.ouvrir("fonctions").json()
        self.assertIn(nouvelle, etat["ordre"][0][1])
        self.assertNotIn(nouvelle, etat["affichage"]["visibilite"])
        self.a.delete()
        etat = self.ouvrir("fonctions").json()
        self.assertEqual((etat["affichage"]["visibilite"], etat["affichage"]["largeurs"]), ({}, {b: 110}))
        self.regler("fonctions", {"largeurs": {nouvelle: 130}}, etat["revision"])
        self.assertEqual(PreferenceOrdreMatrice.objects.get().affichage, {"largeurs": {b: 110, nouvelle: 130}})


class MigrationAffichageMatricesTests(TransactionTestCase):
    avant = ("planning", "0037_longueur_code_statut_disponibilite")
    apres = ("planning", "0038_affichage_matrices")

    def migrer(self, cible):
        executant = MigrationExecutor(connection)
        executant.migrate([cible])
        return MigrationExecutor(connection).loader.project_state([cible]).apps

    def test_aller_retour_sans_perte_de_l_ordre(self):
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(
            [n for n in MigrationExecutor(connection).loader.graph.leaf_nodes() if n[0] == "planning"]))
        anciens = self.migrer(self.avant)
        compte = anciens.get_model("auth", "User").objects.create(username="000104")
        Ancienne = anciens.get_model("planning", "PreferenceOrdreMatrice")
        ligne = Ancienne.objects.create(utilisateur=compte, matrice="fonctions", ordre=[["fonctions", ["2", "1"]]])

        Nouvelle = self.migrer(self.apres).get_model("planning", "PreferenceOrdreMatrice")
        migree = Nouvelle.objects.get(pk=ligne.pk)
        self.assertEqual((migree.ordre, migree.revision, migree.affichage), (ligne.ordre, ligne.revision, {}))
        Nouvelle.objects.filter(pk=ligne.pk).update(affichage={"largeurs": {"1": 120}})
        # Une image antérieure ignore la colonne : modification puis création.
        Ancienne.objects.update_or_create(utilisateur=compte, matrice="fonctions", defaults={"ordre": []})
        creee = Ancienne.objects.create(utilisateur=compte, matrice="gestion")
        self.assertEqual(Nouvelle.objects.get(pk=ligne.pk).affichage, {"largeurs": {"1": 120}})
        self.assertEqual(Nouvelle.objects.get(pk=creee.pk).affichage, {})

        Ancienne = self.migrer(self.avant).get_model("planning", "PreferenceOrdreMatrice")
        self.assertEqual(Ancienne.objects.get(pk=ligne.pk).revision, ligne.revision)
        self.assertEqual(Ancienne.objects.count(), 2)
        Nouvelle = self.migrer(self.apres).get_model("planning", "PreferenceOrdreMatrice")
        self.assertEqual(set(Nouvelle.objects.values_list("pk", flat=True)), {ligne.pk, creee.pk})
        with connection.cursor() as curseur:
            self.assertEqual(curseur.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(curseur.execute("PRAGMA foreign_key_check").fetchall(), [])


@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3",
            "Nécessite deux connexions à la base SQLite fictive sur disque.")
class ConcurrencePreferencesMatricesTests(TransactionTestCase):
    def setUp(self):
        self.compte = get_user_model().objects.create_superuser(username="racine")
        self.a, self.b = (str(FonctionAgent.objects.create(nom=nom).pk) for nom in ("Appui fictif", "Bureau fictif"))
        self.url = reverse("preference_matrice", args=["fonctions"])

    def poster(self, appareil, **corps):
        return appareil.post(self.url, json.dumps(corps), content_type="application/json", secure=True)

    def simultanement(self, *changements):
        appareils = [Client() for _ in changements]
        for appareil in appareils:
            appareil.force_login(self.compte)
        revision = appareils[0].get(self.url, secure=True).json()["revision"]
        depart = Barrier(len(changements))

        def envoyer(appareil, changement):
            try:
                depart.wait(timeout=10)
                return self.poster(appareil, **changement, revision=revision).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=len(changements)) as pool:
            codes = list(pool.map(envoyer, appareils, changements))
        self.assertCountEqual(codes, [200, 409])
        perdant = codes.index(409)
        relue = appareils[perdant].get(self.url, secure=True).json()
        reponse = self.poster(appareils[perdant], **changements[perdant], revision=relue["revision"])
        self.assertEqual(reponse.status_code, 200)
        return reponse.json()

    def test_ecritures_simultanees_conservees(self):
        ordre = {"ordre": [["fonctions", [self.b, self.a]]]}
        etat = self.simultanement(ordre, {"affichage": {"largeurs": {self.a: 120}}})
        self.assertEqual(etat["ordre"], ordre["ordre"])
        self.assertEqual(etat["affichage"]["largeurs"], {self.a: 120})
        etat = self.simultanement({"affichage": {"largeurs": {self.b: 200}}}, {"affichage": {"visibilite": {self.a: False}}})
        etat = self.simultanement({"affichage": {"largeurs": {"identite": 150}}}, {"affichage": {"largeurs": {self.a: 130}}})
        self.assertEqual(etat["affichage"]["largeurs"], {self.a: 130, self.b: 200, "identite": 150})
        self.assertEqual(etat["affichage"]["visibilite"], {self.a: False})
        self.assertEqual(etat["ordre"], ordre["ordre"])
        self.assertEqual(PreferenceOrdreMatrice.objects.count(), 1)
