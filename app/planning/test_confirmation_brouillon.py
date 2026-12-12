import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import timedelta
from threading import Barrier
from unittest import skipUnless
from unittest.mock import patch
from uuid import uuid4

from django.core import signing
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, OperationalError, connection, connections, transaction
from django.test import TestCase, TransactionTestCase
from django.test.utils import CaptureQueriesContext

from . import catalogue_habilitations as cat
from .models import Disponibilite, EpoqueDisponibilites, JournalAction, RecuDisponibilite, StatutDisponibilite
from .services import confirmation_brouillon as semaine
from .services import ecritures_disponibilites as classique
from .services.disponibilites import CalculateurDisponibilites, Creneau
from .services.temps_disponibilites import Intervalle
from .test_brouillon_disponibilites import LUNDI, PARIS, instant
from .test_ecritures_disponibilites import creer_profil, donner

MARDI = LUNDI + timedelta(days=1)
MERCREDI = LUNDI + timedelta(days=2)
AVANT = instant("00:00", LUNDI - timedelta(days=1))


def ajouter(statut, debut="08:00", fin="10:00", jour=LUNDI):
    return {"type": "ajouter", "id": str(uuid4()), "jour": jour.isoformat(), "statut": statut,
            "debut": [debut], "fin": [fin]}


def supprimer(cible):
    return {"type": "supprimer", "id": str(uuid4()), "cible": cible}


def deplacer(cible, debut, jour=LUNDI):
    return {"type": "deplacer", "id": str(uuid4()), "cible": cible, "jour": jour.isoformat(), "debut": [debut]}


def arguments(profil, *, auteur=None, lundi=LUNDI):
    return {"auteur_id": (auteur or profil).utilisateur_id, "profil_id": profil.pk, "lundi": lundi.isoformat()}


def demande(acces, contexte, *intentions, operation_id=None):
    return {**acces, "contexte": contexte["contexte"], "intentions": json.dumps(intentions),
            "operation_id": operation_id or str(uuid4())}


def confirmer(demande, apercu):
    return semaine.confirmer_brouillon(**demande, preuve=apercu["preuve"])


def journal(profil):
    return JournalAction.objects.filter(objet_id=profil.pk, action__startswith="disponibilite.")


def verifier_integrite(test):
    with connection.cursor() as curseur:
        test.assertEqual(curseur.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
        test.assertEqual(curseur.execute("PRAGMA foreign_key_check").fetchall(), [])
        curseur.execute("SELECT name FROM sqlite_schema WHERE type='trigger' AND tbl_name='planning_disponibilite'")
        test.assertEqual({nom for nom, in curseur.fetchall()}, {"dispo_integrite_insert", "dispo_integrite_update"})


class ConfirmationBrouillonTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.profil = creer_profil("b03-auteur")
        cls.autre = creer_profil("b03-autre")
        cls.actif = StatutDisponibilite.objects.get(code="A1")
        cls.ind = StatutDisponibilite.objects.get(code="IND")

    def setUp(self):
        self.acces = arguments(self.profil)
        self.horloge = self.enterContext(patch("django.utils.timezone.now", return_value=AVANT))

    def ligne(self, d, f, *, statut=None, jour=LUNDI, fin_jour=None, profil=None):
        return Disponibilite.objects.create(
            profil=profil or self.profil, debut=instant(d, jour), fin=instant(f, fin_jour or jour),
            statut=statut or self.actif,
        )

    def demander(self, *intentions):
        return demande(self.acces, semaine.ouvrir_brouillon(**self.acces), *intentions)

    def ecrire_classique(self, commande):
        apercu = classique.preparer_disponibilites(
            auteur_id=self.acces["auteur_id"], profil_id=self.profil.pk, commande=commande,
        )
        return classique.confirmer_disponibilites(auteur_id=self.acces["auteur_id"], preuve=apercu.preuve)

    def test_contexte_signe_prepare_projection_et_confirme_les_jours_atomiquement(self):
        d = self.demander(ajouter(self.ind.pk), ajouter(self.actif.pk, jour=MERCREDI))
        donnees = signing.loads(d["contexte"], salt=semaine.SEL_CONTEXTE)
        self.assertEqual(donnees["auteur"], self.profil.utilisateur_id)
        self.assertEqual(donnees["fuseau"], str(PARIS))
        self.assertEqual(donnees["reference"], AVANT.isoformat())
        apercu = semaine.preparer_brouillon(**d)
        self.assertEqual(apercu["jours_modifies"], [LUNDI.isoformat(), MERCREDI.isoformat()])
        self.assertEqual(len(apercu["jours"]), 7)
        self.assertFalse(Disponibilite.objects.exists())
        self.assertFalse(RecuDisponibilite.objects.exists())
        recu = confirmer(d, apercu)
        self.assertEqual(recu["creations"], 2)
        self.assertEqual(recu["operation_id"], d["operation_id"])
        self.assertEqual(Disponibilite.objects.count(), 2)
        action = journal(self.profil).get()
        self.assertEqual(action.action, "disponibilite.brouillon_hebdomadaire")
        self.assertEqual(len(action.details["plages"]), 2)
        self.assertEqual(len(action.details["apres"]), 2)
        verifier_integrite(self)

    def test_contexte_altere_ou_hors_perimetre(self):
        d = self.demander()
        with self.assertRaisesRegex(semaine.ErreurBrouillonServeur, "contexte_invalide"):
            semaine.preparer_brouillon(**{**d, "contexte": "x" + d["contexte"]})
        donner(self.autre, cat.DISPONIBILITES_AUTRUI)
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        for modification in ({"auteur_id": self.autre.utilisateur_id}, {"profil_id": self.autre.pk},
                             {"lundi": (LUNDI + timedelta(days=7)).isoformat()}):
            with self.subTest(modification=modification), self.assertRaises(PermissionDenied):
                semaine.preparer_brouillon(**{**d, **modification})
        with self.assertRaisesRegex(semaine.ErreurBrouillonServeur, "semaine_invalide"):
            semaine.ouvrir_brouillon(**{**self.acces, "lundi": MARDI.isoformat()})

    def test_expirations_distinctes_et_renouvellement_explicitement_prepare(self):
        with patch("django.core.signing.time.time", return_value=70000) as t:
            d = self.demander(ajouter(self.ind.pk))
            apercu = semaine.preparer_brouillon(**d)
            t.return_value += semaine.DUREE_PREUVE + 1
            with self.assertRaisesRegex(semaine.ExpirationBrouillon, "preuve_expire"):
                confirmer(d, apercu)
            nouvelle = semaine.preparer_brouillon(**d)
            self.assertNotEqual(nouvelle["preuve"], apercu["preuve"])
            t.return_value = 70000 + semaine.DUREE_CONTEXTE + 1
            with self.assertRaisesRegex(semaine.ExpirationBrouillon, "contexte_expire"):
                semaine.preparer_brouillon(**d)
            with self.assertRaisesRegex(semaine.ExpirationBrouillon, "contexte_expire"):
                confirmer(d, nouvelle)
        self.assertFalse(Disponibilite.objects.exists())

    def test_intentions_malformees_limites_et_reference_invalide(self):
        d = self.demander()
        a = ajouter(self.ind.pk)
        cas = (
            ("intentions_invalides", "{}"),
            ("intentions_invalides", '[{"type":"modifier","type":"ajouter"}]'),
            ("trop_d_intentions", json.dumps([a] * 129)),
            ("intentions_trop_volumineuses", " " * (64 * 1024 + 1)),
            ("intention_invalide", json.dumps([{**a, "delta": []}])),
            ("intention_invalide", json.dumps([{**a, "statut": True}])),
            ("intention_invalide", json.dumps([{**a, "id": "non-uuid"}])),
            ("intention_invalide", json.dumps([{**a, "fin": ["24:00", 1]}])),
            ("jour_hors_semaine", json.dumps([{**a, "jour": (LUNDI - timedelta(days=1)).isoformat()}])),
            ("identifiant_intention_invalide", json.dumps([a, a])),
            ("reference_fragment_invalide", json.dumps([supprimer({
                "source": 10, "jour": LUNDI.isoformat(), "statut": self.ind.pk,
                "debut": instant("08:00").isoformat(), "fin": instant("10:00").isoformat(),
            })])),
        )
        for code, intentions in cas:
            with self.subTest(code=code), self.assertRaisesRegex(semaine.ErreurBrouillonServeur, code):
                semaine.preparer_brouillon(**{**d, "intentions": intentions})
        self.assertFalse(RecuDisponibilite.objects.exists())

    def test_lignes_chargees_avec_limite_sql_avant_composition(self):
        self.ligne("01:00", "02:00")
        self.ligne("02:00", "03:00")
        with patch.object(semaine, "MAX_LIGNES", 1), patch.object(semaine, "composer_brouillon") as composer:
            with self.assertRaisesRegex(semaine.ErreurBrouillonServeur, "instantane_trop_volumineux"):
                semaine.ouvrir_brouillon(**self.acces)
        composer.assert_not_called()

    def test_refus_autrui_retrait_du_droit_et_confidentialite_du_jeton(self):
        self.horloge.return_value = instant("01:00", MARDI)
        a = arguments(self.autre, auteur=self.profil)
        with self.assertRaises(PermissionDenied):
            semaine.ouvrir_brouillon(**a)
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        historique = self.ligne("01:00", "04:00", profil=self.autre)
        traversante = self.ligne("21:00", "06:00", fin_jour=MARDI, profil=self.autre)
        contexte = semaine.ouvrir_brouillon(**a)
        self.assertEqual(contexte["jours"][0]["fragments"], [])
        self.assertFalse(contexte["jours"][0]["visible"])
        lignes_signees = signing.loads(contexte["contexte"], salt=semaine.SEL_CONTEXTE)["lignes"]
        self.assertNotIn(historique.pk, [l[0] for l in lignes_signees])
        self.assertEqual(lignes_signees, [[
            traversante.pk, self.actif.pk, instant("00:00", MARDI).isoformat(), traversante.fin.isoformat(),
        ]])
        self.assertEqual(signing.loads(contexte["contexte"], salt=semaine.SEL_CONTEXTE)["multijours"], [])
        d = demande(a, contexte, ajouter(self.ind.pk, jour=MERCREDI))
        apercu = semaine.preparer_brouillon(**d)
        self.profil.utilisateur.user_permissions.clear()
        with self.assertRaises(PermissionDenied):
            confirmer(d, apercu)
        self.assertFalse(RecuDisponibilite.objects.exists())
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        d = demande(a, semaine.ouvrir_brouillon(**a), ajouter(self.ind.pk, jour=MERCREDI))
        confirmer(d, semaine.preparer_brouillon(**d))
        self.profil.utilisateur.user_permissions.clear()
        with self.assertRaises(PermissionDenied):
            semaine.consulter_recu_brouillon(**a, operation_id=d["operation_id"])

    def test_refus_cible_desactivee_a_confirmation(self):
        d = self.demander(ajouter(self.ind.pk))
        apercu = semaine.preparer_brouillon(**d)
        self.profil.utilisateur.is_active = False
        self.profil.utilisateur.save(update_fields=["is_active"])
        with self.assertRaises(PermissionDenied):
            confirmer(d, apercu)

    def test_sans_effet_recu_sans_journal_et_metadonnees_intactes(self):
        ligne = self.ligne("08:00", "10:00", statut=self.ind)
        d = self.demander(ajouter(self.ind.pk))
        apercu = semaine.preparer_brouillon(**d)
        self.assertEqual(apercu["jours_modifies"], [])
        recu = confirmer(d, apercu)
        self.assertTrue(recu["sans_effet"])
        self.assertFalse(journal(self.profil).exists())
        self.assertEqual(RecuDisponibilite.objects.count(), 1)
        self.assertEqual(Disponibilite.objects.values_list("pk", "cree_le", "modifie_le").get(),
                         (ligne.pk, ligne.cree_le, ligne.modifie_le))

    def test_rejeu_recu_consultation_lecture_seule_et_perte_de_reponse(self):
        d = self.demander(ajouter(self.ind.pk))
        apercu = semaine.preparer_brouillon(**d)
        consultation = {**self.acces, "operation_id": d["operation_id"]}
        with CaptureQueriesContext(connection) as requetes:
            self.assertIsNone(semaine.consulter_recu_brouillon(**consultation))
        self.assertTrue(all(r["sql"].lstrip().upper().startswith("SELECT") for r in requetes))
        self.assertFalse(RecuDisponibilite.objects.exists())

        appliquer = semaine._confirmer_brouillon
        def perdre_reponse(*args):
            appliquer(*args)
            raise OperationalError("réponse perdue")

        with patch.object(semaine, "_confirmer_brouillon", side_effect=perdre_reponse):
            with self.assertRaises(classique.ResultatDisponibilitesIncertain):
                confirmer(d, apercu)
        recu = semaine.consulter_recu_brouillon(**consultation)
        self.assertIsNotNone(recu)
        d["intentions"] = json.dumps(json.loads(d["intentions"]), sort_keys=True, indent=2)
        with patch("django.core.signing.time.time", return_value=9999999999):
            EpoqueDisponibilites.objects.filter(pk=1).update(version=uuid4())
            self.assertEqual(confirmer(d, apercu), recu)
        self.assertEqual(Disponibilite.objects.count(), 1)
        self.assertEqual(journal(self.profil).count(), 1)
        self.assertEqual(RecuDisponibilite.objects.count(), 1)
        self.assertIsNone(semaine.consulter_recu_brouillon(**{
            **consultation, "lundi": (LUNDI + timedelta(days=7)).isoformat(),
        }))

    def test_operation_reutilisee_avec_contenu_different_ou_preuve_incompatible(self):
        d = self.demander(ajouter(self.ind.pk))
        autre = {**d, "intentions": json.dumps([ajouter(self.actif.pk)])}
        p = semaine.preparer_brouillon(**d)
        q = semaine.preparer_brouillon(**autre)
        with self.assertRaisesRegex(semaine.ErreurBrouillonServeur, "preuve_incompatible"):
            confirmer(autre, p)
        confirmer(d, p)
        with self.assertRaisesRegex(semaine.ConflitBrouillon, "operation_reutilisee"):
            confirmer(autre, q)

    def test_rollback_si_le_recu_echoue_apres_mutations_et_journal(self):
        d = self.demander(ajouter(self.ind.pk), ajouter(self.actif.pk, jour=MARDI))
        apercu = semaine.preparer_brouillon(**d)
        with patch.object(RecuDisponibilite.objects, "create", side_effect=IntegrityError):
            with self.assertRaisesRegex(semaine.ErreurBrouillonTechnique, "ecriture_annulee"):
                confirmer(d, apercu)
        self.assertFalse(Disponibilite.objects.exists())
        self.assertFalse(journal(self.profil).exists())
        self.assertFalse(RecuDisponibilite.objects.exists())
        verifier_integrite(self)

    def test_conflit_aba_sur_une_autre_plage_du_meme_jour(self):
        d = self.demander(ajouter(self.ind.pk))
        apercu = semaine.preparer_brouillon(**d)
        self.ecrire_classique({"type": "declarer", "debut": [LUNDI.isoformat(), "14:00"],
                               "fin": [LUNDI.isoformat(), "16:00"], "statut": self.actif.pk})
        self.ecrire_classique({"type": "supprimer", "jour": LUNDI.isoformat(), "pk": Disponibilite.objects.get().pk})
        self.assertFalse(Disponibilite.objects.exists())
        with self.assertRaisesRegex(semaine.ConflitBrouillon, "jour_modifie"):
            confirmer(d, apercu)

    def test_scission_distante_sur_un_jour_independant_rapproche_pk_et_preserve_etat(self):
        multijour = self.ligne("12:00", "11:00", fin_jour=MERCREDI)
        c = semaine.ouvrir_brouillon(**self.acces)
        cible, = c["jours"][2]["fragments"]
        d = demande(self.acces, c, supprimer(cible))
        p = semaine.preparer_brouillon(**d)
        self.ecrire_classique({"type": "supprimer", "jour": MARDI.isoformat(), "pk": multijour.pk})
        lointaine = Disponibilite.objects.get(debut=instant("00:00", MERCREDI))
        self.assertNotEqual(lointaine.pk, multijour.pk)
        confirmer(d, p)
        self.assertEqual(tuple(Disponibilite.objects.values_list("pk", "debut", "fin")), (
            (multijour.pk, instant("12:00"), instant("24:00")),
        ))

    def reprendre(self, commande, index=None):
        corps = {k: v for k, v in commande.items() if k != "operation_id"}
        return semaine.synchroniser_brouillon(
            **corps, mode="reprendre", index=len(json.loads(corps["intentions"])) if index is None else index,
        )

    def test_reprise_scission_disjointe_conserve_intention_et_dependance(self):
        multijour = self.ligne("12:00", "11:00", fin_jour=MERCREDI)
        c = semaine.ouvrir_brouillon(**self.acces)
        cible, = c["jours"][2]["fragments"]
        insertion = ajouter(self.ind.pk, "04:00", "07:00", jour=MERCREDI)
        commande = demande(self.acces, c, insertion)
        fragments = semaine.preparer_brouillon(**commande)["jours"][2]["fragments"]
        suppression = supprimer(fragments[-1])
        commande = demande(self.acces, c, insertion, suppression)
        self.ecrire_classique({"type": "supprimer", "jour": MARDI.isoformat(), "pk": multijour.pk})
        lointaine = Disponibilite.objects.get(debut=instant("00:00", MERCREDI))
        self.assertNotEqual(lointaine.pk, multijour.pk)
        avant = list(Disponibilite.objects.order_by("pk").values())
        trace = journal(self.profil).count()

        resultat = self.reprendre(commande, index=1)
        reprise = resultat["reprise"]
        self.assertEqual(reprise["ajustements"], [])
        self.assertEqual(reprise["index"], 1)
        attendue = {**suppression, "cible": {**suppression["cible"], "source": str(lointaine.pk),
                                             "statut": str(self.actif.pk)}}
        self.assertEqual(reprise["intentions"], [{**insertion, "statut": str(self.ind.pk)}, attendue])
        self.assertEqual(list(Disponibilite.objects.order_by("pk").values()), avant)
        self.assertEqual(journal(self.profil).count(), trace)

        attendue["cible"]["source"] = lointaine.pk
        attendue["cible"]["statut"] = self.actif.pk
        nouvelle = demande(self.acces, resultat, insertion, attendue)
        confirmer(nouvelle, semaine.preparer_brouillon(**nouvelle))
        self.assertFalse(Disponibilite.objects.filter(debut__gte=instant("07:00", MERCREDI)).exists())
        self.assertTrue(Disponibilite.objects.filter(pk=multijour.pk, fin=instant("24:00")).exists())
        verifier_integrite(self)

    def test_reprise_conserve_le_conflit_pk_sans_preuve_ou_apres_aba(self):
        for motif in ("sans_preuve", "fragment_modifie", "aba"):
            with self.subTest(motif=motif):
                ligne = self.ligne("12:00", "11:00", fin_jour=MERCREDI)
                c = semaine.ouvrir_brouillon(**self.acces)
                cible, = c["jours"][2]["fragments"]
                commande = demande(self.acces, c, supprimer(cible))
                if motif == "sans_preuve":
                    ligne.delete()
                    self.ligne("12:00", "11:00", fin_jour=MERCREDI)
                else:
                    self.ecrire_classique({"type": "supprimer", "jour": MERCREDI.isoformat(), "pk": ligne.pk})
                    if motif == "aba":
                        self.ecrire_classique({"type": "declarer", "debut": [MERCREDI.isoformat(), "00:00"],
                                               "fin": [MERCREDI.isoformat(), "11:00"], "statut": self.actif.pk})
                avant = list(Disponibilite.objects.order_by("pk").values())
                trace = journal(self.profil).count()
                reprise = self.reprendre(commande)["reprise"]
                self.assertEqual(reprise["intentions"], [])
                self.assertEqual(reprise["ajustements"][0]["jour"], MERCREDI.isoformat())
                self.assertEqual(list(Disponibilite.objects.order_by("pk").values()), avant)
                self.assertEqual(journal(self.profil).count(), trace)
                Disponibilite.objects.all().delete()

    def test_pk_recree_sans_provenance_verifiable_refuse(self):
        for fin_jour in (LUNDI, MARDI):
            with self.subTest(fin_jour=fin_jour):
                ligne = self.ligne("08:00", "10:00", fin_jour=fin_jour)
                c = semaine.ouvrir_brouillon(**self.acces)
                d = demande(self.acces, c, supprimer(c["jours"][0]["fragments"][0]))
                apercu = semaine.preparer_brouillon(**d)
                ligne.delete()
                repli = self.ligne("08:00", "10:00", fin_jour=fin_jour)
                with self.assertRaisesRegex(semaine.ConflitBrouillon, "reference_modifiee"):
                    confirmer(d, apercu)
                repli.delete()

    def test_correspondance_ambigue_refusee(self):
        origine = Creneau(Intervalle(instant("08:00"), instant("10:00")), self.ind.pk, 1)
        with self.assertRaisesRegex(semaine.ConflitBrouillon, "reference_modifiee"):
            semaine._correspondance(origine, (replace(origine, pk=2), replace(origine, pk=3)))

    def test_rejeu_ne_peut_etendre_effet_a_un_jour_initialement_intact(self):
        self.ligne("08:00", "10:00", statut=self.ind, jour=MARDI)
        d = self.demander(ajouter(self.ind.pk), ajouter(self.ind.pk, jour=MARDI))
        apercu = semaine.preparer_brouillon(**d)
        self.assertEqual(apercu["jours_modifies"], [LUNDI.isoformat()])
        self.ecrire_classique({"type": "declarer", "debut": [MARDI.isoformat(), "08:00"],
                               "fin": [MARDI.isoformat(), "10:00"], "statut": self.actif.pk})
        with self.assertRaisesRegex(semaine.ConflitBrouillon, "effets_modifies"):
            confirmer(d, apercu)
        self.assertEqual(Disponibilite.objects.get().statut_id, self.actif.pk)

    def test_conflit_catalogue_pertinent_et_epoque(self):
        d = self.demander(ajouter(self.ind.pk))
        apercu = semaine.preparer_brouillon(**d)
        EpoqueDisponibilites.objects.filter(pk=1).update(version=uuid4())
        with self.assertRaisesRegex(semaine.ConflitBrouillon, "epoque_modifiee"):
            confirmer(d, apercu)
        d = self.demander(ajouter(self.actif.pk))
        apercu = semaine.preparer_brouillon(**d)
        StatutDisponibilite.objects.filter(pk=self.actif.pk).update(version=uuid4())
        with self.assertRaisesRegex(semaine.ConflitBrouillon, "statut_modifie"):
            confirmer(d, apercu)

    def test_temps_ecoule_refus_sans_tronquer_et_queue_future_sur_creneau_entame(self):
        preexistante = self.ligne("06:00", "18:00")
        self.horloge.return_value = instant("07:00") + timedelta(microseconds=100)
        d = self.demander(ajouter(self.ind.pk, "09:00", "10:00"))
        p = semaine.preparer_brouillon(**d)
        self.horloge.return_value = instant("09:10")
        with self.assertRaisesRegex(semaine.ConflitBrouillon, "brouillon_devenu_passe"):
            confirmer(d, p)
        self.assertEqual(Disponibilite.objects.get().fin, preexistante.fin)

        c = semaine.ouvrir_brouillon(**self.acces)
        cible = c["jours"][0]["fragments"][0]
        d = demande(self.acces, c, {"type": "modifier", "id": str(uuid4()), "cible": cible, "fin": ["14:00"]})
        p = semaine.preparer_brouillon(**d)
        self.horloge.return_value += timedelta(seconds=15, microseconds=78)
        confirmer(d, p)
        self.assertEqual(tuple(Disponibilite.objects.order_by("debut").values_list("debut", "fin")), (
            (preexistante.debut, self.horloge.return_value),
            (self.horloge.return_value, instant("14:00")),
        ))

    def test_preuve_sur_les_deux_changements_d_heure_et_occurrences(self):
        for dimanche, heures in ((LUNDI.replace(year=2027, month=3, day=28), 23),
                                 (LUNDI.replace(month=10, day=25), 25)):
            with self.subTest(dimanche=dimanche):
                self.horloge.return_value = instant("00:00", dimanche - timedelta(days=10))
                a = arguments(self.profil, lundi=dimanche - timedelta(days=6))
                c = semaine.ouvrir_brouillon(**a)
                action = ajouter(self.ind.pk, "02:30", "04:00", dimanche)
                with self.assertRaisesRegex(semaine.ErreurBrouillonServeur,
                                            "heure_inexistante" if heures == 23 else "occurrence_requise"):
                    semaine.preparer_brouillon(**demande(a, c, action))
                plein = ajouter(self.actif.pk, "00:00", "24:00", dimanche)
                intentions = [plein]
                if heures == 25:
                    intentions.append({**action, "debut": ["02:30", 1], "fin": ["02:30", 2]})
                d = demande(a, c, *intentions)
                p = semaine.preparer_brouillon(**d)
                confirmer(d, p)
                lignes = Disponibilite.objects.filter(
                    debut__gte=instant("00:00", dimanche), fin__lte=instant("24:00", dimanche),
                )
                self.assertEqual(sum((l.fin - l.debut for l in lignes), timedelta()), timedelta(hours=heures))
                if heures == 25:
                    repetee = lignes.get(statut=self.ind)
                    self.assertEqual(repetee.fin - repetee.debut, timedelta(hours=1))

    def test_echange_via_le_brouillon_conserve_pk_cree_le_et_decrit_le_delta_logique(self):
        a = self.ligne("06:00", "08:00")
        b = self.ligne("08:00", "10:00", statut=self.ind)
        stable = self.ligne("13:00", "14:00")
        c = semaine.ouvrir_brouillon(**self.acces)
        p0, p1, _ = c["jours"][0]["fragments"]
        i = deplacer(p0, "10:00")
        j = deplacer(p1, "06:00")
        d = demande(self.acces, c, i, j)
        place_libre = semaine.preparer_brouillon(**d)["jours"][0]["fragments"][1]
        k = deplacer(place_libre, "08:00")
        d = demande(self.acces, c, i, j, k)
        p = semaine.preparer_brouillon(**d)
        self.horloge.return_value += timedelta(seconds=10)
        r = confirmer(d, p)
        self.assertEqual((r["creations"], r["modifications"], r["suppressions"]), (0, 2, 0))
        for ancienne, debut in ((a, "08:00"), (b, "06:00")):
            ligne = Disponibilite.objects.get(pk=ancienne.pk)
            self.assertEqual(ligne.cree_le, ancienne.cree_le)
            self.assertEqual(ligne.modifie_le, self.horloge.return_value)
            self.assertEqual(ligne.debut, instant(debut))
        self.assertEqual(Disponibilite.objects.get(pk=stable.pk).modifie_le, stable.modifie_le)
        self.assertEqual(len(journal(self.profil).get().details["avant"]), 2)
        verifier_integrite(self)


class ApplicationDeltaHebdomadaireTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.profil = creer_profil("b03-delta")
        cls.statut = StatutDisponibilite.objects.get(code="IND")

    def plan(self, mouvements, *, stable=None):
        with patch("django.utils.timezone.now", return_value=AVANT):
            lignes = [Disponibilite.objects.create(
                profil=self.profil, debut=instant(d), fin=instant(f), statut=self.statut,
            ) for d, f, _, _ in mouvements]
            ligne_stable = Disponibilite.objects.create(
                profil=self.profil, debut=instant(stable[0]), fin=instant(stable[1]), statut=self.statut,
            ) if stable else None
        avant = tuple(classique._creneau(c) for c in lignes)
        apres = [replace(c, intervalle=Intervalle(instant(d), instant(f)))
                 for c, (_, _, d, f) in zip(avant, mouvements, strict=True)]
        if ligne_stable:
            c = classique._creneau(ligne_stable)
            avant = (*avant, c)
            apres.append(c)
        moteur = CalculateurDisponibilites(avant, {self.statut.pk: True}, fuseau=PARIS, reference=AVANT)
        plan = moteur._finaliser_plan(sorted(apres, key=lambda c: c.intervalle), ())
        return plan, lignes, ligne_stable

    def verifier_application(self, plan, lignes):
        maintenant = AVANT + timedelta(minutes=7, microseconds=77)
        with transaction.atomic(), patch("django.utils.timezone.now", return_value=maintenant):
            classique._appliquer_delta(self.profil, plan)
        for (avant, apres), originale in zip(plan.modifies, lignes, strict=True):
            c = Disponibilite.objects.get(pk=avant.pk)
            self.assertEqual(classique._creneau(c), apres)
            self.assertEqual(c.cree_le, originale.cree_le)
            self.assertEqual(c.modifie_le, maintenant)
        verifier_integrite(self)

    def test_schema_sans_relation_entrante_sur_les_lignes_reinserees(self):
        self.assertEqual(Disponibilite._meta.related_objects, ())
        with connection.cursor() as curseur:
            for table in connection.introspection.table_names(curseur):
                nom = connection.ops.quote_name(table)
                references = curseur.execute(f"PRAGMA foreign_key_list({nom})").fetchall()
                self.assertNotIn(Disponibilite._meta.db_table, {fk[2] for fk in references})

    def test_dependance_simple_puis_chaine_et_cible_recouvrant_plusieurs_origines(self):
        plan, lignes, _ = self.plan([
            ("01:00", "02:00", "02:00", "03:00"),
            ("02:00", "03:00", "03:00", "04:00"),
            ("03:00", "04:00", "04:00", "05:00"),
            ("09:00", "10:00", "12:30", "14:30"),
            ("12:00", "13:00", "15:00", "16:00"),
            ("14:00", "15:00", "16:00", "17:00"),
        ])
        with patch.object(classique, "_reinserer_cycles") as reinserer:
            self.verifier_application(plan, lignes)
        reinserer.assert_not_called()

    def test_cycle_trois_lignes_et_mutation_independante_sur_place(self):
        plan, lignes, stable = self.plan([
            ("01:00", "02:00", "02:00", "03:00"),
            ("02:00", "03:00", "03:00", "04:00"),
            ("03:00", "04:00", "01:00", "02:00"),
            ("09:00", "10:00", "10:00", "11:00"),
        ], stable=("14:00", "15:00"))
        with patch.object(classique, "_reinserer_cycles", wraps=classique._reinserer_cycles) as reinserer:
            self.verifier_application(plan, lignes)
        reinserer.assert_called_once()
        self.assertEqual(set(reinserer.call_args.args[2]), {lignes[0].pk})
        self.assertEqual(Disponibilite.objects.get(pk=stable.pk).modifie_le, stable.modifie_le)

    def test_echec_de_reinsertion_annule_suppression_et_mises_a_jour(self):
        plan, lignes, stable = self.plan([
            ("01:00", "02:00", "02:00", "03:00"),
            ("02:00", "03:00", "01:00", "02:00"),
            ("09:00", "10:00", "10:00", "11:00"),
        ], stable=("14:00", "15:00"))
        avant = list(Disponibilite.objects.order_by("pk").values())
        reinserer = classique._reinserer_cycles

        def reinsertion_conflictuelle(alias, profil_id, cycles, dates_creation, maintenant):
            cycles = {pk: replace(c, intervalle=Intervalle(stable.debut, stable.fin)) for pk, c in cycles.items()}
            reinserer(alias, profil_id, cycles, dates_creation, maintenant)

        with patch.object(classique, "_reinserer_cycles", side_effect=reinsertion_conflictuelle):
            with self.assertRaisesRegex(IntegrityError, "Chevauchement"), transaction.atomic():
                classique._appliquer_delta(self.profil, plan)
        self.assertEqual(list(Disponibilite.objects.order_by("pk").values()), avant)
        verifier_integrite(self)


@skipUnless(connection.settings_dict["TEST"]["NAME"], "Nécessite SQLite sur fichier.")
class ConcurrenceBrouillonTests(TransactionTestCase):
    def setUp(self):
        self.profil = creer_profil("b03-concurrence")
        # Le statut IND conserve sa preuve d'usage à travers le flush Django.
        # Ces tests de concurrence utilisent un statut fictif recréé par test.
        self.statut = StatutDisponibilite.objects.create(code="B03FIC", libelle="Concurrence", couleur="#AAAAAA")
        EpoqueDisponibilites.objects.get_or_create(pk=1)

    def confirmer_en_parallele(self, jours):
        a = arguments(self.profil)
        barriere = Barrier(2)
        with patch("django.utils.timezone.now", return_value=AVANT):
            contexte = semaine.ouvrir_brouillon(**a)
            demandes = [demande(a, contexte, ajouter(self.statut.pk, d, f, jour))
                        for jour, d, f in zip(jours, ("08:00", "12:00"), ("10:00", "14:00"), strict=True)]
            preuves = [semaine.preparer_brouillon(**d) for d in demandes]

            def soumettre(paire):
                connections.close_all()
                try:
                    barriere.wait(timeout=10)
                    d, p = paire
                    confirmer(d, p)
                    return "enregistre"
                except semaine.ConflitBrouillon as erreur:
                    return erreur.code
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=2) as groupe:
                return list(groupe.map(soumettre, zip(demandes, preuves, strict=True)))

    def test_consultation_lit_un_instantane_pendant_un_verrou_immediate(self):
        acces = arguments(self.profil)
        with patch("django.utils.timezone.now", return_value=AVANT):
            ouverture = semaine.ouvrir_brouillon(**acces)

            def consulter():
                try:
                    with CaptureQueriesContext(connection) as trace:
                        resultat = semaine.synchroniser_brouillon(
                            **acces, contexte=ouverture["contexte"], intentions="[]", index=0, mode="consulter",
                        )
                    return resultat, [q["sql"] for q in trace if q["sql"].startswith("BEGIN")]
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=1) as groupe:
                with transaction.atomic():
                    Disponibilite.objects.create(profil=self.profil, statut=self.statut,
                                                 debut=instant("08:00"), fin=instant("09:00"))
                    resultat, transactions = groupe.submit(consulter).result(timeout=5)
                    self.assertEqual(transactions, ["BEGIN"])
                    self.assertEqual(resultat["jours"][0]["fragments"], [])
                resultat, _ = groupe.submit(consulter).result(timeout=5)
        self.assertEqual(len(resultat["jours"][0]["fragments"]), 1)

    def test_concurrence_sur_meme_jour_disjoint_en_heures_refuse_la_seconde_ecriture(self):
        self.assertCountEqual(self.confirmer_en_parallele((LUNDI, LUNDI)), ["enregistre", "jour_modifie"])
        self.assertEqual(Disponibilite.objects.count(), 1)
        self.assertEqual(journal(self.profil).count(), 1)
        self.assertEqual(RecuDisponibilite.objects.count(), 1)
        verifier_integrite(self)

    def test_concurrence_sur_jours_independants_conserve_les_deux_ecritures(self):
        self.assertEqual(self.confirmer_en_parallele((LUNDI, MERCREDI)), ["enregistre", "enregistre"])
        self.assertEqual(Disponibilite.objects.count(), 2)
        self.assertEqual(journal(self.profil).count(), 2)
        self.assertEqual(RecuDisponibilite.objects.count(), 2)
        verifier_integrite(self)
