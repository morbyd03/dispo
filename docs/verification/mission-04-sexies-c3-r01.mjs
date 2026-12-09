import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {setTimeout as pause} from "node:timers/promises";

const origine = "http://localhost:18465";
const dossierCaptures = process.argv[2];
const reduire = process.argv.includes("--reduire");
const journal = await fs.readFile("/tmp/dispo-sexies-c3-r01-serveur.log", "utf8");
const {comptes} = JSON.parse(journal.match(/^SEXIES_FIXTURE (.+)$/m)[1]);
const profil = await fs.mkdtemp(path.join(os.tmpdir(), "dispo-sexies-c3-r01-firefox-"));
if (reduire) await fs.writeFile(path.join(profil, "user.js"), 'user_pref("ui.prefersReducedMotion", 1);\n');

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
    if (!dossierCaptures || reduire) return;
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
    const session = await bidi("session.new", {capabilities: {alwaysMatch: {unhandledPromptBehavior: {beforeUnload: "ignore"}}}});
    console.log("Firefox", session.capabilities.browserVersion);
    await bidi("session.subscribe", {events: ["log.entryAdded", "network.beforeRequestSent", "network.responseCompleted"]});
    ({context: contexte} = await bidi("browsingContext.create", {type: "tab"}));
    const qualifs = "/agents/qualifications/";
    const routes = [qualifs, "/agents/fonctions/", "/habilitation/matrice/profils/",
        "/habilitation/matrice/individuelles/", "/habilitation/matrice/gestion/"];
    const visuel = ".dispo-glissement-matrice";
    const repere = ".dispo-glissement-repere";
    const cliquer = selecteur => evaluer(`document.querySelector(${JSON.stringify(selecteur)}).click(); true`);
    const ordre = cle => lire(`[...document.querySelectorAll("th[data-ordre-${cle}]")].map(e => e.dataset[${JSON.stringify(cle === "colonne" ? "ordreColonne" : "ordreGroupe")}])`);
    const propre = () => attendre(`!document.querySelector("${visuel}, [data-glissement], [data-glissement-source]")`);
    const enregistrer = () => attendre('document.querySelector("[data-ordre-message]").textContent === "Ordre enregistré."');
    const ouvert = () => attendre('!!document.querySelector("th [data-poignee]:not([hidden])")');
    const animations = () => evaluer("window.transitionsR01");
    const instrumenter = () => evaluer(`(() => {
        const animer = Element.prototype.animate;
        window.transitionsR01 = 0;
        Element.prototype.animate = function(...argumentsAnimation) {
            if (this.matches("th[data-ordre-colonne], th[data-ordre-groupe]")) window.transitionsR01++;
            return animer.apply(this, argumentsAnimation);
        };
        return true;
    })()`);

    function pointeur(type, actions) {
        return bidi("input.performActions", {context: contexte, actions: [
            {type: "pointer", id: type, parameters: {pointerType: type}, actions},
        ]});
    }

    async function positions(cle) {
        return lire(`(() => {
            const cadre = document.querySelector(".conteneur-matrice");
            cadre.scrollIntoView({block: "center", inline: "nearest"});
            const candidats = [...cadre.querySelectorAll("th[data-ordre-${cle}]")];
            const mesures = [];
            for (const [i, source] of candidats.entries()) {
                const cible = candidats[i + 1];
                if (!cible || source.dataset.groupeColonne !== cible.dataset.groupeColonne) continue;
                const bouton = source.querySelector("[data-poignee]");
                const limite = cadre.getBoundingClientRect();
                const fixes = cadre.querySelectorAll("thead .prenom-matrice, thead .nom-matrice");
                const gauche = Math.max(limite.left, ...[...fixes].map(fixe => fixe.getBoundingClientRect().right));
                const r = bouton.getBoundingClientRect();
                cadre.scrollLeft += Math.max(0, r.left + r.width / 2 - gauche - 22);
                const a = bouton.getBoundingClientRect();
                const b = cible.getBoundingClientRect();
                const x = Math.round(a.left + a.width / 2);
                const y = Math.round(a.top + a.height / 2);
                const min = Math.max(b.left + 5, x + 12);
                const max = Math.min(b.right - 5, limite.right - 35);
                const ciblePointeur = document.elementFromPoint(x, y);
                if (y <= 60 || y >= innerHeight || min > max || ciblePointeur?.closest("[data-poignee]") !== bouton) {
                    mesures.push({x, y, min, max, gauche, element: ciblePointeur?.className});
                    continue;
                }
                return {x, y, destination: Math.round((min + max) / 2),
                    source: source.dataset.ordreColonne ?? source.dataset.ordreGroupe,
                    cible: cible.dataset.ordreColonne ?? cible.dataset.ordreGroupe,
                    libelle: source.textContent.trim().replace(/\\s+/g, " ")};
            }
            return {mesures};
        })()`);
    }

    async function glisser(type, cle) {
        const points = await positions(cle);
        assert.ok(!points.mesures, "Deux en-têtes déplaçables doivent être visibles " + JSON.stringify(points.mesures));
        const {x, y, destination, libelle} = points;
        await pointeur(type, [{type: "pointerMove", x, y}, {type: "pointerDown", button: 0}]);
        await pointeur(type, [{type: "pointerMove", x: x + 2, y, duration: 40}]);
        assert.equal(await evaluer(`!!document.querySelector("${visuel}")`), false);
        await pointeur(type, [{type: "pointerMove", x: destination, y, duration: 200}]);
        await attendre(`!document.querySelector("${repere}")?.hidden && !!document.querySelector("${visuel}")`);
        assert.equal(await evaluer('document.querySelector(".dispo-glissement-apercu strong").textContent'), libelle);
        assert.equal(await evaluer('document.querySelector(".dispo-glissement-apercu small").textContent'), cle === "groupe" ? "Catégorie" : "Colonne");
        assert.ok(await evaluer(`(() => {
            const calque = document.querySelector("${visuel}");
            return calque.getAttribute("aria-hidden") === "true" &&
                getComputedStyle(calque).pointerEvents === "none" &&
                !calque.querySelector("[id], button, a, input") &&
                getComputedStyle(calque.firstElementChild).opacity < 1;
        })()`));
        return points;
    }

    async function verifierDepot(type, cle, points) {
        await pointeur(type, [{type: "pointerUp", button: 0}]);
        await propre();
        await enregistrer();
        const actuel = await ordre(cle);
        assert.equal(actuel.indexOf(points.source), actuel.indexOf(points.cible) + 1);
    }

    if (dossierCaptures && !reduire) await fs.mkdir(dossierCaptures, {recursive: true});
    await dimension(1440, 900);
    await connecter("admin");
    await choisir("light");
    await aller(qualifs);
    await ouvert();
    assert.equal(await evaluer('matchMedia("(prefers-reduced-motion: reduce)").matches'), reduire);
    await instrumenter();

    if (reduire) {
        const points = await glisser("mouse", "colonne");
        await verifierDepot("mouse", "colonne", points);
        assert.equal(await animations(), 0);
        console.log("Mouvement réduit : aperçu et repère visibles au geste, aucune transition des en-têtes.");
    } else {
        await cliquer("button[data-basculer]:not([hidden])");
        await attendre('!document.querySelector("#barre-lot").hidden');
        const lotAvant = await evaluer('document.querySelector("#total-lot").textContent');
        const initial = await ordre("colonne");
        let points = await glisser("mouse", "colonne");
        const positionAvant = await evaluer('document.querySelector(".dispo-glissement-apercu").getBoundingClientRect().x');
        await pointeur("mouse", [{type: "pointerMove", x: points.destination + 8, y: points.y, duration: 100}]);
        assert.ok(await evaluer('document.querySelector(".dispo-glissement-apercu").getBoundingClientRect().x') > positionAvant);
        await capture("colonne-souris-1440-clair");
        await verifierDepot("mouse", "colonne", points);
        assert.notDeepEqual(await ordre("colonne"), initial);
        assert.ok(await animations() > 0);
        assert.equal(await evaluer('document.querySelector("#total-lot").textContent'), lotAvant);
        const clavierAvant = await ordre("groupe");
        await evaluer('document.querySelector("th[data-ordre-groupe] [data-poignee]").focus(); true');
        await touche("\uE014");
        await enregistrer();
        assert.notDeepEqual(await ordre("groupe"), clavierAvant);
        await propre();

        await choisir("dark");
        points = await glisser("mouse", "groupe");
        await capture("categorie-souris-1440-sombre");
        await verifierDepot("mouse", "groupe", points);
        await cliquer("#effacer-lot");

        await dimension(390, 844);
        await aller(qualifs);
        await ouvert();
        let tactile = await glisser("touch", "colonne");
        await capture("colonne-tactile-390-sombre");
        await verifierDepot("touch", "colonne", tactile);
        tactile = await glisser("touch", "colonne");
        const defilement = await evaluer('document.querySelector(".conteneur-matrice").scrollLeft');
        const bord = await evaluer('Math.floor(document.querySelector(".conteneur-matrice").getBoundingClientRect().right - 6)');
        await pointeur("touch", [{type: "pointerMove", x: bord, y: tactile.y, duration: 140}, {type: "pause", duration: 260}]);
        assert.ok(await evaluer('document.querySelector(".conteneur-matrice").scrollLeft') > defilement);
        const avantAnnulation = await ordre("colonne");
        await touche("\uE00C");
        await propre();
        await pointeur("touch", [{type: "pointerUp", button: 0}]);
        assert.deepEqual(await ordre("colonne"), avantAnnulation);

        await dimension(1440, 900);
        await aller("/habilitation/matrice/individuelles/");
        await ouvert();
        const avantInterruption = await ordre("colonne");
        await glisser("mouse", "colonne");
        await evaluer(`(() => {
            const poignee = document.querySelector("[data-glissement]");
            const evenement = new Event("dispo:matrice-en-attente");
            poignee.closest("#resultats-matrice").dispatchEvent(evenement);
            return true;
        })()`);
        await propre();
        await pointeur("mouse", [{type: "pointerUp", button: 0}]);
        assert.deepEqual(await ordre("colonne"), avantInterruption);
        // Une perte de capture provoquée ne doit ni déplacer ni laisser de calque.
        await evaluer('document.addEventListener("pointerdown", e => { window.pointeurR01 = e.pointerId; }, {once: true, capture: true}); true');
        await glisser("mouse", "colonne");
        await evaluer(`(() => {
            const poignee = document.querySelector("[data-glissement]");
            if (!poignee.hasPointerCapture(window.pointeurR01)) throw Error("Capture du pointeur absente");
            poignee.releasePointerCapture(window.pointeurR01);
            return true;
        })()`);
        await pointeur("mouse", [{type: "pointerUp", button: 0}]);
        await propre();
        assert.deepEqual(await ordre("colonne"), avantInterruption);

        for (const [w, h] of [[1440, 900], [390, 844], [320, 740]]) {
            await dimension(w, h);
            for (const theme of ["light", "dark"]) {
                await choisir(theme);
                for (const route of routes) {
                    const navigation = await aller(route);
                    assert.equal(ressources.get(navigation.url), 200, route);
                    await verifierFond(theme);
                    await ouvert();
                    assert.deepEqual(await largeur(), [w, w], route);
                    await propre();
                }
            }
        }
        console.log("30 rendus conformes. Souris, toucher simulé, catégories, défilement, lot, clavier et nettoyage vérifiés.");
    }
    assert.deepEqual(erreurs, []);
    assert.deepEqual([...externes], []);
    console.log("Aucune erreur JavaScript ni requête HTTP externe.");
} finally {
    socket?.close();
    firefox.kill("SIGTERM");
    if (firefox.exitCode === null) await Promise.race([new Promise(ok => firefox.once("exit", ok)), pause(1500)]);
    await fs.rm(profil, {recursive: true, force: true});
}
