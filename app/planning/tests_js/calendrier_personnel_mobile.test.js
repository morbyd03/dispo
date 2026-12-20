const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const script = readFileSync(path.join(__dirname, "../static/planning/js/calendrier_personnel_mobile.js"), "utf8");

function installer(surcharge = {}) {
    const donnees = {
        vue: "jour", date: "2026-10-25", aujourdHui: "2026-10-25", minute: "660",
        urlAjout: "/ajouter/?agent=42&ancre=2026-10-25&vue=jour", densite: "detaillee", ...surcharge,
    };
    const mouvements = new Map();
    const destination = [];
    const preferences = new Map([["dispo-calendrier-personnel-densite-semaine", "detaillee"]]);
    let horloge = 100;
    let hauteur = 300;
    const observateurs = new Map();
    const grille = {get offsetHeight() { return donnees.densite === "compacte" ? hauteur : 2 * hauteur; }};
    const defilement = {
        dispatchEvent() {}, scrollTop: 0, get clientHeight() { return hauteur; }, querySelector: () => grille,
        getBoundingClientRect: () => ({top: 0}),
        addEventListener: (nom, action) => mouvements.set(nom, action),
    };
    const calendrier = {dataset: donnees, querySelector: () => defilement};
    const page = {style: {removeProperty() {}}};
    const attributs = new Map();
    const entree = {hidden: true};
    const resume = {focus() { resume.focusee = true; }};
    const bouton = {
        hidden: true, parentElement: entree, setAttribute: (nom, valeur) => attributs.set(nom, valeur),
        addEventListener: (nom, action) => { bouton.action = action; },
    };
    const options = {open: true, querySelector: selecteur => ({"[data-basculer-densite]": bouton, summary: resume})[selecteur]};
    runInNewContext(script, {
        document: {querySelector: selecteur => ({
            "[data-calendrier-mobile]": calendrier, ".calendrier-avec-frise-mobile": page, ".calendrier-options": options,
        })[selecteur], addEventListener() {}},
        window: {
            addEventListener() {},
            matchMedia: () => ({matches: true, addEventListener() {}}),
            location: {origin: "https://dispo.example.test", assign: adresse => destination.push(adresse)},
        },
        localStorage: {getItem: cle => preferences.get(cle), setItem: (cle, val) => preferences.set(cle, val)},
        Event, URL, performance: {now: () => horloge},
        ResizeObserver: class {
            constructor(action) { this.action = action; }
            observe(element) { observateurs.set(element, this.action); }
        },
    });
    function emettre(nom, donnees) {
        const evenement = {
            cancelable: true, defaultPrevented: false,
            preventDefault() { this.defaultPrevented = true; }, stopImmediatePropagation() {}, ...donnees,
        };
        mouvements.get(nom)(evenement);
        return evenement.defaultPrevented;
    }
    const clic = (minute, {jour = donnees.date, zone = false, segment = false, detail = 1} = {}) => emettre("click", {
        detail, clientY: minute * grille.offsetHeight / 1440,
        target: {closest: selecteur => ({
            "[data-date-frise]": jour ? {
                dataset: {dateFrise: jour}, getBoundingClientRect: () => ({top: 0, height: grille.offsetHeight}),
            } : null,
            "[data-zone-civile]": zone,
            "a, .frise-segment, button": segment,
        })[selecteur], addEventListener() {}},
    });
    function redimensionner(taille) {
        hauteur = taille;
        observateurs.get(defilement)();
    }
    return {
        donnees, preferences, destination, clic, emettre, defilement, redimensionner, avancer: () => { horloge += 500; },
        menu: {attributs, entree, resume, bouton, options},
    };
}

test("le menu « … » présente la densité comme une case cochée et se referme après bascule", () => {
    const {donnees, preferences, menu} = installer();
    assert.equal(menu.attributs.get("aria-pressed"), "true");
    assert.equal(menu.bouton.hidden, false);
    assert.equal(menu.entree.hidden, false);
    menu.bouton.action();
    assert.equal(donnees.densite, "compacte");
    assert.equal(preferences.get("dispo-calendrier-personnel-densite-jour"), "compacte");
    assert.equal(menu.attributs.get("aria-pressed"), "false");
    assert.equal(menu.options.open, false);
    assert.equal(menu.resume.focusee, true);
});

test("le pincement change uniquement la densité Jour et neutralise le clic de fin de geste", () => {
    const {donnees, preferences, destination, clic, emettre, defilement} = installer();
    assert.equal(defilement.scrollTop, 175);
    const touches = distance => [{clientX: 0, clientY: 0}, {clientX: 0, clientY: distance}];
    emettre("touchstart", {touches: touches(100)});
    assert.equal(emettre("touchmove", {touches: touches(50)}), true);
    emettre("touchend", {touches: []});
    assert.equal(donnees.densite, "compacte");
    assert.equal(preferences.get("dispo-calendrier-personnel-densite-jour"), "compacte");
    assert.equal(preferences.get("dispo-calendrier-personnel-densite-semaine"), "detaillee");
    assert.equal(clic(720), true);
    assert.deepEqual(destination, []);
});

test("en Semaine, la zone libre active utilise le jour touché et conserve le retour hebdomadaire", () => {
    const {clic, destination} = installer({vue: "semaine", urlAjout: "/ajouter/?agent=42&ancre=2026-10-25&vue=semaine"});
    clic(730, {jour: "2026-10-24"});
    clic(630);
    clic(720, {jour: null});
    clic(150, {jour: "2026-10-26", zone: true});
    clic(710, {segment: true});
    assert.deepEqual(destination, []);
    clic(17, {jour: "2026-10-26"});
    assert.equal(destination.length, 1);
    assert.deepEqual(Object.fromEntries(destination[0].searchParams), {
        agent: "42", ancre: "2026-10-25", vue: "semaine", date: "2026-10-26", heure: "00:17",
    });
});

test("après un geste en Semaine, un lien ne s’ouvre pas par clic tactile mais reste accessible au clavier", () => {
    const {clic, emettre, destination} = installer({vue: "semaine"});
    const touches = distance => [{clientX: 0, clientY: 0}, {clientX: 0, clientY: distance}];
    emettre("touchstart", {touches: touches(100)});
    emettre("touchmove", {touches: touches(150)});
    emettre("touchend", {touches: []});
    assert.equal(clic(720, {segment: true}), true);
    assert.equal(clic(720, {segment: true, detail: 0}), false);
    assert.deepEqual(destination, []);
});

test("le redimensionnement préserve l’heure au milieu de la frise détaillée", () => {
    const {defilement, emettre, redimensionner} = installer();
    defilement.scrollTop = 300;
    emettre("scroll", {});
    redimensionner(200);
    assert.equal(defilement.scrollTop, 200);
});

test("une déclaration par appui Jour garde date, cible et minute sans ouvrir le passé", () => {
    const {destination, clic, emettre, avancer} = installer();
    clic(620);
    assert.deepEqual(destination, []);
    emettre("touchstart", {touches: [{clientX: 0, clientY: 0}]});
    assert.equal(emettre("touchmove", {touches: [{clientX: 20, clientY: 0}]}), false);
    emettre("touchend", {touches: []});
    assert.equal(clic(723), true);
    avancer();
    clic(723);
    assert.equal(destination.length, 1);
    assert.deepEqual(Object.fromEntries(destination[0].searchParams), {
        agent: "42", ancre: "2026-10-25", vue: "jour", date: "2026-10-25", heure: "12:03",
    });
});
