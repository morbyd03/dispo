"""Aperçu collectif du lot E, sous-lot EC : calendriers mensuels Avant / Après calculés côté serveur."""
from datetime import date
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Disponibilite, ProfilAgent, StatutDisponibilite
from .test_calcul_disponibilites import utc


class ApercuCollectifTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.auteur = utilisateurs.create_user("001")
        cls.soi = ProfilAgent.objects.create(utilisateur=cls.auteur)
        cls.autre = ProfilAgent.objects.create(utilisateur=utilisateurs.create_user("00042"))
        cls.statut = StatutDisponibilite.objects.get(code="A1")
        cls.autre_statut = StatutDisponibilite.objects.exclude(pk=cls.statut.pk).filter(actif=True).first()

    def setUp(self):
        # Dimanche 3 janvier 2027 : le lundi 4 est le premier jour cible possible.
        self.enterContext(patch("django.utils.timezone.now", return_value=utc("2027-01-03T11:00")))
        self.enterContext(timezone.override(ZoneInfo("Europe/Paris")))
        self.client.force_login(self.auteur)

    def creer(self, debut, fin, *, profil=None, statut=None):
        return Disponibilite.objects.create(profil=profil or self.soi, statut=statut or self.statut,
                                            debut=utc(debut), fin=utc(fin))

    def preparer(self, sources, ancres, *, agent=None):
        url = reverse("copier_journee") + (f"?agent={agent.pk}" if agent else "")
        return self.client.post(url, {"sources": ",".join(sources), "ancres": ",".join(ancres), "parcours": "classique"},
                                secure=True, HTTP_X_REQUESTED_WITH="XMLHttpRequest")

    def effets(self, reponse):
        return {cellule["date"]: cellule["effet"]
                for semaine in reponse.context["collectif"]["semaines"] for cellule in semaine["jours"]}

    def test_effets_par_journee_et_synthese(self):
        # Motif source du lundi 4 au jeudi 7 : 4 renseigné, 5 vide, 6 renseigné, 7 vide.
        self.creer("2027-01-04T08:00", "2027-01-04T12:00")
        self.creer("2027-01-06T08:00", "2027-01-06T12:00")
        self.creer("2027-01-07T08:00", "2027-01-07T12:00")
        self.creer("2027-01-12T08:00", "2027-01-12T10:00")  # vidé par la source vide du 5
        self.creer("2027-01-13T08:00", "2027-01-13T12:00")  # identique à la source du 6
        self.creer("2027-01-14T14:00", "2027-01-14T18:00", statut=self.autre_statut)  # remplacé par le 7
        reponse = self.preparer(["2027-01-04", "2027-01-05", "2027-01-06", "2027-01-07"], ["2027-01-11"])
        self.assertContains(reponse, "data-apercu-collectif")
        effets = self.effets(reponse)
        self.assertEqual(effets, {
            date(2027, 1, 11): "ajout", date(2027, 1, 12): "effacement",
            date(2027, 1, 13): "inchange", date(2027, 1, 14): "remplacement",
        })
        synthese = reponse.context["collectif"]["synthese"]
        self.assertEqual((synthese["journees"], synthese["changees"], synthese["mois"]), (4, 3, 1))
        self.assertEqual((synthese["ajout"], synthese["remplacement"], synthese["effacement"], synthese["inchange"]),
                         (1, 1, 1, 1))
        # Conséquences regroupées : un seul avertissement par nature, pas une bannière par jour.
        self.assertContains(reponse, "3 journées modifiées")
        self.assertContains(reponse, "1 journée vidée (source vide), sans statut d’indisponibilité", html=False)
        self.assertContains(reponse, "1 journée renseignée intégralement remplacée.")
        self.assertNotContains(reponse, "est déjà renseignée et sera remplacée")
        # EC-O02 : synthèse des avertissements visible, détail dépliable fermé par défaut.
        self.assertEqual(reponse.context["collectif"]["alertes"], ["1 remplacée", "1 vidée"])
        self.assertContains(reponse, '<details class="apercu-avertissement apercu-collectif-consequences">')
        self.assertContains(reponse, "1 remplacée · 1 vidée.")
        self.assertContains(reponse, 'data-nombre-mois="1"')
        self.assertContains(reponse, "data-masquer-inchangees")
        self.assertContains(reponse, 'data-etat="apres"')
        self.assertContains(reponse, 'data-etat-apercu="apres" aria-pressed="true"')
        self.assertContains(reponse, "Confirmer la copie")
        # Le détail exact de chaque journée concernée est présent, Avant et Après.
        self.assertContains(reponse, 'data-detail="2027-01-12" data-effet="effacement"')
        self.assertContains(reponse, "Aucune disponibilité déclarée")
        self.assertContains(reponse, "copie du mardi 5 janvier")
        self.assertContains(reponse, "09:00–13:00")

    def test_mini_frises_avant_apres_calculees_par_le_serveur(self):
        self.creer("2027-01-04T08:00", "2027-01-04T12:00")
        reponse = self.preparer(["2027-01-04"], ["2027-01-11"])
        cellule = next(c for semaine in reponse.context["collectif"]["mois"][0]["semaines"]
                       for c in semaine["jours"] if c["date"] == date(2027, 1, 11))
        self.assertEqual(cellule["effet"], "ajout")
        self.assertEqual(cellule["avant"]["mini_frise"]["segments"], [])
        self.assertEqual(len(cellule["apres"]["mini_frise"]["segments"]), 1)
        self.assertEqual(cellule["apres"]["mini_frise"]["segments"][0]["couleur"], self.statut.couleur_affichage)
        self.assertEqual(cellule["avant"]["etat"], "Non renseigné")
        self.assertEqual(cellule["apres"]["etat"], "Partiellement renseigné")
        # La source, déjà renseignée, apparaît dans le même mois sans être concernée.
        source = next(c for semaine in reponse.context["collectif"]["mois"][0]["semaines"]
                      for c in semaine["jours"] if c["date"] == date(2027, 1, 4))
        self.assertIsNone(source["effet"])
        self.assertEqual(len(source["avant"]["mini_frise"]["segments"]), 1)

    def test_plusieurs_mois_et_semaines_iso(self):
        self.creer("2027-01-04T08:00", "2027-01-04T12:00")
        reponse = self.preparer(["2027-01-04"], ["2027-01-25", "2027-03-01", "2027-03-31"])
        collectif = reponse.context["collectif"]
        self.assertEqual([m["cle"] for m in collectif["mois"]], ["2027-01", "2027-03"])
        self.assertEqual([(s["annee"], s["numero"]) for s in collectif["semaines"]], [(2027, 4), (2027, 9), (2027, 13)])
        self.assertEqual(collectif["synthese"]["mois"], 2)
        self.assertContains(reponse, "sur 3 journées cibles, 2 mois")
        self.assertContains(reponse, 'data-nombre-mois="2"')
        self.assertContains(reponse, "Détail par semaine ISO (3)")
        # Février n'est pas concerné : il n'est pas affiché.
        self.assertNotContains(reponse, "apercu-collectif-mois-2027-02")

    def test_decalage_regroupe_dans_les_consequences(self):
        self.creer("2027-01-04T08:00", "2027-01-04T10:00")
        reponse = self.preparer(["2027-01-04"], ["2027-01-13", "2027-01-20"])
        self.assertContains(reponse, "data-decalage-jour-semaine", count=1)
        # ECbis-O02 : explication brève, dates essentielles, accord rappelé.
        self.assertContains(reponse, "Motif source commençant un lundi, copies décalées : mer 13/01, mer 20/01. Accord requis.")
        # Au-delà de quatre copies décalées : points de suspension, sans point final redoublé.
        reponse = self.preparer(["2027-01-04"], [f"2027-01-{j:02d}" for j in (13, 20, 27)] + ["2027-02-03", "2027-02-10"])
        self.assertContains(reponse, "mer 27/01, mer 03/02… Accord requis.")
        self.assertEqual(reponse.context["collectif"]["alertes"], ["jours de semaine décalés"])

    def test_changement_heure_signale(self):
        self.creer("2027-03-21T08:00", "2027-03-21T10:00")
        reponse = self.preparer(["2027-03-21"], ["2027-03-28"])
        self.assertEqual([c["date"] for c in reponse.context["collectif"]["changements_heure"]], [date(2027, 3, 28)])
        self.assertContains(reponse, "Changement d’heure le 28/03/2027")
        self.assertIn("changement d’heure", reponse.context["collectif"]["alertes"])

    def test_lecture_bornee_pour_autrui_sans_historique(self):
        self.auteur.user_permissions.add(Permission.objects.get(codename="gerer_disponibilites_autrui"))
        self.creer("2027-01-01T08:00", "2027-01-01T10:00", profil=self.autre)  # passé, hors droits
        self.creer("2027-01-04T08:00", "2027-01-04T10:00", profil=self.autre)
        reponse = self.preparer(["2027-01-04"], ["2027-01-11"], agent=self.autre)
        jours = {c["date"]: c for semaine in reponse.context["collectif"]["mois"][0]["semaines"] for c in semaine["jours"]}
        self.assertFalse(jours[date(2027, 1, 1)]["avant"]["lecture_autorisee"])
        self.assertEqual(jours[date(2027, 1, 1)]["avant"]["mini_frise"]["segments"], [])
        self.assertEqual(jours[date(2027, 1, 1)]["avant"]["plages"], [])
        self.assertEqual(len(jours[date(2027, 1, 4)]["avant"]["mini_frise"]["segments"]), 1)

    def test_conflit_reaffiche_l_apercu_collectif(self):
        self.creer("2027-01-04T08:00", "2027-01-04T10:00")
        reponse = self.preparer(["2027-01-04"], ["2027-01-11"])
        self.creer("2027-01-11T14:00", "2027-01-11T16:00")
        conflit = self.client.post(reverse("confirmer_disponibilite"), {
            "preuve": reponse.context["preuve"], "parcours": "classique",
        }, secure=True, HTTP_ACCEPT="application/json")
        self.assertEqual(conflit.status_code, 409)
        self.assertContains(conflit, "data-apercu-collectif", status_code=409)
        self.assertEqual(self.effets(conflit), {date(2027, 1, 11): "remplacement"})
        self.assertEqual(Disponibilite.objects.filter(debut=utc("2027-01-11T08:00")).count(), 0)

    def test_apercu_non_collectif_inchange(self):
        reponse = self.client.post(reverse("ajouter_disponibilite"), {
            "debut": "2027-01-11T08:00", "fin": "2027-01-11T10:00", "statut": self.statut.pk,
        }, secure=True)
        self.assertNotIn("apercu-collectif", reponse.content.decode())
