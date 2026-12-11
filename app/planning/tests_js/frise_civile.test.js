const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const script = readFileSync(path.join(__dirname, "../static/planning/js/frise_civile.js"), "utf8");

function simuler() {
    function cibleEvenements() {
        const ecoutes = new Map();
        return {
            addEventListener: (nom, action) => ecoutes.set(nom, action),
            emettre: (nom, details = {}) => ecoutes.get(nom)?.(details),
        };
    }

    const rectangle = {left: 100, bottom: 285, top: 255, width: 100};
    const espace = {getBoundingClientRect: () => ({top: 100, bottom: 460})};
    function segment(editeur) {
        return {
            ...cibleEvenements(),
            getBoundingClientRect: () => rectangle,
            closest: () => espace,
            hasAttribute: nom => editeur && nom === "data-editeur-fragment",
            getAttribute: () => "Horaires du créneau",
            removeAttribute() {},
        };
    }

    const editeur = segment(true), autre = segment(false);
    const panneau = cibleEvenements(), window = cibleEvenements();
    const classes = new Set(), delais = new Map();
    const bulle = {
        ...cibleEvenements(), hidden: true, offsetWidth: 100, offsetHeight: 40, style: {},
        classList: {toggle: (nom, present) => present ? classes.add(nom) : classes.delete(nom)},
        setAttribute() {},
    };
    const document = {
        ...cibleEvenements(),
        activeElement: null,
        body: {append() {}},
        documentElement: {clientWidth: 800, clientHeight: 500},
        querySelectorAll: () => [editeur, autre],
        querySelector: () => panneau,
        createElement: () => bulle,
        fonts: {ready: {then() {}}},
    };
    let compteur = 0;
    runInNewContext(script, {
        document, window, ResizeObserver: class {observe() {}},
        setTimeout(action) { delais.set(++compteur, action); return compteur; },
        clearTimeout: id => delais.delete(id),
    });
    function avancer() {
        for (const [id, action] of delais) {
            delais.delete(id);
            action();
        }
    }

    return {editeur, autre, panneau, window, document, bulle, classes, avancer, rectangle};
}

test("l’éditeur ferme la bulle au départ du pointeur même si le créneau garde le focus", () => {
    const {editeur, panneau, document, bulle, classes} = simuler();
    document.activeElement = editeur;
    editeur.emettre("mouseenter");
    assert.equal(bulle.hidden, false);
    assert.ok(classes.has("frise-infobulle-editeur"));
    editeur.emettre("mouseleave");
    assert.equal(bulle.hidden, true);

    editeur.emettre("focus");
    panneau.emettre("mouseenter");
    assert.equal(bulle.hidden, true);
});

test("l’éditeur préserve le focus clavier et ferme la bulle au défilement, à la sélection ou au départ de la page", () => {
    const {editeur, document, window, bulle, rectangle} = simuler();
    editeur.emettre("focus");
    document.emettre("scroll");
    assert.equal(bulle.hidden, false);
    rectangle.top = 75;
    rectangle.bottom = 95;
    document.emettre("scroll");
    assert.equal(bulle.hidden, true);

    rectangle.top = 255;
    rectangle.bottom = 285;
    for (const fermer of [
        () => editeur.emettre("blur"),
        () => document.emettre("keydown", {key: "Escape"}),
        () => document.emettre("calendrier:fragment-selectionne", {target: editeur}),
        () => window.emettre("pagehide"),
    ]) {
        editeur.emettre("focus");
        assert.equal(bulle.hidden, false);
        fermer();
        assert.equal(bulle.hidden, true);
    }
    editeur.emettre("mouseenter");
    document.emettre("scroll");
    assert.equal(bulle.hidden, true);
});

test("la bulle reste survolable et le focus reste prioritaire hors de l’éditeur", () => {
    const {autre, document, bulle, classes, avancer} = simuler();
    autre.emettre("mouseenter");
    assert.ok(!classes.has("frise-infobulle-editeur"));
    autre.emettre("mouseleave");
    bulle.emettre("mouseenter");
    avancer();
    assert.equal(bulle.hidden, false);
    bulle.emettre("mouseleave");
    avancer();
    assert.equal(bulle.hidden, true);

    document.activeElement = autre;
    autre.emettre("focus");
    autre.emettre("mouseleave");
    avancer();
    assert.equal(bulle.hidden, false);
});
