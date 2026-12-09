import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {setTimeout as pause} from "node:timers/promises";

const origine = "http://localhost:18468";
const dossierCaptures = process.argv[2];
const sansScript = process.argv.includes("--sans-js");
const journal = await fs.readFile("/tmp/dispo-sexies-d-r01-serveur.log", "utf8");
const {comptes, refs, demandes, dispo} = JSON.parse(journal.match(/^SEXIES_FIXTURE (.+)$/m)[1]);
const profil = await fs.mkdtemp(path.join(os.tmpdir(), "dispo-sexies-d-r01-firefox-"));
if (sansScript) await fs.writeFile(path.join(profil, "user.js"), 'user_pref("javascript.enabled", false);\n');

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
    if (!dossierCaptures || sansScript) return;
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
    const cliquer = selecteur => evaluer(`document.querySelector(${JSON.stringify(selecteur)}).click(); true`);
    const focus = selecteur => evaluer(`document.querySelector(${JSON.stringify(selecteur)}).focus(); true`);
    const qualifications = "/agents/qualifications/";
    const droits = "/habilitation/matrice/individuelles/";
    const gestion = "/habilitation/matrice/gestion/";
    const matrices = [
        ["fonctions", "/agents/fonctions/"],
        ["qualifications", qualifications],
        ["profils", "/habilitation/matrice/profils/"],
        ["droits", droits],
        ["gestion", gestion],
    ];
    const lireEtatsQualifications = () => lire(`[...new Set([...document.querySelectorAll(
        ".basculer-cellule:not([hidden]) [data-etat-enregistre], .qualification-archivee .etat-cellule-matrice, [data-etat-statique]:not([hidden]) .etat-cellule-matrice"
    )].map(e => e.className.match(/etat-(valide|non_attribuee|future|expiree|expiration_proche|archivee)(?!-)/)?.[1]).filter(Boolean))].sort()`);
    if (dossierCaptures && !sansScript) await fs.mkdir(dossierCaptures, {recursive: true});
    await dimension(390, 844);
    await connecter("admin");

    if (sansScript) {
        await aller(qualifications);
        assert.equal(await evaluer('document.querySelector("td.cellule-qualification [data-etat-statique]").hidden'), false);
        assert.ok(await evaluer('document.querySelector("td.cellule-qualification .etat-cellule-matrice").textContent.trim().length > 2'));
        await aller(droits);
        assert.equal(await evaluer('getComputedStyle(document.querySelector("[data-cle]")).clipPath'), "none");
        assert.ok(await evaluer('!!document.querySelector(".sources-habilitation summary")'));
        assert.deepEqual(await largeur(), [390, 390]);
        console.log("Sans JavaScript : états textuels, sources héritées et cases natives accessibles.");
    } else {
        for (const [w, h] of [[1440, 900], [1920, 1080], [390, 844], [320, 740]]) {
            await dimension(w, h);
            for (const theme of ["light", "dark"]) {
                await choisir(theme);
                for (const [nom, route] of matrices) {
                    const {url} = await aller(route);
                    assert.equal(ressources.get(url), 200, nom);
                    await verifierFond(theme);
                    await attendre('!!document.querySelector("th [data-poignee]:not([hidden])")');
                    assert.deepEqual(await largeur(), [w, w], nom);
                    const mesure = await lire(`(() => {
                        const cadre = document.querySelector(".conteneur-matrice");
                        const fixe = cadre.querySelector("tbody .nom-matrice");
                        const entete = cadre.querySelector("thead");
                        cadre.scrollIntoView({block: "center"});
                        const avant = fixe.getBoundingClientRect().left;
                        const haut = entete.getBoundingClientRect().top;
                        cadre.scrollLeft = 240;
                        cadre.scrollTop = 90;
                        const visibles = [...cadre.querySelectorAll("tbody .etat-cellule-matrice")].filter(e => e.getClientRects().length);
                        const rogne = visibles.find(e => e.scrollWidth - e.clientWidth > 1);
                        return {horizontal: cadre.scrollLeft, vertical: cadre.scrollTop,
                            nomFixe: Math.abs(avant - fixe.getBoundingClientRect().left) < 1,
                            enteteFixe: Math.abs(haut - entete.getBoundingClientRect().top) < 1,
                            rogne: rogne?.textContent.trim() ?? "", etats: visibles.length};
                    })()`);
                    assert.ok(mesure.etats && mesure.nomFixe && mesure.enteteFixe, JSON.stringify({nom, w, theme, mesure}));
                    assert.equal(mesure.rogne, "", JSON.stringify({nom, w, theme}));
                    if (w <= 390) assert.ok(mesure.horizontal > 0, nom);
                    if (nom !== "gestion") assert.ok(mesure.vertical > 0, nom);
                    if ((w === 1440 && theme === "light") || (w === 390 && theme === "dark")) {
                        await evaluer(`(() => {
                            const cadre = document.querySelector(".conteneur-matrice");
                            const cellule = cadre.querySelector("tbody td.cellule-qualification");
                            const fixes = cadre.querySelectorAll("tbody tr:first-child :is(.nom-matrice, .prenom-matrice)");
                            const bord = Math.max(...[...fixes].map(e => e.getBoundingClientRect().right));
                            cadre.scrollLeft += cellule.getBoundingClientRect().left - bord;
                            cadre.scrollTop = 0;
                            return true;
                        })()`);
                        await capture(`${nom}-${w}-${theme}`);
                    }
                }
            }
        }

        await dimension(1440, 900);
        await aller(qualifications);
        await attendre('!!document.querySelector("[data-basculer]:not([hidden])")');
        assert.deepEqual(await lireEtatsQualifications(), ["archivee", "expiration_proche", "expiree", "future", "non_attribuee", "valide"]);
        await evaluer(`(() => {
            const cellule = document.querySelector('td[data-fin]:not([data-fin=""])[data-modifier="oui"]');
            cellule.querySelector("[data-dates]").click();
            return true;
        })()`);
        await attendre('document.querySelector("#dates-cellule").open');
        await evaluer(`(() => {
            const champ = document.querySelector("#dates-cellule [name=date_expiration]");
            champ.value = "2099-12-30";
            document.querySelector("#appliquer-dates-cellule").click();
            return true;
        })()`);
        await attendre('!!document.querySelector(".prevu-modifier [data-marqueur]:not([hidden])")');
        assert.match(await evaluer('document.querySelector(".prevu-modifier [data-marqueur]").textContent'), /Dates à modifier/);
        assert.equal(await evaluer('document.querySelector(".prevu-modifier [data-date-cellule]").textContent'), "Fin 30/12/2099");
        const lot = await evaluer('document.querySelector("#total-lot").textContent');
        await focus("th[data-ordre-groupe] [data-poignee]");
        await touche("\uE014");
        await attendre('document.querySelector("[data-ordre-message]").textContent === "Ordre enregistré."');
        assert.equal(await evaluer('document.querySelector("#total-lot").textContent'), lot);
        await dimension(1920, 1080);
        await evaluer('document.querySelector("td.prevu-modifier").scrollIntoView({block:"center",inline:"center"}); true');
        await capture("qualifications-dates-preparees");
        await cliquer("#effacer-lot");
        await attendre('!document.querySelector("td.prevu-modifier")');
        await cliquer("[data-ordre-matrice] summary");
        await cliquer("[data-ordre-officiel]");
        await attendre('document.querySelector("[data-ordre-message]").textContent === "Ordre officiel restauré."');

        await dimension(390, 844);
        await aller(droits);
        assert.ok(await evaluer('[...document.querySelectorAll("td [data-libelle-cellule]")].some(e => e.textContent.trim() === "Droit direct")'));
        assert.ok(await evaluer('[...document.querySelectorAll("td [data-libelle-cellule]")].some(e => e.textContent.trim() === "Sans droit direct")'));
        await cliquer(".sources-habilitation summary");
        assert.ok(await evaluer('document.querySelector(".sources-habilitation[open] .provenance-habilitations").textContent.trim().length > 0'));
        await cliquer('input[data-cle][data-present="1"]');
        assert.ok(await evaluer('document.querySelector("[data-ton-cellule=retrait]").textContent.includes("Retrait prévu")'));
        await cliquer("[data-abandon]");
        await attendre('!document.querySelector("[data-ton-cellule=retrait]")');
        await aller(gestion);
        await attendre('!document.querySelector("[data-ajouter]").hidden');
        await cliquer("[data-ajouter]");
        await attendre('!!document.querySelector("[data-creation] .droit-nouveau-profil")');
        await cliquer("[data-creation] .droit-nouveau-profil");
        assert.ok(await evaluer('document.querySelector("[data-creation] .droit-nouveau-profil").textContent.includes("Attribution prévue")'));
        await cliquer("[data-abandon]");
        await attendre('!document.querySelector("[data-creation]")');
        console.log("40 rendus conformes. Six états, dates prévues, droits directs et hérités, profil en préparation, lot, figement et clavier vérifiés.");
    }
    assert.deepEqual(erreurs, []);
    assert.deepEqual([...externes], []);
    console.log("Aucune erreur JavaScript ni requête HTTP externe à l’application.");
} finally {
    socket?.close();
    firefox.kill("SIGTERM");
    if (firefox.exitCode === null) await Promise.race([new Promise(ok => firefox.once("exit", ok)), pause(1500)]);
    await fs.rm(profil, {recursive: true, force: true});
}
