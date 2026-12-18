const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const lire = nom => readFileSync(path.join(__dirname, "../static/planning/js", nom), "utf8");
const initialisation = lire("navigation_init.js");
const script = lire("navigation.js");

function ouvrir({largeur = 1440, memorise = null, stockage = true, souris = true} = {}) {
    const actions = () => {
        const liste = new Map();
        return {liste, addEventListener: (nom, action) => liste.set(nom, action)};
    };
    let valeur = memorise;
    const seuil = {...actions(), matches: largeur >= 1100};
    const minuteries = new Map();
    let numero = 0;
    const etat = {survol: false, focus: null, rappels: 0};
    const texte = {textContent: ""};
    const attributs = {};
    const barre = {
        ...actions(),
        contains: element => Boolean(element?.interne),
        matches: () => etat.survol,
        querySelector: () => etat.focus?.interne && etat.focus.clavier ? etat.focus : null,
    };
    const commande = {
        ...actions(), hidden: true, title: "",
        closest: () => barre,
        querySelector: () => texte,
        setAttribute: (nom, contenu) => { attributs[nom] = contenu; },
    };
    const racine = {
        dataset: {},
        toggleAttribute: (nom, present) => { racine[nom] = present; },
    };
    const document = {
        ...actions(), documentElement: racine,
        getElementById: () => null,
        querySelector: selecteur => selecteur === ".dispo-replier" ? commande : null,
        get activeElement() { return etat.focus; },
    };
    const window = actions();
    const contexte = {
        document, window,
        localStorage: {
            getItem: () => { if (!stockage) throw Error("indisponible"); return valeur; },
            setItem: (cle, contenu) => { if (!stockage) throw Error("indisponible"); valeur = contenu; },
        },
        matchMedia: requete => requete.includes("min-width") ? seuil : {matches: souris},
        setTimeout: (action, delai) => { minuteries.set(++numero, {action, delai}); return numero; },
        clearTimeout: id => minuteries.delete(id),
    };
    runInNewContext(initialisation, contexte);
    const avantAffichage = racine.dataset.navigationCompacte === "true";
    runInNewContext(script, contexte);
    const emettre = (cible, nom, evenement = {}) => cible.liste.get(nom)(evenement);
    return {
        etat, attributs, minuteries, avantAffichage,
        lu: () => ({
            compacte: racine.dataset.navigationCompacte === "true",
            temporaire: racine["data-navigation-temporaire"], libelle: texte.textContent,
        }),
        memorise: () => valeur,
        cliquer: () => emettre(commande, "click"),
        redimensionner: nouvelle => { seuil.matches = nouvelle >= 1100; emettre(seuil, "change"); },
        entrer: (pointerType = "mouse") => { etat.survol = true; emettre(barre, "pointerenter", {pointerType}); },
        sortir: (pointerType = "mouse") => { etat.survol = false; emettre(barre, "pointerleave", {pointerType}); },
        ecouler: () => { for (const [id, {action}] of [...minuteries]) { minuteries.delete(id); action(); } },
        focaliser: (clavier = true) => {
            etat.focus = {interne: true, clavier, matches: () => clavier,
                scrollIntoView: () => { etat.rappels += 1; }};
            emettre(barre, "focusin", {target: etat.focus});
        },
        quitterFocus: () => { etat.focus = null; emettre(barre, "focusout", {relatedTarget: null}); },
        echap: () => {
            let annule = false;
            emettre(document, "keydown", {key: "Escape", defaultPrevented: false, preventDefault: () => { annule = true; }});
            return annule;
        },
        quitterPage: () => emettre(window, "pagehide"),
    };
}

test("le repli est automatique sous 1 100 px dès le premier affichage et suit la largeur", () => {
    for (const [largeur, compacte] of [[1100, false], [1099, true]]) {
        const page = ouvrir({largeur});
        assert.equal(page.avantAffichage, compacte);
        assert.equal(page.lu().compacte, compacte);
    }
    const page = ouvrir({largeur: 1440});
    page.redimensionner(1024);
    assert.equal(page.lu().compacte, true);
    page.redimensionner(1440);
    assert.equal(page.lu().compacte, false);
    assert.equal(page.memorise(), null);
});

test("le choix manuel est prioritaire dans les deux sens et reste mémorisé", () => {
    for (const [memorise, largeur] of [["false", 1024], ["true", 1440]]) {
        const page = ouvrir({memorise, largeur});
        assert.equal(page.avantAffichage, memorise === "true");
        assert.equal(page.lu().compacte, memorise === "true");
        page.redimensionner(largeur === 1024 ? 1440 : 1024);
        assert.equal(page.lu().compacte, memorise === "true");
    }
    const page = ouvrir({largeur: 1024});
    page.cliquer();
    assert.equal(page.memorise(), "false");
    assert.deepEqual(page.lu(), {compacte: false, temporaire: false, libelle: "Réduire le menu"});
    page.cliquer();
    assert.equal(page.memorise(), "true");
});

test("le survol déploie temporairement et se referme après 350 ms", () => {
    const page = ouvrir({largeur: 1024});
    assert.equal(page.attributs["aria-expanded"], "false");
    page.entrer();
    assert.deepEqual(page.lu(), {compacte: false, temporaire: true, libelle: "Maintenir le menu ouvert"});
    assert.equal(page.attributs["aria-expanded"], "true");
    page.sortir();
    assert.equal(page.lu().temporaire, true);
    assert.deepEqual([...page.minuteries.values()].map(m => m.delai), [350]);
    page.entrer();
    page.ecouler();
    assert.equal(page.lu().temporaire, true);
    page.sortir();
    page.ecouler();
    assert.deepEqual(page.lu(), {compacte: true, temporaire: false, libelle: "Déployer le menu"});
    assert.equal(page.memorise(), null);

    page.entrer();
    page.cliquer();
    assert.deepEqual(page.lu(), {compacte: false, temporaire: false, libelle: "Réduire le menu"});
    assert.equal(page.memorise(), "false");
});

test("le toucher ne déploie pas le menu", () => {
    const tactile = ouvrir({largeur: 1024, souris: false});
    tactile.entrer("touch");
    tactile.focaliser(false);
    assert.equal(tactile.lu().temporaire, false);
    tactile.entrer("mouse");
    assert.equal(tactile.lu().temporaire, false);
    const hybride = ouvrir({largeur: 1024});
    hybride.entrer("touch");
    assert.equal(hybride.lu().temporaire, false);
});

test("le clavier ouvre le menu, Échap le referme et garde le focus à l’écran", () => {
    const page = ouvrir({largeur: 1024});
    page.focaliser();
    assert.equal(page.lu().temporaire, true);
    page.entrer();
    page.sortir();
    assert.equal(page.minuteries.size, 0);
    assert.equal(page.echap(), true);
    assert.equal(page.lu().compacte, true);
    assert.ok(page.etat.focus);
    assert.equal(page.etat.rappels, 1);
    assert.equal(page.echap(), false);

    page.focaliser();
    page.quitterFocus();
    assert.equal(page.lu().temporaire, false);
    assert.equal(page.etat.rappels, 1);
});

test("le menu reste utilisable sans stockage et se referme en quittant la page", () => {
    const page = ouvrir({largeur: 1024, stockage: false});
    assert.equal(page.lu().compacte, true);
    page.entrer();
    page.quitterPage();
    assert.equal(page.lu().temporaire, false);
    page.cliquer();
    assert.equal(page.lu().compacte, false);
});
