import assert from "node:assert/strict";
import test from "node:test";
import {decalerJour, heuresDuJour, libelleDate} from "../static/planning/js/selecteur_roues.mjs";

const inexistantes = (jour, fuseau = "Europe/Paris") => heuresDuJour(jour, fuseau).filter(h => h.inexistante).map(h => h.h);
const repetees = (jour, fuseau = "Europe/Paris") => heuresDuJour(jour, fuseau).filter(h => h.repetee).map(h => h.h);

test("une journée ordinaire compte 24 heures sans saut ni répétition", () => {
    const heures = heuresDuJour("2026-12-24", "Europe/Paris");
    assert.deepEqual(heures.map(h => h.h), Array.from({length: 24}, (_, h) => h));
    assert.deepEqual(inexistantes("2026-12-24"), []);
    assert.deepEqual(repetees("2026-12-24"), []);
});

test("le passage à l’heure d’été rend 02 inexistante et celui d’hiver répète 02", () => {
    assert.deepEqual(inexistantes("2027-03-28"), [2]);
    assert.deepEqual(repetees("2027-03-28"), []);
    assert.deepEqual(repetees("2026-10-25"), [2]);
    assert.deepEqual(inexistantes("2026-10-25"), []);
    // Les veilles et lendemains restent ordinaires.
    for (const jour of ["2027-03-27", "2027-03-29", "2026-10-24", "2026-10-26"]) {
        assert.deepEqual([inexistantes(jour), repetees(jour)], [[], []], jour);
    }
});

test("les heures civiles suivent le fuseau de l’installation", () => {
    assert.deepEqual(inexistantes("2027-03-14", "America/New_York"), [2]);
    assert.deepEqual(repetees("2026-11-01", "America/New_York"), [1]);
    assert.deepEqual(inexistantes("2027-03-28", "UTC"), []);
});

test("les libellés de date nomment aujourd’hui, demain et l’année si elle change", () => {
    assert.equal(libelleDate("2026-12-20", "2026-12-20"), "Aujourd’hui");
    assert.equal(libelleDate("2026-12-21", "2026-12-20"), "Demain");
    assert.equal(libelleDate("2026-12-24", "2026-12-20"), "jeu. 24 déc.");
    assert.equal(libelleDate("2027-01-15", "2026-12-20"), "ven. 15 janv. 2027");
});

test("le décalage de jour traverse mois, années bissextiles et refuse les années hors bornes", () => {
    assert.equal(decalerJour("2026-12-31", 1), "2027-01-01");
    assert.equal(decalerJour("2028-02-28", 1), "2028-02-29");
    assert.equal(decalerJour("2026-03-28", 1), "2026-03-29");
    assert.equal(decalerJour("9999-12-31", 1), null);
    assert.equal(decalerJour("0001-01-01", -1), null);
});
