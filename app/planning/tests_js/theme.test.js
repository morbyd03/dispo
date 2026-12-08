const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const script = fs.readFileSync(path.join(__dirname, "../static/planning/js/theme.js"), "utf8");

function ouvrirPage(valeurInitiale, stockageDisponible = true) {
    let valeur = valeurInitiale;
    const localStorage = {
        getItem: () => {
            if (!stockageDisponible) throw Error("Stockage indisponible");
            return valeur;
        },
        setItem: (cle, nouvelleValeur) => {
            if (!stockageDisponible) throw Error("Stockage indisponible");
            valeur = nouvelleValeur;
        },
        removeItem: () => { valeur = null; },
    };
    const racine = {dataset: {}};
    const selecteurs = Array.from({length: 2}, () => {
        const conteneur = {hidden: true};
        return Object.assign(new EventTarget(), {closest: () => conteneur, conteneur});
    });
    const window = new EventTarget();
    const document = Object.assign(new EventTarget(), {
        documentElement: racine,
        querySelectorAll: () => selecteurs,
    });
    vm.runInNewContext(script, {document, window, localStorage});
    assert.equal(racine.dataset.theme, ["light", "dark"].includes(valeurInitiale) && stockageDisponible
        ? valeurInitiale : "system");
    document.dispatchEvent(new Event("DOMContentLoaded"));
    return {
        theme: () => racine.dataset.theme,
        selecteurs,
        lireStockage: () => valeur,
        choisir(mode) {
            selecteurs[0].value = mode;
            selecteurs[0].dispatchEvent(new Event("change"));
        },
        modifierDepuisUnAutreOnglet(mode, cle = "dispo-theme") {
            valeur = mode;
            const evenement = Object.assign(new Event("storage"), {storageArea: localStorage, key: cle});
            window.dispatchEvent(evenement);
        },
    };
}

test("reprend le thème existant et synchronise les deux sélecteurs", () => {
    const page = ouvrirPage("dark");
    assert.ok(page.selecteurs.every(({value, conteneur}) => value === "dark" && !conteneur.hidden));
    page.choisir("light");
    assert.equal(page.lireStockage(), "light");
    assert.equal(page.selecteurs[1].value, "light");
    page.choisir("system");
    assert.equal(page.theme(), "system");
    assert.equal(page.lireStockage(), null);
});

test("suit le stockage des autres onglets et revient au système pour une valeur inconnue", () => {
    const page = ouvrirPage("ancien-format");
    page.modifierDepuisUnAutreOnglet("dark");
    assert.equal(page.theme(), "dark");
    page.modifierDepuisUnAutreOnglet(null, null);
    assert.equal(page.theme(), "system");
    assert.equal(page.selecteurs[0].value, "system");
});

test("le choix reste utilisable pendant la page si le stockage est bloqué", () => {
    const page = ouvrirPage(null, false);
    page.choisir("dark");
    assert.equal(page.theme(), "dark");
    assert.equal(page.lireStockage(), null);
});
