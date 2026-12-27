import test from "node:test";
import assert from "node:assert/strict";

import {conditionsRemplies} from "../static/planning/js/apercu_collectif.mjs";

const formulaire = champs => ({querySelectorAll: () => champs});

test("confirmation : disponible sans condition obligatoire", () => {
    assert.equal(conditionsRemplies(formulaire([])), true);
});

test("confirmation : l'accusé de décalage non coché la désactive", () => {
    const accuse = {type: "checkbox", checked: false};
    assert.equal(conditionsRemplies(formulaire([accuse])), false);
    accuse.checked = true;
    assert.equal(conditionsRemplies(formulaire([accuse])), true);
});

test("confirmation : un champ obligatoire vide la désactive", () => {
    assert.equal(conditionsRemplies(formulaire([{type: "hidden", value: ""}])), false);
    assert.equal(conditionsRemplies(formulaire([{type: "hidden", value: "x"}])), true);
});
