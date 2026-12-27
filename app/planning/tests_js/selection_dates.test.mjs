import assert from "node:assert/strict";
import test from "node:test";

import {
    BALAYAGE, appliquerPlage, axeDuGeste, basculer, basculerSemaine, dansBornes, decalerIso, decalerMois, intentionDepuis, joursEntre,
    libelleNombre, lundiDe, pasDuBalayage, raisonIndisponible,
} from "../static/planning/js/selection_dates.mjs";

const toujours = () => true;
const trie = selection => [...selection].sort();

test("calendrier civil : jours, mois, semaines ISO et année bissextile", () => {
    assert.deepEqual(joursEntre("2028-02-27", "2028-03-01"), ["2028-02-27", "2028-02-28", "2028-02-29", "2028-03-01"]);
    assert.deepEqual(joursEntre("2027-01-02", "2026-12-31"), ["2026-12-31", "2027-01-01", "2027-01-02"]);
    assert.equal(decalerIso("2027-03-27", 2), "2027-03-29");
    assert.equal(decalerMois("2026-12", 1), "2027-01");
    assert.equal(decalerMois("2027-01", -13), "2025-12");
    assert.equal(lundiDe("2027-01-03"), "2026-12-28");
    assert.equal(lundiDe("2027-01-04"), "2027-01-04");
});

test("clic simple : sélection, désélection et date non sélectionnable", () => {
    const pair = iso => Number(iso.slice(8)) % 2 === 0;
    let selection = basculer(new Set(), "2027-01-04", pair);
    assert.deepEqual(trie(selection), ["2027-01-04"]);
    selection = basculer(selection, "2027-01-05", pair);
    assert.deepEqual(trie(selection), ["2027-01-04"]);
    assert.deepEqual(trie(basculer(selection, "2027-01-04", pair)), []);
});

test("glissement : toutes les dates entre les extrémités, intention de la première case", () => {
    const base = new Set(["2027-01-10", "2027-02-01"]);
    assert.equal(intentionDepuis(base, "2027-01-04"), true);
    const ajout = appliquerPlage(base, "2027-01-04", "2027-01-07", true, toujours);
    assert.deepEqual(trie(ajout), ["2027-01-04", "2027-01-05", "2027-01-06", "2027-01-07", "2027-01-10", "2027-02-01"]);
    // Revenir en arrière réduit la période sans toucher aux sélections préexistantes.
    const reduit = appliquerPlage(base, "2027-01-04", "2027-01-05", true, toujours);
    assert.deepEqual(trie(reduit), ["2027-01-04", "2027-01-05", "2027-01-10", "2027-02-01"]);
    // Geste commencé sur une date sélectionnée : désélection de la période.
    assert.equal(intentionDepuis(ajout, "2027-01-05"), false);
    const retrait = appliquerPlage(ajout, "2027-01-05", "2027-01-11", false, toujours);
    assert.deepEqual(trie(retrait), ["2027-01-04", "2027-02-01"]);
    // Le geste peut remonter dans le temps.
    assert.deepEqual(trie(appliquerPlage(new Set(), "2027-01-03", "2027-01-01", true, toujours)),
        ["2027-01-01", "2027-01-02", "2027-01-03"]);
});

test("période sur plusieurs mois et années, contraintes de bornes respectées", () => {
    const bornes = {debut: "2027-01-04", fin: null};
    const selectionnable = iso => dansBornes(iso, bornes);
    const selection = appliquerPlage(new Set(), "2026-12-30", "2027-01-06", true, selectionnable);
    assert.deepEqual(trie(selection), ["2027-01-04", "2027-01-05", "2027-01-06"]);
    assert.equal(appliquerPlage(new Set(), "2027-12-01", "2028-03-01", true, toujours).size, 92);
    assert.equal(dansBornes("2027-01-03", {debut: null, fin: "2027-01-03"}), true);
    assert.equal(dansBornes("2027-01-04", {debut: null, fin: "2027-01-03"}), false);
});

test("semaine ISO : sélection des sept jours puis désélection", () => {
    const lundi = "2026-12-28";
    let selection = basculerSemaine(new Set(["2026-12-29"]), lundi, toujours);
    assert.deepEqual(trie(selection), joursEntre(lundi, "2027-01-03"));
    selection = basculerSemaine(selection, lundi, toujours);
    assert.deepEqual(trie(selection), []);
    // Seuls les jours sélectionnables sont ajoutés ; la semaine est alors considérée complète.
    const demain = iso => iso >= "2027-01-01";
    selection = basculerSemaine(new Set(), lundi, demain);
    assert.deepEqual(trie(selection), ["2027-01-01", "2027-01-02", "2027-01-03"]);
    assert.deepEqual(trie(basculerSemaine(selection, lundi, demain)), []);
});

test("libellés de comptage et raisons", () => {
    assert.equal(libelleNombre(0), "Aucune date sélectionnée");
    assert.equal(libelleNombre(1), "1 date sélectionnée");
    assert.equal(libelleNombre(12), "12 dates sélectionnées");
    assert.equal(raisonIndisponible("hors_bornes", "cible", "2027-01-03", {}), "à partir de demain uniquement");
    assert.equal(raisonIndisponible("hors_bornes", "suppression", "2027-01-02", {}), "date passée");
    assert.equal(raisonIndisponible("hors_bornes", "source", "2026-12-01", {debut: "2027-01-03"}), "historique non consultable");
    assert.equal(raisonIndisponible("consultation", "source", "2026-12-01", {}), "consultation non autorisée");
});

test("balayage mobile : axe verrouillé et seuils du calendrier personnel", () => {
    assert.deepEqual(BALAYAGE, {axe: 14, seuil: 45, bord: 18});
    assert.equal(axeDuGeste(8, 3), null);
    assert.equal(axeDuGeste(20, 10), "horizontal");
    assert.equal(axeDuGeste(10, 20), "vertical");
    assert.equal(axeDuGeste(20, 15), null);
    assert.equal(axeDuGeste(2, 80, "horizontal"), "horizontal");
    assert.equal(pasDuBalayage(-60, 10, "horizontal"), 1);
    assert.equal(pasDuBalayage(60, -10, "horizontal"), -1);
    assert.equal(pasDuBalayage(-40, 0, "horizontal"), 0);
    assert.equal(pasDuBalayage(-60, 50, "horizontal"), 0);
    assert.equal(pasDuBalayage(-80, 10, "vertical"), 0);
    assert.equal(pasDuBalayage(-80, 10, null), 0);
});
