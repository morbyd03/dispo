"use strict";

const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const script = readFileSync(path.join(__dirname, "../static/planning/js/recherche_dynamique.js"), "utf8");

function cible(proprietes = {}) {
    const ecoutes = new Map();
    return {
        ...proprietes,
        addEventListener(type, fonction) { ecoutes.set(type, fonction); },
        declencher(type, evenement = {}) { return ecoutes.get(type)?.(evenement); },
    };
}

function monter({matrice = false, protection = null} = {}) {
    const requetes = [];
    const recherche = cible({name: "recherche", value: "", type: "search"});
    const etat = {textContent: ""};
    const resultats = cible({
        innerHTML: "Résultats affichés",
        replaceChildren() { this.innerHTML = ""; },
        setAttribute() {},
        removeAttribute() {},
        querySelector() { return null; },
        querySelectorAll() { return []; },
        dispatchEvent(evenement) { this.declencher(evenement.type, evenement); },
    });
    const validation = {};
    const formulaire = cible({
        // Un filtre nommé "action" masque la propriété DOM formulaire.action.
        action: {value: "agent.modifier"},
        getAttribute: nom => nom === "action" ? "/agents/" : null,
        elements: Object.assign([recherche], {recherche}),
        dataset: {rechercheDynamique: "resultats"},
        hasAttribute: nom => matrice && nom === "data-recherche-matrice",
        parentElement: {querySelector: () => etat},
        querySelector: selecteur => selecteur === "[data-valider-recherche]" ? validation : null,
        querySelectorAll: () => [],
    });
    const fenetre = cible();
    const location = {
        href: "https://dispo.exemple.test/agents/",
        assign(url) { this.destination = url.href; },
    };
    const historique = [];
    let minuteur;
    runInNewContext(script, {
        document: {baseURI: location.href, getElementById: id => id === "resultats" ? resultats : null, querySelectorAll: () => [formulaire]},
        window: fenetre,
        protectionsSaisie: new Map([[resultats, protection]]),
        matchMedia: () => cible({matches: false}),
        setTimeout(action, delai) {
            assert.equal(delai, 300);
            minuteur = action;
            return action;
        },
        clearTimeout() { minuteur = null; },
        FormData: class {
            [Symbol.iterator]() { return [["recherche", recherche.value]].values(); }
        },
        fetch(url, options) {
            return new Promise((resoudre, rejeter) => requetes.push({url, options, resoudre, rejeter}));
        },
        AbortController, Event, URL, location,
        history: {pushState(_etat, _titre, url) {
            location.href = url.href;
            historique.push(url.searchParams.get("recherche"));
        }},
    });
    return {
        historique, location, resultats, requetes, etat, validation, recherche, fenetre,
        saisir(valeur) {
            recherche.value = valeur;
            recherche.declencher("input");
        },
        attendreLaFrappe() {
            assert.ok(minuteur);
            return minuteur();
        },
    };
}

function fragment(html) {
    return {ok: true, headers: new Headers({"X-Dispo-Resultats": "1"}), text: async () => html};
}

test("la temporisation regroupe les frappes et une réponse annulée ne remplace jamais la plus récente", async () => {
    const page = monter();
    assert.equal(page.validation.hidden, true);
    page.saisir("Je");
    page.saisir("Jean");
    assert.equal(page.requetes.length, 0);
    const premiere = page.attendreLaFrappe();
    assert.equal(page.requetes[0].url.searchParams.get("recherche"), "Jean");

    page.saisir("Marie");
    assert.equal(page.requetes[0].options.signal.aborted, true);
    const deuxieme = page.attendreLaFrappe();
    page.requetes[1].resoudre(fragment("Marie"));
    await deuxieme;
    page.requetes[0].resoudre(fragment("Jean"));
    await premiere;

    assert.equal(page.resultats.innerHTML, "Marie");
    assert.deepEqual(page.historique, ["Marie"]);
});

test("une erreur réseau conserve la liste, une redirection de session la vide", async () => {
    const page = monter();
    page.saisir("Marie");
    const echec = page.attendreLaFrappe();
    page.requetes[0].rejeter(new TypeError("hors ligne"));
    await echec;
    assert.equal(page.resultats.innerHTML, "Résultats affichés");
    assert.match(page.etat.textContent, /échoué/);

    page.saisir("Jean");
    const expiration = page.attendreLaFrappe();
    assert.equal(page.requetes[1].options.redirect, "manual");
    page.requetes[1].resoudre({type: "opaqueredirect", status: 0});
    await expiration;
    assert.equal(page.resultats.innerHTML, "");
    assert.equal(page.location.destination, "https://dispo.exemple.test/agents/?recherche=Jean");
});

test("le bouton précédent resynchronise le champ sans créer d’entrée d’historique", async () => {
    const page = monter();
    page.location.href = "https://dispo.exemple.test/agents/?recherche=Baron";
    page.fenetre.declencher("popstate");
    assert.equal(page.recherche.value, "Baron");
    assert.equal(page.requetes[0].url.searchParams.get("recherche"), "Baron");
    page.requetes[0].resoudre(fragment("Baron"));
    await new Promise(setImmediate);

    assert.equal(page.resultats.innerHTML, "Baron");
    assert.deepEqual(page.historique, []);
});

test("la matrice cache ses anciennes lignes pendant une recherche et après une erreur", async () => {
    const page = monter({matrice: true});
    let remplacements = 0;
    page.resultats.addEventListener("dispo:matrice-chargee", () => remplacements++);
    page.saisir("Marie");
    assert.equal(page.resultats.hidden, true);
    const echec = page.attendreLaFrappe();
    page.requetes[0].rejeter(new TypeError("hors ligne"));
    await echec;
    assert.equal(page.resultats.hidden, true);
    assert.equal(remplacements, 0);
    page.saisir("Éric");
    const succes = page.attendreLaFrappe();
    page.requetes[1].resoudre(fragment("Éric"));
    await succes;
    assert.equal(page.resultats.hidden, false);
    assert.equal(page.resultats.innerHTML, "Éric");
    assert.equal(remplacements, 1);
});


test("une décision en préparation bloque le filtrage, y compris si la réponse arrive tard", async () => {
    let aUneSaisie = false;
    let misesAJour = 0;
    const page = monter({
        protection: {modifie: () => aUneSaisie, actualiser: () => misesAJour++},
    });
    page.saisir("Marie");
    const enCours = page.attendreLaFrappe();
    aUneSaisie = true;
    page.requetes[0].resoudre(fragment("Marie"));
    await enCours;
    assert.equal(page.resultats.innerHTML, "Résultats affichés");
    assert.equal(page.recherche.value, "");
    assert.match(page.etat.textContent, /saisie a été conservée/);
    page.saisir("Paul");
    await page.attendreLaFrappe();
    assert.equal(page.requetes.length, 1);
    aUneSaisie = false;
    page.saisir("Paul");
    const termine = page.attendreLaFrappe();
    page.requetes[1].resoudre(fragment("Paul"));
    await termine;
    assert.equal(page.resultats.innerHTML, "Paul");
    assert.equal(misesAJour, 1);
});
