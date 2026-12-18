const assert = require("node:assert/strict");
const test = require("node:test");
const {
    mesuresColonne, largeurAppliquee, colonneVisible, compterVisibles, commandesAppliquees, retablissement,
} = require("../static/planning/js/matrices_reglages.js");

test("les largeurs restent dans leurs bornes et le compactage suit le support", () => {
    const pc = mesuresColonne("12", "qualifications");
    // Arbitrage C6.3b-6 : sans réglage enregistré, la colonne est compacte.
    assert.deepEqual([undefined, null, "compacte", "developpee", 10, 380].map(v => largeurAppliquee(v, pc)), [94, 94, 94, 164, 80, 340]);
    assert.equal(largeurAppliquee("compacte", mesuresColonne("12", "qualifications", {tactile: true})), 96);
    assert.equal(largeurAppliquee("developpee", mesuresColonne("12", "qualifications", {tactile: true})), 132);
    assert.equal(largeurAppliquee(undefined, mesuresColonne("identite", "gestion")), 162);
    assert.equal(largeurAppliquee("developpee", mesuresColonne("identite", "gestion")), 224);
    assert.equal(largeurAppliquee(300, mesuresColonne("identite", "gestion", {etroit: true})), 134);
});

test("toutes les largeurs produites sont acceptées par le serveur (40 à 380 px)", () => {
    for (const mode of ["fonctions", "qualifications", "profils", "individuelles", "gestion"]) {
        for (const id of ["identite", "matricule", "grade", "statut", "titulaires", "archives", "1"]) {
            for (const support of [{}, {tactile: true}, {tactile: true, etroit: true}]) {
                const {min, developpe, compact, max} = mesuresColonne(id, mode, support);
                assert.ok(40 <= min && min <= compact && compact <= developpe && developpe <= max && max <= 380, `${mode} ${id}`);
            }
        }
    }
});

test("une nouvelle colonne est visible, l'identification suit sa valeur par défaut", () => {
    const etat = {affichage: {visibilite: {grade: true, 7: false}}, identification: {grade: false, statut: false}};
    assert.deepEqual(["grade", "statut", "7", "8"].map(id => colonneVisible(id, etat)), [true, false, false, true]);
});

test("un groupe a trois états", () => {
    const compter = visibles => {
        const {toutes, partiel} = compterVisibles(["a", "b"], id => visibles.includes(id));
        return [toutes, partiel];
    };
    assert.deepEqual([compter(["a", "b"]), compter(["a"]), compter([])], [[true, false], [false, true], [false, false]]);
});

test("les commandes s'adaptent à l'écran sauf choix explicite, et se replient en mode étendu", () => {
    const ecran = (largeur, hauteur, etendu = false) => ({largeur, hauteur, etendu});
    assert.equal(commandesAppliquees("auto", ecran(1366, 768)), "developpe");
    assert.equal(commandesAppliquees("auto", ecran(1280, 600)), "compact");
    assert.equal(commandesAppliquees("auto", ecran(1024, 768)), "compact");
    assert.equal(commandesAppliquees("developpe", ecran(390, 844)), "developpe");
    assert.equal(commandesAppliquees("developpe", ecran(1920, 1080, true)), "compact");
});

test("chaque rétablissement ne vise que sa rubrique", () => {
    assert.deepEqual(retablissement("largeurs"), {largeurs: null});
    assert.deepEqual(retablissement("visibilite"), {visibilite: null});
    assert.deepEqual(retablissement("tout"), {largeurs: null, visibilite: null});
});
