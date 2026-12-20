const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const script = readFileSync(path.join(__dirname, "../static/planning/js/calendrier_personnel.js"), "utf8");
const commandesBasses = ["rond", "libelle", "fleche-precedente", "fleche-suivante"];

function simulerJour(formatMobile) {
    const mediaActions = new Map(), fenetreActions = new Map();
    const replis = [];
    const urlSemaine = "/?date=2026-10-25&vue=semaine&agent=42";
    const media = {
        matches: formatMobile,
        addEventListener: (nom, action) => mediaActions.set(nom, action),
    };
    runInNewContext(script, {
        document: {getElementById: id => id === "calendrier-page" ? {dataset: {urlSemaine}, querySelector: () => null} : null},
        window: {
            matchMedia: () => media,
            addEventListener: (nom, action) => fenetreActions.set(nom, action),
            location: {replace: adresse => replis.push(adresse)},
        },
    });
    return {media, mediaActions, fenetreActions, replis, urlSemaine};
}

test("un lien Jour ouvert au format ordinateur est remplacé par la semaine correspondante", () => {
    const {mediaActions, fenetreActions, replis, urlSemaine} = simulerJour(false);
    assert.deepEqual(replis, [urlSemaine]);
    fenetreActions.get("pageshow")();
    mediaActions.get("change")();
    assert.deepEqual(replis, [urlSemaine]);
});

test("Jour est conservé au format mobile et bascule une seule fois après agrandissement", () => {
    const {media, mediaActions, replis, urlSemaine} = simulerJour(true);
    assert.deepEqual(replis, []);
    media.matches = false;
    mediaActions.get("change")();
    assert.deepEqual(replis, [urlSemaine]);
    media.matches = true;
    mediaActions.get("change")();
    assert.deepEqual(replis, [urlSemaine]);
});

function simulerGestes(vueActive = "semaine", autoriser = () => true) {
    const actions = new Map(), destinations = [];
    const liens = ["jour", "semaine", "mois"].map(vue => ({
        dataset: {lienVue: vue}, href: `/?date=2026-10-25&vue=${vue}&agent=42`,
    }));
    const options = {open: false, addEventListener() {}};
    // Barre temporelle C6.4c : vue active, liens de vue (sélecteur ou menu) et menu « … ».
    const barre = {
        dataset: {vueActive},
        contains: cible => commandesBasses.includes(cible.zone) || ["formulaire-date", "menu"].includes(cible.zone),
        querySelectorAll: () => liens, getBoundingClientRect: () => ({height: 107}),
        querySelector: selecteur => selecteur === ".calendrier-options" ? options : {href: selecteur},
    };
    const page = {
        dataset: {}, style: {removeProperty() {}, setProperty() {}}, classList: {add() {}, toggle() {}, contains: () => true},
        querySelector: selecteur => selecteur === ".calendrier-barre-temporelle" ? barre : null,
    };
    const mini = {hidden: true};
    const entete = {querySelector: () => null};
    let dialogue = false;
    runInNewContext(script, {
        document: {
            getElementById: id => id === "calendrier-page" ? page : mini,
            querySelector: selecteur => selecteur === ".dispo-entete" ? entete : selecteur === "[data-puce-agent]" ? null : dialogue,
            documentElement: {clientWidth: 390},
            dispatchEvent: autoriser,
            addEventListener: (nom, action) => actions.set(nom, action),
        },
        window: {
            addEventListener() {},
            matchMedia: () => ({matches: true, addEventListener() {}}),
            location: {assign: adresse => destinations.push(adresse)},
        },
        CustomEvent, ResizeObserver: class { observe() {} },
        performance: {now: () => 100},
    });
    function emettre(nom, zone, donnees) {
        const target = {
            zone,
            closest: selecteur => (
                (["bouton", "menu", "libelle", "formulaire-date"].includes(zone) && selecteur.startsWith("button")) ||
                (zone === "menu" && selecteur === ".calendrier-options") ||
                (zone === "formulaire-date" && selecteur === "form") ||
                (zone === "navigation-principale" && selecteur.includes(".dispo-barre-mobile")) ||
                (["surface", "numero"].includes(zone) && selecteur.includes("[data-geste-periode]")) ||
                ((zone === "en-tete" || commandesBasses.includes(zone)) && selecteur.includes("[data-geste-vue]"))
            ),
        };
        let annule = false;
        actions.get(nom)({
            target, cancelable: true, preventDefault() { annule = true; }, stopImmediatePropagation() {}, ...donnees,
        });
        return annule;
    }
    const doigt = (clientX, clientY, identifier = 1) => ({clientX, clientY, identifier});
    const debut = (zone, x = 180, y = 100) => emettre("touchstart", zone, {touches: [doigt(x, y)]});
    const bouger = (zone, x, y) => emettre("touchmove", zone, {touches: [doigt(x, y)]});
    const fin = (zone, x, y) => emettre("touchend", zone, {touches: [], changedTouches: [doigt(x, y)]});
    const clic = (zone, detail = 1, pointerType) => emettre("click", zone, {detail, pointerType});
    return {destinations, debut, bouger, fin, clic, emettre, doigt, mini, options,
        ouvrirDialogue: () => { dialogue = true; }};
}

test("un balayage horizontal conserve son mode d’origine et neutralise le clic sur une semaine ISO", () => {
    const {debut, bouger, fin, clic, destinations} = simulerGestes();
    debut("numero");
    assert.equal(bouger("en-tete", 104, 106), true);
    fin("en-tete", 80, 107);
    assert.deepEqual(destinations, ['[data-pas-periode="1"]']);
    assert.equal(clic("numero"), true);
    assert.equal(clic("numero", 0), false);
    debut("numero");
    fin("numero", 180, 100);
    assert.equal(clic("numero"), false);
});

test("l’en-tête change de vue sans changer d’ancre ni boucler aux extrémités", () => {
    const {debut, fin, destinations} = simulerGestes("mois");
    debut("en-tete");
    fin("surface", 90, 101);
    assert.deepEqual(destinations, []);
    debut("en-tete");
    fin("surface", 255, 104);
    assert.deepEqual(destinations, ["/?date=2026-10-25&vue=semaine&agent=42"]);
});

test("les quatre types de commandes basses permettent le balayage et gardent l’appui simple", () => {
    for (const zone of commandesBasses) {
        const {destinations, debut, bouger, fin, clic} = simulerGestes();
        debut(zone);
        assert.equal(bouger(zone, 105, 106), true, zone);
        assert.equal(fin(zone, 90, 106), true, zone);
        assert.deepEqual(destinations, ["/?date=2026-10-25&vue=mois&agent=42"], zone);
        assert.equal(clic(zone), true, zone);
        assert.equal(clic(zone, 0, "touch"), true, zone);
        assert.equal(clic(zone, 0), false, zone);
        debut(zone);
        assert.equal(fin(zone, 183, 101), false, zone);
        assert.equal(clic(zone), false, zone);
        assert.equal(destinations.length, 1, zone);
    }
});

test("en bout de parcours un balayage reconnu neutralise aussi la commande de départ", () => {
    const {destinations, debut, fin, clic} = simulerGestes("jour");
    debut("fleche-suivante");
    assert.equal(fin("fleche-suivante", 255, 104), true);
    assert.equal(clic("fleche-suivante"), true);
    assert.deepEqual(destinations, []);
});

test("le scroll vertical, la diagonale, les bords et les commandes ne changent pas le calendrier", () => {
    const {debut, bouger, fin, destinations} = simulerGestes();
    for (const [zone, x, y] of [
        ["surface", 160, 190], ["surface", 235, 148], ["bouton", 260, 100], ["menu", 260, 100],
        ["libelle", 160, 190], ["rond", 235, 148], ["navigation-principale", 260, 100], ["formulaire-date", 260, 100],
    ]) {
        debut(zone);
        assert.equal(bouger(zone, x, y), false);
        assert.equal(fin(zone, x, y), false);
    }
    for (const zone of ["surface", "fleche-precedente"]) {
        debut(zone, 10);
        assert.equal(bouger(zone, 95, 102), false);
        assert.equal(fin(zone, 95, 102), false);
    }
    assert.deepEqual(destinations, []);
});

test("multitouch, touchcancel, menu, dialogue et mini-calendrier interrompent ou excluent le balayage", () => {
    const {debut, emettre, doigt, fin, destinations, mini, options, ouvrirDialogue} = simulerGestes();
    for (const zone of ["surface", "rond"]) {
        debut(zone);
        emettre("touchstart", zone, {touches: [doigt(160, 100), doigt(190, 100, 2)]});
        fin(zone, 251, 100);
        debut(zone);
        emettre("touchcancel", zone, {});
        fin(zone, 252, 100);
    }
    mini.hidden = false;
    debut("surface");
    fin("surface", 255, 100);
    mini.hidden = true;
    options.open = true;
    debut("surface");
    fin("surface", 255, 100);
    options.open = false;
    ouvrirDialogue();
    debut("surface");
    fin("surface", 255, 100);
    assert.deepEqual(destinations, []);
});
