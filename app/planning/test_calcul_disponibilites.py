from datetime import UTC, date, datetime, timedelta
from random import Random
from unittest import TestCase
from zoneinfo import ZoneInfo

from .services.disponibilites import (
    CalculateurDisponibilites, Creneau, ErreurPlan, ProblemeJour, motif_copie,
)
from .services.temps_disponibilites import (
    BorneCivile, ErreurTemporelle, Intervalle, intervalle_jour, projeter_jours,
    resoudre_borne, vers_horaire_civil,
)


PARIS = ZoneInfo("Europe/Paris")
FUSEAU_UTC = ZoneInfo("UTC")
STATUTS = {1: True, 2: True, 3: False, 4: False}


def utc(texte):
    return datetime.fromisoformat(texte).replace(tzinfo=UTC)


def civil(texte, occurrence=None):
    return BorneCivile(datetime.fromisoformat(texte), occurrence)


def plage(debut, fin):
    return Intervalle(utc(debut), utc(fin))


def creneau(pk, debut, fin, statut=1):
    return Creneau(plage(debut, fin), statut, pk)


class TempsDisponibilitesTests(TestCase):
    def test_intervalles_semi_ouverts(self):
        debut = utc("2026-01-01")
        unite = timedelta(minutes=1)
        principal = Intervalle(debut + unite, debut + 4 * unite)
        for a, b, attendu in ((5, 6, None), (4, 5, None), (2, 3, (2, 3)), (0, 2, (1, 2))):
            with self.subTest(a=a, b=b):
                autre = Intervalle(debut + a * unite, debut + b * unite)
                coupe = principal.intersection(autre)
                if attendu:
                    self.assertEqual(coupe, Intervalle(*(debut + i * unite for i in attendu)))
                else:
                    self.assertIsNone(coupe)

    def test_bornes_invalides_et_instants_naifs(self):
        instant = utc("2026-01-01")
        for a, b in ((instant, instant), (instant, instant - timedelta(seconds=1)),
                     (instant.replace(tzinfo=None), instant)):
            with self.subTest(a=a, b=b), self.assertRaises(ErreurTemporelle):
                Intervalle(a, b)

    def test_instants_de_la_meme_heure_civile(self):
        debut = datetime(2026, 10, 25, 2, 30, tzinfo=PARIS, fold=0)
        fin = debut.replace(fold=1)
        self.assertEqual(Intervalle(debut, fin).duree, timedelta(hours=1))

    def test_heure_ambigue_aller_retour(self):
        for occurrence, heure_utc in ((1, "00:30"), (2, "01:30"), (None, "01:30")):
            with self.subTest(occurrence=occurrence):
                saisie = civil("2026-10-25 02:30", occurrence)
                resultat = resoudre_borne(saisie, PARIS)
                self.assertEqual(resultat.instant, utc(f"2026-10-25 {heure_utc}"))
                self.assertEqual(vers_horaire_civil(resultat.instant, PARIS).occurrence, occurrence or 2)
        with self.assertRaisesRegex(ErreurTemporelle, "horaire_non_ambigu"):
            resoudre_borne(civil("2026-10-24 02:30", 1), PARIS)

    def test_heures_inexistantes_sauts_entier_et_non_entier(self):
        for zone, horaire, ajuste, minutes in (
            (PARIS, "2026-03-29 02:30", "2026-03-29 03:30", 60),
            (ZoneInfo("Australia/Lord_Howe"), "2026-10-04 02:10", "2026-10-04 02:40", 30),
        ):
            with self.subTest(zone=zone):
                res = resoudre_borne(civil(horaire), zone)
                self.assertEqual(res.decalage, timedelta(minutes=minutes))
                self.assertEqual(vers_horaire_civil(res.instant, zone).horaire, datetime.fromisoformat(ajuste))

    def test_jours_et_nuits_de_durees_variables(self):
        for jour, heures in ((date(2026, 3, 29), 23), (date(2026, 5, 1), 24), (date(2026, 10, 25), 25)):
            with self.subTest(jour=jour):
                self.assertEqual(intervalle_jour(jour, PARIS).duree, timedelta(hours=heures))
                veille = jour - timedelta(days=1)
                debut = resoudre_borne(civil(f"{veille} 21:00"), PARIS).instant
                fin = resoudre_borne(civil(f"{jour} 06:00"), PARIS).instant
                self.assertEqual(Intervalle(debut, fin).duree, timedelta(hours=heures - 15))

    def test_saut_a_minuit(self):
        sao_paulo = ZoneInfo("America/Sao_Paulo")
        jour = date(2018, 11, 4)
        fenetre = intervalle_jour(jour, sao_paulo)
        self.assertEqual(fenetre.debut, utc("2018-11-04 03:00"))
        self.assertEqual(fenetre.duree, timedelta(hours=23))
        resolution = resoudre_borne(civil("2018-11-04 00:30"), sao_paulo)
        self.assertEqual(resolution.instant, utc("2018-11-04 03:30"))

    def test_minuit_repete_ouvre_le_jour_a_la_premiere_occurrence(self):
        la_havane = ZoneInfo("America/Havana")
        jour = date(2025, 11, 2)
        fenetre = intervalle_jour(jour, la_havane)
        self.assertEqual(fenetre.duree, timedelta(hours=25))
        minuit = civil("2025-11-02 00:00")
        self.assertEqual(fenetre.debut, resoudre_borne(civil("2025-11-02 00:00", 1), la_havane).instant)
        self.assertEqual(resoudre_borne(minuit, la_havane).instant - fenetre.debut, timedelta(hours=1))

    def test_fin_24h_avant_minuit_repete(self):
        fuseau = ZoneInfo("America/Havana")
        jour = date(2025, 11, 1)
        fin = BorneCivile.depuis_saisie(jour, "24:00", fuseau, fin=True)
        self.assertEqual(resoudre_borne(fin, fuseau).instant, utc("2025-11-02 04:00"))
        self.assertEqual(resoudre_borne(fin, fuseau).instant, intervalle_jour(jour, fuseau).fin)
        minuit = BorneCivile.depuis_saisie(date(2025, 11, 2), "00:00", fuseau, fin=True)
        self.assertEqual(resoudre_borne(minuit, fuseau).instant, utc("2025-11-02 05:00"))

    def test_fin_24h_avant_une_date_civile_sautee(self):
        fuseau = ZoneInfo("Pacific/Apia")
        jour = date(2011, 12, 29)
        fin = BorneCivile.depuis_saisie(jour, "24:00", fuseau, fin=True)
        self.assertEqual(resoudre_borne(fin, fuseau).instant, intervalle_jour(jour, fuseau).fin)
        self.assertEqual(resoudre_borne(fin, fuseau).instant, utc("2011-12-30 10:00"))
        with self.assertRaisesRegex(ErreurTemporelle, "date_civile_inexistante"):
            BorneCivile.depuis_saisie(date(2011, 12, 30), "24:00", fuseau, fin=True)

    def test_date_civile_sautee_et_projection_traversante(self):
        apia = ZoneInfo("Pacific/Apia")
        manquant = date(2011, 12, 30)
        for f, entree in ((intervalle_jour, manquant), (resoudre_borne, civil("2011-12-30 12:00"))):
            with self.subTest(f=f.__name__), self.assertRaisesRegex(ErreurTemporelle, "date_civile_inexistante"):
                f(entree, apia)
        intervalle = plage("2011-12-30 09:00", "2011-12-30 11:00")
        portions = tuple(projeter_jours(intervalle, apia))
        self.assertEqual([j for j, _ in portions], [date(2011, 12, 29), date(2011, 12, 31)])
        self.assertEqual(portions[0][1].fin, portions[1][1].debut)
        self.assertEqual(sum((p.duree for _, p in portions), timedelta()), intervalle.duree)

    def test_minuit_annee_iso_et_bissextile(self):
        portions = tuple(projeter_jours(plage("2026-12-31 23:59", "2027-01-02"), FUSEAU_UTC))
        self.assertEqual([j for j, _ in portions], [date(2026, 12, 31), date(2027, 1, 1)])
        self.assertEqual([(j.isocalendar().year, j.isocalendar().week) for j, _ in portions], [(2026, 53)] * 2)
        jour = date(2028, 2, 29)
        fin = BorneCivile.depuis_saisie(jour, "24:00", FUSEAU_UTC, fin=True)
        self.assertEqual(resoudre_borne(fin, FUSEAU_UTC).instant, utc("2028-03-01 00:00"))
        self.assertEqual(BorneCivile.depuis_saisie(jour, "23:59", FUSEAU_UTC, fin=True), civil("2028-02-29 23:59"))
        for heure, fin in (("24:00", False), ("24:01", True), (" 8:00", False)):
            with self.subTest(heure=heure, fin=fin), self.assertRaisesRegex(ErreurTemporelle, "heure_invalide"):
                BorneCivile.depuis_saisie(jour, heure, FUSEAU_UTC, fin=fin)


class PlansDisponibilitesTests(TestCase):
    jour = date(2026, 1, 1)

    def calculateur(self, *creneaux, reference="2025-12-31", fuseau=FUSEAU_UTC):
        return CalculateurDisponibilites(creneaux, STATUTS, fuseau=fuseau, reference=utc(reference))

    def test_declaration_recouvre_plusieurs_creneaux_et_trous(self):
        gauche = creneau(10, "2026-01-01 08:00", "2026-01-01 13:00")
        droite = creneau(11, "2026-01-01 14:00", "2026-01-01 18:00")
        plan = self.calculateur(droite, gauche).declarer(civil("2026-01-01 09:00"), civil("2026-01-01 16:00"), 2)
        self.assertEqual(plan.apres, (
            creneau(10, "2026-01-01 08:00", "2026-01-01 09:00"),
            creneau(None, "2026-01-01 09:00", "2026-01-01 16:00", 2),
            creneau(11, "2026-01-01 16:00", "2026-01-01 18:00"),
        ))
        self.assertEqual(len(plan.modifies), 2)
        self.assertEqual(plan.crees, (plan.apres[1],))
        self.assertEqual([a.code for a in plan.avertissements], ["recouvrement"] * 2)
        self.assertEqual(plan.intervalles_modifies, (plage("2026-01-01 09:00", "2026-01-01 16:00"),))

    def test_deplacement_meme_statut_recouvrant_un_voisin(self):
        original = creneau(10, "2026-01-01 08:00", "2026-01-01 11:00")
        voisin = creneau(11, "2026-01-01 12:00", "2026-01-01 17:00", 2)
        plan = self.calculateur(original, voisin).modifier(
            10, self.jour, 1, debut=civil("2026-01-01 13:00"), fin=civil("2026-01-01 18:00"),
        )
        self.assertEqual(plan.apres, (
            creneau(11, "2026-01-01 12:00", "2026-01-01 13:00", 2),
            creneau(10, "2026-01-01 13:00", "2026-01-01 18:00"),
        ))
        self.assertEqual(len(plan.portee.ecritures), 2)
        self.assertEqual(plan.portee.origine, original)

    def test_redimensionnement_meme_statut_avec_fin_raccourcie(self):
        original = creneau(1, "2026-01-01 08:00", "2026-01-01 18:00")
        plan = self.calculateur(original).modifier(1, self.jour, 1, fin=civil("2026-01-01 17:30"))
        self.assertEqual(plan.apres, (creneau(1, "2026-01-01 08:00", "2026-01-01 17:30"),))
        self.assertEqual(plan.avertissements, ())

    def test_remplacement_de_statut_partiel_et_total(self):
        original = creneau(1, "2026-01-01 08:00", "2026-01-01 18:00")
        moteur = self.calculateur(original)
        partiel = moteur.modifier(1, self.jour, 2, debut=civil("2026-01-01 12:00"), fin=civil("2026-01-01 14:00"))
        self.assertEqual(partiel.apres, (
            creneau(1, "2026-01-01 08:00", "2026-01-01 12:00"),
            creneau(None, "2026-01-01 12:00", "2026-01-01 14:00", 2),
            creneau(None, "2026-01-01 14:00", "2026-01-01 18:00"),
        ))
        total = moteur.modifier(1, self.jour, 2)
        self.assertEqual(total.supprimes, (original,))
        self.assertEqual(total.apres, (Creneau(original.intervalle, 2),))

    def test_edition_et_suppression_limitees_au_fragment_du_jour(self):
        original = creneau(1, "2026-01-01 21:00", "2026-01-03 06:00")
        moteur = self.calculateur(original)
        milieu = date(2026, 1, 2)
        edit = moteur.modifier(1, milieu, 1, fin=civil("2026-01-02 12:00"))
        self.assertEqual(edit.apres, (
            creneau(1, "2026-01-01 21:00", "2026-01-02 00:00"),
            creneau(None, "2026-01-02 00:00", "2026-01-02 12:00"),
            creneau(None, "2026-01-03 00:00", "2026-01-03 06:00"),
        ))
        sup = moteur.supprimer(1, milieu)
        self.assertEqual(sup.apres, (edit.apres[0], edit.apres[2]))
        self.assertEqual(sup.portee.ecritures, (plage("2026-01-02", "2026-01-03"),))

    def test_suppression_collective_jour_courant_et_jour_vide(self):
        original = creneau(1, "2025-12-31 21:00", "2026-01-02 06:00")
        moteur = self.calculateur(original, reference="2026-01-01 12:34:12.345678")
        plan = moteur.supprimer_jours([self.jour, date(2026, 1, 4)])
        self.assertEqual(plan.apres, (
            creneau(1, "2025-12-31 21:00", "2026-01-01 12:34:12.345678"),
            creneau(None, "2026-01-02 00:00", "2026-01-02 06:00"),
        ))
        self.assertEqual([j.effet for j in plan.apercus_jours], ["remplacement", "inchange"])
        with self.assertRaisesRegex(ErreurPlan, "jour_passe"):
            moteur.supprimer_jours([date(2025, 12, 31), self.jour])

    def test_protection_du_passe_et_minute_technique(self):
        moteur = self.calculateur(
            creneau(9, "2026-01-01 08:00", "2026-01-01 12:05"), reference="2026-01-01 12:00:48.123",
        )
        plan = moteur.declarer(civil("2026-01-01 12:00"), civil("2026-01-01 12:01"), 2)
        self.assertEqual(plan.apres[0].intervalle.fin, utc("2026-01-01 12:00:48.123"))
        self.assertEqual(plan.crees[0].intervalle.duree, timedelta(seconds=11, milliseconds=877))
        self.assertEqual(plan.avertissements[0].code, "debut_ecoule")
        self.assertEqual(len(moteur.supprimer(9, self.jour).apres), 1)
        with self.assertRaisesRegex(ErreurPlan, "fin_ecoulee"):
            moteur.declarer(civil("2026-01-01 11:00"), civil("2026-01-01 12:00"), 2)
        with self.assertRaisesRegex(ErreurPlan, "fragment_passe"):
            self.calculateur(plan.apres[0], reference="2026-01-01 12:01").supprimer(9, self.jour)
        with self.assertRaisesRegex(ErreurPlan, "duree_saisie_inferieure_minute"):
            moteur.declarer(civil("2026-01-01 12:01"), civil("2026-01-01 12:01:59"), 2)

    def test_borne_inchangee_garde_occurrence_et_microsecondes(self):
        original = creneau(1, "2026-10-25 00:30:12.123456", "2026-10-25 03:30:14.987654")
        moteur = self.calculateur(original, fuseau=PARIS)
        jour = date(2026, 10, 25)
        self.assertTrue(moteur.modifier(1, jour, 1).sans_effet)
        plan = moteur.modifier(1, jour, 1, fin=civil("2026-10-25 04:45"))
        self.assertEqual(plan.apres[0].intervalle.debut, original.intervalle.debut)
        plan = moteur.modifier(1, jour, 1, debut=civil("2026-10-25 02:15", 2))
        self.assertEqual(plan.apres[0].intervalle.fin, original.intervalle.fin)
        self.assertEqual(plan.apres[0].intervalle.debut, utc("2026-10-25 01:15"))

    def test_frontieres_de_meme_statut_et_operation_identique(self):
        original = creneau(1, "2026-01-01 08:00", "2026-01-01 11:00")
        moteur = self.calculateur(original)
        identique = moteur.declarer(civil("2026-01-01 08:00"), civil("2026-01-01 11:00"), 1)
        self.assertTrue(identique.sans_effet)
        self.assertEqual(identique.apres, (original,))
        self.assertEqual(identique.bornes_modifiees, ())
        divise = moteur.declarer(civil("2026-01-01 09:00"), civil("2026-01-01 10:00"), 1)
        self.assertFalse(divise.sans_effet)
        self.assertEqual(len(divise.apres), 3)
        self.assertEqual(divise.intervalles_modifies, ())
        self.assertEqual(divise.bornes_modifiees, (utc("2026-01-01 09:00"), utc("2026-01-01 10:00")))

    def test_decoupe_a_minuit_seule_ne_change_pas_les_frontieres_editables(self):
        continu = creneau(1, "2026-01-01 08:00", "2026-01-04 18:00")
        moteur = self.calculateur(continu)
        plan = moteur.declarer(civil("2026-01-02 00:00"), civil("2026-01-03 00:00"), 1)
        self.assertTrue(plan.sans_effet)
        self.assertEqual(plan.apres, (continu,))
        self.assertEqual(plan.bornes_modifiees, ())

    def test_instantane_invalide_refuse(self):
        original = creneau(1, "2026-01-01 08:00", "2026-01-01 11:00")
        with self.assertRaisesRegex(ErreurPlan, "identifiants_invalides"):
            self.calculateur(original, original)
        with self.assertRaisesRegex(ErreurPlan, "snapshot_superpose"):
            self.calculateur(original, creneau(2, "2026-01-01 10:00", "2026-01-01 12:00"))

    def test_statut_archive_reductible_et_remplacable_sans_extension(self):
        original = creneau(1, "2026-01-01 08:00", "2026-01-01 18:00", 3)
        moteur = self.calculateur(original)
        reduction = moteur.modifier(1, self.jour, 3, fin=civil("2026-01-01 17:00"))
        self.assertEqual(reduction.apres, (creneau(1, "2026-01-01 08:00", "2026-01-01 17:00", 3),))
        remplacement = moteur.modifier(1, self.jour, 2, debut=civil("2026-01-01 09:00"), fin=civil("2026-01-01 10:00"))
        self.assertEqual([c.statut_id for c in remplacement.apres], [3, 2, 3])
        self.assertEqual(moteur.supprimer(1, self.jour).apres, ())
        with self.assertRaisesRegex(ErreurPlan, "statut_archive"):
            moteur.modifier(1, self.jour, 3, fin=civil("2026-01-01 19:00"))
        with self.assertRaisesRegex(ErreurPlan, "statut_archive"):
            moteur.declarer(civil("2026-01-01 09:00"), civil("2026-01-01 10:00"), 3)
        with self.assertRaisesRegex(ErreurPlan, "statut_inconnu"):
            moteur.modifier(1, self.jour, 99)

    def test_motif_relatif_et_collisions(self):
        dates = [date(2026, 1, j) for j in (4, 5, 7, 9)]
        correspondances = motif_copie(reversed(dates), [date(2026, 1, 21), date(2026, 1, 14)])
        self.assertEqual([j.destination.day for j in correspondances], [14, 15, 17, 19, 21, 22, 24, 26])
        with self.assertRaises(ErreurPlan) as erreur:
            motif_copie(dates, [date(2026, 1, 14), date(2026, 1, 15)])
        self.assertIn(ProblemeJour(date(2026, 1, 15), "collision_ancres"), erreur.exception.problemes)

    def test_copie_source_vide_efface_jour_non_selectionne_intact(self):
        s1, d1 = date(2026, 1, 1), date(2026, 1, 8)
        d2, d3 = date(2026, 1, 9), date(2026, 1, 10)
        garde = creneau(6, "2026-01-09 08:00", "2026-01-09 10:00", 2)
        moteur = self.calculateur(
            creneau(1, "2026-01-01 10:05", "2026-01-01 12:06"), garde,
            creneau(7, "2026-01-10 08:00", "2026-01-10 10:00"),
        )
        plan = moteur.copier([s1, date(2026, 1, 3)], [d1])
        self.assertEqual(plan.apres, (moteur.creneaux[0], creneau(None, "2026-01-08 10:05", "2026-01-08 12:06"), garde))
        self.assertEqual([(j.jour, j.effet) for j in plan.apercus_jours], [(d1, "ajout"), (d3, "effacement")])
        self.assertNotIn(d2, [j.jour for j in plan.apercus_jours])
        self.assertEqual(len(plan.portee.lectures), 2)

    def test_copie_sources_et_cibles_superposees_sans_cascade(self):
        premier = creneau(1, "2026-01-01 09:00", "2026-01-01 10:00")
        second = creneau(2, "2026-01-02 11:00", "2026-01-02 12:00", 2)
        moteur = self.calculateur(premier, second)
        plan = moteur.copier([self.jour, date(2026, 1, 2)], [date(2026, 1, 2)])
        self.assertEqual(plan.apres, (
            premier, creneau(None, "2026-01-02 09:00", "2026-01-02 10:00"),
            creneau(None, "2026-01-03 11:00", "2026-01-03 12:00", 2),
        ))
        self.assertEqual([a.code for a in plan.avertissements], ["remplacement_jour", "decalage_jour_semaine"])

    def test_copie_identique_conserve_pk_creneau_traversant(self):
        continu = creneau(1, "2026-01-01 00:00", "2026-01-04 12:00")
        moteur = self.calculateur(continu)
        plan = moteur.copier([date(2026, 1, 2)], [date(2026, 1, 3)])
        self.assertTrue(plan.sans_effet)
        self.assertEqual(plan.apres, (continu,))
        self.assertEqual(plan.apercus_jours[0].effet, "inchange")
        self.assertEqual(plan.portee.ecritures, (plage("2026-01-03", "2026-01-04"),))

    def test_copie_preserve_les_parties_archivees_hors_destination(self):
        source = creneau(1, "2026-01-01 10:00", "2026-01-01 11:00", 3)
        cible = creneau(2, "2026-01-02 12:00", "2026-01-04 12:00", 4)
        moteur = self.calculateur(source, cible)
        for substitutions in (None, {3: 4}, {3: 18}):
            with self.subTest(substitutions=substitutions), self.assertRaises(ErreurPlan) as erreur:
                moteur.copier([self.jour], [date(2026, 1, 3)], substitutions)
            self.assertEqual(erreur.exception.statuts, (3,))
        plan = moteur.copier([self.jour], [date(2026, 1, 3)], {3: 2})
        self.assertEqual(plan.apres, (
            source, creneau(2, "2026-01-02 12:00", "2026-01-03", 4),
            creneau(None, "2026-01-03 10:00", "2026-01-03 11:00", 2),
            creneau(None, "2026-01-04", "2026-01-04 12:00", 4),
        ))
        self.assertEqual(plan.portee.statuts, (2, 3, 4))

    def test_copie_destinations_a_partir_de_demain_et_date_inexistante(self):
        with self.assertRaises(ErreurPlan) as erreur:
            self.calculateur(reference="2026-01-01 11:00").copier([self.jour], [self.jour])
        self.assertIn(ProblemeJour(self.jour, "destination_avant_demain"), erreur.exception.problemes)
        manque = date(2011, 12, 30)
        moteur = self.calculateur(reference="2011-12-20", fuseau=ZoneInfo("Pacific/Apia"))
        for source, cible in ((manque, date(2011, 12, 31)), (date(2011, 12, 29), manque)):
            with self.subTest(source=source, cible=cible), self.assertRaises(ErreurPlan) as erreur:
                moteur.copier([source], [cible])
            self.assertIn(ProblemeJour(manque, "date_civile_inexistante"), erreur.exception.problemes)

    def test_copie_ne_touche_pas_le_passe_lors_d_un_repli_au_dela_de_minuit(self):
        fuseau = ZoneInfo("America/St_Johns")
        aujourd_hui, cible = date(2007, 11, 3), date(2007, 11, 4)
        moteur = self.calculateur(reference="2007-11-04 02:45", fuseau=fuseau)
        self.assertEqual(moteur.reference.astimezone(fuseau).date(), aujourd_hui)
        with self.assertRaises(ErreurPlan) as erreur:
            moteur.copier([aujourd_hui], [cible])
        self.assertEqual(erreur.exception.problemes, (ProblemeJour(cible, "destination_deja_commencee"),))

    def test_copie_refuse_la_superposition_creee_par_le_saut_de_printemps(self):
        moteur = self.calculateur(
            creneau(1, "2026-03-28 01:10", "2026-03-28 01:20"),
            creneau(2, "2026-03-28 02:10", "2026-03-28 02:20", 2),
            fuseau=PARIS,
        )
        cible = date(2026, 3, 29)
        with self.assertRaises(ErreurPlan) as erreur:
            moteur.copier([date(2026, 3, 28)], [cible])
        self.assertEqual(erreur.exception.problemes, (ProblemeJour(cible, "plages_copiees_superposees"),))

    def test_copie_vers_heure_inexistante_et_depuis_jour_de_transition(self):
        source = creneau(1, "2026-03-28 01:30", "2026-03-28 03:00")
        moteur = self.calculateur(source, fuseau=PARIS)
        plan = moteur.copier([date(2026, 3, 28)], [date(2026, 3, 29)])
        self.assertEqual(plan.crees[0], creneau(None, "2026-03-29 01:30", "2026-03-29 02:00"))
        self.assertIn("heure_decalee", [a.code for a in plan.avertissements])
        retour = self.calculateur(Creneau(plan.crees[0].intervalle, 1, 2), fuseau=PARIS).copier(
            [date(2026, 3, 29)], [date(2026, 3, 30)],
        )
        self.assertEqual(retour.crees[0], creneau(None, "2026-03-30 01:30", "2026-03-30 02:00"))

    def test_copie_heure_repetee_conserve_fold_ou_applique_defaut(self):
        ancien = date(2025, 10, 26)
        nouveau = date(2026, 10, 25)
        moteur = self.calculateur(
            creneau(1, "2025-10-26 00:10:00.123", "2025-10-26 00:20"),
            creneau(2, "2025-10-26 01:10", "2025-10-26 01:20", 2),
            creneau(3, "2026-10-24 00:10", "2026-10-24 00:20"),
            fuseau=PARIS,
        )
        replica = moteur.copier([ancien], [nouveau])
        self.assertEqual(replica.crees, (
            creneau(None, "2026-10-25 00:10:00.123", "2026-10-25 00:20"),
            creneau(None, "2026-10-25 01:10", "2026-10-25 01:20", 2),
        ))
        defaut = moteur.copier([date(2026, 10, 24)], [nouveau])
        self.assertEqual(defaut.crees[0], creneau(None, "2026-10-25 01:10", "2026-10-25 01:20"))
        self.assertEqual([a.code for a in defaut.avertissements].count("seconde_occurrence"), 2)
        avec_collision = date(2026, 10, 26)
        with self.assertRaises(ErreurPlan) as erreur:
            moteur.copier([ancien], [avec_collision])
        self.assertEqual(erreur.exception.problemes, (ProblemeJour(avec_collision, "plages_copiees_superposees"),))

    def test_copie_refuse_bornes_inversees_et_signale_plusieurs_jours(self):
        origine = date(2026, 10, 25)
        cibles = (date(2026, 10, 26), date(2026, 10, 27))
        moteur = self.calculateur(
            creneau(1, "2026-10-25 00:50", "2026-10-25 01:10"), fuseau=PARIS,
        )
        with self.assertRaises(ErreurPlan) as erreur:
            moteur.copier([origine], cibles)
        self.assertEqual(erreur.exception.problemes, tuple(ProblemeJour(c, "duree_invalide") for c in cibles))
        self.assertEqual(len(moteur.creneaux), 1)

    def test_copie_de_jour_entier_avec_saut_a_minuit_dans_les_deux_sens(self):
        fuseau = ZoneInfo("America/Sao_Paulo")
        avec_saut, ordinaire = date(2018, 11, 4), date(2018, 11, 5)
        for source, cible in ((avec_saut, ordinaire), (ordinaire, avec_saut)):
            with self.subTest(source=source, cible=cible):
                moteur = self.calculateur(
                    Creneau(intervalle_jour(source, fuseau), 1, 1),
                    reference="2018-11-01", fuseau=fuseau,
                )
                plan = moteur.copier([source], [cible])
                self.assertEqual(plan.crees[0].intervalle, intervalle_jour(cible, fuseau))
                self.assertNotIn("heure_decalee", [a.code for a in plan.avertissements])

    def test_copie_partielle_distinguant_le_debut_de_jour_et_une_borne_ordinaire(self):
        fuseau = ZoneInfo("America/Sao_Paulo")
        source, cible = date(2018, 11, 4), date(2018, 11, 5)
        a_la_frontiere = Creneau(
            Intervalle(intervalle_jour(source, fuseau).debut, utc("2018-11-04 04:00")), 1, 1,
        )
        apres_la_frontiere = creneau(2, "2018-11-04 04:30", "2018-11-04 05:00")
        moteur = self.calculateur(
            a_la_frontiere, apres_la_frontiere, reference="2018-11-01", fuseau=fuseau,
        )
        plan = moteur.copier([source], [cible])
        self.assertEqual(plan.crees, (
            creneau(None, "2018-11-05 02:00", "2018-11-05 04:00"),
            creneau(None, "2018-11-05 04:30", "2018-11-05 05:00"),
        ))

    def test_copie_vers_un_minuit_repete_preserve_frontiere_et_heure_civile(self):
        fuseau = ZoneInfo("America/Havana")
        source, cible = date(2025, 11, 1), date(2025, 11, 2)
        moteur = self.calculateur(
            creneau(1, "2025-11-01 04:00", "2025-11-01 04:15"),
            creneau(2, "2025-11-01 04:30", "2025-11-01 06:00"),
            reference="2025-10-30", fuseau=fuseau,
        )
        plan = moteur.copier([source], [cible])
        self.assertEqual(plan.crees, (
            creneau(None, "2025-11-02 04:00", "2025-11-02 05:15"),
            creneau(None, "2025-11-02 05:30", "2025-11-02 07:00"),
        ))
        self.assertEqual(
            [a.borne for a in plan.avertissements if a.code == "seconde_occurrence"], ["fin", "debut"],
        )

    def test_copie_d_une_seconde_occurrence_de_minuit_conserve_l_occurrence(self):
        fuseau = ZoneInfo("America/Havana")
        source, cible = date(2024, 11, 3), date(2025, 11, 2)
        moteur = self.calculateur(
            creneau(1, "2024-11-03 05:00", "2024-11-03 05:30"),
            reference="2024-11-01", fuseau=fuseau,
        )
        plan = moteur.copier([source], [cible])
        self.assertEqual(plan.crees, (creneau(None, "2025-11-02 05:00", "2025-11-02 05:30"),))

    def test_copie_terminant_a_minuit_sur_journee_de_25_heures(self):
        origine = intervalle_jour(date(2026, 10, 24), PARIS)
        plan = self.calculateur(Creneau(origine, 1, 1), fuseau=PARIS).copier(
            [date(2026, 10, 24)], [date(2026, 10, 25)],
        )
        self.assertEqual(plan.crees[0].intervalle, intervalle_jour(date(2026, 10, 25), PARIS))

    def test_motif_annuel_bissextile_a_deux_ancres(self):
        premier = date(2028, 1, 1)
        jours = [premier + timedelta(days=i) for i in range(366)]
        ancres = [date(2029, 1, 1), date(2030, 1, 3)]
        source = tuple(
            creneau(i * 3 + j, f"{jour} {h:02}:00", f"{jour} {h + 2:02}:00", 1 + j % 2)
            for i, jour in enumerate(jours)
            for j, h in enumerate((6, 12, 18), start=1)
        )
        plan = self.calculateur(*source).copier(jours, ancres)
        self.assertEqual(len(plan.apercus_jours), 732)
        self.assertEqual(len(plan.crees), 2196)
        self.assertEqual(plan.supprimes, ())
        self.assertEqual(plan.modifies, ())
        self.assertEqual(len(plan.portee.ecritures), 2)

    def test_invariants_sur_300_recouvrements_reproductibles(self):
        alea = Random(20261209)
        base = utc("2026-01-01")
        reference = base + timedelta(minutes=12, seconds=17)
        pas = timedelta(minutes=1)
        for essai in range(300):
            bornes = sorted(alea.sample(range(48), 12))
            initial = tuple(
                Creneau(Intervalle(base + a * pas, base + b * pas), alea.choice([1, 2, 3]), pk)
                for pk, (a, b) in enumerate(zip(bornes[::2], bornes[1::2]), start=1)
            )
            a = alea.randrange(46)
            b = alea.randrange(max(a + 1, 13), 49)
            d, f = base + a * pas, base + b * pas
            moteur = CalculateurDisponibilites(initial, STATUTS, fuseau=FUSEAU_UTC, reference=reference)
            plan = moteur.declarer(BorneCivile(d.replace(tzinfo=None)), BorneCivile(f.replace(tzinfo=None)), 2)
            with self.subTest(essai=essai):
                self.assertEqual(plan, moteur.declarer(
                    BorneCivile(d.replace(tzinfo=None)), BorneCivile(f.replace(tzinfo=None)), 2,
                ))
                self.assertTrue(all(x.intervalle.fin <= y.intervalle.debut for x, y in zip(plan.apres, plan.apres[1:])))
                ids = [c.pk for c in plan.apres if c.pk is not None]
                self.assertEqual(len(ids), len(set(ids)))
                for t in (base + i * pas for i in range(49)):
                    attendu = 2 if max(d, reference) <= t < f else next(
                        (c.statut_id for c in initial if c.intervalle.debut <= t < c.intervalle.fin), None,
                    )
                    obtenu = next((c.statut_id for c in plan.apres if c.intervalle.debut <= t < c.intervalle.fin), None)
                    self.assertEqual(obtenu, attendu)
                ids_modifies = {ancien.pk for ancien, _ in plan.modifies} | {c.pk for c in plan.supprimes}
                delta = [c for c in initial if c.pk not in ids_modifies]
                delta.extend(nouveau for _, nouveau in plan.modifies)
                delta.extend(plan.crees)
                self.assertEqual(tuple(sorted(delta, key=lambda c: c.intervalle)), plan.apres)
