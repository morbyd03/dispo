const assert = require("node:assert/strict");
const test = require("node:test");
const {appliquerReglage, creerPreferencesMatrice} = require("../static/planning/js/preferences_matrices.js");

// Serveur de test partagé entre plusieurs appareils, avec la même comparaison de révision que l'API.
function serveur(colonnes = ["a", "b", "c"]) {
    const etat = {ordre: [["g", colonnes]], affichage: {visibilite: {}, largeurs: {}, commandes: "auto", presentation: "auto"},
        identification: {grade: false}, revision: ""};
    const envois = [];
    const pannes = [];
    let numero = 0;
    const repondre = (status, corps) => ({ok: status === 200, status, json: async () => structuredClone(corps)});
    function ecrire(corps) {
        const connues = new Set([...etat.ordre.flatMap(([, ids]) => ids), "grade", "identite"]);
        if (corps.ordre) {
            if (corps.ordre.flatMap(([, ids]) => ids).some(id => !connues.has(id))) return repondre(400, {erreur: "Invalide."});
        } else if (["visibilite", "largeurs"].some(r => Object.keys(corps.affichage[r] ?? {}).some(id => !connues.has(id)))) {
            return repondre(400, {erreur: "Invalide."});
        }
        if (corps.revision !== etat.revision) return repondre(409, {erreur: "Conflit."});
        if (corps.ordre) etat.ordre = corps.ordre.length ? corps.ordre : [["g", [...etat.ordre[0][1]].sort()]];
        else appliquerReglage(etat.affichage, corps.affichage);
        etat.revision = String(++numero);
        return repondre(200, etat);
    }
    async function requete(url, {method, body}) {
        if (method !== "POST") return repondre(200, etat);
        const corps = JSON.parse(body);
        envois.push(corps);
        const panne = pannes.shift();
        if (panne === "avant") throw new Error("réseau");
        if (typeof panne === "function") await panne();
        if (panne === 503 || panne === 403) return repondre(panne, {erreur: `Erreur ${panne}.`});
        const reponse = ecrire(corps);
        if (panne === "après") throw new Error("réponse perdue");
        return reponse;
    }
    return {etat, envois, pannes, requete, ecrire};
}

async function appareil(distant) {
    const signaux = [];
    let attendus = [];
    const preferences = creerPreferencesMatrice({
        url: "/p", jeton: () => "jeton", requete: distant.requete,
        signaler(signal) {
            signaux.push(signal);
            if (["enregistrement", "relu"].includes(signal.code)) return;
            attendus.forEach(resoudre => resoudre(signal));
            attendus = [];
        },
    });
    const fin = () => new Promise(resoudre => attendus.push(resoudre)).then(async signal => {
        await new Promise(setImmediate);
        return signal;
    });
    const faire = async action => { const signal = fin(); action(preferences); return signal; };
    await faire(p => p.charger());
    return {preferences, signaux, fin, faire};
}

test("réapplique le seul déplacement sur un ordre et un affichage plus récents", async () => {
    const distant = serveur();
    const pc = await appareil(distant);
    const mobile = await appareil(distant);
    await pc.faire(p => p.deplacer("g", "a", "c"));
    await pc.faire(p => p.regler({largeurs: {b: 200}, visibilite: {c: false}}));
    const signal = await mobile.faire(p => p.deplacer("g", "c", "b"));
    assert.equal(signal.code, "enregistre");
    // L'ordre du PC (b, c, a) est conservé, puis « c avant b » est rejoué.
    assert.deepEqual(distant.etat.ordre, [["g", ["c", "b", "a"]]]);
    assert.deepEqual(distant.etat.affichage.largeurs, {b: 200});
    assert.deepEqual(distant.etat.affichage.visibilite, {c: false});
    assert.deepEqual(mobile.preferences.etat(), distant.etat);
});

test("n’envoie que le réglage modifié et garde les réglages concurrents", async () => {
    const distant = serveur();
    const [pc, mobile] = [await appareil(distant), await appareil(distant)];
    await pc.faire(p => p.regler({largeurs: {a: 120}}));
    await mobile.faire(p => p.regler({largeurs: {b: "compacte"}}));
    assert.deepEqual(distant.etat.affichage.largeurs, {a: 120, b: "compacte"});
    assert.deepEqual(distant.envois.map(({affichage}) => affichage),
        [{largeurs: {a: 120}}, {largeurs: {b: "compacte"}}, {largeurs: {b: "compacte"}}]);
});

test("met en file les changements faits pendant une écriture", async () => {
    const distant = serveur();
    const pc = await appareil(distant);
    distant.pannes.push(async () => {
        pc.preferences.regler({largeurs: {a: 100}});
        pc.preferences.regler({largeurs: {a: 110, b: 90}});
        pc.preferences.deplacer("g", "a", "b");
    });
    await pc.faire(p => p.deplacer("g", "c", "a"));
    assert.equal(distant.envois.length, 3);
    assert.deepEqual(distant.envois[1].affichage, {largeurs: {a: 110, b: 90}});
    assert.deepEqual(distant.etat.ordre, [["g", ["c", "b", "a"]]]);
});

test("une réponse perdue ne rejoue pas deux fois le déplacement", async () => {
    const distant = serveur();
    const pc = await appareil(distant);
    distant.pannes.push("après");
    assert.equal((await pc.faire(p => p.deplacer("g", "a", "b"))).code, "incertain");
    assert.deepEqual(distant.etat.ordre, [["g", ["b", "a", "c"]]]);
    assert.equal((await pc.faire(p => p.reessayer())).code, "enregistre");
    assert.deepEqual(distant.etat.ordre, [["g", ["b", "a", "c"]]]);
});

test("une seule reprise automatique, puis les changements restent disponibles", async () => {
    const distant = serveur();
    const pc = await appareil(distant);
    const concurrent = largeur => async () => distant.ecrire({affichage: {largeurs: {c: largeur}}, revision: distant.etat.revision});
    distant.pannes.push(concurrent(100), concurrent(110));
    const signal = await pc.faire(p => p.regler({largeurs: {a: 120}}));
    assert.deepEqual([signal.code, signal.reprise, distant.envois.length], ["refus", true, 2]);
    assert.equal(pc.preferences.etat().affichage.largeurs.a, 120);
    await pc.faire(p => p.reessayer());
    assert.deepEqual(distant.etat.affichage.largeurs, {a: 120, c: 110});
});

test("une panne garde les réglages sur la page et un droit retiré n’est pas retenté", async () => {
    const distant = serveur();
    const pc = await appareil(distant);
    distant.pannes.push(503, 403);
    let signal = await pc.faire(p => p.regler({visibilite: {a: false}}));
    assert.deepEqual([signal.code, signal.reprise], ["refus", true]);
    assert.deepEqual(pc.preferences.etat().affichage.visibilite, {a: false});
    signal = await pc.faire(p => p.reessayer());
    assert.deepEqual([signal.code, signal.reprise, distant.envois.length], ["refus", false, 2]);
    await pc.faire(p => p.charger(true));
    assert.deepEqual(pc.preferences.etat().affichage.visibilite, {});
});

test("abandonne et signale le réglage d’une colonne disparue, garde les autres", async () => {
    const distant = serveur();
    const pc = await appareil(distant);
    distant.etat.ordre = [["g", ["a", "b"]]];
    let signal = await pc.faire(p => p.regler({largeurs: {a: 120, c: 130}}));
    assert.deepEqual([signal.code, signal.abandons], ["enregistre", 1]);
    assert.deepEqual(distant.etat.affichage.largeurs, {a: 120});
    distant.etat.ordre = [["g", ["a"]]];
    signal = await pc.faire(p => p.deplacer("g", "a", "b"));
    assert.equal(signal.code, "abandon");
    assert.deepEqual(distant.etat.ordre, [["g", ["a"]]]);
});

test("un rétablissement complet n’efface pas un état plus récent sans nouvelle demande", async () => {
    const distant = serveur();
    const [pc, mobile] = [await appareil(distant), await appareil(distant)];
    await pc.faire(p => p.deplacer("g", "a", "c"));
    let signal = await mobile.faire(p => p.restaurerOrdre());
    assert.deepEqual([signal.code, signal.reprise], ["refus", true]);
    assert.deepEqual(distant.etat.ordre, [["g", ["b", "c", "a"]]]);
    assert.equal((await mobile.faire(p => p.reessayer())).restauration, true);
    assert.deepEqual(distant.etat.ordre, [["g", ["a", "b", "c"]]]);

    // Un conflit sur la seule largeur n'empêche pas de restaurer l'ordre.
    await pc.faire(p => p.charger(true));
    await mobile.faire(p => p.regler({largeurs: {a: 120}}));
    signal = await pc.faire(p => p.restaurerOrdre());
    assert.equal(signal.code, "enregistre");
    signal = await mobile.faire(p => p.regler({largeurs: {b: 90}}));
    assert.equal((await pc.faire(p => p.regler({largeurs: null}))).code, "refus");
    assert.deepEqual(distant.etat.affichage.largeurs, {a: 120, b: 90});
});

test("une lecture tardive n’écrase pas un changement local", async () => {
    const distant = serveur();
    const pc = await appareil(distant);
    const lecture = pc.preferences.charger();
    await pc.faire(p => p.deplacer("g", "a", "b"));
    await lecture;
    assert.deepEqual(pc.preferences.etat().ordre, [["g", ["b", "a", "c"]]]);
    assert.equal(pc.preferences.etat().revision, distant.etat.revision);
});

test("l'état fourni par la page évite la première lecture et garde sa révision", async () => {
    const distant = serveur();
    let lectures = 0;
    const termine = new Promise(resoudre => {
        const preferences = creerPreferencesMatrice({
            url: "/p", jeton: () => "jeton", initial: structuredClone(distant.etat),
            signaler: ({code}) => { if (code === "enregistre") resoudre(); },
            requete: (url, options) => {
                if (options.method !== "POST") lectures++;
                return distant.requete(url, options);
            },
        });
        assert.equal(preferences.pret(), true);
        preferences.regler({visibilite: {a: false}});
    });
    await termine;
    assert.equal(lectures, 0);
    assert.deepEqual(distant.etat.affichage.visibilite, {a: false});
});
