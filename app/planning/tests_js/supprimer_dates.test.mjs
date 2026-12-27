import assert from "node:assert/strict";
import test from "node:test";

import {libelleSuppression} from "../static/planning/js/supprimer_dates.mjs";
import {monterConfirmationCollective} from "../static/planning/js/parcours_collectif.mjs";

test("compteur de la suppression", () => {
    assert.equal(libelleSuppression(0), "Aucune date");
    assert.equal(libelleSuppression(1), "1 date à vider");
    assert.equal(libelleSuppression(12), "12 dates à vider");
});

test("module commun d'aperçu et de confirmation exporté", () => {
    assert.equal(typeof monterConfirmationCollective, "function");
});
