import assert from "node:assert/strict";
import test from "node:test";

import {
    ancreEnConflit, ancresEnCollision, couverturePeriodes, decalagesMotif, ecartJours, ecartsInterdits, joursCibles,
    joursPeriode, libelleCibles, motifsIncomplets, refusPeriode, rythmeMotif,
} from "../static/planning/js/copie_dates.mjs";

const trie = ensemble => [...ensemble].sort();

test("motif : origine à la première source, écarts calendaires conservés", () => {
    assert.equal(ecartJours("2027-01-04", "2027-01-09"), 5);
    assert.equal(ecartJours("2028-02-28", "2028-03-01"), 2, "année bissextile");
    // Exemple du CDC : sources 4, 5, 7 et 9, ancre 14 → 14, 15, 17 et 19.
    const decalages = decalagesMotif(["2027-01-09", "2027-01-04", "2027-01-07", "2027-01-05", "2027-01-04"]);
    assert.deepEqual(decalages, [0, 1, 3, 5]);
    assert.deepEqual(trie(joursCibles(["2027-01-14"], decalages).keys()),
        ["2027-01-14", "2027-01-15", "2027-01-17", "2027-01-19"]);
    assert.equal(joursCibles(["2027-01-14"], decalages).get("2027-01-19"), "2027-01-14");
});

test("collisions : écarts interdits entre ancres, détection et ancre en cause", () => {
    const ecarts = ecartsInterdits(decalagesMotif(["2027-01-04", "2027-01-05", "2027-01-07"]));
    assert.deepEqual([...ecarts].sort((a, b) => a - b), [-3, -2, -1, 1, 2, 3]);
    const ancres = new Set(["2027-01-11"]);
    assert.equal(ancreEnConflit("2027-01-12", ancres, ecarts), "2027-01-11");
    assert.equal(ancreEnConflit("2027-01-14", ancres, ecarts), "2027-01-11");
    assert.equal(ancreEnConflit("2027-01-15", ancres, ecarts), null, "occurrences jointives sans superposition");
    assert.equal(ancreEnConflit("2027-01-11", ancres, ecarts), null, "une ancre ne se heurte pas à elle-même");
    // Motif d'une journée : aucune collision possible, quelle que soit la stratégie de parcours.
    const grand = new Set(Array.from({length: 40}, (_, i) => `2027-02-${String(i % 28 + 1).padStart(2, "0")}`));
    assert.equal(ancreEnConflit("2027-02-03", grand, ecartsInterdits([0])), null);
    // Parcours par les écarts lorsque les ancres sont plus nombreuses.
    assert.equal(ancreEnConflit("2027-02-03", grand, new Set([1, -1])), "2027-02-04");
    assert.deepEqual(trie(ancresEnCollision(["2027-01-11", "2027-01-13", "2027-01-25"], ecarts)), ["2027-01-11", "2027-01-13"]);
});

test("période bornée (EC bis) : rythme du motif, dernier motif incomplet, aucun dépassement", () => {
    // Exemple de l'analyse : motif de 3 jours (4 → 6 janvier), période du 11 au 24 janvier.
    const decalages = decalagesMotif(["2027-01-04", "2027-01-05", "2027-01-06"]);
    assert.equal(rythmeMotif(decalages), 3);
    const jours = joursPeriode("2027-01-11", "2027-01-24", decalages);
    assert.equal(jours.size, 14, "toute la période, rien au-delà");
    assert.ok(!jours.has("2027-01-25"));
    assert.deepEqual([...new Set(jours.values())], ["2027-01-11", "2027-01-14", "2027-01-17", "2027-01-20", "2027-01-23"]);
    assert.deepEqual(motifsIncomplets([{debut: "2027-01-11", fin: "2027-01-24"}], decalages), ["2027-01-23"]);
    // Période multiple du rythme : aucun motif incomplet.
    assert.deepEqual(motifsIncomplets([{debut: "2027-01-11", fin: "2027-01-22"}], decalages), []);
});

test("période bornée : motif discontinu, écarts conservés, sans arrondi à la semaine", () => {
    // Sources lundi, mercredi et vendredi : étendue de 5 jours, répétée tous les 5 jours.
    const decalages = decalagesMotif(["2027-01-04", "2027-01-06", "2027-01-08"]);
    assert.equal(rythmeMotif(decalages), 5);
    const jours = joursPeriode("2027-01-11", "2027-01-23", decalages);
    assert.deepEqual([...jours.keys()].sort(),
        ["2027-01-11", "2027-01-13", "2027-01-15", "2027-01-16", "2027-01-18", "2027-01-20", "2027-01-21", "2027-01-23"]);
    assert.equal(jours.get("2027-01-23"), "2027-01-21", "dernier motif tronqué après sa deuxième journée");
    // Période plus courte que le motif : seules les journées incluses.
    assert.deepEqual([...joursPeriode("2027-01-11", "2027-01-12", decalages).keys()], ["2027-01-11"]);
});

test("période bornée : collisions refusées explicitement", () => {
    const decalages = decalagesMotif(["2027-01-04", "2027-01-05"]);
    const periodes = [{debut: "2027-01-11", fin: "2027-01-17"}];
    assert.equal(couverturePeriodes(periodes, decalages).size, 7);
    assert.deepEqual(refusPeriode("2027-01-17", "2027-01-20", periodes, new Map()), {periode: periodes[0]});
    assert.equal(refusPeriode("2027-01-18", "2027-01-20", periodes, new Map()), null, "périodes adjacentes admises");
    const manuelles = joursCibles(["2027-01-20"], decalages);
    assert.deepEqual(refusPeriode("2027-01-18", "2027-01-21", periodes, manuelles), {ancre: "2027-01-20"});
    assert.equal(refusPeriode("2027-01-18", "2027-01-19", periodes, manuelles), null);
});

test("compteur des cibles", () => {
    assert.equal(libelleCibles(0, 3), "Aucune copie");
    assert.equal(libelleCibles(1, 1), "1 copie · 1 journée cible");
    assert.equal(libelleCibles(2, 3), "2 copies · 6 journées cibles");
    assert.equal(libelleCibles(2, 0), "2 copies");
    assert.equal(libelleCibles(0, 3, {periodes: 1, journeesPeriodes: 14}), "1 période · 14 journées cibles");
    assert.equal(libelleCibles(1, 3, {periodes: 2, journeesPeriodes: 10}), "1 copie · 2 périodes · 13 journées cibles");
});
