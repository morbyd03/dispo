"use strict";

const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const script = readFileSync(path.join(__dirname, "../static/planning/js/qualifications_collectives.js"), "utf8");

class Element {
    constructor(proprietes = {}) {
        Object.assign(this, proprietes);
        this.ecouteurs = new Map();
        const classes = new Set();
        this.classList = {
            toggle: (classe, valeur) => valeur ? classes.add(classe) : classes.delete(classe),
            contains: classe => classes.has(classe),
        };
        this.attributs = {};
    }

    addEventListener(nom, fonction) { this.ecouteurs.set(nom, fonction); }
    removeEventListener(nom, fonction) {
        if (this.ecouteurs.get(nom) === fonction) this.ecouteurs.delete(nom);
    }
    setAttribute(nom, valeur) { this.attributs[nom] = valeur; }

    emettre(nom, target = this) {
        const evenement = {
            target, button: 0, defaultPrevented: false,
            preventDefault() { this.defaultPrevented = true; },
        };
        this.ecouteurs.get(nom)?.(evenement);
        return evenement;
    }
}

function cellule(profil, competence, {attribuee = false, fin = "", droit = true} = {}) {
    const elements = {
        "[data-basculer]": droit ? new Element({hidden: true}) : null,
        "[data-dates]": new Element({hidden: true}),
        "[data-marqueur]": new Element(),
        "[data-etat-attente]": new Element(),
        "[data-etat-statique]": new Element(),
    };
    const corps = new Element({
        dataset: {
            profil, competence, attribuee: attribuee ? "oui" : "non",
            debut: "", fin, modifier: droit ? "oui" : "non", libelle: "Agent fictif · Compétence",
        },
        querySelector: nom => elements[nom],
    });
    for (const bouton of [elements["[data-basculer]"], elements["[data-dates]"]].filter(Boolean)) {
        bouton.closest = selecteur => selecteur === "[data-profil]" ? corps : bouton;
    }
    return {corps, basculer: elements["[data-basculer]"], dates: elements["[data-dates]"]};
}

function monterMatrice(lotInitial = [], {modeFonctions = false, brouillons} = {}) {
    const premiere = cellule("9007199254740993", "1");
    const seconde = cellule("2", "2", {attribuee: true, fin: "2029-01-02"});
    const troisieme = cellule("2", "1", {attribuee: true, fin: "2028-01-01"});
    const lectureSeule = cellule("2", "3", {attribuee: true, droit: false});
    const agents = ["9007199254740993", "2"].map(valeur => new Element({value: valeur, checked: false}));
    const noms = [
        "barre-lot", "envoyer-lot", "effacer-lot", "information-lot", "nombre-agents", "cible-dates-cellule",
        "appliquer-dates-cellule", "annuler-dates-cellule", "fermer-dates-cellule", "aide-dates-cellule",
        "total-attribuer", "total-modifier", "total-retirer", "total-lot", "selection-tous-agents",
        "appliquer-selection", "lot-masque", "montrer-lot", "montrer-colonnes-lot", "resultats-matrice",
    ];
    const elements = Object.fromEntries(noms.map(nom => [nom, new Element()]));
    let agentsAffiches = agents;
    let cellulesAffichees = [premiere, seconde, troisieme, lectureSeule];
    const formulaire = new Element({
        action: {value: "attribuer"},
        getAttribute: nom => nom === "action" ? "/agents/qualifications/" : null,
        elements: {
            competence: {value: "1"}, action: {value: "attribuer"},
            date_validation: {value: ""}, date_expiration: {value: ""}, effacer_dates_vides: {checked: false},
        },
        querySelector: () => null,
        querySelectorAll: selecteur => {
            if (selecteur === 'input[name="agents"]') return agentsAffiches;
            if (selecteur === "[data-profil][data-competence]") return cellulesAffichees.map(cellule => cellule.corps);
            return [];
        },
    });
    const formulaireLot = new Element({
        elements: {lot: {value: ""}},
        dataset: {limite: "5000", brouillon: brouillons ? "qualifications" : ""},
    });
    const dialogue = new Element({
        showModal() { this.open = true; }, close() { this.open = false; },
    });
    const formulaireDates = new Element({
        elements: {
            date_validation: new Element(),
            date_expiration: new Element({
                setCustomValidity(message) { this.erreur = message; },
                reportValidity() { this.erreurAffichee = true; },
            }),
        },
    });
    Object.assign(elements, {
        "operation-qualifications": formulaire, "previsualiser-lot": formulaireLot,
        "dates-cellule": dialogue, "formulaire-dates-cellule": formulaireDates,
        "lot-initial-qualifications": {textContent: JSON.stringify(lotInitial)},
    });
    const changementMode = new Element({closest: selecteur => selecteur === "[data-conserver-lot]" ? changementMode : null});
    if (modeFonctions) {
        delete elements["dates-cellule"];
        delete elements["formulaire-dates-cellule"];
        delete elements["total-modifier"];
        delete formulaire.elements.date_validation;
        delete formulaire.elements.date_expiration;
    }
    const document = new Element({
        getElementById: id => elements[id],
        querySelectorAll: () => [],
    });
    const window = new Element({confirmer: false, confirm() { return this.confirmer; }});
    if (brouillons) {
        window.sessionStorage = {
            getItem: cle => brouillons.get(cle),
            setItem: (cle, valeur) => brouillons.set(cle, valeur),
            removeItem: cle => brouillons.delete(cle),
        };
    }
    const colonnesMasquees = new Set();
    runInNewContext(script, {document, window, colonnesMasquees});
    return {
        elements, formulaire, formulaireLot, formulaireDates, window, dialogue, agents, changementMode, document,
        premiere, seconde, troisieme, lectureSeule,
        masquerColonnes(...ids) {
            colonnesMasquees.clear();
            for (const id of ids) colonnesMasquees.add(id);
            elements["resultats-matrice"].emettre("dispo:colonnes-modifiees");
        },
        detailler() {
            const detail = [];
            elements["resultats-matrice"].ecouteurs.get("dispo:detail-lot")({detail});
            return detail;
        },
        filtrer(selection, visibles) {
            agentsAffiches = selection;
            cellulesAffichees = visibles;
            elements["resultats-matrice"].emettre("dispo:matrice-chargee");
        },
    };
}

function lireLot(matrice) {
    const {formulaireLot} = matrice;
    assert.equal(formulaireLot.emettre("submit").defaultPrevented, false);
    return JSON.parse(formulaireLot.elements.lot.value);
}

test("les clics préparent des opérations sur plusieurs cellules et un second clic les annule", () => {
    const matrice = monterMatrice();
    const {formulaire, elements, premiere, seconde, window} = matrice;
    assert.equal(matrice.formulaireLot.action, "/agents/qualifications/");
    assert.equal(elements["envoyer-lot"].disabled, true);
    assert.equal(premiere.dates.hidden, true);
    formulaire.emettre("click", premiere.basculer);
    formulaire.emettre("click", seconde.basculer);
    assert.equal(elements["total-lot"].textContent, 2);
    assert.equal(premiere.basculer.attributs["aria-pressed"], "true");
    assert.equal(seconde.corps.classList.contains("prevu-retirer"), true);
    assert.equal(premiere.dates.hidden, false);
    assert.equal(window.emettre("beforeunload").defaultPrevented, true);
    formulaire.emettre("click", seconde.basculer);
    assert.equal(elements["total-retirer"].textContent, 0);
    assert.deepEqual(lireLot(matrice), [{
        profil_id: "9007199254740993", competence_id: "1", action: "attribuer",
        date_validation: "", date_expiration: "",
    }]);
    elements["effacer-lot"].emettre("click");
    assert.equal(elements["envoyer-lot"].disabled, true);
    assert.equal(window.emettre("beforeunload").defaultPrevented, false);
});

test("un clic sur l’icône du calendrier conserve le lot et ne bascule pas la cellule", () => {
    const matrice = monterMatrice();
    const {formulaire, premiere, elements, dialogue, window} = matrice;
    formulaire.emettre("click", premiere.basculer);
    const icone = new Element({closest: () => premiere.dates});
    formulaire.emettre("click", icone);
    assert.equal(dialogue.open, true);
    assert.equal(elements["total-lot"].textContent, 1);
    assert.equal(premiere.basculer.attributs["aria-pressed"], "true");
    elements["fermer-dates-cellule"].emettre("click");
    assert.equal(window.emettre("beforeunload").defaultPrevented, true);
    assert.equal(lireLot(matrice)[0].action, "attribuer");
});

test("l’enregistrement attend toutes les confirmations requises", () => {
    for (const avecRetrait of [false, true]) {
        const cases = Array.from({length: avecRetrait ? 2 : 1}, () => new Element({checked: false}));
        const enregistrer = new Element();
        const formulaire = new Element({querySelectorAll: () => cases});
        const elements = {
            "confirmer-apercu-qualifications": formulaire,
            "enregistrer-apercu-qualifications": enregistrer,
        };
        const document = {getElementById: id => elements[id]};
        const window = new Element();
        runInNewContext(script, {document, window});
        assert.equal(enregistrer.disabled, true);
        cases[0].checked = true;
        formulaire.emettre("change");
        assert.equal(enregistrer.disabled, avecRetrait);
        cases.at(-1).checked = true;
        formulaire.emettre("change");
        assert.equal(enregistrer.disabled, false);
        cases[0].checked = false;
        window.emettre("pageshow");
        assert.equal(enregistrer.disabled, true);
    }
});

test("les dates préremplies ne changent que sur action explicite et une date invalide reste dans le dialogue", () => {
    const matrice = monterMatrice();
    const {formulaire, formulaireDates, seconde, lectureSeule, elements, dialogue} = matrice;
    const champs = formulaireDates.elements;
    formulaire.emettre("click", lectureSeule.dates);
    assert.equal(champs.date_expiration.disabled, true);
    assert.equal(elements["appliquer-dates-cellule"].hidden, true);
    elements["fermer-dates-cellule"].emettre("click");
    formulaire.emettre("click", seconde.dates);
    assert.equal(champs.date_expiration.value, "2029-01-02");
    formulaireDates.emettre("submit");
    assert.equal(elements["total-lot"].textContent, 0);
    formulaire.emettre("click", seconde.dates);
    champs.date_validation.value = "2030-01-01";
    formulaireDates.emettre("submit");
    assert.equal(dialogue.open, true);
    assert.equal(champs.date_expiration.erreurAffichee, true);
    champs.date_expiration.value = "";
    formulaireDates.emettre("input");
    formulaireDates.emettre("submit");
    assert.equal(dialogue.open, false);
    assert.equal(elements["total-modifier"].textContent, 1);
    assert.equal(lireLot(matrice)[0].date_expiration, "");
});

test("la reprise et les actions collectives alimentent le même lot en conservant les dates ciblées", () => {
    const operation = {
        profil_id: "9007199254740993", competence_id: "1", action: "attribuer",
        date_validation: "2027-01-01", date_expiration: "2028-01-01",
    };
    const matrice = monterMatrice([operation]);
    const {formulaire, elements, seconde, window} = matrice;
    assert.equal(elements["total-attribuer"].textContent, 1);
    assert.equal(window.emettre("beforeunload").defaultPrevented, true);
    elements["selection-tous-agents"].checked = true;
    elements["selection-tous-agents"].emettre("change");
    assert.equal(formulaire.emettre("submit").defaultPrevented, true);
    formulaire.emettre("click", seconde.basculer);
    assert.deepEqual(lireLot(matrice), [operation, {
        profil_id: "2", competence_id: "2", action: "retirer",
        date_validation: "", date_expiration: "",
    }]);
    assert.equal(window.emettre("beforeunload").defaultPrevented, false);
});

test("la modification collective conserve les dates vides sauf demande explicite d’effacement", () => {
    const matrice = monterMatrice();
    const {formulaire, elements} = matrice;
    elements["selection-tous-agents"].checked = true;
    elements["selection-tous-agents"].emettre("change");
    formulaire.elements.action.value = "modifier";
    formulaire.elements.date_validation.value = "2030-01-01";
    formulaire.emettre("submit");
    assert.match(elements["information-lot"].textContent, /incohérentes/);
    assert.equal(elements["total-lot"].textContent, 0);
    formulaire.elements.date_validation.value = "2027-01-01";
    formulaire.emettre("submit");
    assert.equal(lireLot(matrice)[0].date_expiration, "2028-01-01");
    formulaire.elements.effacer_dates_vides.checked = true;
    formulaire.emettre("submit");
    assert.equal(lireLot(matrice)[0].date_expiration, "");
});

test("les filtres conservent le lot et la sélection globale ne touche que les lignes affichées", () => {
    const matrice = monterMatrice();
    const {agents, elements, formulaire, premiere, seconde, troisieme} = matrice;
    formulaire.emettre("click", premiere.basculer);
    matrice.filtrer([agents[1]], [seconde, troisieme]);
    assert.equal(elements["total-lot"].textContent, 1);
    assert.match(elements["lot-masque"].textContent, /1 modification.*masquée/);
    assert.equal(elements["envoyer-lot"].disabled, true);
    elements["selection-tous-agents"].checked = true;
    elements["selection-tous-agents"].emettre("change");
    assert.deepEqual(agents.map(agent => agent.checked), [false, true]);
    assert.match(elements["nombre-agents"].textContent, /1 agent sélectionné/);
    formulaire.emettre("click", seconde.basculer);
    matrice.filtrer(agents, [premiere, seconde, troisieme]);
    assert.deepEqual(lireLot(matrice).map(operation => operation.action), ["attribuer", "retirer"]);
    assert.equal(matrice.premiere.corps.classList.contains("prevu-attribuer"), true);
});

test("le brouillon revient en revenant d’une fiche et une cellule modifiée exige une nouvelle préparation", () => {
    const brouillons = new Map();
    const avant = monterMatrice([], {brouillons});
    avant.formulaire.emettre("click", avant.seconde.basculer);
    assert.equal(avant.document.emettre("click", avant.changementMode).defaultPrevented, false);
    const retour = monterMatrice([], {brouillons});
    assert.equal(retour.elements["total-lot"].textContent, 1);
    assert.equal(retour.seconde.basculer.attributs["aria-pressed"], "true");
    retour.seconde.corps.dataset.fin = "2030-01-02";
    retour.filtrer(retour.agents, [retour.premiere, retour.seconde, retour.troisieme]);
    assert.equal(retour.elements["envoyer-lot"].disabled, true);
    assert.match(retour.elements["lot-masque"].textContent, /ont changé/);
    retour.formulaire.emettre("click", retour.seconde.basculer);
    assert.equal(retour.elements["total-lot"].textContent, 0);
    assert.equal(brouillons.size, 0);
});

test("le mode fonctions prépare un lot sans dates et protège le changement de mode", () => {
    const matrice = monterMatrice([], {modeFonctions: true});
    const {agents, formulaire, elements, changementMode, window, document} = matrice;
    agents[0].checked = true;
    formulaire.emettre("submit");
    assert.equal(elements["total-attribuer"].textContent, 1);
    assert.equal(document.emettre("click", changementMode).defaultPrevented, true);
    assert.equal(window.emettre("beforeunload").defaultPrevented, true);
    window.confirmer = true;
    assert.equal(document.emettre("click", changementMode).defaultPrevented, false);
    assert.deepEqual(lireLot(matrice), [{
        profil_id: "9007199254740993", competence_id: "1", action: "attribuer",
        date_validation: "", date_expiration: "",
    }]);
});

test("une opération sur une colonne masquée reste dans le lot, signalée et envoyée", () => {
    const matrice = monterMatrice();
    const {formulaire, elements, premiere, seconde} = matrice;
    formulaire.emettre("click", premiere.basculer);
    formulaire.emettre("click", seconde.basculer);
    matrice.masquerColonnes("2");
    assert.match(elements["lot-masque"].textContent, /^1 sur des colonnes masquées/);
    assert.equal(elements["montrer-colonnes-lot"].hidden, false);
    assert.equal(elements["montrer-lot"].hidden, true);
    assert.equal(elements["envoyer-lot"].disabled, false);
    assert.deepEqual(lireLot(matrice).map(o => o.competence_id).sort(), ["1", "2"]);
    assert.deepEqual(matrice.detailler().map(o => [o.colonne, o.filtree]), [["1", false], ["2", false]]);

    // La même cellule absente des résultats est écartée par un filtre : l'envoi est bloqué.
    matrice.filtrer(matrice.agents, [premiere]);
    assert.match(elements["lot-masque"].textContent, /1 modification.*masquée.*filtres/);
    assert.equal(elements["envoyer-lot"].disabled, true);
});
