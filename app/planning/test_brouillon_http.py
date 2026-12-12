import json
from datetime import datetime, timedelta
from io import BytesIO
from sqlite3 import SQLITE_BUSY
from unittest.mock import patch
from uuid import uuid4

from django.conf import settings
from django.core import signing
from django.db import IntegrityError, OperationalError, connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from . import catalogue_habilitations as cat
from .brouillon_http import TAILLE_CORPS
from .models import Disponibilite, RecuDisponibilite, SecuriteCompte, StatutDisponibilite
from .securite_sessions import CLE_EXPIRATION_SESSION, CLE_PERSISTANCE_SESSION
from .services import confirmation_brouillon as semaine
from .services import ecritures_disponibilites as classique
from .services.securite import revoquer_acces_compte
from .test_brouillon_disponibilites import LUNDI, PARIS, instant
from .test_confirmation_brouillon import AVANT, MARDI, MERCREDI, ajouter, journal, supprimer
from .test_ecritures_disponibilites import creer_profil, donner


class BrouillonHTTPTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.profil = creer_profil("http-auteur-fictif")
        cls.autre = creer_profil("http-cible-fictive")
        cls.actif = StatutDisponibilite.objects.get(code="A1")
        cls.ind = StatutDisponibilite.objects.get(code="IND")

    def setUp(self):
        self.horloge = self.enterContext(patch("django.utils.timezone.now", return_value=AVANT))
        self.client = Client(enforce_csrf_checks=True)
        self.client.force_login(self.profil.utilisateur)
        self.perimetre = {"profil_id": str(self.profil.pk), "lundi": LUNDI.isoformat()}

    def lire(self, route="ouvrir_brouillon", *, client=None, **parametres):
        return (client or self.client).get(reverse(route), {**self.perimetre, **parametres}, secure=True)

    def envoyer(self, route, corps, **options):
        entetes = {"HTTP_ORIGIN": "https://testserver"}
        if settings.CSRF_COOKIE_NAME in self.client.cookies:
            entetes["HTTP_X_CSRFTOKEN"] = self.client.cookies[settings.CSRF_COOKIE_NAME].value
        entetes.update(options)
        return self.client.post(reverse(route), corps, content_type="application/json", secure=True, **entetes)

    def commande(self, *intentions):
        ouverture = self.lire()
        self.assertEqual(ouverture.status_code, 200)
        return {
            **self.perimetre, "contexte": ouverture.json()["contexte"],
            "intentions": list(intentions), "operation_id": str(uuid4()),
        }

    def preparer(self, commande):
        preparation = self.envoyer("preparer_brouillon", commande)
        self.assertEqual(preparation.status_code, 200, preparation.content)
        return preparation.json()

    def recu(self, commande, **parametres):
        return self.lire("consulter_recu_brouillon", operation_id=commande["operation_id"], **parametres)

    def verifier_erreur(self, reponse, statut, code, **details):
        self.assertEqual(reponse.status_code, statut, reponse.content)
        self.assertEqual(reponse.json(), {"erreur": {"code": code, **details}})
        self.assertIn("no-store", reponse["Cache-Control"])

    def synchroniser(self, commande, mode="consulter", index=None):
        corps = {cle: valeur for cle, valeur in commande.items() if cle != "operation_id"}
        corps.update(mode=mode, index=len(corps["intentions"]) if index is None else index)
        reponse = self.envoyer("synchroniser_brouillon", corps)
        self.assertEqual(reponse.status_code, 200, reponse.content)
        return reponse.json()

    def test_synchronisation_independante_sans_ecriture_ni_renouvellement_session(self):
        session = self.client.session
        session[CLE_PERSISTANCE_SESSION] = True
        session.save()
        expiration = session[CLE_EXPIRATION_SESSION]
        commande = self.commande(ajouter(str(self.ind.pk)))
        Disponibilite.objects.create(profil=self.profil, statut=self.actif,
                                    debut=instant("09:00", MERCREDI), fin=instant("12:00", MERCREDI))
        self.horloge.return_value += timedelta(seconds=42, microseconds=19)
        with CaptureQueriesContext(connection) as requetes:
            resultat = self.synchroniser(commande)
        self.assertEqual(resultat["reference"], self.horloge.return_value.isoformat())
        self.assertEqual(resultat["jours_distants"], [MERCREDI.isoformat()])
        self.assertEqual(resultat["jours"][2]["fragments"][0]["statut"], str(self.actif.pk))
        self.assertNotIn("probleme", resultat)
        self.assertNotIn("preuve", resultat)
        self.assertFalse(any(q["sql"].lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                             for q in requetes))
        self.assertEqual(self.client.session[CLE_EXPIRATION_SESSION], expiration)

    def test_aba_et_reprise_explicitement_limitee_aux_intentions_independantes(self):
        lundi = ajouter(str(self.ind.pk))
        mercredi = ajouter(str(self.ind.pk), jour=MERCREDI)
        commande = self.commande(lundi, mercredi)
        distance = self.commande(ajouter(str(self.actif.pk)))
        preuve = self.preparer(distance)["preuve"]
        self.assertEqual(self.envoyer("confirmer_brouillon", {**distance, "preuve": preuve}).status_code, 200)
        cible, = self.lire().json()["jours"][0]["fragments"]
        distance = self.commande(supprimer(cible))
        preuve = self.preparer(distance)["preuve"]
        self.assertEqual(self.envoyer("confirmer_brouillon", {**distance, "preuve": preuve}).status_code, 200)
        self.assertFalse(Disponibilite.objects.exists())

        resultat = self.synchroniser(commande)
        self.assertEqual(resultat["jours_distants"], [LUNDI.isoformat()])
        self.assertEqual(resultat["probleme"]["code"], "jour_modifie")
        proposition = self.synchroniser(commande, "reprendre")
        self.assertEqual(proposition["reprise"]["ajustements"], [
            {"id": lundi["id"], "jour": LUNDI.isoformat(), "code": "jour_modifie"},
        ])
        self.assertEqual(proposition["reprise"]["intentions"], [mercredi])
        self.assertEqual(proposition["reprise"]["jours_modifies"], [MERCREDI.isoformat()])
        self.assertEqual(RecuDisponibilite.objects.count(), 2)
        self.assertFalse(Disponibilite.objects.exists())
        reprise = {**commande, "contexte": proposition["contexte"], "intentions": [mercredi]}
        preuve = self.preparer(reprise)["preuve"]
        self.assertEqual(self.envoyer("confirmer_brouillon", {**reprise, "preuve": preuve}).status_code, 200)
        self.assertEqual(Disponibilite.objects.get().debut, instant("08:00", MERCREDI))

    def test_contexte_expire_repris_par_nouveau_contexte_et_retablissement(self):
        mercredi = ajouter(str(self.ind.pk), jour=MERCREDI)
        with patch("django.core.signing.time.time", return_value=70000) as signature:
            commande = self.commande(ajouter(str(self.actif.pk)), mercredi)
            signature.return_value += semaine.DUREE_CONTEXTE + 1
            self.assertEqual(self.synchroniser(commande)["probleme"], {"code": "contexte_expire"})
            proposition = self.synchroniser(commande, "reprendre", index=1)
            self.assertNotEqual(proposition["contexte"], commande["contexte"])
            self.assertEqual(proposition["reprise"]["intentions"], commande["intentions"])
            self.assertEqual(proposition["reprise"]["index"], 1)
            self.assertEqual(proposition["reprise"]["jours_modifies"], [LUNDI.isoformat()])
            self.assertEqual(self.preparer({**commande, "contexte": proposition["contexte"]})["jours_modifies"],
                             [LUNDI.isoformat(), MERCREDI.isoformat()])

    def test_jour_independant_redevient_editable_apres_reprise_avec_retablissement(self):
        intentions = [ajouter(str(self.ind.pk)), ajouter(str(self.ind.pk), jour=MERCREDI)]
        commande = self.commande(*intentions)
        distante = Disponibilite.objects.create(
            profil=self.profil, statut=self.actif, debut=instant("09:00", MARDI), fin=instant("12:00", MARDI),
        )
        proposition = self.synchroniser(commande, "reprendre", index=1)
        reprise = proposition["reprise"]
        self.assertNotEqual(proposition["contexte"], commande["contexte"])
        self.assertEqual(reprise["intentions"], intentions)
        self.assertEqual(reprise["index"], 1)
        self.assertEqual(reprise["ajustements"], [])
        self.assertEqual(reprise["jours_modifies"], [LUNDI.isoformat()])

        cible, = reprise["jours"][1]["fragments"]
        self.assertEqual(cible["source"], str(distante.pk))
        modification = {"type": "modifier", "id": str(uuid4()), "cible": cible, "fin": ["11:30"]}
        # Le préfixe et son rétablissement restent utilisables. La nouvelle
        # action se réfère au fragment enregistré dans le contexte repris.
        commande["contexte"] = proposition["contexte"]
        self.assertEqual(self.preparer(commande)["jours_modifies"], [LUNDI.isoformat(), MERCREDI.isoformat()])
        commande["intentions"].append(modification)
        apercu = self.preparer(commande)
        self.assertEqual(apercu["jours_modifies"], [LUNDI.isoformat(), MARDI.isoformat(), MERCREDI.isoformat()])
        resultat = self.envoyer("confirmer_brouillon", {**commande, "preuve": apercu["preuve"]})
        self.assertEqual(resultat.status_code, 200, resultat.content)
        distante.refresh_from_db()
        self.assertEqual(distante.fin, instant("11:30", MARDI))

    def test_reprise_temporelle_explicite_revalide_les_dependances(self):
        premiere = ajouter(str(self.actif.pk), "08:00", "12:00")
        commande = self.commande(premiere)
        cible, = self.preparer(commande)["jours"][0]["fragments"]
        ordonnance = {"type": "modifier", "id": str(uuid4()), "cible": cible, "fin": ["11:30"]}
        mercredi = ajouter(str(self.ind.pk), jour=MERCREDI)
        commande["intentions"] += [ordonnance, mercredi]
        self.horloge.return_value = instant("09:00") + timedelta(microseconds=459321)
        self.client.force_login(self.profil.utilisateur)
        self.assertEqual(self.synchroniser(commande)["probleme"]["code"], "brouillon_devenu_passe")
        proposition = self.synchroniser(commande, "reprendre")
        reprise = proposition["reprise"]
        self.assertEqual([a["code"] for a in reprise["ajustements"]], [
            "debut_reporte", "reference_fragment_invalide",
        ])
        self.assertEqual(reprise["intentions"][0]["debut"], ["09:01"])
        self.assertEqual(reprise["intentions"][1], mercredi)
        self.assertEqual(self.preparer({**commande, "contexte": proposition["contexte"],
                                       "intentions": reprise["intentions"]})["jours_modifies"],
                         [LUNDI.isoformat(), MERCREDI.isoformat()])
        self.assertFalse(RecuDisponibilite.objects.exists())

    def test_synchronisation_apres_changement_de_statut_et_revocation(self):
        droit = cat.DISPONIBILITES_AUTRUI
        donner(self.profil, droit)
        ouverture = self.lire(profil_id=str(self.autre.pk)).json()
        commande = {**self.perimetre, "profil_id": str(self.autre.pk), "contexte": ouverture["contexte"],
                    "intentions": [ajouter(str(self.actif.pk)), ajouter(str(self.ind.pk), jour=MERCREDI)]}
        StatutDisponibilite.objects.filter(pk=self.actif.pk).update(version=uuid4(), libelle="Nouveau statut")
        resultat = self.synchroniser(commande)
        self.assertEqual(resultat["probleme"]["code"], "statut_modifie")
        self.assertIn("Nouveau statut", [s["libelle"] for s in resultat["statuts"]])
        reprise = self.synchroniser(commande, "reprendre")["reprise"]
        self.assertEqual(reprise["intentions"], commande["intentions"][1:])
        self.assertEqual(reprise["ajustements"][0]["code"], "statut_modifie")
        self.profil.utilisateur.user_permissions.clear()
        for mode in ("consulter", "reprendre"):
            self.verifier_erreur(self.envoyer("synchroniser_brouillon", {**commande, "index": 2, "mode": mode}),
                                 403, "acces_refuse")

    def test_reprise_preserve_les_intentions_immediates_et_leurs_dependances(self):
        ligne, commande, cible = self.commande_entamee()
        commande["intentions"] = [{"type": "modifier", "id": str(uuid4()), "cible": cible,
                                  "statut": str(self.ind.pk), "immediate": True}]
        fragment = self.preparer(commande)["jours"][0]["fragments"][-1]
        fragment.pop("debut_mobile")
        commande["intentions"].append({"type": "modifier", "id": str(uuid4()), "cible": fragment, "fin": ["17:37"]})
        self.horloge.return_value += timedelta(minutes=3, seconds=17, microseconds=77)
        proposition = self.synchroniser(commande, "reprendre")
        reprise = proposition["reprise"]
        self.assertEqual(reprise["ajustements"], [])
        self.assertTrue(reprise["intentions"][0]["immediate"])
        self.assertEqual(reprise["intentions"][1]["cible"]["debut"], proposition["reference"])
        commande.update(contexte=proposition["contexte"], intentions=reprise["intentions"])
        preuve = self.preparer(commande)["preuve"]
        self.horloge.return_value += timedelta(seconds=29, microseconds=31)
        self.assertEqual(self.envoyer("confirmer_brouillon", {**commande, "preuve": preuve}).status_code, 200)
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, self.horloge.return_value)
        futur = Disponibilite.objects.get(statut=self.ind)
        self.assertEqual((futur.debut, futur.fin), (self.horloge.return_value, instant("17:37")))

    def test_reprise_temporelle_conserve_occurrence_en_heure_repetee(self):
        dimanche = datetime(2026, 10, 25).date()
        self.horloge.return_value = instant("00:00", dimanche)
        self.client.force_login(self.profil.utilisateur)
        self.perimetre["lundi"] = (dimanche - timedelta(days=6)).isoformat()
        commande = self.commande({**ajouter(str(self.ind.pk), jour=dimanche),
                                  "debut": ["02:15", 1], "fin": ["02:45", 2]})
        self.horloge.return_value = instant("02:30", dimanche, occurrence=1) + timedelta(seconds=29, microseconds=87)
        proposition = self.synchroniser(commande, "reprendre")
        reprise = proposition["reprise"]
        self.assertEqual(reprise["intentions"][0]["debut"], ["02:31", 1])
        fragment, = reprise["jours"][6]["fragments"]
        self.assertEqual(fragment["debut"], instant("02:31", dimanche, occurrence=1).isoformat())
        self.assertEqual(fragment["fin"], instant("02:45", dimanche, occurrence=2).isoformat())

    def test_fuseau_modifie_refuse_preparation_confirmation_synchronisation_et_reprise(self):
        with timezone.override(PARIS):
            commande = self.commande(ajouter(str(self.actif.pk)), ajouter(str(self.ind.pk), jour=MERCREDI))
            apercu = self.preparer(commande)
        synchronisation = {k: v for k, v in commande.items() if k != "operation_id"}
        with timezone.override("America/Montreal"):
            for route, corps in (
                ("preparer_brouillon", commande),
                ("confirmer_brouillon", {**commande, "preuve": apercu["preuve"]}),
                ("synchroniser_brouillon", {**synchronisation, "index": 2, "mode": "consulter"}),
                ("synchroniser_brouillon", {**synchronisation, "index": 2, "mode": "reprendre"}),
            ):
                with self.subTest(route=route, mode=corps.get("mode")):
                    self.verifier_erreur(self.envoyer(route, corps), 409, "contexte_securite_modifie")
        self.assertFalse(Disponibilite.objects.exists())
        self.assertFalse(journal(self.profil).exists())
        self.assertFalse(RecuDisponibilite.objects.exists())

    def test_evolution_des_droits_et_version_de_la_cible_sans_perte_d_acces(self):
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        self.perimetre["profil_id"] = str(self.autre.pk)
        preexistante = Disponibilite.objects.create(
            profil=self.autre, statut=self.actif, debut=instant("12:00"), fin=instant("14:00"),
        )
        disponibilites = list(Disponibilite.objects.values())
        for changement in (
            lambda: donner(self.profil, cat.HISTORIQUE_DISPONIBILITES),
            lambda: revoquer_acces_compte(self.autre.utilisateur_id),
        ):
            with self.subTest(changement=changement):
                commande = self.commande(ajouter(str(self.ind.pk)), ajouter(str(self.actif.pk), jour=MERCREDI))
                apercu = self.preparer(commande)
                changement()
                self.assertEqual(self.lire().status_code, 200)
                self.verifier_erreur(self.envoyer("confirmer_brouillon", {**commande, "preuve": apercu["preuve"]}),
                                     409, "contexte_securite_modifie")
                self.assertEqual(list(Disponibilite.objects.values()), disponibilites)
                self.assertFalse(journal(self.autre).exists())
                self.assertFalse(RecuDisponibilite.objects.exists())
        self.assertEqual(Disponibilite.objects.get().pk, preexistante.pk)

    def test_recu_apres_changement_de_securite_tant_que_l_acces_actuel_est_autorise(self):
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        self.perimetre["profil_id"] = str(self.autre.pk)
        with timezone.override(PARIS):
            commande = self.commande(ajouter(str(self.actif.pk)))
            confirmation = {**commande, "preuve": self.preparer(commande)["preuve"]}
            resultat = self.envoyer("confirmer_brouillon", confirmation)
            self.assertEqual(resultat.status_code, 200, resultat.content)
        revoquer_acces_compte(self.autre.utilisateur_id)
        with timezone.override("America/Montreal"):
            self.assertEqual(self.recu(commande).json(), resultat.json())
            self.assertEqual(self.envoyer("confirmer_brouillon", confirmation).json(), resultat.json())
            self.profil.utilisateur.user_permissions.clear()
            for reponse in (self.recu(commande), self.envoyer("confirmer_brouillon", confirmation)):
                self.verifier_erreur(reponse, 403, "acces_refuse")
        self.assertEqual(Disponibilite.objects.count(), 1)
        self.assertEqual(journal(self.autre).count(), 1)
        self.assertEqual(RecuDisponibilite.objects.count(), 1)

    def test_authentification_methodes_et_csrf(self):
        anonyme = Client(enforce_csrf_checks=True)
        self.verifier_erreur(self.lire(client=anonyme), 401, "authentification_requise")
        for route, methode in (("ouvrir_brouillon", "GET"), ("consulter_recu_brouillon", "GET"),
                               ("preparer_brouillon", "POST"), ("synchroniser_brouillon", "POST"),
                               ("confirmer_brouillon", "POST")):
            url = reverse(route)
            with self.subTest(route=route):
                reponse = self.client.generic("PUT", url, secure=True)
                self.verifier_erreur(reponse, 405, "methode_interdite")
                self.assertEqual(reponse["Allow"], methode)
                if methode == "POST":
                    self.verifier_erreur(anonyme.post(url, {}, content_type="application/json", secure=True),
                                         401, "authentification_requise")
                    self.verifier_erreur(self.client.post(url, {}, content_type="application/json", secure=True),
                                         403, "csrf_invalide")
        commande = self.commande()
        self.verifier_erreur(
            self.envoyer("preparer_brouillon", commande, HTTP_ORIGIN="https://tiers.invalid"),
            403, "csrf_invalide",
        )
        self.assertEqual(self.preparer(commande)["jours_modifies"], [])

    def test_ouverture_et_preparation_sans_ecriture_et_confirmation_multijour(self):
        with CaptureQueriesContext(connection) as requetes:
            commande = self.commande(ajouter(str(self.ind.pk)), ajouter(str(self.actif.pk), jour=MERCREDI))
            apercu = self.preparer(commande)
        self.assertFalse(any(q["sql"].lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                             for q in requetes))
        self.assertEqual(apercu["jours_modifies"], [LUNDI.isoformat(), MERCREDI.isoformat()])
        self.assertEqual(len(apercu["jours"]), 7)
        self.assertEqual(apercu["jours"][0]["fragments"][0]["source"], commande["intentions"][0]["id"])
        self.assertEqual(apercu["jours"][0]["fragments"][0]["debut"], instant("08:00").isoformat())

        confirmation = {**commande, "preuve": apercu["preuve"]}
        recu = self.envoyer("confirmer_brouillon", confirmation)
        self.assertEqual(recu.status_code, 200)
        self.assertIn("no-store", recu["Cache-Control"])
        self.assertEqual(recu.json(), {
            "operation": "brouillon_hebdomadaire", "operation_id": commande["operation_id"],
            **self.perimetre, "sans_effet": False, "creations": 2, "modifications": 0,
            "suppressions": 0, "avertissements": [],
        })
        self.assertEqual(self.recu(commande).json(), recu.json())
        self.assertEqual(self.envoyer("confirmer_brouillon", confirmation).json(), recu.json())
        self.assertEqual(Disponibilite.objects.count(), 2)
        self.assertEqual(journal(self.profil).count(), 1)
        self.assertEqual(RecuDisponibilite.objects.count(), 1)

    def test_projections_successives_restituent_la_portion_recouverte_sans_ecriture(self):
        ligne = Disponibilite.objects.create(
            pk=9007199254740993, profil=self.profil, statut=self.actif,
            debut=instant("06:00") + timedelta(microseconds=123456), fin=instant("15:00"),
        )
        insertion = ajouter(str(self.ind.pk), "08:00", "10:00")
        commande = self.commande(insertion)
        with CaptureQueriesContext(connection) as requetes:
            projection = self.preparer(commande)
            gauche, provisoire, droite = projection["jours"][0]["fragments"]
            self.assertEqual(gauche["source"], str(ligne.pk))
            self.assertEqual(gauche["debut"], ligne.debut.isoformat())
            self.assertEqual(provisoire["source"], insertion["id"])
            self.assertEqual(droite["debut"], instant("10:00").isoformat())

            modifier = {"type": "modifier", "id": str(uuid4()), "cible": provisoire, "fin": ["09:17"]}
            commande["intentions"].append(modifier)
            projection = self.preparer(commande)
            _, provisoire, droite = projection["jours"][0]["fragments"]
            self.assertEqual(provisoire["fin"], instant("09:17").isoformat())
            self.assertEqual(droite["debut"], provisoire["fin"])
            self.assertEqual(droite["source"], str(ligne.pk))

            commande["intentions"].append(supprimer(provisoire))
            projection = self.preparer(commande)
            self.assertEqual(projection["jours_modifies"], [])
            entier, = projection["jours"][0]["fragments"]
            self.assertEqual(entier["debut"], ligne.debut.isoformat())
            self.assertEqual(entier["fin"], ligne.fin.isoformat())
        self.assertFalse(any(q["sql"].lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                             for q in requetes))
        self.assertEqual(Disponibilite.objects.count(), 1)
        self.assertFalse(journal(self.profil).exists())
        self.assertFalse(RecuDisponibilite.objects.exists())

    def test_projection_sur_les_deux_occurrences_et_rejet_de_l_heure_inexistante(self):
        for lundi, dimanche, duree, code in (
            ("2027-03-22", "2027-03-28", 23, "heure_inexistante"),
            ("2027-10-25", "2027-10-31", 25, "occurrence_requise"),
        ):
            with self.subTest(lundi=lundi):
                self.perimetre["lundi"] = lundi
                ouverture = self.lire().json()
                debut, fin = ouverture["jours"][6]["intervalle"]
                self.assertEqual(datetime.fromisoformat(fin) - datetime.fromisoformat(debut), timedelta(hours=duree))
                intention = {
                    "type": "ajouter", "id": str(uuid4()), "jour": dimanche,
                    "debut": ["02:53"], "fin": ["03:11"], "statut": str(self.ind.pk),
                }
                commande = self.commande(intention)
                self.verifier_erreur(self.envoyer("preparer_brouillon", commande), 400, code,
                                     index=0, jour=dimanche)
                if duree == 25:
                    for occurrence, heure in ((1, "00:53"), (2, "01:53")):
                        intention["debut"] = ["02:53", occurrence]
                        fragment, = self.preparer(commande)["jours"][6]["fragments"]
                        self.assertEqual(fragment["debut"], f"{dimanche}T{heure}:00+00:00")

    def test_deux_bornes_deplacees_ensemble_dans_une_seule_projection(self):
        ligne = Disponibilite.objects.create(
            profil=self.profil, statut=self.actif, debut=instant("05:00"), fin=instant("10:30"),
        )
        cible, = self.lire().json()["jours"][0]["fragments"]
        modification = {"type": "modifier", "id": str(uuid4()), "cible": cible,
                        "debut": ["14:00"], "fin": ["18:00"]}
        commande = self.commande(modification)
        portion, = self.preparer(commande)["jours"][0]["fragments"]
        self.assertEqual((portion["debut"], portion["fin"]),
                         (instant("14:00").isoformat(), instant("18:00").isoformat()))
        del modification["fin"]
        self.verifier_erreur(self.envoyer("preparer_brouillon", commande), 400, "duree_invalide",
                             index=0, jour=LUNDI.isoformat())
        ligne.refresh_from_db()
        self.assertEqual((ligne.debut, ligne.fin), (instant("05:00"), instant("10:30")))
        self.assertFalse(RecuDisponibilite.objects.exists())

    def test_projection_entamee_preserve_le_passe_avec_une_horloge_qui_avance(self):
        self.horloge.return_value = instant("09:00") + timedelta(microseconds=123456)
        self.client.force_login(self.profil.utilisateur)
        ligne = Disponibilite.objects.create(
            profil=self.profil, statut=self.actif, debut=instant("06:00"), fin=instant("18:00"),
        )
        ouverture = self.lire().json()
        cible, = ouverture["jours"][0]["fragments"]
        commande = self.commande({"type": "modifier", "id": str(uuid4()), "cible": cible, "fin": ["16:34"]})
        self.horloge.return_value += timedelta(seconds=3)
        fragments = self.preparer(commande)["jours"][0]["fragments"]
        self.assertEqual(fragments[0]["debut"], ligne.debut.isoformat())
        self.assertEqual(fragments[-1]["fin"], instant("16:34").isoformat())

        commande["intentions"] = [supprimer(cible)]
        self.verifier_erreur(self.envoyer("preparer_brouillon", commande), 409, "brouillon_devenu_passe",
                             jour=LUNDI.isoformat())
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, instant("18:00"))

    def commande_entamee(self):
        self.horloge.return_value = instant("13:42") + timedelta(microseconds=123456)
        self.client.force_login(self.profil.utilisateur)
        ligne = Disponibilite.objects.create(
            profil=self.profil, statut=self.actif, debut=instant("08:00"), fin=instant("18:00"),
        )
        ouverture = self.lire().json()
        cible, = ouverture["jours"][0]["fragments"]
        commande = {**self.perimetre, "contexte": ouverture["contexte"],
                    "operation_id": str(uuid4()), "intentions": []}
        return ligne, commande, cible

    def test_actions_immediates_rejouent_les_references_exactes_et_les_bornes_fixes(self):
        ligne, commande, cible = self.commande_entamee()
        statut = {"type": "modifier", "id": str(uuid4()), "cible": cible,
                  "statut": str(self.ind.pk), "immediate": True}
        commande["intentions"].append(statut)
        premiere = self.preparer(commande)
        fragment = premiere["jours"][0]["fragments"][-1]
        self.assertTrue(fragment.pop("debut_mobile"))
        self.assertEqual(fragment["debut"], self.horloge.return_value.isoformat())
        commande["intentions"].extend([
            {"type": "modifier", "id": str(uuid4()), "cible": fragment, "fin": ["17:37"]},
            ajouter(str(self.actif.pk), "15:31", "16:07"),
        ])
        self.horloge.return_value = instant("13:43") + timedelta(seconds=29)
        preparation = self.preparer(commande)
        self.assertEqual(preparation["jours"][0]["fragments"][1]["debut"], fragment["debut"])
        self.assertEqual(self.recu(commande).status_code, 404)
        confirmation = {**commande, "preuve": preparation["preuve"]}
        prise_effet = instant("13:45") + timedelta(seconds=16, microseconds=975318)
        self.horloge.return_value = prise_effet
        resultat = self.envoyer("confirmer_brouillon", confirmation)
        self.assertEqual(resultat.status_code, 200, resultat.content)
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, prise_effet)
        self.assertEqual(list(Disponibilite.objects.order_by("debut").values_list("debut", "fin", "statut_id")), [
            (instant("08:00"), prise_effet, self.actif.pk),
            (prise_effet, instant("15:31"), self.ind.pk),
            (instant("15:31"), instant("16:07"), self.actif.pk),
            (instant("16:07"), instant("17:37"), self.ind.pk),
            (instant("17:37"), instant("18:00"), self.actif.pk),
        ])
        self.horloge.return_value += timedelta(minutes=21)
        self.assertEqual(self.recu(commande).json(), resultat.json())
        self.assertEqual(self.envoyer("confirmer_brouillon", confirmation).json(), resultat.json())
        self.assertEqual(journal(self.profil).count(), 1)

    def test_suppression_immediate_preserve_exactement_la_partie_ecoulee(self):
        ligne, commande, cible = self.commande_entamee()
        commande["intentions"] = [{**supprimer(cible), "immediate": True}]
        self.horloge.return_value += timedelta(seconds=35)
        preparation = self.preparer(commande)
        self.horloge.return_value += timedelta(minutes=2, microseconds=999)
        resultat = self.envoyer("confirmer_brouillon", {**commande, "preuve": preparation["preuve"]})
        self.assertEqual(resultat.status_code, 200, resultat.content)
        ligne.refresh_from_db()
        self.assertEqual((ligne.debut, ligne.fin), (instant("08:00"), self.horloge.return_value))
        self.assertEqual(Disponibilite.objects.count(), 1)

    def test_suppression_immediate_apres_un_changement_de_statut(self):
        ligne, commande, cible = self.commande_entamee()
        commande["intentions"] = [{"type": "modifier", "id": str(uuid4()), "cible": cible,
                                  "statut": str(self.ind.pk), "immediate": True}]
        fragment = self.preparer(commande)["jours"][0]["fragments"][-1]
        fragment.pop("debut_mobile")
        commande["intentions"].append({**supprimer(fragment), "immediate": True})
        preparation = self.preparer(commande)
        self.horloge.return_value += timedelta(minutes=3, seconds=17, microseconds=35001)
        resultat = self.envoyer("confirmer_brouillon", {**commande, "preuve": preparation["preuve"]})
        self.assertEqual(resultat.status_code, 200, resultat.content)
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, self.horloge.return_value)
        self.assertEqual(Disponibilite.objects.count(), 1)

    def test_matrice_coupes_mobiles_recouvrements_fixes_et_autre_jour(self):
        ligne, commande, cible = self.commande_entamee()
        commande["intentions"] = [
            {"type": "modifier", "id": str(uuid4()), "cible": cible, "statut": str(self.ind.pk), "immediate": True},
            ajouter(str(self.actif.pk), "15:31", "16:07"),
            ajouter(str(self.ind.pk), "15:45", "15:56"),
        ]
        premiere = self.preparer(commande)
        fragment = premiere["jours"][0]["fragments"][1]
        self.assertTrue(fragment.pop("debut_mobile"))
        self.assertEqual(fragment["fin"], instant("15:31").isoformat())
        commande["intentions"].extend([
            {**supprimer(fragment), "immediate": True},
            ajouter(str(self.ind.pk), "10:12", "11:24", MARDI),
        ])
        self.horloge.return_value += timedelta(seconds=29, microseconds=258)
        preparation = self.preparer(commande)
        self.assertEqual(preparation["jours_modifies"], [LUNDI.isoformat(), MARDI.isoformat()])
        self.horloge.return_value += timedelta(minutes=3, seconds=17, microseconds=123)
        effet = self.horloge.return_value
        resultat = self.envoyer("confirmer_brouillon", {**commande, "preuve": preparation["preuve"]})
        self.assertEqual(resultat.status_code, 200, resultat.content)
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, effet)
        self.assertEqual(list(Disponibilite.objects.order_by("debut").values_list("debut", "fin", "statut_id")), [
            (instant("08:00"), effet, self.actif.pk),
            (instant("15:31"), instant("15:45"), self.actif.pk),
            (instant("15:45"), instant("15:56"), self.ind.pk),
            (instant("15:56"), instant("16:07"), self.actif.pk),
            (instant("16:07"), instant("18:00"), self.ind.pk),
            (instant("10:12", MARDI), instant("11:24", MARDI), self.ind.pk),
        ])
        self.assertEqual(journal(self.profil).get().details["frontiere_reference"], effet.isoformat())
        self.assertEqual(RecuDisponibilite.objects.count(), 1)

    def test_matrice_minuit_refus_atomique_puis_reprise_independante(self):
        self.horloge.return_value = instant("23:59") + timedelta(seconds=17, microseconds=3527)
        self.client.force_login(self.profil.utilisateur)
        ligne = Disponibilite.objects.create(
            profil=self.profil, statut=self.actif, debut=instant("22:00"), fin=instant("05:00", MARDI),
        )
        ouverture = self.lire().json()
        cible, = ouverture["jours"][0]["fragments"]
        fixe = ajouter(str(self.ind.pk), "07:03", "08:24", MARDI)
        suppression = {**supprimer(cible), "immediate": True}
        commande = {**self.perimetre, "contexte": ouverture["contexte"], "operation_id": str(uuid4()),
                    "intentions": [suppression, fixe]}
        preuve = self.preparer(commande)["preuve"]
        self.horloge.return_value = instant("00:00", MARDI) + timedelta(seconds=19, microseconds=75)
        self.verifier_erreur(self.envoyer("confirmer_brouillon", {**commande, "preuve": preuve}),
                             409, "brouillon_devenu_passe", jour=MARDI.isoformat())
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, instant("05:00", MARDI))
        self.assertEqual(Disponibilite.objects.count(), 1)
        self.assertFalse(RecuDisponibilite.objects.exists())
        self.assertFalse(journal(self.profil).exists())

        proposition = self.synchroniser(commande, "reprendre")
        self.assertEqual(proposition["reprise"]["ajustements"], [
            {"id": suppression["id"], "jour": LUNDI.isoformat(), "code": "fragment_passe"},
        ])
        self.assertEqual(proposition["reprise"]["intentions"], [fixe])
        nouvelle = {**commande, "operation_id": str(uuid4()), "contexte": proposition["contexte"], "intentions": [fixe]}
        preuve = self.preparer(nouvelle)["preuve"]
        self.assertEqual(self.envoyer("confirmer_brouillon", {**nouvelle, "preuve": preuve}).status_code, 200)
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, instant("05:00", MARDI))
        self.assertEqual(Disponibilite.objects.get(statut=self.ind).debut, instant("07:03", MARDI))

    def test_effet_fixe_ecoule_ne_bouge_pas_avec_une_action_immediate(self):
        ligne, commande, cible = self.commande_entamee()
        commande["intentions"] = [
            {**supprimer(cible), "immediate": True},
            ajouter(str(self.ind.pk), "13:45", "14:00"),
        ]
        preparation = self.preparer(commande)
        self.horloge.return_value = instant("13:45") + timedelta(microseconds=43210)
        self.verifier_erreur(
            self.envoyer("confirmer_brouillon", {**commande, "preuve": preparation["preuve"]}),
            409, "brouillon_devenu_passe", jour=LUNDI.isoformat(),
        )
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, instant("18:00"))
        self.assertFalse(RecuDisponibilite.objects.exists())
        self.assertFalse(journal(self.profil).exists())

    def test_debut_et_deplacement_verrouilles_meme_avec_une_borne_future(self):
        ligne, commande, cible = self.commande_entamee()
        for action in ({"type": "modifier", "debut": ["15:00"]},
                       {"type": "deplacer", "jour": LUNDI.isoformat(), "debut": ["15:00"]}):
            with self.subTest(action=action):
                commande["intentions"] = [{**action, "id": str(uuid4()), "cible": cible}]
                self.verifier_erreur(self.envoyer("preparer_brouillon", commande), 400, "debut_verrouille",
                                     index=0, jour=LUNDI.isoformat())
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, instant("18:00"))

    def test_retour_immediat_au_statut_initial_sans_ecriture_metier(self):
        ligne, commande, cible = self.commande_entamee()
        changement = {"type": "modifier", "id": str(uuid4()), "cible": cible,
                      "statut": str(self.ind.pk), "immediate": True}
        commande["intentions"] = [changement]
        fragment = self.preparer(commande)["jours"][0]["fragments"][-1]
        fragment.pop("debut_mobile")
        commande["intentions"].append({**changement, "id": str(uuid4()), "cible": fragment,
                                       "statut": str(self.actif.pk)})
        self.horloge.return_value += timedelta(minutes=2)
        preparation = self.preparer(commande)
        self.assertEqual(preparation["jours_modifies"], [])
        resultat = self.envoyer("confirmer_brouillon", {**commande, "preuve": preparation["preuve"]})
        self.assertEqual(resultat.status_code, 200, resultat.content)
        self.assertTrue(resultat.json()["sans_effet"])
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, instant("18:00"))
        self.assertEqual(Disponibilite.objects.count(), 1)
        self.assertFalse(journal(self.profil).exists())

    def test_annulation_transactionnelle_meme_apres_application_du_delta(self):
        commande = self.commande(ajouter(str(self.actif.pk)), ajouter(str(self.actif.pk), jour=MERCREDI))
        apercu = self.preparer(commande)
        with patch.object(classique, "_journaliser_plan", side_effect=IntegrityError("détail confidentiel")):
            reponse = self.envoyer("confirmer_brouillon", {**commande, "preuve": apercu["preuve"]})
        self.verifier_erreur(reponse, 503, "ecriture_annulee")
        self.assertFalse(Disponibilite.objects.exists())
        self.assertFalse(journal(self.profil).exists())
        self.assertFalse(RecuDisponibilite.objects.exists())

    def test_resultat_incertain_consulte_et_rejoue_apres_perte_de_reponse(self):
        commande = self.commande(ajouter(str(self.actif.pk)))
        confirmation = {**commande, "preuve": self.preparer(commande)["preuve"]}
        self.verifier_erreur(self.recu(commande), 404, "recu_introuvable")
        appliquer = semaine._confirmer_brouillon

        def perdre_reponse(*args):
            appliquer(*args)
            raise OperationalError("détail confidentiel")

        with patch.object(semaine, "_confirmer_brouillon", side_effect=perdre_reponse):
            reponse = self.envoyer("confirmer_brouillon", confirmation)
        self.verifier_erreur(reponse, 503, "resultat_incertain")
        self.assertEqual(reponse["Retry-After"], "5")
        recu = self.recu(commande)
        self.assertEqual(recu.status_code, 200)
        self.assertEqual(self.envoyer("confirmer_brouillon", confirmation).json(), recu.json())
        self.assertEqual(journal(self.profil).count(), 1)

    def test_contention_en_lecture_distincte_de_la_confirmation_incertaine(self):
        class VerrouSQLite(Exception):
            sqlite_errorcode = SQLITE_BUSY

        def verrou(*args):
            raise OperationalError("détail confidentiel") from VerrouSQLite()

        commande = self.commande()
        apercu = self.preparer(commande)
        with patch.object(semaine, "_acces", side_effect=verrou):
            self.verifier_erreur(self.lire(), 503, "contention")
            self.verifier_erreur(self.recu(commande), 503, "contention")
            self.verifier_erreur(self.envoyer("preparer_brouillon", commande), 503, "contention")
            self.verifier_erreur(self.envoyer("confirmer_brouillon", {**commande, "preuve": apercu["preuve"]}),
                                 503, "resultat_incertain")

    def test_reference_exacte_entier_64_bits_et_microsecondes(self):
        pk = 2**53 + 1
        debut = instant("08:00") + timedelta(microseconds=123456)
        ligne = Disponibilite.objects.create(pk=pk, profil=self.profil, debut=debut,
                                             fin=instant("10:00"), statut=self.actif)
        ouverture = self.lire().json()
        fragment, = ouverture["jours"][0]["fragments"]
        self.assertEqual(fragment, {
            "source": str(pk), "statut": str(self.actif.pk), "jour": LUNDI.isoformat(),
            "debut": debut.isoformat(), "fin": ligne.fin.isoformat(),
        })
        commande = {**self.perimetre, "contexte": ouverture["contexte"],
                    "intentions": [supprimer(fragment)], "operation_id": str(uuid4())}
        apercu = self.preparer(commande)
        self.assertEqual(apercu["jours"][0]["fragments"], [])
        self.assertEqual(self.envoyer("confirmer_brouillon", {**commande, "preuve": apercu["preuve"]}).status_code,
                         200)
        self.assertFalse(Disponibilite.objects.exists())

    def test_tiers_habilite_et_historique_masque_dans_le_json_et_le_contexte(self):
        self.horloge.return_value = instant("01:00", MARDI)
        self.client.force_login(self.profil.utilisateur)
        historique = Disponibilite.objects.create(profil=self.autre, debut=instant("01:00"),
                                                   fin=instant("04:00"), statut=self.actif)
        traversante = Disponibilite.objects.create(profil=self.autre, debut=instant("21:00"),
                                                   fin=instant("06:00", MARDI), statut=self.actif)
        cible = {"profil_id": str(self.autre.pk)}
        self.verifier_erreur(self.lire(**cible), 403, "acces_refuse")
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        reponse = self.lire(**cible)
        self.assertEqual(reponse.status_code, 200)
        donnees = reponse.json()
        self.assertEqual(donnees["fuseau"], str(PARIS))
        self.assertEqual(donnees["reference"], self.horloge.return_value.isoformat())
        self.assertFalse(donnees["jours"][0]["visible"])
        self.assertEqual(donnees["jours"][0]["fragments"], [])
        contexte = signing.loads(donnees["contexte"], salt=semaine.SEL_CONTEXTE)
        self.assertEqual(contexte["lignes"], [[traversante.pk, self.actif.pk,
                                               instant("00:00", MARDI).isoformat(), traversante.fin.isoformat()]])
        self.assertNotIn(historique.debut.isoformat().encode(), reponse.content)
        self.assertNotIn(self.autre.utilisateur.username.encode(), reponse.content)

        commande = {**self.perimetre, **cible, "contexte": donnees["contexte"],
                    "intentions": [ajouter(str(self.actif.pk), jour=MERCREDI)], "operation_id": str(uuid4())}
        confirmation = {**commande, "preuve": self.preparer(commande)["preuve"]}
        self.assertEqual(self.envoyer("confirmer_brouillon", confirmation).status_code, 200)
        self.assertEqual(self.recu(commande, **cible).status_code, 200)
        self.profil.utilisateur.user_permissions.clear()
        self.verifier_erreur(self.recu(commande, **cible), 403, "acces_refuse")
        self.verifier_erreur(self.envoyer("confirmer_brouillon", confirmation), 403, "acces_refuse")

    def test_cible_desactivee_et_cible_absente_memes_refus(self):
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        self.perimetre["profil_id"] = str(self.autre.pk)
        commande = self.commande(ajouter(str(self.actif.pk)))
        confirmation = {**commande, "preuve": self.preparer(commande)["preuve"]}
        self.autre.utilisateur.is_active = False
        self.autre.utilisateur.save(update_fields=["is_active"])
        self.verifier_erreur(self.envoyer("confirmer_brouillon", confirmation), 403, "acces_refuse")
        self.verifier_erreur(self.lire(), 403, "acces_refuse")
        self.verifier_erreur(self.lire(profil_id=str(2**63 - 1)), 403, "acces_refuse")
        self.assertFalse(RecuDisponibilite.objects.exists())

    def test_session_revoquee_et_changement_de_mot_de_passe_requis(self):
        commande = self.commande()
        SecuriteCompte.objects.update_or_create(utilisateur=self.profil.utilisateur,
                                               defaults={"changement_mot_de_passe_requis": True})
        self.verifier_erreur(self.lire(), 403, "changement_mot_de_passe_requis")
        self.verifier_erreur(self.envoyer("preparer_brouillon", commande), 403, "changement_mot_de_passe_requis")
        revoquer_acces_compte(self.profil.utilisateur_id)
        self.verifier_erreur(self.lire(), 401, "authentification_requise")
        self.verifier_erreur(self.envoyer("preparer_brouillon", commande), 401, "authentification_requise")

    def test_session_persistante_seules_les_interactions_explicites_reussies_la_prolongent(self):
        session = self.client.session
        session[CLE_PERSISTANCE_SESSION] = True
        session.save()
        expiration = session[CLE_EXPIRATION_SESSION]
        commande = self.commande()
        self.horloge.return_value += timedelta(seconds=10)
        for entetes in ({}, {"HTTP_SEC_FETCH_MODE": "navigate", "HTTP_ACCEPT": "text/html"},
                        {"HTTP_X_DISPO_ACTIVITE": "utilisateur", "HTTP_SEC_FETCH_SITE": "cross-site"},
                        {"HTTP_X_DISPO_ACTIVITE": "utilisateur", "HTTP_SEC_PURPOSE": "prefetch"}):
            self.assertEqual(self.client.get(reverse("ouvrir_brouillon"), self.perimetre, secure=True,
                                             **entetes).status_code,
                             200)
            self.assertEqual(self.client.session[CLE_EXPIRATION_SESSION], expiration)
        interaction = {"HTTP_X_DISPO_ACTIVITE": "utilisateur", "HTTP_SEC_FETCH_SITE": "same-origin",
                       "HTTP_SEC_FETCH_MODE": "same-origin"}
        self.assertEqual(self.envoyer("preparer_brouillon", {}, **interaction).status_code, 400)
        self.assertEqual(self.client.session[CLE_EXPIRATION_SESSION], expiration)
        self.assertEqual(self.envoyer("preparer_brouillon", commande, **interaction).status_code, 200)
        self.assertEqual(self.client.session[CLE_EXPIRATION_SESSION],
                         int(self.horloge.return_value.timestamp()) + settings.DISPO_SESSION_PERSISTANTE)

    def test_reconciliation_de_la_page_apres_recu_ne_prolonge_pas_la_session(self):
        session = self.client.session
        session[CLE_PERSISTANCE_SESSION] = True
        session.save()
        expiration = session[CLE_EXPIRATION_SESSION]
        self.horloge.return_value += timedelta(seconds=10)
        requete = {"secure": True, "HTTP_SEC_FETCH_MODE": "navigate", "HTTP_ACCEPT": "text/html"}
        url = reverse("mes_disponibilites")
        donnees = {"date": LUNDI.isoformat(), "vue": "semaine"}
        self.assertEqual(self.client.get(url, {**donnees, "reconcilier_brouillon": "1"}, **requete).status_code, 200)
        self.assertEqual(self.client.session[CLE_EXPIRATION_SESSION], expiration)
        self.assertEqual(self.client.get(url, donnees, **requete).status_code, 200)
        self.assertGreater(self.client.session[CLE_EXPIRATION_SESSION], expiration)

    def test_corps_parametres_et_formats_invalides(self):
        commande = self.commande()
        for corps in (b'{"contexte":"a","contexte":"b"}', b'\xff', b'{"a":NaN}', b'[' * 5000,
                      {**commande, "auteur_id": str(self.autre.utilisateur_id)},
                      {**commande, "intentions": '[ ]', "lundi": LUNDI.isoformat(), "autre": 1}):
            with self.subTest(corps=type(corps)):
                self.verifier_erreur(self.envoyer("preparer_brouillon", corps), 400, "requete_invalide")
        self.verifier_erreur(self.envoyer("preparer_brouillon", {**commande, "intentions": "[]"}),
                             400, "intentions_invalides")
        self.verifier_erreur(self.envoyer("preparer_brouillon", {
            **commande, "intentions": [ajouter(self.actif.pk)],
        }), 400, "intention_invalide", index=0)
        self.verifier_erreur(self.envoyer("preparer_brouillon", {**commande, "profil_id": True}),
                             400, "profil_invalide")
        self.verifier_erreur(self.lire(lundi=MARDI.isoformat()), 400, "semaine_invalide")
        self.verifier_erreur(self.lire("consulter_recu_brouillon", operation_id="incorrect"),
                             400, "identifiant_operation_invalide")
        self.verifier_erreur(self.lire(lundi=[LUNDI.isoformat()] * 2), 400, "requete_invalide")
        self.verifier_erreur(self.client.post(reverse("preparer_brouillon"), {"preuve": "formulaire"}, secure=True),
                             415, "format_non_pris_en_charge")

    def test_limites_du_transport_y_compris_le_flux_sans_longueur(self):
        commande = self.commande()
        self.verifier_erreur(self.lire(lundi="x" * 256), 414, "parametres_trop_volumineux")
        self.verifier_erreur(self.envoyer("preparer_brouillon", b" " * (TAILLE_CORPS + 1)),
                             413, "corps_trop_volumineux")
        self.verifier_erreur(self.envoyer("preparer_brouillon", {
            **commande, "contexte": "x" * (semaine.TAILLE_CONTEXTE + 1),
        }), 413, "contexte_trop_volumineux")
        self.verifier_erreur(self.envoyer("preparer_brouillon", {
            **commande, "intentions": [{"champ": "x" * 65536}],
        }), 413, "intentions_trop_volumineuses")

        class Flux(BytesIO):
            def read(self, taille):
                if taille != TAILLE_CORPS + 1:
                    raise AssertionError("lecture non bornée")
                return super().read(taille)

        flux = Flux(b" " * (TAILLE_CORPS + 100))
        options = {"wsgi.input_terminated": True, "CONTENT_LENGTH": ""}
        self.verifier_erreur(self.envoyer("preparer_brouillon", b" ", **options, **{"wsgi.input": flux}),
                             413, "corps_trop_volumineux")
        self.assertEqual(flux.tell(), TAILLE_CORPS + 1)
        flux = Flux(json.dumps(commande).encode("utf-8"))
        self.assertEqual(self.envoyer("preparer_brouillon", b" ", **options, **{"wsgi.input": flux}).status_code,
                         200)

    def test_contexte_et_preuve_alteres_expires_ou_hors_perimetre(self):
        with patch("django.core.signing.time.time", return_value=70000) as signature:
            commande = self.commande()
            apercu = self.preparer(commande)
            confirmation = {**commande, "preuve": apercu["preuve"]}
            self.verifier_erreur(self.envoyer("preparer_brouillon", {
                **commande, "contexte": "x" + commande["contexte"],
            }), 400, "contexte_invalide")
            self.verifier_erreur(self.envoyer("confirmer_brouillon", {
                **confirmation, "preuve": "x" + confirmation["preuve"],
            }), 400, "preuve_invalide")
            autre_lundi = (LUNDI + timedelta(days=7)).isoformat()
            self.verifier_erreur(self.envoyer("preparer_brouillon", {**commande, "lundi": autre_lundi}),
                                 403, "acces_refuse")
            signature.return_value += semaine.DUREE_PREUVE + 1
            self.verifier_erreur(self.envoyer("confirmer_brouillon", confirmation), 409, "preuve_expire")
            self.preparer(commande)
            signature.return_value = 70000 + semaine.DUREE_CONTEXTE + 1
            self.verifier_erreur(self.envoyer("preparer_brouillon", commande), 409, "contexte_expire")

    def test_recu_invisible_pour_un_autre_auteur_une_autre_cible_ou_semaine_et_uuid_reutilise(self):
        commande = self.commande(ajouter(str(self.actif.pk)))
        confirmation = {**commande, "preuve": self.preparer(commande)["preuve"]}
        self.assertEqual(self.envoyer("confirmer_brouillon", confirmation).status_code, 200)
        different = {**confirmation, "intentions": [ajouter(str(self.actif.pk), jour=MARDI)]}
        self.verifier_erreur(self.envoyer("confirmer_brouillon", different), 409, "operation_reutilisee")
        self.verifier_erreur(self.recu(commande, lundi=(LUNDI + timedelta(days=7)).isoformat()),
                             404, "recu_introuvable")
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        self.verifier_erreur(self.recu(commande, profil_id=str(self.autre.pk)), 404, "recu_introuvable")

        autre_client = Client()
        donner(self.autre, cat.DISPONIBILITES_AUTRUI)
        autre_client.force_login(self.autre.utilisateur)
        self.verifier_erreur(self.lire("consulter_recu_brouillon", client=autre_client,
                                      operation_id=commande["operation_id"]), 404, "recu_introuvable")

    def test_conflit_sur_un_jour_annule_tout_et_changement_disjoint_accepte(self):
        commande = self.commande(ajouter(str(self.actif.pk)), ajouter(str(self.actif.pk), jour=MERCREDI))
        confirmation = {**commande, "preuve": self.preparer(commande)["preuve"]}
        distante = Disponibilite.objects.create(profil=self.profil, statut=self.actif,
                                               debut=instant("12:00", MERCREDI), fin=instant("14:00", MERCREDI))
        self.verifier_erreur(self.envoyer("confirmer_brouillon", confirmation),
                             409, "jour_modifie", jour=MERCREDI.isoformat())
        self.assertEqual(list(Disponibilite.objects.values_list("pk", flat=True)), [distante.pk])
        self.assertFalse(RecuDisponibilite.objects.exists())
        distante.delete()
        distante = Disponibilite.objects.create(profil=self.profil, statut=self.actif,
                                               debut=instant("12:00", MARDI), fin=instant("14:00", MARDI))
        self.assertEqual(self.envoyer("confirmer_brouillon", confirmation).status_code, 200)
        self.assertTrue(Disponibilite.objects.filter(pk=distante.pk, debut=distante.debut, fin=distante.fin).exists())

    def test_effet_devenu_passe_refuse_et_ligne_conservee(self):
        self.horloge.return_value = instant("07:00")
        self.client.force_login(self.profil.utilisateur)
        ligne = Disponibilite.objects.create(profil=self.profil, statut=self.actif,
                                             debut=instant("08:00"), fin=instant("10:00"))
        ouverture = self.lire().json()
        commande = {**self.perimetre, "contexte": ouverture["contexte"], "operation_id": str(uuid4()),
                    "intentions": [supprimer(ouverture["jours"][0]["fragments"][0])]}
        confirmation = {**commande, "preuve": self.preparer(commande)["preuve"]}
        self.horloge.return_value = instant("09:00")
        self.verifier_erreur(self.envoyer("confirmer_brouillon", confirmation),
                             409, "brouillon_devenu_passe", jour=LUNDI.isoformat())
        self.assertEqual(Disponibilite.objects.get(pk=ligne.pk).fin, ligne.fin)
        self.assertFalse(RecuDisponibilite.objects.exists())
