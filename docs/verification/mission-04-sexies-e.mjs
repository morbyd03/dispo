import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {setTimeout as pause} from "node:timers/promises";

const origine = "http://localhost:18469";
const dossierCaptures = process.argv[2];
const journal = await fs.readFile("/tmp/dispo-sexies-e-serveur.log", "utf8");
const {comptes, demandes} = JSON.parse(journal.match(/^SEXIES_FIXTURE (.+)$/m)[1]);
const profil = await fs.mkdtemp(path.join(os.tmpdir(), "dispo-sexies-e-firefox-"));

const firefox = spawn("firefox", ["--headless", "--no-remote", "--profile", profil,
    "--remote-debugging-port", "0", "about:blank"]);
let socket;
let contexte;
let sequence = 0;
const enCours = new Map();
const erreurs = [];
const externes = new Set();
const ressources = new Map();
let bloquerDepot = false;
let requeteBloquee;
const incidents = new Set();
const largeur = async () => lire("[innerWidth, document.documentElement.scrollWidth]");

function bidi(method, params = {}) {
    return new Promise((ok, erreur) => {
        const delai = setTimeout(() => erreur(Error("Firefox ne répond pas à " + method)), 20000);
        const id = ++sequence;
        enCours.set(id, {ok, erreur, delai});
        socket.send(JSON.stringify({id, method, params}));
    });
}

async function evaluer(expression) {
    const reponse = await bidi("script.evaluate", {expression, target: {context: contexte}, awaitPromise: true});
    assert.equal(reponse.type, "success", JSON.stringify(reponse.exceptionDetails));
    return reponse.result.value;
}

async function lire(expression) {
    return JSON.parse(await evaluer(`JSON.stringify(${expression})`));
}

async function aller(route) {
    return bidi("browsingContext.navigate", {context: contexte, url: origine + route, wait: "complete"});
}

async function attendre(expression) {
    for (let tentative = 0; tentative < 80; tentative++) {
        if (await evaluer(expression)) return;
        await pause(50);
    }
    throw Error("Condition absente " + expression);
}

async function dimension(width, height) {
    await bidi("browsingContext.setViewport", {context: contexte, viewport: {width, height}, devicePixelRatio: 1});
}

async function touche(value) {
    await bidi("input.performActions", {context: contexte, actions: [{
        type: "key", id: "clavier", actions: [{type: "keyDown", value}, {type: "keyUp", value}],
    }]});
}

async function choisir(mode) {
    await evaluer(`(() => {
        const choix = document.querySelector("[data-preference-theme]");
        choix.value = "${mode}";
        choix.dispatchEvent(new Event("change", {bubbles: true}));
        return true;
    })()`);
}

async function verifierFond(mode) {
    const fond = mode === "dark" ? "rgb(24, 28, 34)" : "rgb(244, 245, 247)";
    await attendre(`getComputedStyle(document.documentElement).backgroundColor === "${fond}"`);
}

async function connecter(compte) {
    await aller("/connexion/");
    await evaluer(`(() => {
        document.querySelector("[name=username]").value = ${JSON.stringify(comptes[compte].login)};
        const champ = document.querySelector("[name=password]");
        champ.value = "DiSPo-Sexies-A-Seulement-Fictif!27";
        champ.focus();
        return true;
    })()`);
    await touche("\uE007");
    await attendre('location.pathname !== "/connexion/" && document.readyState === "complete"');
}

async function capture(nom) {
    if (!dossierCaptures) return;
    const {data} = await bidi("browsingContext.captureScreenshot", {context: contexte});
    await fs.writeFile(path.join(dossierCaptures, nom + ".png"), Buffer.from(data, "base64"));
}

try {
    const port = await new Promise((ok, erreur) => {
        const delai = setTimeout(() => erreur(Error("Firefox BiDi indisponible")), 12000);
        const lirePort = donnees => {
            const resultat = donnees.toString().match(/WebDriver BiDi listening on ws:\/\/[^:]+:(\d+)/);
            if (resultat) { clearTimeout(delai); ok(resultat[1]); }
        };
        firefox.stdout.on("data", lirePort);
        firefox.stderr.on("data", lirePort);
        firefox.once("error", erreur);
    });
    socket = new WebSocket(`ws://127.0.0.1:${port}/session`);
    await new Promise((ok, erreur) => { socket.onopen = ok; socket.onerror = erreur; });
    socket.onmessage = ({data}) => {
        const message = JSON.parse(data);
        if (message.method === "log.entryAdded" && message.params.type === "javascript" && message.params.level === "error") {
            erreurs.push(message.params.text);
        }
        if (message.method === "network.beforeRequestSent" && message.params.context) {
            const url = new URL(message.params.request.url);
            if (["http:", "https:"].includes(url.protocol) && url.origin !== origine) externes.add(url.href);
        }
        if (message.method === "network.fetchError") incidents.add(message.params.request.request);
        if (message.method === "network.beforeRequestSent" && message.params.isBlocked) {
            const demande = message.params.request;
            if (bloquerDepot && demande.method === "POST") {
                requeteBloquee = demande.request;
                bidi("network.failRequest", {request: demande.request});
            } else {
                bidi("network.continueRequest", {request: demande.request});
            }
        }
        if (message.method === "network.responseCompleted" && message.params.context) {
            const {url, status} = message.params.response;
            ressources.set(url, status);
        }
        const rappel = enCours.get(message.id);
        if (rappel) {
            enCours.delete(message.id);
            clearTimeout(rappel.delai);
            if (message.error) rappel.erreur(Error(message.message));
            else rappel.ok(message.result);
        }
    };
    const session = await bidi("session.new", {capabilities: {alwaysMatch: {
        unhandledPromptBehavior: {beforeUnload: "ignore", confirm: "accept"},
    }}});
    console.log("Firefox", session.capabilities.browserVersion);
    await bidi("session.subscribe", {events: ["log.entryAdded", "network.beforeRequestSent", "network.responseCompleted", "network.fetchError"]});
    ({context: contexte} = await bidi("browsingContext.create", {type: "tab"}));
    const qualifications = "/agents/qualifications/";
    const journalURL = "/journal/";
    const historique = "/profil/?rubrique=mes-demandes#mes-demandes";
    const demande = "/profil/demander/qualification/";
    const fiche = `/agents/${comptes.agent.agent}/modifier/`;
    let contexteUtilisateur;
    const ouvrirCompte = async compte => {
        const {userContext} = await bidi("browser.createUserContext", {});
        contexteUtilisateur = userContext;
        ({context: contexte} = await bidi("browsingContext.create", {type: "tab", userContext}));
        await dimension(1440, 900);
        await connecter(compte);
    };
    const verifier = async (route, statut) => {
        const {url} = await aller(route);
        assert.equal(ressources.get(url), statut, route);
        assert.equal(new URL(url).pathname, new URL(route, origine).pathname, route);
    };
    if (dossierCaptures) await fs.mkdir(dossierCaptures, {recursive: true});
    await ouvrirCompte("lecteur");
    await verifier(fiche, 200);
    await verifier(qualifications, 403);
    await ouvrirCompte("delegue");
    await verifier(qualifications, 200);
    assert.ok(await evaluer('!!document.querySelector("td[data-attribuee=non] [data-basculer]")'));
    assert.ok(await evaluer('!!document.querySelector("td[data-attribuee=oui]:not(:has([data-basculer]))")'));
    await ouvrirCompte("journal");
    await verifier(journalURL, 200);
    await verifier(qualifications, 403);
    await ouvrirCompte("admin");
    await verifier(qualifications, 200);
    await verifier(journalURL, 200);
    console.log("E-T01 : fiche et refus de matrice pour le lecteur, délégation partielle, journal indépendant et administration.");

    const rapportContraste = [];
    async function contraste(route, cibles, ouvrir = "") {
        await aller(route);
        if (ouvrir) await evaluer(`document.querySelector(${JSON.stringify(ouvrir)}).open = true; true`);
        for (const [nom, selecteur, indicateur = false] of cibles) {
            const paires = await lire(`(() => {
                const cadre = document.createElement("canvas");
                cadre.width = cadre.height = 1;
                const dessin = cadre.getContext("2d", {willReadFrequently: true});
                function rgba(valeur) {
                    dessin.clearRect(0, 0, 1, 1);
                    dessin.fillStyle = valeur;
                    dessin.fillRect(0, 0, 1, 1);
                    const [r, g, b, a] = dessin.getImageData(0, 0, 1, 1).data;
                    return [r, g, b, a / 255];
                }
                function sur(f, a) {
                    return a.map((v, i) => f[i] * f[3] + v * (1 - f[3]));
                }
                function luminance(rgb) {
                    const lin = rgb.map(x => x / 255).map(x => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4);
                    return lin[0] * .2126 + lin[1] * .7152 + lin[2] * .0722;
                }
                const minimum = [...document.querySelectorAll(${JSON.stringify(selecteur)})].filter(e => e.getClientRects().length);
                return minimum.map(e => {
                    const parents = [];
                    const indicateur = ${indicateur};
                    for (let p = indicateur ? e.parentElement : e; p; p = p.parentElement) {
                        parents.push(rgba(getComputedStyle(p).backgroundColor));
                    }
                    const fond = parents.reverse().reduce((a, f) => sur(f, a), [255, 255, 255]);
                    const style = getComputedStyle(e);
                    const texte = sur(rgba(indicateur ? style.backgroundColor : style.color), fond);
                    const lum = [luminance(texte), luminance(fond)];
                    return (Math.max(...lum) + .05) / (Math.min(...lum) + .05);
                }).filter(Number.isFinite);
            })()`);
            assert.ok(paires.length, nom);
            rapportContraste.push([nom, Number(Math.min(...paires).toFixed(2))]);
        }
    }
    await dimension(390, 844);
    for (const theme of ["light", "dark"]) {
        await choisir(theme);
        await verifierFond(theme);
        await contraste("/agents/", [
            [theme + " · liens de fiche", ".annuaire-fiche"],
            [theme + " · ajout", ".annuaire .dispo-bouton-principal"],
            [theme + " · indicateur d’attente", ".dispo-indicateur-attente[aria-label]", true],
        ]);
        await contraste(qualifications, [
            [theme + " · états des qualifications", ".etat-cellule-matrice"],
            [theme + " · dates", ".dates-cellule:not([hidden])"],
        ]);
        await contraste("/habilitation/matrice/individuelles/", [
            [theme + " · héritage", ".sources-habilitation summary"],
        ]);
        await contraste(journalURL, [[theme + " · étiquettes du journal", ".journal-etiquette"]]);
        await contraste(`/agents/demandes/${demandes.lot}/`, [
            [theme + " · tout accepter", "[data-decider-tout=accepte]"],
            [theme + " · tout refuser", "[data-decider-tout=refuse]"],
        ], "details:has([data-decisions-demande])");
    }
    console.log("E-T03 · rapports minimaux par paire de couleurs", JSON.stringify(rapportContraste));

    await ouvrirCompte("agent");
    await verifier(qualifications, 403);
    await verifier(journalURL, 403);
    await dimension(320, 740);
    await verifier(demande, 200);
    await choisir("dark");
    const prepararer = index => evaluer(`(() => {
        const c = [...document.querySelectorAll('[data-cible-demande]:has(select option[value=attribuer])')][${index}];
        c.querySelector("details").open = true;
        const s = c.querySelector("select");
        s.value = "attribuer";
        s.dispatchEvent(new Event("change", {bubbles:true}));
        return c.dataset.nom;
    })()`);
    const premier = await prepararer(0);
    await attendre('document.querySelectorAll("[data-elements-prepares] li").length === 1');
    const flux = await evaluer('getComputedStyle(document.querySelector("[data-envoi-demande]")).position');
    const second = await prepararer(1);
    await attendre('document.querySelectorAll("[data-elements-prepares] li").length === 2');
    const fixe = await evaluer('getComputedStyle(document.querySelector("[data-envoi-demande]")).position');
    await evaluer(`(() => {
        const recherche = document.querySelector("[data-recherche-elements]");
        recherche.value = "Introuvable-E";
        recherche.dispatchEvent(new Event("input", {bubbles:true}));
        return true;
    })()`);
    await attendre('!document.querySelector("[data-aucune-cible]").hidden');
    const recap = await evaluer('document.querySelector("[data-elements-prepares]").innerText');
    assert.ok(recap.includes(premier) && recap.includes(second));
    assert.deepEqual(await largeur(), [320, 320]);
    await evaluer('document.querySelector("[data-recapitulatif-demande]").scrollIntoView({block:"center"}); true');
    await capture("selection-masquee-320-sombre");
    console.log("E-T02 : deux choix masqués conservés, barre", flux, "pour un choix et", fixe, "pour deux.");

    const contexteDemande = contexte;
    ({context: contexte} = await bidi("browsingContext.create", {type: "tab", userContext: contexteUtilisateur}));
    await aller(historique);
    const nbAvant = await evaluer('document.querySelectorAll("main article").length');
    const historiqueAvant = await evaluer('document.querySelector("main").textContent');
    const contexteHistorique = contexte;
    contexte = contexteDemande;
    const {intercept} = await bidi("network.addIntercept", {
        phases: ["beforeRequestSent"], urlPatterns: [{type: "string", pattern: origine + demande}],
    });
    bloquerDepot = true;
    const cliquerDepot = evaluer('document.querySelector("button[value=deposer]").click(); true').catch(() => undefined);
    for (let i = 0; i < 80 && !incidents.has(requeteBloquee); i++) await pause(50);
    await cliquerDepot;
    assert.ok(requeteBloquee && incidents.has(requeteBloquee), "Le POST doit être interrompu avant envoi");
    await bidi("network.removeIntercept", {intercept});
    contexte = contexteHistorique;
    await aller(historique);
    assert.equal(await evaluer('document.querySelectorAll("main article").length'), nbAvant);
    assert.equal(await evaluer('document.querySelector("main").textContent'), historiqueAvant);
    console.log("E-T04 : POST interrompu avant envoi, historique identique après reprise.");
    assert.deepEqual(erreurs, []);
    assert.deepEqual([...externes], []);
    console.log("Aucune erreur JavaScript ni requête HTTP externe.");
} finally {
    socket?.close();
    firefox.kill("SIGTERM");
    if (firefox.exitCode === null) await Promise.race([new Promise(ok => firefox.once("exit", ok)), pause(1500)]);
    await fs.rm(profil, {recursive: true, force: true});
}
