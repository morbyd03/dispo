const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const code = fs.readFileSync(path.join(__dirname, "../static/planning/js/matrices_habilitations.js"), "utf8");

function navigateur() {
    const donnees = new Map();
    const sessionStorage = {getItem: cle => donnees.get(cle) || null, removeItem: cle => donnees.delete(cle)};
    const ctx = {sessionStorage, document: {querySelectorAll: () => []}};
    vm.runInNewContext(code, ctx);
    return {donnees, ...ctx};
}

test("seule la version confirmée du lot de cet onglet est effacée", () => {
    const {donnees, effacerLotConfirme} = navigateur();
    donnees.set("profils", "initial");
    donnees.set("gestion", "autre lot");
    donnees.set("profils.apercu", JSON.stringify({id: "a", contenu: "initial"}));
    effacerLotConfirme("profils", "confirmation remplacée");
    assert.equal(donnees.get("profils"), "initial");
    donnees.set("profils", "corrigé");
    effacerLotConfirme("profils", "a");
    assert.equal(donnees.get("profils"), "corrigé");
    donnees.set("profils", "initial");
    effacerLotConfirme("profils", "a");
    assert.equal(donnees.has("profils"), false);
    assert.equal(donnees.get("gestion"), "autre lot");
});

test("les états affichés distinguent droits directs, héritage, lot et révisions obsolètes", () => {
    const {presentationCellule} = navigateur();
    const lire = (...parametres) => Array.from(presentationCellule(...parametres));
    assert.deepEqual(lire(false, null, "r1"), ["–", "Absent", "absent"]);
    assert.deepEqual(lire(true, null, "r1"), ["✓", "Attribué", "present"]);
    assert.deepEqual(lire(true, null, "r1", "individuelles", true), ["✓", "Droit direct", "present"]);
    assert.deepEqual(lire(false, null, "r1", "individuelles", true), ["–", "Sans droit direct", "absent"]);
    assert.deepEqual(lire(false, ["1/2", "r1", true], "r1"), ["✓", "Attribution prévue", "attribution"]);
    assert.deepEqual(lire(true, ["1/2", "r1", false], "r1"), ["×", "Retrait prévu", "retrait"]);
    assert.deepEqual(lire(true, ["1/2", "r1", false], "r2"), ["!", "Modification obsolète", "obsolete"]);
});

function element(attributs = {}) {
    const ecouteurs = new Map();
    return {
        addEventListener: (nom, action) => ecouteurs.set(nom, action),
        emettre(nom, target, details = {}) {
            const evenement = {target, ...details, preventDefault() { this.bloque = true; }};
            ecouteurs.get(nom)(evenement);
            return evenement;
        },
        setAttribute() {},
        append() {},
        ...attributs,
    };
}

function monterMatrice(donnees, mode = "profils") {
    const lignes = ["1", "2", "3"].map(id => {
        const champs = ["4", "5"].map(colonne => {
            const symbole = {};
            const libelle = {};
            const etat = element({
                dataset: {},
                querySelector: selecteur => selecteur === "[data-symbole]" ? symbole : libelle,
            });
            return element({
                dataset: {cle: id + "/" + colonne, revision: "r1", present: id === "2" ? "1" : "0"},
                libelle,
                closest: () => ({title: "Agent " + id, querySelector: () => etat}),
                matches: selecteur => selecteur === "[data-cle]",
            });
        });
        return element({champs, closest: () => ({querySelectorAll: () => champs})});
    });
    let visibles = lignes;
    const tous = element({matches: selecteur => selecteur.includes("[data-tous]")});
    const boutons = ["oui", "non"].map(action => element({
        dataset: {action},
        closest(selecteur) { return selecteur === "[data-action]" ? this : null; },
    }));
    const envoyer = {};
    const bilan = {};
    const barre = element();
    const afficher = {};
    const colonnes = {};
    const colonnesMasquees = new Set();
    const onglets = ["profils", "individuelles", "gestion"].map(onglet => {
        const compteur = {};
        return {dataset: {onglet}, compteur, querySelector: () => compteur};
    });
    const table = element({
        querySelectorAll: selecteur => ({
            "[data-action]": boutons,
            "[data-cle]": visibles.flatMap(ligne => ligne.champs),
            "[data-ligne]": visibles,
            "[data-ligne]:checked": visibles.filter(ligne => ligne.checked),
        })[selecteur],
        querySelector: selecteur => ({
            "[data-tous]": tous, "[data-collectif]": {}, "[data-selection]": {}, "[name=colonne]": {value: "4"},
        })[selecteur],
    });
    const racine = element({
        dataset: {stockage: "session-fictive", matriceDroits: mode},
        querySelectorAll: () => onglets,
        querySelector: selecteur => ({
            "#resultats-matrice": table,
            '[form="lot-droits"][type="submit"],button[form="lot-droits"]': envoyer,
            "[data-bilan]": bilan,
            "[data-barre-lot]": barre,
            "#montrer-lot": afficher,
            "#montrer-colonnes-lot": colonnes,
            "[data-abandon]": {},
        })[selecteur],
    });
    const document = {
        querySelectorAll: () => [],
        getElementById: () => ({textContent: "null"}),
        createElement: () => element(),
    };
    const sessionStorage = {
        getItem: cle => donnees.get(cle), setItem: (cle, val) => donnees.set(cle, val),
        removeItem: cle => donnees.delete(cle),
    };
    vm.runInNewContext(code + "\nactiverMatriceDroits(racine);", {document, racine, sessionStorage, colonnesMasquees, window: element()});
    const formulaire = {id: "lot-droits", append(champ) { this.lot = JSON.parse(champ.value); }, querySelectorAll: () => []};
    return {
        lignes, onglets, envoyer, bilan, barre, afficher, colonnes, formulaire,
        masquerColonnes(...ids) {
            colonnesMasquees.clear();
            for (const id of ids) colonnesMasquees.add(id);
            table.emettre("dispo:colonnes-modifiees");
        },
        detailler() {
            const detail = [];
            table.emettre("dispo:detail-lot", null, {detail});
            return detail;
        },
        clic: champ => racine.emettre("change", champ),
        collectif: index => racine.emettre("click", boutons[index]),
        soumettre: () => racine.emettre("submit", formulaire),
        filtrer(selection) { visibles = selection; table.emettre("dispo:matrice-chargee"); },
        toutSelectionner() { tous.checked = true; racine.emettre("change", tous); },
    };
}

test("les lots et compteurs restent indépendants lorsqu’on passe d’un onglet à l’autre", () => {
    const stockage = new Map();
    const profils = monterMatrice(stockage);
    assert.equal(profils.barre.hidden, true);
    profils.clic(profils.lignes[0].champs[0]);
    assert.equal(profils.lignes[0].champs[0].libelle.textContent, "Attribution prévue");
    assert.equal(profils.barre.hidden, false);
    const droits = monterMatrice(stockage, "individuelles");
    assert.equal(droits.onglets[0].compteur.textContent, "(1)");
    assert.equal(droits.lignes[0].champs[0].checked, false);
    droits.clic(droits.lignes[1].champs[1]);
    const retour = monterMatrice(stockage);
    assert.equal(retour.onglets[1].compteur.textContent, "(1)");
    assert.equal(retour.lignes[0].champs[0].checked, true);
    assert.equal(retour.soumettre().bloque, undefined);
    assert.deepEqual(retour.formulaire.lot.cellules, [["1/4", "r1", true]]);
});

test("une opération masquée puis obsolète bloque la soumission jusqu’à sa reprise", () => {
    const matrice = monterMatrice(new Map());
    const [premiere, seconde] = matrice.lignes;
    matrice.clic(premiere.champs[0]);
    matrice.filtrer([seconde]);
    assert.match(matrice.bilan.textContent, /1 masquée/);
    assert.equal(matrice.afficher.hidden, false);
    assert.equal(matrice.soumettre().bloque, true);
    matrice.filtrer(matrice.lignes);
    assert.equal(matrice.envoyer.disabled, false);
    premiere.champs[0].dataset.revision = "r2";
    matrice.filtrer(matrice.lignes);
    assert.match(matrice.bilan.textContent, /1 obsolète/);
    assert.equal(matrice.soumettre().bloque, true);
    matrice.toutSelectionner();
    matrice.collectif(0);
    assert.equal(matrice.soumettre().bloque, true);
    matrice.clic(premiere.champs[0]);
    matrice.clic(premiere.champs[0]);
    assert.equal(matrice.soumettre().bloque, undefined);
    assert.deepEqual(matrice.formulaire.lot.cellules[0], ["3/4", "r1", true]);
    assert.deepEqual(matrice.formulaire.lot.cellules[1], ["1/4", "r2", true]);
});

test("une action collective ne touche que la colonne choisie des lignes visibles sélectionnées", () => {
    const matrice = monterMatrice(new Map());
    const [premiere, seconde] = matrice.lignes;
    matrice.filtrer([premiere, seconde]);
    matrice.toutSelectionner();
    matrice.collectif(0);
    matrice.soumettre();
    assert.deepEqual(matrice.formulaire.lot.cellules, [["1/4", "r1", true]]);
    matrice.collectif(1);
    matrice.soumettre();
    assert.deepEqual(matrice.formulaire.lot.cellules, [["2/4", "r1", false]]);
});

test("une colonne masquée par préférence est signalée sans bloquer, une ligne filtrée bloque", () => {
    const matrice = monterMatrice(new Map());
    const [premiere] = matrice.lignes;
    matrice.clic(premiere.champs[0]);
    matrice.masquerColonnes("4");
    assert.match(matrice.bilan.textContent, /1 sur des colonnes masquées/);
    assert.doesNotMatch(matrice.bilan.textContent, /filtres/);
    assert.equal(matrice.colonnes.hidden, false);
    assert.equal(matrice.afficher.hidden, true);
    assert.equal(matrice.envoyer.disabled, false);
    matrice.soumettre();
    assert.deepEqual(matrice.formulaire.lot.cellules, [["1/4", "r1", true]]);

    matrice.masquerColonnes();
    matrice.filtrer([]);
    assert.match(matrice.bilan.textContent, /1 masquée\(s\) par les filtres/);
    assert.equal(matrice.colonnes.hidden, true);
    assert.equal(matrice.envoyer.disabled, true);
    const [operation] = matrice.detailler();
    assert.deepEqual([operation.ligne, operation.colonne, operation.filtree], ["1", "4", true]);
    operation.annuler();
    assert.equal(matrice.detailler().length, 0);
});
