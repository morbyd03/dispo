import assert from "node:assert/strict";
import test from "node:test";

import {appliquerPlage} from "../static/planning/js/selection_dates.mjs";
import {
    ancreEnConflit, ancresEnCollision, decalagesMotif, ecartJours, ecartsInterdits, joursCibles, libelleCibles,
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

test("ancres par période : contrainte progressive, retrait toujours possible", () => {
    const ecarts = ecartsInterdits(decalagesMotif(["2027-01-04", "2027-01-05"]));
    const admissible = (iso, courant) => !ancreEnConflit(iso, courant, ecarts);
    // Glisser du 11 au 16 avec un motif de deux jours : une ancre sur deux est retenue.
    const ajout = appliquerPlage(new Set(), "2027-01-11", "2027-01-16", true, admissible);
    assert.deepEqual(trie(ajout), ["2027-01-11", "2027-01-13", "2027-01-15"]);
    const retrait = appliquerPlage(ajout, "2027-01-11", "2027-01-13", false, () => true);
    assert.deepEqual(trie(retrait), ["2027-01-15"]);
});

test("compteur des cibles", () => {
    assert.equal(libelleCibles(0, 3), "Aucune copie");
    assert.equal(libelleCibles(1, 1), "1 copie · 1 journée cible");
    assert.equal(libelleCibles(2, 3), "2 copies · 6 journées cibles");
    assert.equal(libelleCibles(2, 0), "2 copies");
});
