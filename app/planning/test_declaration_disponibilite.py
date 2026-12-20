from datetime import date, timedelta
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from . import catalogue_habilitations as cat
from .models import Disponibilite, JournalAction, RecuDisponibilite, StatutDisponibilite
from .test_calcul_disponibilites import utc
from .test_ecritures_disponibilites import creer_profil, declarer, donner
from .services import ecritures_disponibilites as service


class DeclarationDisponibiliteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.profil = creer_profil("auteur-lot-d")
        cls.autre = creer_profil("cible-lot-d")
        cls.ind = StatutDisponibilite.objects.get(code="IND")
        cls.a1 = StatutDisponibilite.objects.get(code="A1")

    def setUp(self):
        horloge = patch("django.utils.timezone.now", return_value=utc("2027-01-03T11:03:21.123456"))
        self.horloge = horloge.start()
        self.addCleanup(horloge.stop)
        self.client.force_login(self.profil.utilisateur)
        self.ajout = reverse("ajouter_disponibilite")
        self.donnees = {
            "parcours": "classique", "statut": self.ind.pk,
            "debut_0": "2027-01-04", "debut_1": "6h53", "fin_0": "2027-01-04", "fin_1": "8",
        }

    def preparer(self, *, url=None, **champs):
        return self.client.post(url or self.ajout, self.donnees | champs, secure=True)

    def confirmer(self, page, *, direct=False):
        return self.client.post(page.context["url_confirmer"], {
            "parcours": "classique", "preuve": page.context["preuve"],
            "automatique": "1" if direct else "0",
        }, secure=True, HTTP_ACCEPT="application/json")

    def creer(self, debut, fin, *, profil=None):
        return Disponibilite.objects.create(
            profil=profil or self.profil, debut=utc(debut), fin=utc(fin), statut=self.a1,
        )

    def test_prefill_vue_minute_actuelle_statut_ind_et_fin_vide(self):
        for vue in ("jour", "semaine", "mois"):
            with self.subTest(vue=vue):
                response = self.client.get(self.ajout, {"ancre": "2027-01-04", "vue": vue}, secure=True)
                formulaire = response.context["formulaire"]
                self.assertEqual(formulaire["debut"].value(), [date(2027, 1, 4), ""])
                self.assertEqual(formulaire["fin"].value(), [date(2027, 1, 4), ""])
                self.assertEqual(formulaire["statut"].value(), self.ind.pk)
        formulaire = self.client.get(self.ajout, secure=True).context["formulaire"]
        self.assertEqual(formulaire["debut"].value(), [date(2027, 1, 3), "12:03"])
        response = self.client.get(self.ajout, {"ancre": "2027-01-01", "vue": "mois"}, secure=True)
        self.assertTrue(response.context["ancre_passee"])
        self.assertEqual(response.context["formulaire"]["debut"].value(), [date(2027, 1, 3), "12:03"])

    def test_selecteur_a_trois_roues_sans_changer_les_champs_envoyes(self):
        # G17 : la feuille mobile complète la page ; les champs soumis restent la saisie classique.
        response = self.client.get(self.ajout, {"ancre": "2027-01-04", "vue": "jour"}, secure=True)
        self.assertContains(response, 'data-fuseau="Europe/Paris"')
        self.assertContains(response, "data-selecteur-roues", count=1)
        self.assertContains(response, "Valider l’heure")
        self.assertContains(response, 'id="selecteur-roues-calendrier"')
        self.assertContains(response, "data-mode-saisie")
        self.assertContains(response, "Saisir les horaires au clavier")
        for nom in ("debut_0", "debut_1", "fin_0", "fin_1"):
            self.assertContains(response, f'name="{nom}"', count=1)
        self.assertNotContains(response, 'name="occurrence')

    def test_prefill_explicite_deux_bornes(self):
        formulaire = self.client.get(self.ajout, {
            "date": "2027-01-04", "heure": "23:59", "fin_date": "2027-01-06", "fin_heure": "24:00",
        }, secure=True).context["formulaire"]
        self.assertEqual(formulaire["debut"].value(), [date(2027, 1, 4), "23:59"])
        self.assertEqual(formulaire["fin"].value(), [date(2027, 1, 6), "24:00"])

    def test_direct_multijour_et_rejeu_identique(self):
        url = self.ajout + f"?agent={self.profil.pk}&ancre=2027-01-04&vue=mois"
        page = self.preparer(url=url, fin_0="2027-01-06", fin_1="24:00")
        self.assertContains(page, "data-direct")
        self.assertFalse(Disponibilite.objects.exists())
        recu = self.confirmer(page, direct=True)
        self.assertEqual(recu.status_code, 200)
        self.assertIn("date=2027-01-04&vue=mois", recu.json()["retour"])
        self.assertEqual(self.confirmer(page, direct=True).json(), recu.json())
        ligne = Disponibilite.objects.get()
        self.assertEqual((ligne.debut, ligne.fin), (utc("2027-01-04T05:53"), utc("2027-01-06T23:00")))
        self.assertEqual(RecuDisponibilite.objects.count(), 1)
        self.assertEqual(JournalAction.objects.filter(action="disponibilite.declarer").count(), 1)

    def test_minute_actuelle_enregistre_sans_arrondi(self):
        page = self.preparer(debut_0="2027-01-03", debut_1="1203", fin_0="2027-01-03", fin_1="13h")
        self.assertTrue(page.context["direct"])
        self.horloge.return_value += timedelta(seconds=7)
        self.assertEqual(self.confirmer(page, direct=True).status_code, 200)
        self.assertEqual(Disponibilite.objects.get().debut, self.horloge.return_value)

    def test_si_la_minute_est_depassee_un_apercu_est_requis(self):
        page = self.preparer(debut_0="2027-01-03", debut_1="1203", fin_0="2027-01-03", fin_1="13h")
        self.horloge.return_value += timedelta(minutes=1)
        reponse = self.confirmer(page, direct=True)
        self.assertContains(reponse, "Le début est ramené", status_code=409)
        self.assertFalse(Disponibilite.objects.exists())

    def test_heure_fixe_devenue_ecoulee_meme_dans_sa_minute(self):
        page = self.preparer(debut_0="2027-01-03", debut_1="12:04", fin_0="2027-01-03", fin_1="13h")
        self.assertTrue(page.context["direct"])
        self.horloge.return_value += timedelta(seconds=42)
        reponse = self.confirmer(page, direct=True)
        self.assertContains(reponse, "Le début est ramené", status_code=409)
        self.assertFalse(Disponibilite.objects.exists())

    def test_recouvrement_concurrent_exige_une_confirmation_explicite(self):
        page = self.preparer()
        self.assertTrue(page.context["direct"])
        concurrent = service.preparer_disponibilites(
            auteur_id=self.profil.utilisateur_id, profil_id=self.profil.pk,
            commande=declarer("07:00", "09:00", statut_id=self.a1.pk),
        )
        service.confirmer_disponibilites(auteur_id=self.profil.utilisateur_id, preuve=concurrent.preuve)
        conflit = self.confirmer(page, direct=True)
        self.assertContains(conflit, "recouvre une ou plusieurs déclarations.", count=1, status_code=409)
        self.assertEqual(Disponibilite.objects.get().statut_id, self.a1.pk)
        self.assertEqual(RecuDisponibilite.objects.count(), 1)
        self.assertEqual(self.confirmer(conflit, direct=True).status_code, 409)
        self.assertEqual(self.confirmer(conflit).status_code, 200)
        self.assertEqual(Disponibilite.objects.count(), 2)

    def test_suppression_apercu_et_portions_multijours_conservees(self):
        ligne = self.creer("2027-01-04T10:00", "2027-01-06T16:00")
        url = reverse("supprimer_disponibilite", args=[ligne.pk]) + "?jour=2027-01-05"
        page = self.client.get(url, secure=True)
        self.assertContains(page, "Avant")
        self.assertContains(page, "Après")
        self.assertNotContains(page, "recouvre une ou plusieurs déclarations.")
        self.assertEqual(Disponibilite.objects.count(), 1)
        self.assertEqual(self.confirmer(page, direct=True).status_code, 409)
        self.assertEqual(self.confirmer(page).status_code, 200)
        self.assertEqual(list(Disponibilite.objects.order_by("debut").values_list("debut", "fin")), [
            (utc("2027-01-04T10:00"), utc("2027-01-04T23:00")),
            (utc("2027-01-05T23:00"), utc("2027-01-06T16:00")),
        ])

    def test_autre_journee_de_la_meme_ligne_exige_un_apercu(self):
        ligne = self.creer("2027-01-04T06:00", "2027-01-06T16:00")
        url = reverse("modifier_disponibilite", args=[ligne.pk]) + "?jour=2027-01-04"
        origine = self.client.get(url, secure=True).context["formulaire"]["origine"].value()
        page = self.preparer(url=url, origine=origine, debut_1="07:00", fin_0="2027-01-05", fin_1="12:00")
        self.assertFalse(page.context["direct"])
        self.assertContains(page, "recouvre une ou plusieurs déclarations.", count=1)
        self.assertEqual(self.confirmer(page, direct=True).status_code, 409)
        self.assertEqual(RecuDisponibilite.objects.count(), 0)

    def test_comparaison_multijour_avec_les_creneaux_independants_du_jour(self):
        self.creer("2027-01-04T06:00:00.123456", "2027-01-04T07:00")
        self.creer("2027-01-05T13:00", "2027-01-05T14:00")
        self.creer("2027-01-06T06:00", "2027-01-06T09:00")
        page = self.preparer(debut_1="18:00", fin_0="2027-01-06", fin_1="08:00")
        self.assertEqual(sum(a.code == "recouvrement" for a in page.context["apercu"].plan.avertissements), 2)
        self.assertContains(page, "recouvre une ou plusieurs déclarations.", count=1)
        self.assertContains(page, 'class="apercu-legende"', count=1)
        jours = page.context["comparaison"]
        self.assertEqual([j["date"].isoformat() for j in jours], ["2027-01-04", "2027-01-05", "2027-01-06"])
        avant, apres = [frise for _, frise in jours[0]["frises"]]
        self.assertEqual(avant["details"][0], apres["details"][0])
        self.assertIn("07:00:00.123456", avant["details"][0]["horaires"])
        self.assertEqual([d["portion"]["statut"]["code"] for d in apres["details"]], ["A1", "IND"])
        avant, apres = [frise for _, frise in jours[1]["frises"]]
        self.assertEqual([d["portion"]["statut"]["code"] for d in avant["details"]], ["A1"])
        self.assertEqual([d["portion"]["statut"]["code"] for d in apres["details"]], ["IND"])
        self.assertContains(page, 'data-comparaison-jour=', count=3)

    def test_comparaison_civile_saut_et_occurrences_repetees(self):
        for jour, type_zone, duree, debut in (("2027-03-28", "saut", 23, "00:30"), ("2027-10-31", "repetition", 25, "00:13")):
            with self.subTest(jour=jour):
                ligne = self.creer(f"{jour}T{debut}:00.123456", f"{jour}T03:00")
                page = self.preparer(debut_0=jour, fin_0=jour, debut_1="02:13", fin_1="04:00")
                self.assertContains(page, "recouvre une ou plusieurs déclarations.", count=1)
                comparaison, = page.context["comparaison"]
                avant, apres = [frise for _, frise in comparaison["frises"]]
                self.assertEqual(comparaison["duree"], duree)
                self.assertEqual(avant["zone"], apres["zone"])
                self.assertEqual(avant["zone"]["type"], type_zone)
                self.assertEqual(avant["segments"][0]["debut_utc"], ligne.debut.isoformat())
                if type_zone == "repetition":
                    self.assertTrue({1, 2} <= {p["niveau"] for p in avant["segments"]})
                    self.assertContains(page, "La seconde occurrence de l’heure répétée est utilisée.")
                    self.assertContains(page, "Heure répétée · première occurrence en haut")
                else:
                    self.assertContains(page, "Heure corrigée à 28/03/2027 03:13.")
                self.assertFalse(RecuDisponibilite.objects.exists())

    def test_modification_garde_la_borne_exacte_et_refuse_un_formulaire_perime(self):
        ligne = self.creer("2027-01-04T05:53:00.123456", "2027-01-04T09:00")
        url = reverse("modifier_disponibilite", args=[ligne.pk]) + "?jour=2027-01-04"
        origine = self.client.get(url, secure=True).context["formulaire"]["origine"].value()
        page = self.preparer(url=url, origine=origine, statut=self.a1.pk, fin_1="9h30")
        self.assertTrue(page.context["direct"])
        self.assertEqual(self.confirmer(page, direct=True).status_code, 200)
        ligne.refresh_from_db()
        self.assertEqual(ligne.debut, utc("2027-01-04T05:53:00.123456"))
        self.assertContains(self.preparer(url=url, origine=origine), "contexte d’ouverture a changé")
        self.assertEqual(RecuDisponibilite.objects.count(), 1)

    def test_duree_utc_et_correction_du_changement_dheure(self):
        for jour, heures in (("2027-03-28", 23), ("2027-10-31", 25)):
            mesure = self.preparer(mesurer="1", debut_0=jour, fin_0=jour, debut_1="0h", fin_1="24:00")
            self.assertEqual(mesure.json()["secondes"], heures * 3600)
        printemps = self.preparer(debut_0="2027-03-28", fin_0="2027-03-28", debut_1="2h13", fin_1="4")
        self.assertContains(printemps, "Heure corrigée")
        automne = self.preparer(debut_0="2027-10-31", fin_0="2027-10-31", debut_1="2h13", fin_1="4")
        self.assertContains(automne, "seconde occurrence")
        self.assertFalse(Disponibilite.objects.exists())

    def test_mesure_refuse_les_saisies_invalides(self):
        for champs in ({"debut_1": "24:00"}, {"fin_1": "24:01"}, {"fin_1": "6h00"}, {"debut_1": ""}):
            with self.subTest(champs=champs):
                self.assertEqual(self.preparer(mesurer="1", **champs).status_code, 422)
        self.assertEqual(RecuDisponibilite.objects.count(), 0)

    def test_gestion_autrui_et_revocation_apres_preparation(self):
        url = self.ajout + f"?agent={self.autre.pk}&ancre=2027-01-04&vue=semaine"
        self.assertEqual(self.preparer(url=url).status_code, 403)
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        page = self.preparer(url=url)
        self.assertTrue(page.context["direct"])
        self.profil.utilisateur.user_permissions.clear()
        self.assertEqual(self.confirmer(page, direct=True).status_code, 403)
        self.assertFalse(Disponibilite.objects.exists())
