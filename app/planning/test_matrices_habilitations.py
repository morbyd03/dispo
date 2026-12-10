import json
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from . import catalogue_habilitations as cat
from .autorisations import a_habilitation
from .models import ConfirmationHabilitations, FonctionAgent, JournalAction, ProfilHabilitation, SecuriteCompte
from .services import fonctions_collectives
from .services.lots_habilitations import normaliser
from .test_services_droits import BaseHabilitations


class MatricesHabilitationsTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()
        self.client.force_login(self.admin.utilisateur)
        self.partage = self.creer_profil("Équipe fictive", cat.CONSULTER)
        self.fonction = FonctionAgent.objects.create(nom="Responsabilité fictive", profil_habilitation=self.partage)

    def test_acces_fragments_recherche_et_inactifs(self):
        self.autre.utilisateur.is_active = False
        self.autre.utilisateur.save()
        for mode in ("profils", "individuelles", "gestion"):
            url = reverse("matrice_habilitations", args=[mode])
            self.assertContains(self.client.get(url, secure=True), "Vérifier les modifications")
            rep = self.client.get(url, {"tri": "nombre" if mode == "gestion" else "matricule", "ordre": "desc"},
                                  HTTP_X_DISPO_RESULTATS="1", secure=True)
            self.assertEqual(rep["X-Dispo-Resultats"], "1")
            if mode != "gestion":
                self.assertNotContains(rep, f'id="agent-{self.autre.pk}"')
                self.assertContains(self.client.get(url, {"desactives": "on", "recherche": "autre"}, secure=True),
                                    f'id="agent-{self.autre.pk}"')
            self.client.force_login(self.cible.utilisateur)
            for methode in (self.client.get, self.client.post):
                self.assertEqual(methode(url, HTTP_X_DISPO_RESULTATS="1", secure=True).status_code, 403)
            self.client.force_login(self.admin.utilisateur)

    def test_lot_sans_javascript_corriger_et_confirmer(self):
        url = reverse("matrice_habilitations", args=["profils"])
        rep = self.client.get(url, secure=True)
        cellule = next(c for l in rep.context["lignes"] if l["id"] == self.cible.pk
                       for c in l["cellules"] if c["col"] == self.partage.pk)
        valeurs = {"cellule": cellule["cle"] + "|" + cellule["revision"]}
        def preparer():
            rep = self.client.post(url, valeurs, secure=True)
            self.assertContains(rep, self.partage.nom)
            return reverse("confirmer_habilitations", args=[rep.context["identifiant"]])
        premier = preparer()
        self.assertFalse(a_habilitation(self.cible.utilisateur, cat.CONSULTER))
        self.assertContains(self.client.post(premier, {"action": "corriger"}, secure=True), "checked")
        self.assertEqual(self.client.post(premier, secure=True).status_code, 404)
        self.assertEqual(self.client.post(preparer(), secure=True).status_code, 302)
        self.assertTrue(a_habilitation(self.cible.utilisateur, cat.CONSULTER))
        self.assertEqual(self.client.post(url, valeurs, secure=True).status_code, 409)

    def test_lot_partage_sources_et_droits_effectifs(self):
        autre = self.creer_profil("Second fictif", cat.CONSULTER)
        self.partage.groupe.user_set.add(self.cible.utilisateur, self.autre.utilisateur)
        autre.groupe.user_set.add(self.cible.utilisateur)
        self.appliquer(normaliser("individuelles", [[self.cible.pk, cat.CONSULTER, True]], []))
        operation = normaliser("gestion", [[self.partage.pk, cat.CONSULTER, False], [autre.pk, cat.EXPORT, True]],
                               [{"nom": nom, "droits": [cat.EXPORT]} for nom in ("Création A", "Création B")])
        brouillon, (impact, _, _) = self.preparer(operation)
        self.assertFalse(ProfilHabilitation.objects.filter(nom__startswith="Création").exists())
        self.assertEqual(impact[0]["gagnes"], [cat.EXPORT])
        self.assertEqual(impact[0]["perdus"], [])
        self.assertEqual(impact[1]["perdus"], [cat.CONSULTER])
        self.assertIn((cat.CATALOGUE[cat.CONSULTER].libelle, sorted([self.partage.nom, autre.nom]), [autre.nom]),
                      impact[0]["provenances"])
        self.confirmer(brouillon)
        self.assertEqual(ProfilHabilitation.objects.filter(nom__startswith="Création").count(), 2)
        with self.assertRaises(ValidationError):
            self.confirmer(brouillon)

    def test_echec_creation_dupliquee_annule_tous_les_changements(self):
        with self.assertRaises(ValidationError):
            self.preparer(normaliser("gestion", [[self.partage.pk, cat.CONSULTER, False]],
                                     [{"nom": self.partage.nom, "droits": []}]))
        self.assertTrue(self.partage.groupe.permissions.exists())

    def test_dernier_administrateur_et_profil_archive(self):
        with self.assertRaises(ValidationError):
            self.preparer(normaliser("profils", [[self.admin.pk, "administration", False]], []))
        self.appliquer(self.operation_profil(self.partage.nom, profil=self.partage, mode="archiver"))
        with self.assertRaises(ValidationError):
            self.preparer(normaliser("profils", [[self.cible.pk, self.partage.pk, True]], []))
        with self.assertRaises(ValidationError):
            self.preparer(self.operation_profil(self.partage.nom, profil=self.partage, mode="supprimer"))

    def proposition(self, action="attribuer"):
        return fonctions_collectives.preparer_lot(auteur_id=self.admin.utilisateur_id, operations=[
            {"profil_id": self.cible.pk, "competence_id": self.fonction.pk, "action": action},
        ])

    def test_proposition_ignorable_et_retrait_explicite(self):
        identifiant, apercu = self.proposition()
        self.assertEqual(len(apercu["propositions"]), 1)
        fonctions_collectives.confirmer_previsualisation(auteur_id=self.admin.utilisateur_id, identifiant=identifiant,
                                                        confirmation=True, confirmation_retraits=False)
        self.assertFalse(a_habilitation(self.cible.utilisateur, cat.CONSULTER))
        self.partage.groupe.user_set.add(self.cible.utilisateur)
        seconde = FonctionAgent.objects.create(nom="Autre responsabilité", profil_habilitation=self.partage)
        self.cible.fonctions.add(seconde)
        identifiant, apercu = self.proposition("retirer")
        self.assertCountEqual(apercu["propositions"][0]["fonctions"], [self.fonction.nom, seconde.nom])
        reponse = self.client.post(reverse("preparer_fonctions_profils", args=[identifiant]), {"toutes": "oui"}, secure=True)
        self.assertContains(reponse, self.fonction.nom)
        url = reverse("confirmer_habilitations", args=[reponse.context["identifiant"]])
        self.client.post(url, {"confirmation": "oui"}, secure=True)
        self.assertTrue(self.cible.fonctions.filter(pk=self.fonction.pk).exists())
        self.client.post(url, {"confirmation": "oui", "confirmation_retraits": "oui"}, secure=True)
        self.assertFalse(self.cible.fonctions.filter(pk=self.fonction.pk).exists())
        self.assertFalse(a_habilitation(self.cible.utilisateur, cat.CONSULTER))

    def test_conflit_association_invalide_les_deux_parties(self):
        identifiant, _ = self.proposition()
        rep = self.client.post(reverse("preparer_fonctions_profils", args=[identifiant]), {"toutes": "oui"}, secure=True)
        self.assertContains(rep, self.partage.nom)
        self.fonction.profil_habilitation = None
        self.fonction.save()
        journal = JournalAction.objects.count()
        self.client.post(reverse("confirmer_habilitations", args=[rep.context["identifiant"]]), {"confirmation": "oui"}, secure=True)
        self.assertFalse(self.cible.fonctions.exists())
        self.assertFalse(self.cible.utilisateur.groups.exists())
        self.assertEqual(journal, JournalAction.objects.count())

    def test_concurrence_admin_expiration_et_remplacement(self):
        self.autre.utilisateur.groups.add(self.groupe)
        lot = normaliser("profils", [[self.cible.pk, self.partage.pk, True]], [])
        premier, _ = self.preparer(lot)
        second, _ = self.preparer(lot, auteur=self.autre.utilisateur)
        self.confirmer(second, auteur=self.autre.utilisateur)
        with self.assertRaises(ValidationError):
            self.confirmer(premier)
        retrait = normaliser("profils", [[self.cible.pk, self.partage.pk, False]], [])
        a, _ = self.preparer(retrait)
        b, _ = self.preparer(retrait)
        with self.assertRaises(ValidationError):
            self.confirmer(a)
        ConfirmationHabilitations.objects.filter(pk=b.pk).update(expire_le=timezone.now()-timedelta(seconds=1))
        with self.assertRaises(ValidationError):
            self.confirmer(b)

    def test_delegation_fonction_sans_administration_ne_propose_aucun_profil(self):
        self.appliquer(self.operation_agent(self.autre, delegations=[cat.CONSULTER, cat.FONCTION_AJOUT]))
        identifiant, apercu = fonctions_collectives.preparer_lot(auteur_id=self.autre.utilisateur_id, operations=[
            {"profil_id": self.cible.pk, "competence_id": self.fonction.pk, "action": "attribuer"},
        ])
        self.assertEqual(apercu["propositions"], [])
        self.client.force_login(self.autre.utilisateur)
        self.assertEqual(self.client.post(reverse("preparer_fonctions_profils", args=[identifiant]),
                                          {"toutes": "oui"}, secure=True).status_code, 403)

    def test_apercu_partage_invalide_si_detenteurs_changent(self):
        lot = normaliser("gestion", [[self.partage.pk, cat.CONSULTER, False]], [])
        brouillon, _ = self.preparer(lot)
        self.partage.groupe.user_set.add(self.cible.utilisateur)
        with self.assertRaises(ValidationError):
            self.confirmer(brouillon)
        self.assertTrue(a_habilitation(self.cible.utilisateur, cat.CONSULTER))

    def test_preparation_fiche_perimee_necrase_pas_les_droits(self):
        url = reverse("droits_agent", args=[self.cible.pk])
        rep = self.client.get(url, secure=True)
        self.appliquer(self.operation_agent(delegations=[cat.CONSULTER]))
        rep = self.client.post(url, {"revision_fiche": rep.context["revision_fiche"]}, secure=True)
        self.assertContains(rep, "Les habilitations ont changé", status_code=409)
        self.assertFalse(ConfirmationHabilitations.objects.exists())
        self.assertTrue(a_habilitation(self.cible.utilisateur, cat.CONSULTER))

    def test_lot_masque_refuse_jusqu_a_reaffichage(self):
        url = reverse("matrice_habilitations", args=["profils"])
        rep = self.client.get(url, secure=True)
        cellule = next(c for ligne in rep.context["lignes"] if ligne["id"] == self.cible.pk
                       for c in ligne["cellules"] if c["col"] == self.partage.pk)
        donnees = {"lot": json.dumps({"cellules": [[cellule["cle"], cellule["revision"], True]], "creations": []})}
        self.assertEqual(self.client.post(url + "?recherche=agent-introuvable", donnees, secure=True).status_code, 409)
        self.assertFalse(ConfirmationHabilitations.objects.exists())
        self.assertContains(self.client.post(url, donnees, secure=True), "Confirmer la modification")

    def test_panneau_metadonnees_conserve_les_droits_et_la_revision(self):
        url = reverse("profil_habilitation", args=[self.partage.pk])
        panneau = self.client.get(url, HTTP_X_DISPO_PANNEAU_PROFIL="1", secure=True)
        self.assertEqual(panneau["X-Dispo-Panneau-Profil"], "1")
        self.assertContains(panneau, 'name="description"')
        self.assertNotContains(panneau, 'name="droits"')
        self.assertContains(self.client.get(url, secure=True), 'name="droits"')

        donnees = {"nom": "Équipe renommée", "description": "Nouvelle description",
                   "mode": "metadonnees", "droits": [cat.EXPORT]}
        self.assertEqual(self.client.post(url, donnees, secure=True).status_code, 409)
        donnees["revision_profil"] = panneau.context["revision_profil"]
        rep = self.client.post(url, donnees, secure=True)
        self.assertContains(rep, "Équipe renommée")
        self.partage.refresh_from_db()
        self.assertNotEqual(self.partage.nom, donnees["nom"])
        self.client.post(reverse("confirmer_habilitations", args=[rep.context["identifiant"]]), secure=True)
        self.partage.refresh_from_db()
        self.assertEqual(self.partage.nom, donnees["nom"])
        self.assertEqual(list(self.partage.groupe.permissions.values_list("codename", flat=True)),
                         [cat.CONSULTER.split(".")[1]])
        self.assertEqual(self.client.post(url, donnees, secure=True).status_code, 409)
        self.client.force_login(self.cible.utilisateur)
        self.assertEqual(self.client.get(url, HTTP_X_DISPO_PANNEAU_PROFIL="1", secure=True).status_code, 403)

    def test_panneau_profil_et_fiche_conservent_le_filtre_de_gestion(self):
        matrice = reverse("matrice_habilitations", args=["gestion"])
        filtre = "?recherche=fictive&tri=nombre&ordre=desc"
        profil = reverse("profil_habilitation", args=[self.partage.pk])
        self.partage.groupe.user_set.add(self.cible.utilisateur)
        rep = self.client.get(matrice + filtre, secure=True)
        self.assertContains(rep, profil + filtre.replace("&", "&amp;"))
        rep = self.client.get(profil + filtre, secure=True)
        self.assertEqual(rep.context["retour"], matrice + filtre)
        titulaire = rep.context["titulaires"][0]
        self.assertIn("rubrique=habilitations", titulaire.url_habilitations)
        rep = self.client.get(titulaire.url_habilitations, secure=True)
        self.assertEqual(rep.context["retour_matrice"], matrice + filtre)

    def test_plusieurs_creations_sans_javascript_et_abandon(self):
        url = reverse("matrice_habilitations", args=["gestion"])
        rep = self.client.post(url, {"nouveau_nom": "Première", "continuer": "oui"}, secure=True)
        self.assertContains(rep, 'value="Première"')
        rep = self.client.post(url, {"creation_nom": ["Première"], "creation_droit_0": cat.CONSULTER,
                                     "nouveau_nom": "Seconde"}, secure=True)
        self.assertContains(rep, "Seconde")
        rep = self.client.post(reverse("confirmer_habilitations", args=[rep.context["identifiant"]]),
                               {"action": "annuler"}, secure=True)
        self.assertEqual(rep.status_code, 302)
        self.assertFalse(ProfilHabilitation.objects.filter(nom__in=["Première", "Seconde"]).exists())
        self.assertFalse(ConfirmationHabilitations.objects.exists())

    def test_gain_sensible_en_lot_revoque_et_exige_le_changement(self):
        cible = self.cible.utilisateur
        cible.set_password("Fictif-test-administre!4567")
        cible.save(update_fields=["password"])
        securite, _ = SecuriteCompte.objects.get_or_create(utilisateur=self.cible.utilisateur)
        securite.mot_de_passe_administre = True
        securite.save()
        version = securite.version
        operation = normaliser("individuelles", [[self.cible.pk, c, True] for c in (cat.CONSULTER, cat.EXPORT)], [])
        brouillon, (impact, _, _) = self.preparer(operation)
        self.assertTrue(impact[0]["changement_mot_de_passe_requis"])
        securite.refresh_from_db()
        self.assertEqual(securite.version, version)
        self.confirmer(brouillon)
        securite.refresh_from_db()
        self.assertTrue(securite.changement_mot_de_passe_requis)
        self.assertEqual(securite.version, version + 1)

    def test_mesures_requetes_matrices_et_apercu(self):
        mesures = {}
        profils = [self.admin, self.cible, self.autre]
        partage = self.creer_profil("Suivi fictif", cat.CONSULTER)
        self.fonction.profil_habilitation = partage
        self.fonction.save()
        self.partage.groupe.user_set.add(*(p.utilisateur_id for p in profils))
        for debut, fin in [(3, 15), (15, 100)]:
            for i in range(debut, fin):
                agent = self.creer_agent(f"fictif{i:03}")
                self.partage.groupe.user_set.add(agent.utilisateur_id)
                profils.append(agent)
            compte = {}
            for mode in ("profils", "individuelles", "gestion"):
                with CaptureQueriesContext(connection) as capture:
                    rep = self.client.get(reverse("matrice_habilitations", args=[mode]), secure=True)
                self.assertEqual(rep.status_code, 200)
                compte[mode] = len(capture)
            with CaptureQueriesContext(connection) as capture:
                self.preparer(normaliser("gestion", [[self.partage.pk, cat.CONSULTER, False]], []))
            compte["apercu"] = len(capture)
            with CaptureQueriesContext(connection) as capture:
                rep = self.client.get(reverse("modifier_agent", args=[self.cible.pk]), secure=True)
            self.assertEqual(rep.status_code, 200)
            compte["fiche"] = len(capture)
            lot = normaliser("combine", [[p.pk, partage.pk, True] for p in profils], [])
            lot["fonctions"] = [{"profil_id": p.pk, "competence_id": self.fonction.pk, "action": "attribuer"}
                               for p in profils]
            with CaptureQueriesContext(connection) as capture:
                self.preparer(lot)
            compte["combine"] = len(capture)
            mesures[fin] = compte
        print("Mesures SQL C3", mesures)
        for cle in mesures[15]:
            self.assertLessEqual(mesures[100][cle], mesures[15][cle] + 2)


class MigrationFonctionProfilTests(TransactionTestCase):
    def test_0029_vers_0030_sans_effet_retroactif(self):
        ancienne = ("planning", "0029_categories_qualifications")
        executor = MigrationExecutor(connection)
        executor.migrate([ancienne])
        try:
            apps = executor.loader.project_state([ancienne]).apps
            fonction = apps.get_model("planning", "FonctionAgent").objects.create(nom="Historique C3")
            groupe = apps.get_model("auth", "Group").objects.create(name="Héritage fictif")
            compte = apps.get_model("auth", "User").objects.create(username="ancienne", email="ancienne@example.test")
            compte.groups.add(groupe)
        finally:
            executor = MigrationExecutor(connection)
            executor.migrate(executor.loader.graph.leaf_nodes("planning"))
        self.assertIsNone(FonctionAgent.objects.get(pk=fonction.pk).profil_habilitation_id)
        self.assertTrue(groupe.user_set.filter(pk=compte.pk).exists())
