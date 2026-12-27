"""Parcours « Copie dates » du lot E, sous-lot EB : page, préparation, accusé de décalage (Q4)."""
from datetime import date
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import NoReverseMatch, reverse
from django.utils import timezone

from .models import Disponibilite, ProfilAgent, RecuDisponibilite, StatutDisponibilite
from .test_calcul_disponibilites import utc


class CopieDatesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.auteur = utilisateurs.create_user("001")
        cls.soi = ProfilAgent.objects.create(utilisateur=cls.auteur)
        cls.autre = ProfilAgent.objects.create(utilisateur=utilisateurs.create_user(
            "00042", first_name="Émile", last_name="Dûpré",
        ))
        cls.statut = StatutDisponibilite.objects.get(code="A1")
        cls.archive = StatutDisponibilite.objects.create(
            code="ARCB1", libelle="Archive fictive", couleur="#557799", actif=False,
        )

    def setUp(self):
        # Dimanche 3 janvier 2027 : le lundi 4 est le premier jour cible possible.
        self.enterContext(patch("django.utils.timezone.now", return_value=utc("2027-01-03T11:00")))
        self.enterContext(timezone.override(ZoneInfo("Europe/Paris")))
        self.url = reverse("copier_journee")
        self.client.force_login(self.auteur)

    def autoriser(self, *codes):
        self.auteur.user_permissions.add(*Permission.objects.filter(content_type__app_label="planning", codename__in=codes))

    def creer(self, debut, fin, *, profil=None, statut=None):
        return Disponibilite.objects.create(profil=profil or self.soi, statut=statut or self.statut,
                                            debut=utc(debut), fin=utc(fin))

    def preparer(self, sources, ancres, *, classique=True, agent=None, **extra):
        donnees = {"sources": ",".join(sources), "ancres": ",".join(ancres), **extra}
        if classique:
            donnees["parcours"] = "classique"
        url = self.url + (f"?agent={agent.pk}" if agent else "")
        return self.client.post(url, donnees, secure=True, HTTP_X_REQUESTED_WITH="XMLHttpRequest")

    def confirmer(self, reponse, *, accuse=False, classique=True):
        donnees = {"preuve": reponse.context["preuve"]}
        entetes = {}
        if classique:
            donnees["parcours"] = "classique"
            entetes["HTTP_ACCEPT"] = "application/json"
        if accuse:
            donnees["accuse_decalage"] = "1"
        return self.client.post(reverse("confirmer_disponibilite"), donnees, secure=True, **entetes)

    def plages(self, profil=None):
        return list(Disponibilite.objects.filter(profil=profil or self.soi).order_by("debut").values_list("debut", "fin"))

    # Page et ouverture

    def test_page_deux_calendriers_sans_preselection_sur_le_mois_du_contexte(self):
        reponse = self.client.get(self.url, {"ancre": "2027-03-14", "vue": "semaine"}, secure=True)
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "data-copie-dates")
        self.assertContains(reponse, 'data-usage="source"', count=1)
        self.assertContains(reponse, 'data-usage="cible"', count=1)
        self.assertContains(reponse, 'data-semaine="evenement"', count=1)
        self.assertContains(reponse, "data-montage-differe", count=2)
        # Q2 : mois du contexte de navigation, aucune présélection.
        self.assertContains(reponse, 'data-mois="2027-03"', count=2)
        self.assertNotContains(reponse, 'aria-pressed="true"')
        self.assertContains(reponse, 'name="sources" value=""')
        self.assertContains(reponse, 'name="ancres" value=""')
        # Aucun cadre ni liste exhaustive des dates sélectionnées, aucune légende permanente.
        self.assertNotContains(reponse, "Dates sélectionnées")
        self.assertNotContains(reponse, "Légende")
        self.assertRegex(reponse.context["cle_confirmation"], r"^[0-9a-f]{64}$")
        self.assertContains(reponse, 'aria-label="Navigation mobile"')
        self.assertContains(reponse, "ancre=2027-03-14")

    def test_page_sans_contexte_sur_le_mois_courant(self):
        self.assertContains(self.client.get(self.url, secure=True), 'data-mois="2027-01"', count=2)

    def test_commande_du_calendrier_ouvre_la_modale(self):
        reponse = self.client.get(reverse("mes_disponibilites"), {"vue": "mois", "date": "2027-01-10"}, secure=True)
        self.assertContains(reponse, "data-formulaire-calendrier>")
        self.assertContains(reponse, "planning/css/copie_dates.")
        self.assertContains(reponse, "Copie dates")

    def test_support_de_recette_ea_retire(self):
        with self.assertRaises(NoReverseMatch):
            reverse("selection_dates_recette")

    # Préparation sans écriture

    def test_motif_discontinu_plusieurs_ancres_puis_confirmation(self):
        for jour in (4, 5, 7):
            self.creer(f"2027-01-{jour:02d}T08:00", f"2027-01-{jour:02d}T10:00")
        reponse = self.preparer(["2027-01-07", "2027-01-04", "2027-01-05"], ["2027-01-11", "2027-01-18"])
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "data-apercu-declaration")
        self.assertContains(reponse, "data-previsualisation")
        self.assertNotContains(reponse, "data-decalage-jour-semaine")
        self.assertNotContains(reponse, "accuse_decalage")
        self.assertEqual(Disponibilite.objects.count(), 3)
        self.assertEqual(self.confirmer(reponse).json()["etat"], "confirme")
        attendus = [4, 5, 7, 11, 12, 14, 18, 19, 21]
        self.assertEqual(self.plages(), [(utc(f"2027-01-{j:02d}T08:00"), utc(f"2027-01-{j:02d}T10:00")) for j in attendus])

    def test_limite_transitoire_de_100_dates_levee(self):
        self.creer("2027-01-04T08:00", "2027-01-04T10:00")
        ancres = [date.fromordinal(date(2027, 1, 11).toordinal() + 7 * i).isoformat() for i in range(120)]
        reponse = self.preparer(["2027-01-04"], ancres)
        self.assertContains(reponse, "data-apercu-declaration")
        self.assertEqual(len(reponse.context["apercu"].plan.apercus_jours), 120)

    def test_plafond_de_1500_journees(self):
        sources = [date.fromordinal(date(2027, 1, 4).toordinal() + i).isoformat() for i in range(2)]
        ancres = [date.fromordinal(date(2027, 2, 1).toordinal() + 2 * i).isoformat() for i in range(751)]
        reponse = self.preparer(sources, ancres)
        self.assertContains(reponse, "1 500 journées")
        self.assertNotIn("preuve", reponse.context)
        self.assertContains(self.preparer(["2027-01-04"], ["x" * 20000]), "1 500 journées")

    def test_collision_entre_occurrences_refusee(self):
        reponse = self.preparer(["2027-01-04", "2027-01-05"], ["2027-01-11", "2027-01-12"])
        self.assertContains(reponse, "data-erreurs-copie")
        self.assertContains(reponse, "superposées")
        self.assertNotContains(reponse, "data-apercu-declaration")

    def test_cible_avant_demain_refusee(self):
        reponse = self.preparer(["2027-01-04"], ["2027-01-03"])
        self.assertNotContains(reponse, "data-apercu-declaration")
        self.assertEqual(reponse.context["erreur"].count("03/01/2027"), 1)

    def test_selection_vide_ou_invalide(self):
        self.assertContains(self.preparer([], ["2027-01-11"]), "Sélectionnez au moins une date source et une date cible.")
        self.assertContains(self.preparer(["2027-01-04"], ["2027-13-01"]), "Une date sélectionnée est invalide.")
        # Les champs de l'ancien formulaire ne sont plus lus.
        reponse = self.client.post(self.url, {"date_source": "2027-01-04", "dates_destination": "2027-01-11"}, secure=True)
        self.assertContains(reponse, "Sélectionnez au moins une date source et une date cible.")

    def test_source_vide_efface_la_cible(self):
        cible = self.creer("2027-01-11T08:00", "2027-01-11T10:00")
        reponse = self.preparer(["2027-01-04"], ["2027-01-11"])
        self.assertContains(reponse, "data-apercu-declaration")
        self.confirmer(reponse)
        self.assertFalse(Disponibilite.objects.filter(pk=cible.pk).exists())

    # Statuts archivés

    def test_substitution_archivee_obligatoire_sans_preselection(self):
        self.creer("2027-01-04T08:00", "2027-01-04T10:00", statut=self.archive)
        reponse = self.preparer(["2027-01-04"], ["2027-01-11"])
        self.assertContains(reponse, "Choisissez une substitution active")
        self.assertContains(reponse, f'name="substitution_{self.archive.pk}"')
        self.assertContains(reponse, "dispo-tuile-statut")
        self.assertNotContains(reponse, "checked")
        self.assertNotContains(reponse, f'value="{self.archive.pk}"')
        reponse = self.preparer(["2027-01-04"], ["2027-01-11"], **{f"substitution_{self.archive.pk}": str(self.statut.pk)})
        self.assertContains(reponse, "data-apercu-declaration")
        self.confirmer(reponse)
        copie = Disponibilite.objects.get(debut=utc("2027-01-11T08:00"))
        self.assertEqual(copie.statut, self.statut)
        self.assertEqual(Disponibilite.objects.get(debut=utc("2027-01-04T08:00")).statut, self.archive)

    # Q4 : accusé du décalage des jours de la semaine

    def test_decalage_exige_un_accuse_explicite_cote_serveur(self):
        self.creer("2027-01-04T08:00", "2027-01-04T10:00")
        reponse = self.preparer(["2027-01-04"], ["2027-01-13", "2027-01-18"])
        self.assertContains(reponse, "data-decalage-jour-semaine", count=1)
        self.assertContains(reponse, 'name="accuse_decalage" value="1" required')
        self.assertContains(reponse, "mercredi 13/01/2027")
        self.assertContains(reponse, "lundi 18/01/2027")
        refus = self.confirmer(reponse)
        self.assertEqual(refus.status_code, 400)
        self.assertEqual(refus.json(), {"etat": "accuse_decalage_requis"})
        refus = self.confirmer(reponse, classique=False)
        self.assertEqual(refus.status_code, 400)
        self.assertEqual(Disponibilite.objects.count(), 1)
        self.assertFalse(RecuDisponibilite.objects.exists())
        self.assertEqual(self.confirmer(reponse, accuse=True).json()["etat"], "confirme")
        self.assertEqual(Disponibilite.objects.count(), 3)
        # Rejeu idempotent de la même confirmation.
        self.assertEqual(self.confirmer(reponse, accuse=True).json()["etat"], "confirme")
        self.assertEqual(Disponibilite.objects.count(), 3)

    def test_accuse_ignore_sans_decalage(self):
        self.creer("2027-01-04T08:00", "2027-01-04T10:00")
        reponse = self.preparer(["2027-01-04"], ["2027-01-11"])
        self.assertEqual(self.confirmer(reponse).json()["etat"], "confirme")

    # Droits

    def test_gestion_autrui_et_historique(self):
        self.assertEqual(self.client.get(self.url, {"agent": self.autre.pk}, secure=True).status_code, 403)
        self.assertEqual(self.preparer(["2027-01-04"], ["2027-01-11"], agent=self.autre).status_code, 403)
        self.autoriser("gerer_disponibilites_autrui")
        page = self.client.get(self.url, {"agent": self.autre.pk}, secure=True)
        self.assertContains(page, "Agent concerné")
        self.assertContains(page, f'data-agent="{self.autre.pk}"', count=2)
        self.creer("2027-01-04T08:00", "2027-01-04T10:00", profil=self.autre)
        self.assertContains(self.preparer(["2027-01-04"], ["2027-01-11"], agent=self.autre), "data-apercu-declaration")
        self.creer("2026-12-28T08:00", "2026-12-28T10:00", profil=self.autre)
        self.assertEqual(self.preparer(["2026-12-28"], ["2027-01-11"], agent=self.autre).status_code, 403)
        self.autoriser("consulter_historique_disponibilites")
        reponse = self.preparer(["2026-12-28"], ["2027-01-11"], agent=self.autre)
        self.assertContains(reponse, "data-apercu-declaration")
        self.confirmer(reponse)
        self.assertEqual(self.plages(self.autre)[-1], (utc("2027-01-11T08:00"), utc("2027-01-11T10:00")))
        self.assertFalse(Disponibilite.objects.filter(profil=self.soi).exists())
