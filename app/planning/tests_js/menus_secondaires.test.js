"use strict";

const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const lire = nom => readFileSync(path.join(__dirname, "../static/planning/js", nom), "utf8");

function cible(proprietes = {}) {
    const ecoutes = new Map();
    return {
        ...proprietes,
        addEventListener(type, fonction) { ecoutes.set(type, fonction); },
        declencher(type, evenement = {}) { return ecoutes.get(type)?.(evenement); },
    };
}

function monterMenus() {
    const menus = ["a", "b"].map(nom => {
        const resume = {nom, focus() { document.activeElement = resume; }};
        const entree = {closest: selecteur => selecteur === ".dispo-entree-menu" ? entree : null};
        const menu = {
            resume, entree, open: false,
            matches: selecteur => selecteur === "[data-menu-secondaire]",
            contains: element => element === resume || element === entree,
            querySelector: selecteur => selecteur === "summary" ? resume : {scrollIntoView() {}},
        };
        return menu;
    });
    const document = cible({querySelectorAll: () => menus.filter(menu => menu.open), activeElement: null});
    runInNewContext(lire("menus_secondaires.js"), {document});
    return {document, menus};
}

test("un seul menu reste ouvert et un clic extérieur le ferme", () => {
    const {document, menus: [a, b]} = monterMenus();
    a.open = b.open = true;
    document.declencher("toggle", {target: b});
    assert.deepEqual([a.open, b.open], [false, true]);
    document.declencher("click", {target: {closest: () => null}});
    assert.equal(b.open, false);
});

test("Échap et le choix d'une entrée ferment le menu et rendent le focus au bouton", () => {
    const {document, menus: [a]} = monterMenus();
    a.open = true;
    let empeche = false;
    document.declencher("keydown", {key: "Escape", preventDefault() { empeche = true; }});
    assert.deepEqual([a.open, empeche, document.activeElement], [false, true, a.resume]);
    a.open = true;
    document.activeElement = a.entree;
    document.declencher("click", {target: a.entree});
    assert.deepEqual([a.open, document.activeElement], [false, a.resume]);
});

function monterFeuille() {
    const requetes = [];
    const grade = {name: "grade", value: "", type: "select-one"};
    const champs = [grade];
    const contenu = {nom: "contenu"};
    const panneau = {querySelectorAll: () => champs, querySelector: () => contenu, append(e) { this.retour = e; }};
    const zone = {append(e) { this.firstElementChild = e; }};
    const boutons = {appliquer: cible(), annuler: cible(), ouvrir: cible({dataset: {ouvrirFeuille: "filtres"}}), reinitialiser: cible()};
    const feuille = cible({
        open: false,
        showModal() { this.open = true; },
        close() { this.open = false; this.declencher("close"); },
        querySelector: selecteur => ({h2: {focus() {}}, "[data-champs-feuille]": zone, "[data-appliquer-feuille]": boutons.appliquer})[selecteur],
        querySelectorAll: () => [boutons.annuler],
    });
    const resume = {focus() { this.focalise = true; }};
    const compte = {textContent: ""};
    const entrees = [{hidden: true}];
    const menu = {
        hidden: true,
        querySelector: selecteur => ({summary: resume, "[data-compte-filtres]": compte, "[data-reinitialiser-liste]": boutons.reinitialiser})[selecteur] || null,
        querySelectorAll: selecteur => selecteur === "[data-ouvrir-feuille]" ? [boutons.ouvrir] : entrees,
    };
    const resultats = cible({
        setAttribute() {}, removeAttribute() {}, querySelector: () => null, querySelectorAll: () => [], dispatchEvent() {},
    });
    const recherche = cible({name: "recherche", value: "", type: "search"});
    const validation = {};
    const formulaire = cible({
        getAttribute: () => "/agents/", dataset: {rechercheDynamique: "resultats", menuListe: "menu"}, hasAttribute: () => false,
        elements: Object.assign([recherche, grade], {recherche, grade}), parentElement: {querySelector: () => ({textContent: ""})},
        querySelector: selecteur => ({
            "[data-feuille-liste]": feuille, '[data-panneau="filtres"]': panneau, "[data-valider-recherche]": validation,
        })[selecteur] || null,
        querySelectorAll: () => [],
    });
    const location = {href: "https://dispo.exemple.test/agents/"};
    runInNewContext(lire("recherche_dynamique.js"), {
        document: {baseURI: location.href, getElementById: id => ({resultats, menu})[id], querySelectorAll: () => [formulaire]},
        window: cible(), location, history: {pushState() {}}, matchMedia: () => cible({matches: true}),
        FormData: class { *[Symbol.iterator]() { yield ["grade", grade.value]; } },
        fetch: url => { requetes.push(String(url)); return new Promise(() => {}); },
        AbortController, URL, Event, setTimeout, clearTimeout,
    });
    return {boutons, compte, entrees, feuille, formulaire, grade, menu, panneau, contenu, requetes, resume};
}

test("la feuille applique une seule fois les champs du formulaire existant", () => {
    const page = monterFeuille();
    assert.deepEqual([page.menu.hidden, page.entrees[0].hidden, page.formulaire.dataset.menuActif], [false, false, ""]);
    page.boutons.ouvrir.declencher("click");
    page.grade.value = "3";
    page.formulaire.declencher("change", {target: page.grade});
    assert.equal(page.requetes.length, 0);
    page.boutons.appliquer.declencher("click");
    assert.deepEqual(page.requetes, ["https://dispo.exemple.test/agents/?grade=3"]);
    assert.equal(page.compte.textContent, "1 actif");
    assert.equal(page.panneau.retour, page.contenu);
    assert.equal(page.resume.focalise, true);
});

test("Annuler ou Échap rend les valeurs précédentes sans requête", () => {
    const page = monterFeuille();
    for (const fermer of [() => page.boutons.annuler.declencher("click"), () => page.feuille.close()]) {
        page.boutons.ouvrir.declencher("click");
        page.grade.value = "3";
        fermer();
        assert.deepEqual([page.grade.value, page.feuille.open, page.requetes.length], ["", false, 0]);
        assert.equal(page.panneau.retour, page.contenu);
    }
});
