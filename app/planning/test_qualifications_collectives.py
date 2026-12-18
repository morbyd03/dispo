import json
from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ValidationError
from django.db import connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from .autorisations import GROUPE_ADMINISTRATEURS
from .models import (
    CategorieQualification, Competence, CompetenceAgent, FonctionAgent, Grade, JournalAction,
    PrevisualisationQualifications, ProfilAgent,
)
from .services import qualifications_collectives as service
from .services.competences import appliquer_modifications_collectives
from .services.securite import revoquer_acces_compte


class QualificationsCollectivesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.auteur = get_user_model().objects.create(username="auteur", is_superuser=True)
        cls.grade = Grade.objects.create(code="G1", nom="Zèbre", ordre=1)
        cls.autre_grade = Grade.objects.create(code="G7", nom="Aigle", ordre=7)
        cls.iris = cls.creer_agent("0002", "Iris", "Martin", grade=cls.grade)
        cls.alex = cls.creer_agent("010", "Alex", "Benard", grade=cls.autre_grade)
        cls.fonction = FonctionAgent.objects.create(nom="Gestion des équipements")
        cls.iris.fonctions.add(cls.fonction)
        cls.atelier = CategorieQualification.objects.create(nom="Atelier")
        conduite, _ = CategorieQualification.objects.get_or_create(nom="Conduite")
        cls.competence = Competence.objects.create(code="a1", nom="Atelier fictif", categorie=cls.atelier)
        cls.autre_competence = Competence.objects.create(code="a2", nom="Conduite fictive", categorie=conduite)
        cls.archive = Competence.objects.create(
            code="ancienne", nom="Ancienne qualification", categorie=cls.atelier, active=False,
        )
        cls.date_reference = date(2026, 11, 29)

    @staticmethod
    def creer_agent(matricule, prenom="", nom="", *, grade=None, **champs):
        utilisateur = get_user_model().objects.create_user(
            username=matricule, first_name=prenom, last_name=nom, **champs,
        )
        return ProfilAgent.objects.create(utilisateur=utilisateur, grade=grade)

    def setUp(self):
        self.client.force_login(self.auteur)
        self.url = reverse("qualifications_collectives")

    def get(self, url, data=None):
        return self.client.get(url, data, secure=True)

    def post(self, url, data):
        return self.client.post(url, data, secure=True)

    def donner_droits(self, utilisateur, *actions):
        utilisateur.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning",
            codename__in=["consulter_qualifications_agents", *(f"{action}_competenceagent" for action in actions)],
        ))

    def attribuer(self, profil=None, competence=None, **dates):
        return CompetenceAgent.objects.create(
            profil=profil or self.iris, competence=competence or self.competence,
            **dates,
        )

    def previsualiser(self, agents=None, *, competence=None, action="attribuer", filtres="", **dates):
        return self.post(self.url + filtres, {
            "agents": agents if agents is not None else [self.iris.pk],
            "competence": competence or self.competence.pk, "action": action, **dates,
        })

    def soumettre(self, apercu, etape="confirmer", **donnees):
        identifiant = apercu.context["identifiant"]
        url = reverse(f"{etape}_qualifications_collectives", args=[identifiant])
        return self.post(url, donnees)

    def confirmer(self, apercu, **donnees):
        return self.soumettre(apercu, confirmation="oui", **donnees)

    def test_catalogue_dynamique_et_archive_preservee(self):
        archive = self.attribuer(competence=self.archive)
        reponse = self.get(self.url)
        self.assertContains(reponse, "Atelier fictif")
        self.assertContains(reponse, "Conduite fictive")
        self.assertContains(reponse, "Ancienne qualification · Archivée")
        self.assertContains(reponse, "Iris Martin")
        self.assertContains(reponse, "0002")
        groupes = dict(reponse.context["groupes"])
        self.assertIn(self.competence, groupes["Atelier"])
        self.assertNotIn(self.archive, groupes["Atelier"])
        self.assertNotIn(self.archive, reponse.context["operation"].fields["competence"].queryset)
        for action in ("attribuer", "modifier", "retirer"):
            with self.subTest(action=action):
                reponse = self.previsualiser(competence=self.archive.pk, action=action)
                self.assertIn("competence", reponse.context["operation"].errors)
        self.assertTrue(CompetenceAgent.objects.filter(pk=archive.pk).exists())
        self.assertFalse(PrevisualisationQualifications.objects.exists())

    def test_recherche_et_filtres(self):
        desactive = self.creer_agent("020", "Noé", "Désactivé", is_active=False)
        for parametres, attendus in (
            ({}, [self.alex, self.iris]),
            ({"recherche": "0002"}, [self.iris]),
            ({"recherche": "IRIS"}, [self.iris]),
            ({"recherche": "mart"}, [self.iris]),
            ({"grade": self.autre_grade.pk}, [self.alex]),
            ({"fonction": self.fonction.pk}, [self.iris]),
            ({"desactives": "on", "tri": "matricule"}, [self.iris, self.alex, desactive]),
        ):
            with self.subTest(parametres=parametres):
                reponse = self.get(self.url, parametres)
                self.assertEqual([ligne["profil"] for ligne in reponse.context["lignes"]], attendus)
        reponse = self.get(self.url, {"categorie": self.atelier.pk})
        self.assertEqual(list(dict(reponse.context["groupes"])), ["Atelier"])
        # Le panneau « Colonnes visibles » liste tout le catalogue ; la grille et ses filtres restent filtrés.
        resultats = self.client.get(
            self.url, {"categorie": self.atelier.pk}, secure=True, HTTP_X_DISPO_RESULTATS="1",
        )
        self.assertNotContains(resultats, "Conduite fictive")
        self.assertIn("Conduite fictive", [
            nom for _, _, colonnes in reponse.context["catalogue_colonnes"] for _, nom in colonnes
        ])
        self.assertIn("competence", self.previsualiser(
            competence=self.autre_competence.pk, filtres=f"?categorie={self.atelier.pk}",
        ).context["operation"].errors)

    def test_etats_et_bornes_de_validite(self):
        cas = (
            ("Expire bientôt", None, 0),
            ("Expire bientôt", None, 30),
            ("Valide", 0, 31),
            ("Valide", None, None),
            ("Expirée", None, -1),
            ("Validité future", 1, 20),
        )
        for index, (libelle, debut, fin) in enumerate(cas):
            competence = Competence.objects.create(code=f"etat{index}", nom=f"État {index}")
            dates = [self.date_reference + timedelta(days=jour) if jour is not None else None
                     for jour in (debut, fin)]
            self.attribuer(competence=competence, date_validation=dates[0], date_expiration=dates[1])
        with patch("planning.qualifications_collectives.timezone.localdate", return_value=self.date_reference):
            reponse = self.get(self.url)
        cellules = next(ligne["cellules"] for ligne in reponse.context["lignes"] if ligne["profil"] == self.iris)
        etats = {cellule["competence"].code: cellule["etat"] for cellule in cellules}
        for index, (libelle, _, _) in enumerate(cas):
            self.assertEqual(etats[f"etat{index}"], libelle)
            self.assertContains(reponse, f"<span>{libelle}</span>", html=True)
        self.assertEqual(etats[self.competence.code], "Non attribuée")
        self.assertContains(reponse, "29/12/2026")

    def test_tri_liste_et_matrice(self):
        trace = self.creer_agent("1", "Zoé", "Armand", is_active=False)
        self.iris.utilisateur.set_password("mot-fictif")
        self.iris.utilisateur.save(update_fields=["password"])
        liste = reverse("liste_agents")
        for url in (liste, self.url):
            for tri, ordre, attendus in (
                ("nom", "asc", [trace, self.alex, self.iris]),
                ("nom", "desc", [self.iris, self.alex, trace]),
                ("prenom", "asc", [self.alex, self.iris, trace]),
                ("prenom", "desc", [trace, self.iris, self.alex]),
                ("matricule", "asc", [self.iris, self.alex, trace]),
                ("matricule", "desc", [trace, self.alex, self.iris]),
                ("grade", "asc", [self.iris, self.alex, trace]),
                ("grade", "desc", [self.alex, self.iris, trace]),
                ("statut", "asc", [self.alex, self.iris, trace]),
                ("statut", "desc", [trace, self.iris, self.alex]),
            ):
                with self.subTest(url=url, tri=tri, ordre=ordre):
                    reponse = self.get(url, {"tri": tri, "ordre": ordre, "desactives": "on"})
                    profils = (reponse.context["profils"] if url == liste else
                               [ligne["profil"] for ligne in reponse.context["lignes"]])
                    self.assertEqual(profils, attendus)
                    self.assertContains(reponse, "0002")

    def test_tri_et_recherche_alphabetiques_avec_accents(self):
        agent = self.creer_agent("055", "Éric", "Évrard")
        for url in (self.url, reverse("liste_agents")):
            reponse = self.get(url)
            profils = (reponse.context["profils"] if url != self.url else
                       [ligne["profil"] for ligne in reponse.context["lignes"]])
            self.assertEqual(profils, [self.alex, agent, self.iris])
            self.assertContains(self.get(url, {"recherche": "evrard"}), "Évrard")
            self.assertContains(self.get(url, {"recherche": "éric"}), "Évrard")
            self.assertNotContains(self.get(url, {"recherche": "%"}), "Évrard")

    def test_entetes_triables_conservent_les_filtres_et_inversent_le_tri(self):
        url = reverse("liste_agents")
        autre = self.creer_agent("0001", "Iris", "Durand", grade=self.grade)
        autre.fonctions.add(self.fonction)
        filtres = f"recherche=Iris&grade={self.grade.pk}&fonction={self.fonction.pk}"
        reponse = self.get(f"{url}?{filtres}")
        self.assertEqual(reponse.context["profils"], [autre, self.iris])
        self.assertContains(reponse, 'aria-sort="ascending"', count=1)
        self.assertContains(reponse, 'class="colonne-triable"', count=5)
        self.assertContains(reponse, '<select name="tri"')
        self.assertContains(reponse, '<select name="ordre"')
        for critere in ("nom", "prenom", "matricule", "grade", "statut"):
            ordre = "desc" if critere == "nom" else "asc"
            lien = f"?{filtres}&tri={critere}&ordre={ordre}".replace("&", "&amp;")
            self.assertContains(reponse, f'href="{lien}"')

        croissant = f"?{filtres}&tri=matricule&ordre=asc"
        decroissant = f"?{filtres}&tri=matricule&ordre=desc"
        reponse = self.get(url + croissant)
        self.assertEqual(reponse.context["profils"], [autre, self.iris])
        self.assertContains(reponse, decroissant.replace("&", "&amp;"))
        reponse = self.get(url + decroissant)
        self.assertEqual(reponse.context["profils"], [self.iris, autre])
        self.assertContains(reponse, 'aria-sort="descending"', count=1)
        self.assertContains(reponse, '<option value="desc" selected>Décroissant</option>', html=True)
        self.assertContains(reponse, croissant.replace("&", "&amp;"))

    def test_tri_invalide_et_conservation_des_filtres(self):
        for url in (self.url, reverse("liste_agents")):
            reponse = self.get(url, {"tri": "utilisateur__password", "ordre": "hors-liste",
                                           "recherche": "Martin", "fonction": self.fonction.pk})
            self.assertEqual(set(reponse.context["filtres"].errors), {"tri", "ordre"})
            self.assertContains(reponse, 'value="Martin"')
            self.assertContains(reponse, "Iris")
            self.assertNotContains(reponse, "Benard")
        self.assertFalse(PrevisualisationQualifications.objects.exists())
        reponse = self.previsualiser(filtres="?tri=champ_inconnu")
        self.assertIn("tri", reponse.context["filtres"].errors)

    def test_fragment_des_deux_matrices_recherche_et_retour_vers_la_ligne(self):
        agent = self.creer_agent("055", "Éric", "Évrard")
        for route, rubrique in (("fonctions_collectives", "fonctions"),
                                ("qualifications_collectives", "qualifications")):
            with self.subTest(route=route):
                url = reverse(route)
                for recherche in ("évrard   Eric", "ERIC   evrard", "055"):
                    reponse = self.client.get(url, {"recherche": recherche, "ordre": "desc"}, secure=True,
                                              HTTP_X_DISPO_RESULTATS="1")
                    self.assertEqual(reponse["X-Dispo-Resultats"], "1")
                    self.assertIn("X-Dispo-Resultats", reponse["Vary"])
                    self.assertIn("no-store", reponse["Cache-Control"])
                    self.assertNotContains(reponse, "<!DOCTYPE")
                    self.assertContains(reponse, 'name="agents"', count=1)
                    self.assertContains(reponse, 'id="selection-tous-agents"')
                    self.assertContains(reponse, 'aria-sort="descending"', count=1)
                    ligne, = reponse.context["lignes"]
                    self.assertEqual(ligne["profil"], agent)
                    fiche = self.get(ligne["url_fiche"])
                    self.assertEqual(fiche.context["rubrique"], rubrique)
                    self.assertEqual(fiche.context["retour_matrice"], reponse.context["url_matrice"] + f"#agent-{agent.pk}")
                self.assertFalse(PrevisualisationQualifications.objects.exists())

    def test_matrice_ouvre_vers_le_profil_personnel_canonique(self):
        agent = self.iris.utilisateur
        self.donner_droits(agent, "add")
        self.client.force_login(agent)
        reponse = self.get(self.url + "?recherche=0002")
        ligne, = reponse.context["lignes"]
        self.assertTrue(ligne["url_fiche"].startswith(reverse("mon_profil") + "?"))
        self.assertTrue(ligne["url_fiche"].endswith("#qualifications"))
        self.assertEqual(self.get(ligne["url_fiche"]).context["rubrique"], "qualifications")

    def test_attribution_individuelle_sans_ecriture_avant_confirmation(self):
        apercu = self.previsualiser(date_validation="2026-11-29")
        self.assertContains(apercu, "Prévisualisation des qualifications")
        self.assertContains(apercu, "29/11/2026")
        self.assertContains(apercu, "1 agent sélectionné")
        self.assertFalse(CompetenceAgent.objects.exists())
        self.assertFalse(JournalAction.objects.exists())
        self.assertEqual(self.confirmer(apercu).status_code, 302)
        attribution = CompetenceAgent.objects.get()
        self.assertEqual(attribution.valide_par, self.auteur)
        self.assertEqual(attribution.date_validation, self.date_reference)
        self.assertIsNone(attribution.date_expiration)
        journal = JournalAction.objects.get()
        self.assertEqual(journal.action, "competence.attribuer")
        self.assertEqual(journal.auteur, self.auteur)
        self.assertNotIn("matricule", journal.details)

    def test_attribution_collective_preserve_les_dates_et_valide_le_bilan(self):
        existante = self.attribuer(date_expiration=self.date_reference)
        apercu = self.previsualiser([self.alex.pk, self.iris.pk], date_expiration="2028-01-01")
        self.assertEqual(apercu.context["bilan"], {
            "attributions": 1, "modifications": 0, "retraits": 0, "inchanges": 1,
        })
        reponse = self.confirmer(apercu)
        self.assertRedirects(reponse, self.url, fetch_redirect_response=False)
        bilan = self.get(self.url)
        self.assertContains(bilan, "Nouvelles attributions (1)")
        self.assertContains(bilan, "Qualifications inchangées (1)")
        existante.refresh_from_db()
        self.assertEqual(existante.date_expiration, self.date_reference)
        self.assertIsNone(existante.valide_par)
        self.assertEqual(CompetenceAgent.objects.get(profil=self.alex).date_expiration, date(2028, 1, 1))
        self.assertEqual(JournalAction.objects.count(), 1)

    def test_modification_collective_explicite_des_dates(self):
        self.attribuer(date_expiration=self.date_reference)
        self.attribuer(profil=self.alex, date_expiration=self.date_reference)
        champs = {"agents": [self.iris.pk, self.alex.pk], "action": "modifier", "date_validation": "2026-12-01"}
        reponse = self.previsualiser(**champs)
        self.assertContains(reponse, "Les deux champs de date")
        apercu = self.previsualiser(**champs, date_expiration="")
        self.assertEqual(apercu.context["bilan"]["modifications"], 2)
        self.assertContains(apercu, "29/11/2026")
        self.assertContains(apercu, "01/12/2026")
        self.assertEqual(self.confirmer(apercu).status_code, 302)
        self.assertEqual(set(CompetenceAgent.objects.values_list("date_validation", "date_expiration")),
                         {(date(2026, 12, 1), None)})
        self.assertEqual(JournalAction.objects.filter(action="competence.modifier").count(), 2)

    def test_chronologie_des_dates(self):
        reponse = self.previsualiser(date_validation="2027-01-02", date_expiration="2027-01-01")
        self.assertContains(reponse, "précède la validation")
        self.assertFalse(PrevisualisationQualifications.objects.exists())

    def test_retraits_individuel_et_collectif_avec_double_confirmation(self):
        for agents in ([self.iris], [self.iris, self.alex]):
            with self.subTest(agents=agents):
                for profil in agents:
                    self.attribuer(profil)
                apercu = self.previsualiser([profil.pk for profil in agents], action="retirer")
                self.assertEqual(apercu.context["bilan"]["retraits"], len(agents))
                self.assertContains(apercu, "confirmation_retraits")
                self.assertContains(self.soumettre(apercu), "confirmation générale", status_code=400)
                self.assertContains(self.confirmer(apercu), "Confirmez spécifiquement", status_code=400)
                self.assertEqual(CompetenceAgent.objects.count(), len(agents))
                self.assertEqual(self.confirmer(apercu, confirmation_retraits="oui").status_code, 302)
                self.assertFalse(CompetenceAgent.objects.exists())
        self.assertEqual(JournalAction.objects.filter(action="competence.retirer").count(), 3)

    def test_operation_sans_changement_consommable_une_seule_fois(self):
        self.attribuer()
        apercu = self.previsualiser([self.iris.pk, self.iris.pk])
        self.assertEqual(apercu.context["bilan"]["inchanges"], 1)
        self.assertEqual(self.confirmer(apercu).status_code, 302)
        self.assertEqual(self.confirmer(apercu).status_code, 400)
        self.assertEqual(CompetenceAgent.objects.count(), 1)
        self.assertFalse(JournalAction.objects.exists())

    def test_annulation_expiration_remplacement_et_rejeu(self):
        apercu = self.previsualiser()
        self.assertEqual(self.soumettre(apercu, etape="annuler").status_code, 302)
        self.assertEqual(self.confirmer(apercu).status_code, 400)
        ancien = self.previsualiser()
        autre = self.previsualiser()
        self.assertEqual(self.confirmer(ancien).status_code, 400)
        PrevisualisationQualifications.objects.update(expire_le=timezone.now())
        self.assertEqual(self.confirmer(autre).status_code, 400)
        self.assertFalse(CompetenceAgent.objects.exists())
        self.assertFalse(JournalAction.objects.exists())

    def test_confirmation_refuse_un_autre_auteur_et_ignore_une_selection_forgee(self):
        apercu = self.previsualiser()
        autre = get_user_model().objects.create(username="autre", is_superuser=True)
        self.client.force_login(autre)
        self.assertEqual(self.confirmer(apercu).status_code, 400)
        self.soumettre(apercu, etape="annuler")
        self.client.force_login(self.auteur)
        self.assertEqual(self.confirmer(apercu, agents=[self.alex.pk], action="retirer",
                                        competence=self.autre_competence.pk).status_code, 302)
        self.assertEqual(CompetenceAgent.objects.get().profil, self.iris)

    def test_agents_masques_identifiants_invalides_et_conservation_des_filtres(self):
        desactive = self.creer_agent("099", is_active=False)
        for agents, filtres in (([self.iris.pk, self.alex.pk], "?recherche=Iris"),
                                ([desactive.pk], ""), ([-1], ""), ([999999], ""), ([], "")):
            with self.subTest(agents=agents, filtres=filtres):
                reponse = self.previsualiser(agents, filtres=filtres)
                self.assertTrue(reponse.context["operation"].errors)
        self.assertFalse(PrevisualisationQualifications.objects.exists())
        apercu = self.previsualiser([desactive.pk], filtres="?desactives=on")
        self.assertEqual(apercu.context["bilan"]["attributions"], 1)
        confirm = reverse("confirmer_qualifications_collectives", args=[apercu.context["identifiant"]])
        self.assertRedirects(self.post(confirm + "?desactives=on", {"confirmation": "oui"}),
                             self.url + "?desactives=on", fetch_redirect_response=False)
        self.assertEqual(CompetenceAgent.objects.get().profil, desactive)

    def test_acces_anonyme_agent_ordinaire_et_consultation_administrative_seule(self):
        self.client.logout()
        self.assertEqual(self.get(self.url).status_code, 302)
        self.client.force_login(self.iris.utilisateur)
        self.assertEqual(self.get(self.url).status_code, 403)
        self.iris.utilisateur.user_permissions.add(Permission.objects.get(codename="consulter_qualifications_agents"))
        self.assertEqual(self.get(self.url).status_code, 403)
        self.assertNotContains(self.get(reverse("liste_agents")), self.url)

    def test_administrateur_dispo_et_delegations_distinctes(self):
        validateur = get_user_model().objects.create(username="validateur")
        groupe, _ = Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS)
        self.client.force_login(validateur)
        correspondance = {"add": "attribuer", "change": "modifier", "delete": "retirer"}
        for permission in correspondance:
            with self.subTest(permission=permission):
                validateur.user_permissions.clear()
                self.donner_droits(validateur, permission)
                page = self.get(self.url)
                self.assertEqual(page.status_code, 200)
                self.assertEqual([cle for cle, _ in page.context["operation"].fields["action"].choices],
                                 [correspondance[permission]])
                for action in set(correspondance.values()) - {correspondance[permission]}:
                    reponse = self.previsualiser(action=action)
                    self.assertIn("action", reponse.context["operation"].errors)
        validateur.user_permissions.clear()
        validateur.groups.add(groupe)
        apercu = self.previsualiser()
        self.assertEqual(self.confirmer(apercu).status_code, 302)
    def test_compte_propre_technique_et_privilegie_dans_un_lot(self):
        technique = self.creer_agent("technique", is_staff=True)
        privilegie = self.creer_agent("privilegie")
        self.donner_droits(privilegie.utilisateur, "change")
        validateur = self.creer_agent("validateur")
        self.donner_droits(validateur.utilisateur, "add")
        self.client.force_login(validateur.utilisateur)
        self.assertEqual(self.previsualiser([self.iris.pk, technique.pk]).status_code, 403)
        self.assertFalse(PrevisualisationQualifications.objects.exists())
        apercu = self.previsualiser([privilegie.pk, validateur.pk])
        self.assertContains(apercu, "Je confirme les modifications de mes propres qualifications")
        self.assertEqual(self.confirmer(apercu).status_code, 400)
        self.assertFalse(CompetenceAgent.objects.exists())
        self.assertEqual(self.confirmer(apercu, confirmation_personnelle="oui").status_code, 302)
        self.assertTrue(JournalAction.objects.filter(
            action="competence.attribuer", auteur=validateur.utilisateur, details__qualification_personnelle=True,
        ).exists())

    def test_csrf_et_methodes_autorisees(self):
        apercu = self.previsualiser()
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.auteur)
        self.assertEqual(client.post(self.url, secure=True).status_code, 403)
        for action in ("confirmer", "annuler", "reprendre"):
            url = reverse(f"{action}_qualifications_collectives", args=[apercu.context["identifiant"]])
            self.assertEqual(client.get(url, secure=True).status_code, 405)
            self.assertEqual(client.post(url, secure=True).status_code, 403)
        self.assertIn("no-store", client.get(self.url, secure=True)["Cache-Control"])
        self.assertIn("no-store", apercu["Cache-Control"])
        self.assertFalse(CompetenceAgent.objects.exists())

    def test_revocation_de_session_et_du_brouillon(self):
        apercu = self.previsualiser()
        revoquer_acces_compte(self.auteur.pk)
        reponse = self.confirmer(apercu)
        self.assertEqual(reponse.status_code, 302)
        self.assertIn("next=", reponse.url)
        self.client.force_login(self.auteur)
        self.assertContains(self.confirmer(apercu), "Les accès ont changé", status_code=400)
        self.assertFalse(CompetenceAgent.objects.exists())

    def test_perte_temporaire_des_droits_et_changement_de_cible(self):
        validateur = get_user_model().objects.create(username="validateur")
        self.donner_droits(validateur, "add", "change")
        self.client.force_login(validateur)
        apercu = self.previsualiser()
        validateur.user_permissions.remove(Permission.objects.get(
            content_type__app_label="planning", codename="add_competenceagent",
        ))
        self.assertContains(self.confirmer(apercu), "Les accès ont changé", status_code=400)
        self.donner_droits(validateur, "add")
        self.assertContains(self.confirmer(apercu), "Les accès ont changé", status_code=400)
        apercu = self.previsualiser()
        get_user_model().objects.filter(pk=self.iris.utilisateur_id).update(is_staff=True)
        self.assertEqual(self.confirmer(apercu).status_code, 403)
        self.assertFalse(CompetenceAgent.objects.exists())

    def test_conflits_attribution_dates_catalogue_et_statut(self):
        apercu = self.previsualiser()
        attribution = self.attribuer()
        self.assertContains(self.confirmer(apercu), "Les données ont changé", status_code=400)
        apercu = self.previsualiser(action="retirer")
        CompetenceAgent.objects.filter(pk=attribution.pk).update(date_expiration=self.date_reference)
        self.assertEqual(self.confirmer(apercu, confirmation_retraits="oui").status_code, 400)
        apercu = self.previsualiser()
        Competence.objects.filter(pk=self.competence.pk).update(nom="Qualification renommée")
        self.assertEqual(self.confirmer(apercu).status_code, 400)
        apercu = self.previsualiser()
        Competence.objects.filter(pk=self.competence.pk).update(active=False)
        self.assertEqual(self.confirmer(apercu).status_code, 400)
        apercu = self.previsualiser(competence=self.autre_competence.pk)
        get_user_model().objects.filter(pk=self.iris.utilisateur_id).update(is_active=False)
        self.assertEqual(self.confirmer(apercu).status_code, 400)
        self.assertEqual(CompetenceAgent.objects.count(), 1)
        self.assertFalse(JournalAction.objects.exists())

    def test_echec_atomique_et_brouillon_recuperable(self):
        apercu = self.previsualiser([self.iris.pk, self.alex.pk])
        def enregistrer_puis_echouer(*, operations, validateur_id, confirmation_personnelle=False):
            appliquer_modifications_collectives(operations=operations[:1], validateur_id=validateur_id)
            raise ValidationError("Échec simulé de la deuxième attribution.")
        with patch.object(service, "appliquer_modifications_collectives", side_effect=enregistrer_puis_echouer):
            self.assertEqual(self.confirmer(apercu).status_code, 400)
        self.assertFalse(CompetenceAgent.objects.exists())
        self.assertFalse(JournalAction.objects.exists())
        self.assertEqual(self.confirmer(apercu).status_code, 302)
        self.assertEqual(CompetenceAgent.objects.count(), 2)

    def test_rendu_sans_requetes_par_agent_ou_cellule(self):
        validateur = get_user_model().objects.create(username="validateur")
        self.donner_droits(validateur, "add")
        self.client.force_login(validateur)
        with CaptureQueriesContext(connection) as petite:
            self.assertEqual(self.get(self.url).status_code, 200)
        agents = [self.creer_agent(f"fictif{index:03d}") for index in range(40)]
        competences = Competence.objects.bulk_create([
            Competence(code=f"comp{index}", nom=f"Compétence fictive {index}") for index in range(40)
        ])
        CompetenceAgent.objects.bulk_create([
            CompetenceAgent(profil=agent, competence=competence)
            for agent in agents for competence in competences
        ])
        with CaptureQueriesContext(connection) as grande:
            reponse = self.get(self.url)
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(len(reponse.context["lignes"]), 42)
        self.assertGreaterEqual(len(reponse.context["lignes"][0]["cellules"]), 42)
        self.assertEqual(len(grande), len(petite))

    def operation_cellule(self, profil, competence, action, **dates):
        return {"profil_id": str(profil.pk), "competence_id": str(competence.pk), "action": action, **dates}

    def lot_mixte(self):
        self.attribuer(competence=self.autre_competence, date_expiration=self.date_reference)
        self.attribuer(profil=self.alex, date_validation=self.date_reference)
        return [
            self.operation_cellule(self.iris, self.competence, "attribuer"),
            self.operation_cellule(
                self.iris, self.autre_competence, "modifier",
                date_validation="", date_expiration="2028-01-01",
            ),
            self.operation_cellule(self.alex, self.competence, "retirer"),
        ]

    def previsualiser_lot(self, operations, filtres=""):
        return self.post(self.url + filtres, {"lot": json.dumps(operations)})

    def test_matrice_affiche_indicateurs_accessibles_et_commandes_selon_les_droits(self):
        attribution = self.attribuer(date_expiration=self.date_reference)
        validateur = get_user_model().objects.create(username="delegate")
        self.donner_droits(validateur, "change")
        self.client.force_login(validateur)
        reponse = self.get(self.url)
        self.assertContains(reponse, 'data-modifier="oui"')
        self.assertNotContains(reponse, "data-basculer hidden")
        self.assertContains(reponse, f'data-fin="{attribution.date_expiration}"')
        self.assertContains(reponse, 'id="envoyer-lot" form="previsualiser-lot"')
        self.assertContains(reponse, 'aria-label="États des qualifications et modifications prévues"')
        self.assertContains(reponse, 'aria-label="Dates · Iris Martin · Atelier fictif"')
        self.assertContains(reponse, 'aria-haspopup="dialog"')

    def test_actions_repliables_et_erreurs_visibles_sans_javascript(self):
        reponse = self.get(self.url)
        classe = 'class="carte-interface-agents actions-qualifications"'
        self.assertContains(reponse, f'<details {classe}>')
        self.assertContains(reponse, '<summary>Action sur la sélection</summary>', html=True)
        self.assertNotContains(reponse, '<select name="tri"')
        self.assertContains(reponse, 'data-tri=', count=5)
        self.assertContains(reponse, "Filtrer")
        self.assertContains(reponse, "Prévisualiser la sélection")

        reponse = self.previsualiser(action="operation-invalide")
        self.assertContains(reponse, f'<details {classe} open>')
        self.assertIn("action", reponse.context["operation"].errors)

    def test_lot_mixte_plusieurs_agents_competences_et_journal(self):
        lot = self.lot_mixte()
        apercu = self.previsualiser_lot(lot)
        self.assertEqual(apercu.context["bilan"], {
            "attributions": 1, "modifications": 1, "retraits": 1, "inchanges": 0,
        })
        self.assertContains(apercu, "2 agents sélectionnés")
        self.assertContains(apercu, "3 modifications")
        self.assertContains(apercu, "Conduite fictive")
        self.assertContains(apercu, "29/11/2026")
        self.assertContains(apercu, "01/01/2028")
        for code in ("attributions", "modifications", "retraits"):
            self.assertContains(apercu, f'class="changement-qualification changement-{code}"')
        self.assertContains(apercu, 'name="confirmation" value="oui" required')
        self.assertContains(apercu, 'name="confirmation_retraits" value="oui" required')
        self.assertContains(apercu, 'form="reprendre-apercu-qualifications"')
        self.assertContains(apercu, 'form="annuler-apercu-qualifications"')
        self.assertFalse(JournalAction.objects.exists())
        self.assertEqual(self.confirmer(apercu).status_code, 400)
        self.assertEqual(self.confirmer(apercu, confirmation_retraits="oui").status_code, 302)
        self.assertEqual(self.confirmer(apercu, confirmation_retraits="oui").status_code, 400)
        attributions = CompetenceAgent.objects.filter(profil=self.iris, valide_par=self.auteur)
        self.assertCountEqual(
            attributions.values_list("competence_id", "date_expiration"),
            [(self.competence.pk, None), (self.autre_competence.pk, date(2028, 1, 1))],
        )
        self.assertFalse(CompetenceAgent.objects.filter(profil=self.alex).exists())
        self.assertCountEqual(JournalAction.objects.values_list("action", flat=True), [
            "competence.attribuer", "competence.modifier", "competence.retirer",
        ])

    def test_lot_preserve_les_dates_deja_attribuees(self):
        attribution = self.attribuer(date_expiration=self.date_reference)
        apercu = self.previsualiser_lot([
            self.operation_cellule(self.iris, self.competence, "attribuer", date_expiration="2028-01-01"),
            self.operation_cellule(self.iris, self.autre_competence, "attribuer", date_expiration="2028-01-01"),
        ])
        self.assertEqual(apercu.context["bilan"]["inchanges"], 1)
        self.assertEqual(self.confirmer(apercu).status_code, 302)
        attribution.refresh_from_db()
        self.assertEqual(attribution.date_expiration, self.date_reference)
        self.assertEqual(JournalAction.objects.count(), 1)

    def test_lot_refuse_les_doublons_et_actions_contradictoires(self):
        operation = self.operation_cellule(self.iris, self.competence, "attribuer")
        for doublon in (operation, {**operation, "action": "retirer"}, {**operation, "profil_id": self.iris.pk}):
            with self.subTest(doublon=doublon):
                reponse = self.previsualiser_lot([operation, doublon])
                self.assertContains(reponse, "figure plusieurs fois", status_code=400)
        self.assertFalse(PrevisualisationQualifications.objects.exists())
        self.assertFalse(CompetenceAgent.objects.exists())

    def test_lot_refuse_les_donnees_forgees(self):
        operation = self.operation_cellule(self.iris, self.competence, "attribuer")
        for faux in (
            {**operation, "profil_id": True},
            {**operation, "profil_id": 22222222},
            {**operation, "competence_id": self.archive.pk},
            {**operation, "action": ["attribuer"]},
            {**operation, "action": "modifier"},
            {**operation, "date_validation": "invalide"},
            {**operation, "date_validation": "2028-01-02", "date_expiration": "2028-01-01"},
            {**operation, "attribution_id": 22},
            {**operation, "etat": "valide", "nombre": 1},
        ):
            with self.subTest(faux=faux):
                self.assertEqual(self.previsualiser_lot([faux]).status_code, 400)
        for json_invalide in ("[", "null", '{"lot":[]}', '[{"action":"modifier","action":"attribuer"}]'):
            with self.subTest(json=json_invalide):
                self.assertEqual(self.post(self.url, {"lot": json_invalide}).status_code, 400)
        self.assertFalse(PrevisualisationQualifications.objects.exists())

    def test_lot_refuse_cellule_masquee(self):
        for filtres, operation in (
            ("?recherche=Iris", self.operation_cellule(self.alex, self.competence, "attribuer")),
            (f"?categorie={self.atelier.pk}", self.operation_cellule(self.iris, self.autre_competence, "attribuer")),
        ):
            reponse = self.previsualiser_lot([operation], filtres)
            self.assertContains(reponse, "affichés dans la matrice", status_code=400)
        self.assertFalse(PrevisualisationQualifications.objects.exists())

    def test_lot_partiellement_interdit_est_integralement_refuse(self):
        lot = self.lot_mixte()
        validateur = get_user_model().objects.create(username="delegate")
        self.donner_droits(validateur, "add", "change")
        self.client.force_login(validateur)
        self.assertEqual(self.previsualiser_lot(lot).status_code, 403)
        self.assertFalse(PrevisualisationQualifications.objects.exists())
        self.donner_droits(validateur, "delete")
        apercu = self.previsualiser_lot(lot)
        self.assertEqual(apercu.status_code, 200)
        get_user_model().objects.filter(pk=self.alex.utilisateur_id).update(is_staff=True)
        self.assertEqual(self.confirmer(apercu, confirmation_retraits="oui").status_code, 403)
        self.assertEqual(CompetenceAgent.objects.count(), 2)
        self.assertFalse(JournalAction.objects.exists())

    def test_conflit_sur_une_cellule_bloque_le_lot_et_ses_journaux(self):
        apercu = self.previsualiser_lot(self.lot_mixte())
        CompetenceAgent.objects.filter(profil=self.iris, competence=self.autre_competence).update(
            date_expiration=date(2027, 1, 1),
        )
        resultat = self.confirmer(apercu, confirmation_retraits="oui")
        self.assertContains(resultat, "Renouvelez la prévisualisation", status_code=400)
        self.assertEqual(CompetenceAgent.objects.count(), 2)
        self.assertFalse(JournalAction.objects.exists())

    def test_reprendre_restitue_le_lot_et_invalide_l_ancien_apercu(self):
        lot = self.lot_mixte()
        filtres = "?tri=matricule&ordre=desc"
        apercu = self.previsualiser_lot(lot, filtres)
        identifiant = apercu.context["identifiant"]
        url = reverse("reprendre_qualifications_collectives", args=[identifiant])
        self.assertEqual(self.get(url).status_code, 405)
        autre = get_user_model().objects.create(username="autre", is_superuser=True)
        self.client.force_login(autre)
        self.assertEqual(self.post(url, {}).status_code, 400)
        self.client.force_login(self.auteur)
        self.assertEqual(self.post(url + "?recherche=Iris", {}).status_code, 400)
        self.assertTrue(PrevisualisationQualifications.objects.filter(identifiant=identifiant).exists())
        retour = self.post(url + filtres, {})
        self.assertEqual(retour.status_code, 200)
        self.assertIn("no-store", retour["Cache-Control"])
        self.assertEqual(retour.context["url_matrice"], self.url + filtres)
        self.assertEqual([op["action"] for op in retour.context["lot_initial"]], ["attribuer", "modifier", "retirer"])
        self.assertEqual(retour.context["lot_initial"][0]["profil_id"], str(self.iris.pk))
        self.assertEqual(retour.context["lot_initial"][1]["date_expiration"], "2028-01-01")
        self.assertEqual(self.confirmer(apercu, confirmation_retraits="oui").status_code, 400)
        self.assertEqual(CompetenceAgent.objects.count(), 2)
        self.assertFalse(JournalAction.objects.exists())
        nouvel_apercu = self.previsualiser_lot(retour.context["lot_initial"], filtres)
        self.assertEqual(self.confirmer(nouvel_apercu, confirmation_retraits="oui").status_code, 302)

    def test_purge_periodique_des_previsualisations_expirees(self):
        from io import StringIO
        from django.core.management import call_command

        apercu = self.previsualiser_lot(self.lot_mixte())
        autre = get_user_model().objects.create(username="autre", is_superuser=True)
        self.client.force_login(autre)
        valide = self.previsualiser_lot([self.operation_cellule(self.alex, self.autre_competence, "attribuer")])
        PrevisualisationQualifications.objects.filter(identifiant=apercu.context["identifiant"]).update(
            expire_le=timezone.now(),
        )
        sortie = StringIO()
        call_command("purger_imports_temporaires", stdout=sortie)
        self.assertIn("Previsualisations de qualifications supprimees : 1", sortie.getvalue())
        self.assertEqual(PrevisualisationQualifications.objects.get().identifiant, valide.context["identifiant"])
        self.client.force_login(self.auteur)
        self.assertEqual(self.confirmer(apercu, confirmation_retraits="oui").status_code, 400)
        self.assertFalse(JournalAction.objects.exists())

    def test_echec_du_lot_mixte_annule_operations_et_journaux(self):
        apercu = self.previsualiser_lot(self.lot_mixte())

        def echouer_apres_deux_operations(*, operations, validateur_id, confirmation_personnelle=False):
            appliquer_modifications_collectives(operations=operations[:2], validateur_id=validateur_id)
            raise ValidationError("Échec simulé du retrait.")

        with patch.object(service, "appliquer_modifications_collectives", side_effect=echouer_apres_deux_operations):
            self.assertEqual(self.confirmer(apercu, confirmation_retraits="oui").status_code, 400)
        self.assertCountEqual(CompetenceAgent.objects.values_list("profil_id", "competence_id", "date_expiration"), [
            (self.iris.pk, self.autre_competence.pk, self.date_reference),
            (self.alex.pk, self.competence.pk, None),
        ])
        self.assertFalse(JournalAction.objects.exists())
        self.assertEqual(self.confirmer(apercu, confirmation_retraits="oui").status_code, 302)
