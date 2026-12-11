from datetime import date, datetime, timedelta
from unittest import TestCase
from uuid import UUID
from zoneinfo import ZoneInfo

from django.test import TestCase as TestCaseDjango

from .services.brouillon_disponibilites import (
    MAX_INTENTIONS, MAX_LIGNES, Ajouter, Deplacer, ErreurBrouillon, Modifier, Supprimer, composer_brouillon,
)
from .services.disponibilites import CalculateurDisponibilites, Creneau
from .services.temps_disponibilites import BorneCivile, Intervalle, intervalle_jour, resoudre_borne

PARIS = ZoneInfo("Europe/Paris")
LUNDI = date(2026, 12, 14)
D1, D2, IND, ARCHIVE = 1, 2, 3, 4
STATUTS = {D1: True, D2: True, IND: True, ARCHIVE: False}


def uid(numero):
    return UUID(int=numero)


def civil(heure, jour=LUNDI, occurrence=None, *, fin=False):
    return BorneCivile.depuis_saisie(jour, heure, PARIS, fin=fin, occurrence=occurrence)


def instant(heure, jour=LUNDI, occurrence=None):
    return resoudre_borne(civil(heure, jour, occurrence, fin=True), PARIS).instant


def ligne(pk, debut, fin, statut=D1, *, jour=LUNDI, fin_jour=None):
    return Creneau(Intervalle(instant(debut, jour), instant(fin, fin_jour or jour)), statut, pk)


def moteur(*lignes, reference=None):
    return CalculateurDisponibilites(
        lignes, STATUTS, fuseau=PARIS, reference=reference or instant("00:00", date(2026, 1, 1)),
    )


def ajout(numero, debut, fin, statut=IND, jour=LUNDI):
    return Ajouter(uid(numero), jour, civil(debut, jour), civil(fin, jour, fin=True), statut)


class BrouillonDisponibilitesTests(TestCase):
    def composer(self, *intentions, lignes=(), lundi=LUNDI, reference=None):
        return composer_brouillon(moteur(*lignes, reference=reference), lundi, intentions)

    def fragments(self, *intentions, lignes=(), jour=0, **kwargs):
        return self.composer(*intentions, lignes=lignes, **kwargs).jours[jour].fragments

    def verifier_jour(self, resultat, attendu, index=0):
        jour = resultat.jours[index]
        self.assertEqual(
            [(f.intervalle, f.statut_id) for f in jour.fragments],
            [(ligne(None, debut, fin, statut, jour=jour.jour).intervalle, statut)
             for debut, fin, statut in attendu],
        )

    def test_ajouter_modifier_statut_et_supprimer_une_ligne_existante(self):
        lignes = (ligne(7, "06:00", "12:00"), ligne(8, "13:00", "16:00", D2))
        a = ajout(1, "16:00", "18:00")
        premier, second, insertion = self.fragments(a, lignes=lignes)
        reduire = Modifier(uid(2), premier, fin=civil("09:00"))
        _, voisin, _ = self.fragments(a, reduire, lignes=lignes)
        statut = Modifier(uid(3), voisin, statut_id=D1, debut=civil("14:00"))
        result = self.composer(a, reduire, statut, Supprimer(uid(4), insertion), lignes=lignes)
        self.verifier_jour(result, [("06:00", "09:00", D1), ("13:00", "14:00", D2), ("14:00", "16:00", D1)])
        self.assertEqual([a.pk for a, _ in result.plan.modifies], [7, 8])
        self.assertEqual(len(result.plan.crees), 1)
        self.assertEqual(result.jours_modifies, (LUNDI,))
        self.assertEqual(result.plan.portee.statuts, (D1, D2, IND))
        suppression = self.composer(Supprimer(uid(5), premier), lignes=lignes)
        self.assertEqual(suppression.plan.supprimes, (lignes[0],))
        self.assertEqual(suppression.plan.apres, (lignes[1],))

    def test_plusieurs_ajouts_sur_les_sept_journees_de_la_semaine_iso(self):
        lundi = date(2026, 12, 28)
        dates = tuple(lundi + timedelta(days=i) for i in range(7))
        intentions = [ajout(i, "06:00", "12:00", D1, jour) for i, jour in enumerate(dates, 1)]
        intentions += [ajout(8, "12:00", "17:00", D1, dates[5])]
        intentions += [ajout(9, "17:00", "18:00", D2, dates[5])]
        resultat = self.composer(*intentions, lundi=lundi)
        self.assertEqual(resultat.jours_modifies, dates)
        self.assertEqual(len(resultat.plan.crees), 9)
        self.assertEqual(resultat.plan.portee.ecritures, (
            Intervalle(instant("00:00", dates[0]), instant("24:00", dates[-1])),
        ))
        self.verifier_jour(resultat, [("06:00", "12:00", D1), ("12:00", "17:00", D1), ("17:00", "18:00", D2)], 5)

    def test_deplacements_repetes_reduction_agrandissement_et_suppression_provisoires(self):
        lignes = (ligne(10, "00:00", "24:00"),)
        actions = [ajout(1, "00:00", "02:00")]
        for numero, debut, fin in [(2, "09:45", "11:45"), (3, "18:15", "20:15"), (4, "09:45", "11:45")]:
            cible = next(f for f in self.fragments(*actions, lignes=lignes) if f.statut_id == IND)
            actions.append(Deplacer(uid(numero), cible, LUNDI, civil(debut)))
            resultat = self.composer(*actions, lignes=lignes)
            self.verifier_jour(resultat, [("00:00", debut, D1), (debut, fin, IND), (fin, "24:00", D1)])
            self.assertEqual(len(resultat.plan.apres), 3)
            self.assertEqual(resultat.plan.apres[0].pk, 10)
        cible = resultat.jours[0].fragments[1]
        actions.append(Modifier(uid(5), cible, fin=civil("10:30")))
        resultat = self.composer(*actions, lignes=lignes)
        self.verifier_jour(resultat, [("00:00", "09:45", D1), ("09:45", "10:30", IND), ("10:30", "24:00", D1)])
        actions.append(Modifier(uid(6), resultat.jours[0].fragments[1], debut=civil("09:00"), fin=civil("13:00")))
        resultat = self.composer(*actions, lignes=lignes)
        self.verifier_jour(resultat, [("00:00", "09:00", D1), ("09:00", "13:00", IND), ("13:00", "24:00", D1)])
        actions.append(Supprimer(uid(7), resultat.jours[0].fragments[1]))
        resultat = self.composer(*actions, lignes=lignes)
        self.assertTrue(resultat.plan.sans_effet)
        self.assertEqual(resultat.plan.apres, lignes)
        self.assertEqual(resultat.jours_modifies, ())
        self.assertEqual(resultat.plan.portee.ecritures, ())

    def test_restaure_les_modifications_anterieures_et_leurs_references(self):
        lignes = (ligne(7, "00:00", "24:00"),)
        origine, = self.fragments(lignes=lignes)
        statut = Modifier(uid(1), origine, statut_id=D2, debut=civil("09:00"), fin=civil("11:00"))
        a = ajout(2, "08:00", "10:00")
        avant = self.fragments(statut, lignes=lignes)
        _, insertion, reste_modifie, _ = self.fragments(statut, a, lignes=lignes)
        self.assertEqual(reste_modifie.source, uid(1))
        self.assertNotEqual(reste_modifie, avant[1])
        supprimer = Supprimer(uid(3), insertion)
        apres = self.composer(statut, a, supprimer, lignes=lignes)
        self.assertEqual(apres.jours[0].fragments, avant)
        self.assertEqual(apres.plan.apres, self.composer(statut, lignes=lignes).plan.apres)
        self.verifier_jour(apres, [("00:00", "09:00", D1), ("09:00", "11:00", D2), ("11:00", "24:00", D1)])

    def test_modification_d_un_fragment_visible_d_insertion_partiellement_masquee(self):
        lignes = (ligne(5, "06:00", "18:00"),)
        a = ajout(1, "08:00", "16:00", D2)
        b = ajout(2, "10:00", "14:00")
        _, gauche, dessus, droite, _ = self.fragments(a, b, lignes=lignes)
        self.assertEqual(gauche.source, droite.source)
        self.assertNotEqual(gauche, droite)
        c = Modifier(uid(3), gauche, debut=civil("09:00"))
        d = Supprimer(uid(4), dessus)
        self.verifier_jour(self.composer(a, b, c, d, lignes=lignes),
                           [("06:00", "09:00", D1), ("09:00", "10:00", D2),
                            ("10:00", "16:00", D2), ("16:00", "18:00", D1)])

    def test_rejeu_annulation_retablissement_et_dependance_invalidee(self):
        a = ajout(1, "08:00", "10:00")
        cible, = self.fragments(a)
        b = Modifier(uid(2), cible, fin=civil("11:00"))
        cible_modifiee, = self.fragments(a, b)
        c = Supprimer(uid(3), cible_modifiee)
        resultat = self.composer(a, b, c)
        self.assertTrue(resultat.plan.sans_effet)
        self.assertEqual(self.fragments(a, b), (cible_modifiee,))
        self.assertEqual(self.composer(a, b, c), resultat)
        for intentions, index in (((a, c), 1), ((b,), 0), ((a, ajout(4, "09:00", "10:00"), b), 2)):
            with self.subTest(intentions=intentions), self.assertRaises(ErreurBrouillon) as erreur:
                self.composer(*intentions)
            self.assertEqual(erreur.exception.code, "reference_fragment_invalide")
            self.assertEqual(erreur.exception.index, index)
            self.assertEqual(erreur.exception.intention, intentions[index].id)
            self.assertEqual(erreur.exception.cible, intentions[index].cible)

    def test_meme_statut_contigu_frontieres_et_pk_conserves(self):
        lignes = (ligne(7, "06:00", "09:00"), ligne(8, "09:00", "12:00"), ligne(9, "12:00", "14:00", D2))
        a = ajout(1, "09:00", "12:00", D1)
        b = ajout(2, "14:00", "15:00", D2)
        resultat = self.composer(a, b, lignes=lignes)
        self.assertEqual(resultat.plan.apres, (*lignes, ligne(None, "14:00", "15:00", D2)))
        self.assertEqual(resultat.plan.modifies, ())
        self.assertEqual(resultat.plan.supprimes, ())
        self.assertEqual(resultat.jours[0].fragments[1].source, uid(1))
        divise = self.composer(ajout(3, "10:00", "11:00", D1), lignes=lignes)
        self.assertEqual(divise.plan.intervalles_modifies, ())
        self.assertEqual(divise.plan.bornes_modifiees, (instant("10:00"), instant("11:00")))
        self.assertEqual(divise.jours_modifies, (LUNDI,))

    def test_lignes_multijours_et_conservation_des_exterieurs_de_semaine(self):
        dimanche_avant = LUNDI - timedelta(days=1)
        dimanche = LUNDI + timedelta(days=6)
        lundi_apres = LUNDI + timedelta(days=7)
        lignes = (ligne(12, "18:00", "09:00", jour=dimanche_avant, fin_jour=lundi_apres),)
        a = ajout(1, "00:00", "02:00")
        b = ajout(2, "23:00", "24:00", D2, dimanche)
        resultat = self.composer(a, b, lignes=lignes)
        self.assertEqual(resultat.jours_modifies, (LUNDI, dimanche))
        self.assertEqual(resultat.plan.apres, (
            ligne(12, "18:00", "24:00", jour=dimanche_avant),
            ligne(None, "00:00", "02:00", IND),
            ligne(None, "02:00", "23:00", fin_jour=dimanche),
            ligne(None, "23:00", "24:00", D2, jour=dimanche),
            ligne(None, "00:00", "09:00", jour=lundi_apres),
        ))
        self.assertEqual(len(resultat.plan.portee.ecritures), 2)
        no_op = self.composer(ajout(3, "00:00", "24:00", D1), lignes=lignes)
        self.assertTrue(no_op.plan.sans_effet)
        self.assertEqual(no_op.plan.apres, lignes)
        for jour in resultat.jours[1:6]:
            fragment, = jour.fragments
            self.assertEqual(fragment.intervalle, jour.intervalle)
            self.assertEqual(fragment.source, 12)

    def test_suppression_d_un_fragment_multijour_et_deplacement_entre_jours(self):
        mardi = LUNDI + timedelta(days=1)
        mercredi = LUNDI + timedelta(days=2)
        lignes = (ligne(11, "23:00", "01:00", fin_jour=mardi),)
        cible, = self.fragments(lignes=lignes, jour=1)
        resultat = self.composer(Deplacer(uid(1), cible, mercredi, civil("12:00", mercredi)), lignes=lignes)
        self.assertEqual(resultat.plan.apres, (
            ligne(11, "23:00", "24:00"),
            ligne(None, "12:00", "13:00", jour=mercredi),
        ))
        self.assertEqual(resultat.jours_modifies, (mardi, mercredi))
        self.assertEqual(resultat.jours[1].fragments, ())

    def test_deplacement_interjour_d_une_insertion_restaure_les_deux_jours(self):
        mardi = LUNDI + timedelta(days=1)
        lignes = (ligne(11, "00:00", "24:00"), ligne(12, "07:00", "13:00", D2, jour=mardi))
        a = ajout(1, "01:00", "03:00")
        _, cible, _ = self.fragments(a, lignes=lignes)
        b = Deplacer(uid(2), cible, mardi, civil("10:00", mardi))
        resultat = self.composer(a, b, lignes=lignes)
        self.assertEqual(resultat.jours[0].fragments, self.fragments(lignes=lignes))
        self.assertEqual(resultat.jours_modifies, (mardi,))
        self.verifier_jour(resultat, [("07:00", "10:00", D2), ("10:00", "12:00", IND), ("12:00", "13:00", D2)], 1)
        _, deplacee, _ = resultat.jours[1].fragments
        self.assertEqual(self.composer(a, b, Supprimer(uid(3), deplacee), lignes=lignes).plan.apres, lignes)

    def test_echange_de_positions_par_zone_libre_conserve_les_pk(self):
        lignes = (ligne(7, "06:00", "08:00"), ligne(8, "08:00", "10:00", D2))
        premier, second = self.fragments(lignes=lignes)
        recouvrir = Deplacer(uid(1), premier, LUNDI, civil("08:00"))
        with self.assertRaisesRegex(ErreurBrouillon, "reference_fragment_invalide"):
            self.composer(recouvrir, Deplacer(uid(2), second, LUNDI, civil("06:00")), lignes=lignes)
        a = Deplacer(uid(3), premier, LUNDI, civil("10:00"))
        b = Deplacer(uid(4), second, LUNDI, civil("06:00"))
        _, en_attente = self.fragments(a, b, lignes=lignes)
        c = Deplacer(uid(5), en_attente, LUNDI, civil("08:00"))
        resultat = self.composer(a, b, c, lignes=lignes)
        self.assertEqual(resultat.plan.supprimes, ())
        self.assertEqual(resultat.plan.crees, ())
        self.assertEqual(resultat.plan.modifies, (
            (lignes[0], ligne(7, "08:00", "10:00")),
            (lignes[1], ligne(8, "06:00", "08:00", D2)),
        ))

    def test_archivage_restauration_reduction_remplacement_et_refus_extension(self):
        lignes = (ligne(6, "08:00", "17:00", ARCHIVE),)
        a = ajout(1, "10:00", "12:00")
        ancien, provisoire, _ = self.fragments(a, lignes=lignes)
        retour = self.composer(a, Supprimer(uid(2), provisoire), lignes=lignes)
        self.assertEqual(retour.plan.apres, lignes)
        cible, = retour.jours[0].fragments
        r = Modifier(uid(3), cible, fin=civil("15:00"))
        self.assertEqual(self.composer(r, lignes=lignes).plan.apres, (ligne(6, "08:00", "15:00", ARCHIVE),))
        choix = Modifier(uid(4), cible, statut_id=IND)
        self.assertEqual(self.composer(choix, lignes=lignes).plan.apres, (ligne(None, "08:00", "17:00", IND),))
        for intentions in ((ajout(5, "06:00", "08:00", ARCHIVE),),
                           (Modifier(uid(6), cible, fin=civil("18:00")),),
                           (a, Deplacer(uid(7), ancien, LUNDI, civil("07:00")))):
            with self.subTest(intentions=intentions), self.assertRaisesRegex(ErreurBrouillon, "statut_archive"):
                self.composer(*intentions, lignes=lignes)

    def test_journees_printemps_et_automne_et_fin_civile(self):
        for dimanche, heures in [(date(2027, 3, 28), 23), (date(2026, 10, 25), 25)]:
            with self.subTest(dimanche=dimanche):
                lundi = dimanche - timedelta(days=6)
                resultat = self.composer(ajout(1, "00:00", "24:00", jour=dimanche), lundi=lundi)
                fragment, = resultat.jours[-1].fragments
                self.assertEqual(fragment.intervalle, intervalle_jour(dimanche, PARIS))
                self.assertEqual(fragment.intervalle.duree, timedelta(hours=heures))

    def test_jour_civil_saute_garde_sa_place_et_refuse_une_intention(self):
        lundi = date(2011, 12, 26)
        vendredi = date(2011, 12, 30)
        calculateur = CalculateurDisponibilites(
            (), STATUTS, fuseau=ZoneInfo("Pacific/Apia"), reference=instant("00:00", lundi),
        )
        resultat = composer_brouillon(calculateur, lundi, ())
        self.assertEqual(len(resultat.jours), 7)
        self.assertEqual(resultat.jours[4].jour, vendredi)
        self.assertIsNone(resultat.jours[4].intervalle)
        self.assertEqual(resultat.jours[4].fragments, ())
        self.assertEqual(resultat.jours[3].intervalle.fin, resultat.jours[5].intervalle.debut)
        with self.assertRaisesRegex(ErreurBrouillon, "date_civile_inexistante"):
            composer_brouillon(calculateur, lundi, (ajout(1, "07:00", "08:00", jour=vendredi),))

    def test_strict_sur_heure_inexistante_et_occurrence_obligatoire(self):
        for dimanche, code in [(date(2027, 3, 28), "heure_inexistante"), (date(2026, 10, 25), "occurrence_requise")]:
            with self.subTest(dimanche=dimanche), self.assertRaisesRegex(ErreurBrouillon, code) as erreur:
                self.composer(ajout(1, "02:30", "04:00", jour=dimanche), lundi=dimanche - timedelta(days=6))
            self.assertEqual(erreur.exception.jour, dimanche)
        jour = date(2026, 10, 25)
        lundi = jour - timedelta(days=6)
        a = Ajouter(uid(1), jour, civil("02:30", jour, 1), civil("02:30", jour, 2), IND)
        b = Ajouter(uid(2), jour, civil("02:30", jour, 2), civil("03:00", jour), D1)
        resultat = self.composer(a, b, lundi=lundi)
        premier, second = resultat.jours[-1].fragments
        self.assertEqual(premier.intervalle.duree, timedelta(hours=1))
        self.assertEqual(second.intervalle.debut - premier.intervalle.debut, timedelta(hours=1))
        self.assertEqual(premier.intervalle.fin, second.intervalle.debut)

    def test_protection_du_passe_et_precision_heritee(self):
        lignes = (ligne(7, "06:00", "13:00"),)
        maintenant = instant("07:01") + timedelta(seconds=23, microseconds=456)
        cible, = self.fragments(lignes=lignes, reference=maintenant)
        resultat = self.composer(Modifier(uid(1), cible, fin=civil("11:00")), lignes=lignes, reference=maintenant)
        self.assertEqual(resultat.plan.apres[0].intervalle.fin, maintenant)
        self.assertEqual(resultat.plan.apres[1].intervalle.debut, maintenant)
        self.assertEqual(resultat.plan.apres[1].intervalle.fin, instant("11:00"))
        efface = self.composer(Supprimer(uid(2), cible), lignes=lignes, reference=maintenant)
        self.assertEqual(efface.plan.apres, resultat.plan.apres[:1])
        with self.assertRaisesRegex(ErreurBrouillon, "debut_ecoule"):
            self.composer(ajout(3, "07:01", "09:00"), reference=maintenant)
        with self.assertRaisesRegex(ErreurBrouillon, "fragment_passe"):
            self.composer(Supprimer(uid(4), cible), lignes=lignes, reference=instant("13:00"))

    def test_deplacement_conserve_la_duree_reelle_exacte_d_un_creneau_herite(self):
        debut = instant("06:00") + timedelta(seconds=5)
        fin = instant("07:00") + timedelta(microseconds=350)
        lignes = (Creneau(Intervalle(debut, fin), D1, 6),)
        cible, = self.fragments(lignes=lignes)
        resultat = self.composer(Deplacer(uid(1), cible, LUNDI, civil("12:00")), lignes=lignes)
        apres, = resultat.plan.apres
        self.assertEqual(apres.pk, 6)
        self.assertEqual(apres.intervalle.debut, instant("12:00"))
        self.assertEqual(apres.intervalle.duree, fin - debut)

    def test_bornes_invalides_et_limites(self):
        dimanche = LUNDI + timedelta(days=6)
        lundi_suivant = LUNDI + timedelta(days=7)
        a = ajout(1, "08:00", "10:00")
        fin_precise = BorneCivile(datetime.combine(LUNDI, datetime.strptime("09:00:15", "%H:%M:%S").time()))
        for code, intentions in (
            ("identifiant_intention_invalide", (a, a)),
            ("reference_fragment_invalide", (Supprimer(uid(2), 1),)),
            ("jour_hors_semaine", (ajout(2, "07:00", "08:00", jour=lundi_suivant),)),
            ("plage_hors_jour_cible", (Ajouter(uid(3), dimanche, civil("19:00", dimanche), civil("01:00", lundi_suivant), IND),)),
            ("precision_saisie_invalide", (Ajouter(uid(4), LUNDI, civil("07:00"), fin_precise, IND),)),
            ("fin_journee_invalide", (Ajouter(uid(5), LUNDI, civil("24:00", fin=True), civil("07:00"), IND),)),
            ("duree_invalide", (ajout(6, "08:00", "08:00"),)),
            ("statut_inconnu", (ajout(7, "08:00", "09:00", 99),)),
            ("trop_d_intentions", (a,) * (MAX_INTENTIONS + 1)),
        ):
            with self.subTest(code=code), self.assertRaisesRegex(ErreurBrouillon, code):
                self.composer(*intentions)
        with self.assertRaisesRegex(ErreurBrouillon, "lundi_iso_requis"):
            self.composer(lundi=dimanche)
        debut = instant("00:00")
        lignes = [
            Creneau(Intervalle(debut + timedelta(seconds=i), debut + timedelta(seconds=i + 1)), D1, i + 1)
            for i in range(MAX_LIGNES + 1)
        ]
        with self.assertRaisesRegex(ErreurBrouillon, "instantane_trop_volumineux"):
            self.composer(lignes=lignes)


class BrouillonDisponibilitesSansEcritureTests(TestCaseDjango):
    def test_la_composition_n_execute_aucune_requete_sql(self):
        calculateur = moteur(ligne(1, "00:00", "24:00"))
        with self.assertNumQueries(0):
            resultat = composer_brouillon(calculateur, LUNDI, (ajout(1, "07:00", "09:00"),))
        self.assertFalse(resultat.plan.sans_effet)
        self.assertEqual(resultat.plan.avant, calculateur.creneaux)
