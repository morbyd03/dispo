const assert = require("node:assert/strict");
const test = require("node:test");
const {deplacerMatrice, afficherOrdreMatrice, cibleGlissement} = require("../static/planning/js/ordre_matrices.js");

test("déplace des colonnes dans leur catégorie et les catégories entières", () => {
    const ordre = [["a", ["1", "2"]], ["b", ["3"]]];
    assert.equal(deplacerMatrice(ordre, "a", "1", "3"), false);
    assert.equal(deplacerMatrice(ordre, "a", "1", "2"), true);
    assert.equal(deplacerMatrice(ordre, "a", null, "b"), true);
    assert.deepEqual(ordre, [["b", ["3"]], ["a", ["2", "1"]]]);
});

test("repositionne les cellules et conserve les nœuds, le contrôle et les colonnes fixes", () => {
    function cellule(id, modification = false) {
        const element = {dataset: {ordreColonne: id}, modification};
        element.matches = selecteur => Boolean(id && selecteur === "[data-ordre-colonne]");
        return element;
    }
    const nombre = cellule(null);
    const a = cellule("a", true);
    const b = cellule("b");
    const archive = cellule(null);
    const elements = [nombre, a, b, archive];
    const ligne = {
        children: elements,
        insertBefore(element, borne) {
            elements.splice(elements.indexOf(element), 1);
            elements.splice(elements.indexOf(borne), 0, element);
        },
    };
    b.nextElementSibling = archive;
    afficherOrdreMatrice({children: [], rows: [ligne]}, [["catégorie", ["b", "a"]]]);
    assert.deepEqual(elements, [nombre, b, a, archive]);
    assert.equal(elements[2].modification, true);
});

test("indique le bord d’insertion réellement utilisé de chaque côté de la source", () => {
    const entete = (left, right) => ({getBoundingClientRect: () => ({left, right})});
    const a = entete(20, 120);
    const b = entete(120, 220);
    const c = entete(220, 320);
    const candidats = [a, b, c];
    const cadre = {left: 80, right: 280};

    assert.deepEqual(cibleGlissement(candidats, b, 90, cadre), {entete: a, bord: 80});
    assert.equal(cibleGlissement(candidats, b, 160, cadre), null);
    assert.deepEqual(cibleGlissement(candidats, b, 240, cadre), {entete: c, bord: 280});
});

test("recalcule le repère à partir de la position courante après un défilement", () => {
    let scroll = 0;
    const entete = (left, right) => ({getBoundingClientRect: () => ({left: left - scroll, right: right - scroll})});
    const a = entete(0, 100);
    const b = entete(100, 200);
    const c = entete(200, 300);
    const candidats = [a, b, c];
    const cadre = {left: 0, right: 175};

    assert.deepEqual(cibleGlissement(candidats, a, 170, cadre), {entete: b, bord: 175});
    scroll = 50;
    assert.deepEqual(cibleGlissement(candidats, a, 170, cadre), {entete: c, bord: 175});
});
