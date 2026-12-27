"""Parcours « Supprimer dates » (lot E, ED) : sélection, aperçu collectif et confirmation."""
from datetime import date, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Disponibilite, ProfilAgent, RecuDisponibilite, StatutDisponibilite
from .test_calcul_disponibilites import utc


class SupprimerDatesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.auteur = utilisateurs.create_user("001")
        cls.soi = ProfilAgent.objects.create(utilisateur=cls.auteur)
        cls.autre = ProfilAgent.objects.create(utilisateur=utilisateurs.create_user("00042"))
        cls.statut = StatutDisponibilite.objects.get(code="A1")

    def setUp(self):
        # Dimanche 3 janvier 2027, 12 h à Paris : aujourd'hui ne perd que ses heures à venir.
        self.enterContext(patch("django.utils.timezone.now", return_value=utc("2027-01-03T11:00")))
        self.enterContext(timezone.override(ZoneInfo("Europe/Paris")))
        self.url = reverse("supprimer_dates")
        self.client.force_login(self.auteur)

    def autoriser(self, *codes):
        self.auteur.user_permissions.add(*Permission.objects.filter(content_type__app_label="planning", codename__in=codes))

    def creer(self, debut, fin, *, profil=None):
        return Disponibilite.objects.create(profil=profil or self.soi, statut=self.statut, debut=utc(debut), fin=utc(fin))

    def preparer(self, jours, *, agent=None):
        url = self.url + (f"?agent={agent.pk}" if agent else "")
        return self.client.post(url, {"jours": ",".join(jours), "parcours": "classique"},
                                secure=True, HTTP_X_REQUESTED_WITH="XMLHttpRequest")

    def confirmer(self, reponse):
        return self.client.post(reverse("confirmer_disponibilite"), {
            "preuve": reponse.context["preuve"], "parcours": "classique",
        }, secure=True, HTTP_ACCEPT="application/json")

    def plages(self, profil=None):
        return list(Disponibilite.objects.filter(profil=profil or self.soi).order_by("debut").values_list("debut", "fin"))

    # Page et ouverture

    def test_page_un_calendrier_sans_preselection_sur_le_mois_du_contexte(self):
        reponse = self.client.get(self.url, {"ancre": "2027-03-14", "vue": "semaine"}, secure=True)
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "data-supprimer-dates")
        self.assertContains(reponse, 'data-usage="suppression"', count=1)
        self.assertNotContains(reponse, 'data-usage="source"')
        self.assertContains(reponse, 'data-mois="2027-03"', count=1)
        self.assertContains(reponse, 'name="jours" value=""')
        self.assertNotContains(reponse, 'aria-pressed="true"')
        self.assertNotContains(reponse, "Dates sélectionnées")
        self.assertNotContains(reponse, "Légende")
        self.assertRegex(reponse.context["cle_confirmation"], r"^[0-9a-f]{64}$")
        self.assertContains(reponse, "ancre=2027-03-14")
        # Rubrique « Mes dispos » et titre de l'en-tête mobile, comme « Copie dates ».
        self.assertContains(reponse, 'aria-label="Navigation mobile"')
        self.assertRegex(reponse.content.decode(), r"(?s)dispo-entete.*Supprimer dates")

    def test_commande_distincte_a_cote_de_copie_dates(self):
        reponse = self.client.get(reverse("mes_disponibilites"), {"vue": "mois", "date": "2027-01-10"}, secure=True)
        contenu = reponse.content.decode()
        self.assertIn("Supprimer dates", contenu)
        # Barre PC (modale) et menu mobile, après « Copie dates ».
        self.assertEqual(contenu.count(reverse("supprimer_dates")), 2)
        self.assertLess(contenu.index("Copie dates"), contenu.index("Supprimer dates"))
        self.assertIn("planning/js/modale_disponibilite.", contenu)

    # Préparation sans écriture, puis confirmation

    def test_apercu_puis_suppression_aujourd_hui_partielle_et_jours_futurs(self):
        self.creer("2027-01-03T07:00", "2027-01-03T15:00")  # 8 h → 16 h à Paris, en cours
        self.creer("2027-01-05T08:00", "2027-01-05T10:00")
        self.creer("2027-01-05T13:00", "2027-01-05T14:00")
        temoin = self.creer("2027-01-06T08:00", "2027-01-06T10:00")
        reponse = self.preparer(["2027-01-03", "2027-01-05", "2027-01-07"])
        self.assertContains(reponse, "data-apercu-collectif")
        self.assertContains(reponse, "Aperçu de la suppression")
        self.assertContains(reponse, "Confirmer la suppression")
        self.assertContains(reponse, "sur 3 journées sélectionnées")
        self.assertContains(reponse, "Elles deviennent non renseignées, sans statut d’indisponibilité.")
        self.assertContains(reponse, "1 suppression partielle")
        # Avertissements concis : seule la réserve d'aujourd'hui, pas l'effet demandé.
        self.assertEqual(reponse.context["collectif"]["alertes"], ["aujourd’hui : heures passées conservées"])
        self.assertNotContains(reponse, "accuse_decalage")
        self.assertNotContains(reponse, "cible")
        self.assertEqual(Disponibilite.objects.count(), 4)
        confirmation = self.confirmer(reponse).json()
        self.assertEqual((confirmation["etat"], confirmation["message"]), ("confirme", "Dates supprimées."))
        self.assertEqual(self.plages(), [
            (utc("2027-01-03T07:00"), utc("2027-01-03T11:00")),
            (temoin.debut, temoin.fin),
        ])
        # Absence de déclaration, jamais une indisponibilité déclarée.
        self.assertEqual(Disponibilite.objects.count(), 2)
        # Rejeu idempotent.
        self.assertEqual(self.confirmer(reponse).json()["etat"], "confirme")
        self.assertEqual(Disponibilite.objects.count(), 2)

    def test_journee_vide_inchangee_sans_avertissement(self):
        reponse = self.preparer(["2027-01-08"])
        self.assertContains(reponse, "Aucune disponibilité ne changera")
        self.assertEqual(reponse.context["collectif"]["alertes"], [])
        self.assertNotContains(reponse, "apercu-collectif-consequences")

    def test_journee_passee_refusee(self):
        self.creer("2027-01-02T08:00", "2027-01-02T10:00")
        reponse = self.preparer(["2027-01-02", "2027-01-05"])
        self.assertNotContains(reponse, "data-apercu-declaration")
        self.assertContains(reponse, "Les journées passées ne peuvent pas être supprimées.")
        self.assertContains(reponse, "02/01/2027")
        self.assertEqual(Disponibilite.objects.count(), 1)

    def test_selection_vide_invalide_ou_au_dela_du_plafond(self):
        self.assertContains(self.preparer([]), "Sélectionnez au moins une date.")
        self.assertContains(self.preparer(["2027-13-01"]), "Une date sélectionnée est invalide.")
        jours = [(date(2027, 1, 4) + timedelta(days=i)).isoformat() for i in range(1501)]
        reponse = self.preparer(jours)
        self.assertContains(reponse, "1 500 journées")
        self.assertNotIn("preuve", reponse.context)
        self.assertContains(self.preparer(["x" * 20000]), "La suppression est limitée à 1 500 journées")

    def test_conflit_reaffiche_l_apercu_sans_rien_supprimer(self):
        self.creer("2027-01-05T08:00", "2027-01-05T10:00")
        reponse = self.preparer(["2027-01-05"])
        self.creer("2027-01-05T14:00", "2027-01-05T16:00")
        conflit = self.confirmer(reponse)
        self.assertEqual(conflit.status_code, 409)
        self.assertContains(conflit, "data-apercu-collectif", status_code=409)
        self.assertContains(conflit, "Aperçu de la suppression", status_code=409)
        self.assertEqual(Disponibilite.objects.count(), 2)
        self.assertFalse(RecuDisponibilite.objects.exists())

    # Droits

    def test_gestion_autrui(self):
        self.assertEqual(self.client.get(self.url, {"agent": self.autre.pk}, secure=True).status_code, 403)
        self.assertEqual(self.preparer(["2027-01-05"], agent=self.autre).status_code, 403)
        self.autoriser("gerer_disponibilites_autrui")
        page = self.client.get(self.url, {"agent": self.autre.pk}, secure=True)
        self.assertContains(page, "Agent concerné")
        self.assertContains(page, f'data-agent="{self.autre.pk}"', count=1)
        self.creer("2027-01-05T08:00", "2027-01-05T10:00", profil=self.autre)
        mien = self.creer("2027-01-05T08:00", "2027-01-05T10:00")
        reponse = self.preparer(["2027-01-05"], agent=self.autre)
        self.assertContains(reponse, "data-apercu-declaration")
        self.confirmer(reponse)
        self.assertEqual(self.plages(self.autre), [])
        self.assertEqual(self.plages(), [(mien.debut, mien.fin)])
