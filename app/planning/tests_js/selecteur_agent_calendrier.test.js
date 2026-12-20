const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const script = readFileSync(path.join(__dirname, "../static/planning/js/selecteur_agent_calendrier.js"), "utf8");

function noeud(proprietes = {}) {
    const attributs = new Map(), actions = new Map();
    return {
        ...proprietes,
        setAttribute: (nom, valeur) => attributs.set(nom, valeur),
        removeAttribute: nom => attributs.delete(nom),
        attribut: nom => attributs.get(nom),
        addEventListener: (nom, action) => actions.set(nom, action),
        emettre: (nom, evenement = {}) => actions.get(nom)({
            preventDefault() {}, stopPropagation() {}, ...evenement,
        }),
        scrollIntoView() {},
    };
}

function installer(formatMobile = false, avecCalendrier = true, autoriser = () => true) {
    const champ = noeud({value: "Mon calendrier", offsetHeight: 44});
    let focusDemande = false;
    champ.focus = () => { focusDemande = true; };
    const bouton = noeud({getClientRects: () => [], focus() {}});
    const options = [
        noeud({id: "soi", dataset: {}, textContent: "Mon calendrier"}),
        noeud({id: "agent-17", dataset: {nom: "Dûpré", prenom: "Émilie", matricule: "00017", agent: "17"}}),
        noeud({id: "agent-19", dataset: {nom: "Exemple", prenom: "Hélène", matricule: "00019", agent: "19"}}),
    ];
    const annonce = {hidden: true};
    let champDansMenu = false;
    const geometrie = new Map();
    const menu = {
        hidden: true, querySelector: () => annonce, prepend: () => { champDansMenu = true; },
        style: {setProperty: (nom, valeur) => geometrie.set(nom, valeur)},
    };
    const liste = noeud({parentElement: menu, querySelectorAll: () => options});
    const elements = {"input": champ, ".calendrier-combobox-liste": bouton, "[role=listbox]": liste, ".calendrier-menu": menu};
    const support = {top: 600, bottom: 644};
    const entete = {bottom: 90};
    const navigation = {top: 680};
    const viewport = noeud({offsetTop: 0, height: 740});
    const combobox = noeud({
        hidden: true, querySelector: nom => elements[nom], insertBefore: () => { champDansMenu = false; },
        getBoundingClientRect: () => support,
    });
    const secours = {action: "https://dispo.example.test/dispos/", elements: {
        date: {value: "2026-10-25"}, vue: {value: "semaine"},
    }};
    const selecteur = {
        closest: () => avecCalendrier, querySelector: nom => nom === "form" ? secours : combobox,
        contains: cible => cible === champ, dispatchEvent: autoriser,
    };
    const document = noeud({querySelectorAll: () => [selecteur], querySelector: nom => ({
        getBoundingClientRect: () => nom === ".dispo-entete" ? entete : navigation,
    })});
    let destination;
    runInNewContext(script, {
        document, URL, Event, CustomEvent, getComputedStyle: () => ({paddingInlineStart: "8px"}), window: {
            visualViewport: viewport, requestAnimationFrame: action => action(), addEventListener() {},
            matchMedia: () => ({matches: formatMobile, addEventListener() {}}),
            location: {assign: url => { destination = url; }},
        },
    });
    const touche = key => (key === "Escape" ? combobox : champ).emettre("keydown", {key});
    const saisir = valeur => {
        champ.value = valeur;
        champ.emettre("input");
    };
    return {options, champ, bouton, annonce, touche, saisir, secours, combobox, document, liste,
        viewport, support, navigation, geometrie,
        destination: () => destination, focusDemande: () => focusDemande, champDansMenu: () => champDansMenu};
}

test("ouverture complète, recherche composée et choix clavier conservent le contexte", () => {
    const {champ, options, touche, saisir, destination, combobox, secours} = installer();
    assert.equal(combobox.hidden, false);
    assert.equal(secours.hidden, true);
    champ.emettre("click");
    assert.equal(champ.attribut("aria-expanded"), "true");
    assert.equal(options.filter(o => !o.hidden).length, 3);
    saisir(" eMilIe  dupre ");
    assert.deepEqual(options.filter(o => !o.hidden).map(o => o.id), ["agent-17"]);
    touche("ArrowDown");
    assert.equal(champ.attribut("aria-activedescendant"), "agent-17");
    touche("Enter");
    assert.equal(destination().searchParams.get("agent"), "17");
    assert.equal(destination().searchParams.get("date"), "2026-10-25");
    assert.equal(destination().searchParams.get("vue"), "semaine");
});

test("matricule avec zéros, absence de résultat et fermeture au clavier et à l’extérieur", () => {
    const {champ, options, annonce, touche, saisir, document} = installer();
    touche("ArrowDown");
    saisir("00019");
    assert.deepEqual(options.filter(o => !o.hidden).map(o => o.id), ["agent-19"]);
    saisir("999");
    assert.equal(annonce.hidden, false);
    touche("ArrowUp");
    assert.equal(champ.attribut("aria-activedescendant"), undefined);
    touche("Escape");
    assert.equal(champ.value, "Mon calendrier");
    assert.equal(champ.attribut("aria-expanded"), "false");
    champ.emettre("click");
    document.emettre("pointerdown", {target: {}});
    assert.equal(champ.attribut("aria-expanded"), "false");
});

test("choix direct et retour au calendrier personnel", () => {
    const {champ, options, liste, destination} = installer();
    champ.emettre("click");
    liste.emettre("click", {target: {closest: () => options[2]}});
    assert.equal(destination().searchParams.get("agent"), "19");
    liste.emettre("click", {target: {closest: () => options[0]}});
    assert.equal(destination().searchParams.has("agent"), false);
});

test("le bouton mobile expose la liste complète sans donner le focus à la recherche", () => {
    const {champ, bouton, options, liste, focusDemande, destination, champDansMenu} = installer(true);
    assert.equal(champDansMenu(), true);
    bouton.emettre("click");
    assert.equal(bouton.attribut("aria-expanded"), "true");
    assert.equal(champ.attribut("aria-expanded"), "true");
    assert.equal(focusDemande(), false);
    assert.equal(options.filter(o => !o.hidden).length, 3);
    liste.emettre("click", {target: {closest: () => options[1]}});
    assert.equal(bouton.attribut("aria-expanded"), "false");
    assert.equal(destination().searchParams.get("agent"), "17");
});

test("le panneau mobile s’ouvre sous la puce et suit la hauteur et le décalage du viewport sans réinitialiser la recherche", () => {
    // C6.4c : la ligne du sélecteur est sous l’en-tête, la liste s’ouvre vers le bas.
    const {bouton, saisir, champ, geometrie, viewport, support, navigation} = installer(true);
    Object.assign(support, {top: 105, bottom: 149});
    bouton.emettre("click");
    assert.equal(geometrie.get("--selecteur-agent-haut"), "48px");
    assert.equal(geometrie.get("--selecteur-agent-bas"), "auto");
    assert.equal(geometrie.get("--selecteur-agent-hauteur"), "523px");
    saisir("00017");
    navigation.top = 302;
    viewport.height = 340;
    viewport.emettre("resize");
    assert.equal(geometrie.get("--selecteur-agent-hauteur"), "145px");
    viewport.offsetTop = 118;
    viewport.emettre("scroll");
    assert.equal(geometrie.get("--selecteur-agent-haut"), "48px");
    assert.equal(geometrie.get("--selecteur-agent-hauteur"), "145px");
    assert.equal(champ.value, "00017");
    // Trop peu de place sous le bouton : le panneau occupe toute la hauteur visible.
    navigation.top = 250;
    viewport.emettre("resize");
    assert.equal(geometrie.get("--selecteur-agent-haut"), "auto");
    assert.equal(geometrie.get("--selecteur-agent-bas"), "-97px");
    assert.equal(geometrie.get("--selecteur-agent-hauteur"), "124px");
    Object.assign(viewport, {offsetTop: 0, height: 740});
    navigation.top = 680;
    viewport.emettre("resize");
    assert.equal(geometrie.get("--selecteur-agent-hauteur"), "523px");
});

test("une première cible s’ouvre sous le bouton et le panneau PC conserve son positionnement CSS", () => {
    const {bouton, geometrie, support} = installer(true, false);
    Object.assign(support, {top: 105, bottom: 149});
    bouton.emettre("click");
    assert.equal(geometrie.get("--selecteur-agent-haut"), "48px");
    assert.equal(geometrie.get("--selecteur-agent-bas"), "auto");
    const pc = installer();
    pc.champ.emettre("click");
    pc.viewport.emettre("resize");
    assert.equal(pc.geometrie.size, 0);
});
