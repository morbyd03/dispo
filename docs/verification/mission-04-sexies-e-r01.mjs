import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {setTimeout as pause} from "node:timers/promises";

const origine = "http://localhost:18470";
const sansAttente = process.argv.includes("--sans-attente");
const dossierCaptures = sansAttente ? null : process.argv[2];
const journal = await fs.readFile("/tmp/dispo-sexies-e3-serveur.log", "utf8");
const {comptes} = JSON.parse(journal.match(/^SEXIES_FIXTURE (.+)$/m)[1]);
const profil = await fs.mkdtemp(path.join(os.tmpdir(), "dispo-sexies-e3-firefox-"));

const firefox = spawn("firefox", ["--headless", "--no-remote", "--profile", profil,
    "--remote-debugging-port", "0", "about:blank"]);
let socket;
let contexte;
let sequence = 0;
const enCours = new Map();
const erreurs = [];
const externes = new Set();
const ressources = new Map();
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
    await bidi("session.subscribe", {events: ["log.entryAdded", "network.beforeRequestSent", "network.responseCompleted"]});
    ({context: contexte} = await bidi("browsingContext.create", {type: "tab"}));
    const point = ".dispo-indicateur-attente";
    const libelle = "Des demandes sont en attente de traitement";
    const cliquer = selecteur => evaluer(`document.querySelector(${JSON.stringify(selecteur)}).click(); true`);

    async function mesurer(selecteur) {
        const points = await lire(`(() => {
            const canvas = document.createElement("canvas");
            canvas.width = canvas.height = 1;
            const dessin = canvas.getContext("2d", {willReadFrequently: true});
            const composer = couleurs => {
                dessin.clearRect(0, 0, 1, 1);
                for (const couleur of couleurs) {
                    dessin.fillStyle = couleur;
                    dessin.fillRect(0, 0, 1, 1);
                }
                return [...dessin.getImageData(0, 0, 1, 1).data].slice(0, 3);
            };
            const lum = ([r,g,b]) => {
                const [R,G,B] = [r,g,b].map(x => x / 255).map(x =>
                    x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4);
                return .2126 * R + .7152 * G + .0722 * B;
            };
            return [...document.querySelectorAll(${JSON.stringify(selecteur)})]
                .filter(p => p.getClientRects().length && getComputedStyle(p).visibility === "visible")
                .map(p => {
                    const fond = [];
                    for (let parent = p.parentElement; parent; parent = parent.parentElement) {
                        fond.unshift(getComputedStyle(parent).backgroundColor);
                    }
                    const avant = lum(composer(["white", ...fond]));
                    const couleur = getComputedStyle(p).backgroundColor;
                    const apres = lum(composer(["white", ...fond, couleur]));
                    return {rapport: (Math.max(avant, apres) + .05) / (Math.min(avant, apres) + .05),
                        nom: p.getAttribute("aria-label"), role: p.getAttribute("role"), couleur};
                });
        })()`);
        for (const indication of points) {
            assert.equal(indication.nom, libelle);
            assert.equal(indication.role, "img");
            assert.ok(indication.rapport >= 3, JSON.stringify(indication));
        }
        return points;
    }

    async function verifier(nom, theme, w, selecteurs) {
        await verifierFond(theme);
        assert.deepEqual(await largeur(), [w, w]);
        const valeurs = [];
        for (const selecteur of selecteurs) {
            const points = await mesurer(`${selecteur} ${point}`);
            assert.equal(points.length > 0, !sansAttente, nom + " " + selecteur);
            valeurs.push(...points);
        }
        const minimum = valeurs.length ? Math.min(...valeurs.map(p => p.rapport)).toFixed(2) : "aucun signal";
        console.log(nom, theme, minimum, valeurs[0]?.couleur ?? "");
        if (dossierCaptures && theme === "light") await capture(nom + "-clair");
    }

    if (dossierCaptures) await fs.mkdir(dossierCaptures, {recursive: true});
    await dimension(1440, 900);
    await connecter("admin");
    assert.equal(ressources.get((await aller("/agents/demandes/")).url), 200);
    for (const theme of ["light", "dark"]) {
        await dimension(1440, 900);
        await choisir(theme);
        await verifier("ordinateur-actif", theme, 1440, [".dispo-sidebar", ".dispo-entete"]);
        await cliquer(".dispo-replier");
        await attendre('!!document.querySelector(\'[data-navigation-compacte="true"]\')');
        await verifier("ordinateur-reduit", theme, 1440, [".dispo-sidebar", ".dispo-entete"]);
        await cliquer(".dispo-replier");
        await dimension(390, 844);
        await aller("/agents/");
        await verifier("smartphone-navigation", theme, 390, [".dispo-entete", ".dispo-barre-mobile"]);
        await aller("/menu/");
        await verifier("smartphone-menu", theme, 390, [".dispo-page-menu", ".dispo-barre-mobile", ".dispo-entete"]);
        await aller("/agents/demandes/");
    }
    const {userContext} = await bidi("browser.createUserContext", {});
    ({context: contexte} = await bidi("browsingContext.create", {type: "tab", userContext}));
    await dimension(390, 844);
    await connecter("agent");
    assert.equal((await mesurer(point)).length, 0);
    assert.deepEqual(erreurs, []);
    assert.deepEqual([...externes], []);
    console.log("Agent sans habilitation : aucun signal. Aucun débordement, aucune erreur JavaScript, aucune requête HTTP externe.");
} finally {
    socket?.close();
    firefox.kill("SIGTERM");
    if (firefox.exitCode === null) await Promise.race([new Promise(ok => firefox.once("exit", ok)), pause(1500)]);
    await fs.rm(profil, {recursive: true, force: true});
}
