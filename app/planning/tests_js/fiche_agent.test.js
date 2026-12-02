"use strict";

const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const script = readFileSync(path.join(__dirname, "../static/planning/js/fiche_agent.js"), "utf8");

function monterFiche(...formulaires) {
    const fenetre = new EventTarget();
    fenetre.confirm = () => false;
    const document = new EventTarget();
    document.querySelector = () => null;
    document.querySelectorAll = () => [];
    const support = new EventTarget();
    support.querySelectorAll = selecteur => selecteur === "[data-annuler-edition]" ? [] : formulaires;
    const contexte = {
        window: fenetre, document, support, File,
        FormData: class {
            constructor(formulaire) { return formulaire.donnees.entries(); }
        },
    };
    runInNewContext(script + "\nprotegerModifications(support);", contexte);
    return {
        avertissement() {
            const evenement = new Event("beforeunload", {cancelable: true});
            fenetre.dispatchEvent(evenement);
            return evenement.defaultPrevented;
        },
        envoyer(formulaire) {
            const evenement = new Event("submit", {cancelable: true});
            Object.defineProperty(evenement, "target", {value: formulaire});
            document.dispatchEvent(evenement);
            return evenement.defaultPrevented;
        },
        changer() { support.dispatchEvent(new Event("input")); },
        revenir() { fenetre.dispatchEvent(new Event("pageshow")); },
    };
}

function formulaire({previsualisation = false, saisie = ""} = {}) {
    return {
        donnees: new Map([["telephone", "06"]]),
        dataset: {modifications: saisie},
        hasAttribute: nom => nom === "data-previsualisation" && previsualisation,
    };
}

test("la protection suit les changements et s’efface si la valeur initiale est rétablie", () => {
    const edition = formulaire();
    const fiche = monterFiche(edition);
    assert.equal(fiche.avertissement(), false);
    edition.donnees.set("telephone", "07");
    fiche.changer();
    assert.equal(fiche.avertissement(), true);
    edition.donnees.set("telephone", "06");
    fiche.changer();
    assert.equal(fiche.avertissement(), false);
});

test("une saisie reprise ou un aperçu reste protégé si un autre formulaire est envoyé", () => {
    for (const edition of [formulaire({previsualisation: true}), formulaire({saisie: "en-cours"})]) {
        const autre = formulaire();
        const fiche = monterFiche(edition, autre);
        assert.equal(fiche.avertissement(), true);
        assert.equal(fiche.envoyer(autre), true);
        assert.equal(fiche.avertissement(), true);
        assert.equal(fiche.envoyer(edition), false);
        assert.equal(fiche.avertissement(), false);
        fiche.revenir();
        assert.equal(fiche.avertissement(), true);
    }
});
