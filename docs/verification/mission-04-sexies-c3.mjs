import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {setTimeout as pause} from "node:timers/promises";

const origine = "http://localhost:18464";
const dossierCaptures = process.argv[2];
const sansScript = process.argv.includes("--sans-js");
const journal = await fs.readFile("/tmp/dispo-sexies-c3-serveur.log", "utf8");
const {comptes, refs} = JSON.parse(journal.match(/^SEXIES_FIXTURE (.+)$/m)[1]);
const profil = await fs.mkdtemp(path.join(os.tmpdir(), "dispo-sexies-c3-firefox-"));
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
    const session = await bidi("session.new", {capabilities: {alwaysMatch: {unhandledPromptBehavior: {beforeUnload: "ignore"}}}});
    console.log("Firefox", session.capabilities.browserVersion);
    await bidi("session.subscribe", {events: ["log.entryAdded", "network.beforeRequestSent", "network.responseCompleted"]});
    ({context: contexte} = await bidi("browsingContext.create", {type: "tab"}));
    const cliquer = selecteur => evaluer(`document.querySelector(${JSON.stringify(selecteur)}).click(); true`);
    const focus = selecteur => evaluer(`document.querySelector(${JSON.stringify(selecteur)}).focus(); true`);
    const urlQualifications = "/agents/qualifications/";
    const ajout = "a[data-ouvrir-dialogue='panneau']";
    const ordreGroupes = () => lire('[...document.querySelectorAll("th[data-ordre-groupe]")].map(e => e.dataset.ordreGroupe)');
    const ordreColonnes = () => lire('[...document.querySelectorAll("th[data-ordre-colonne]")].map(e => e.dataset.ordreColonne)');
    const sauve = () => attendre('document.querySelector("[data-ordre-message]").textContent === "Ordre enregistré."');
    const ouvert = () => attendre('!!document.querySelector("#dispo-dialogue[open] [data-formulaire-dialogue]")');
    const saisir = (selecteur, valeur) => evaluer(`(() => {
        const champ = document.querySelector(${JSON.stringify(selecteur)});
        champ.value = ${JSON.stringify(valeur)};
        champ.dispatchEvent(new Event("input", {bubbles: true}));
        return champ.value;
    })()`);
    if (dossierCaptures && !sansScript) await fs.mkdir(dossierCaptures, {recursive: true});
    await dimension(390, 844);
    await connecter("admin");
    await aller("/agents/");

    if (sansScript) {
        await cliquer(ajout);
        await attendre('location.pathname === "/agents/ajouter/" && document.readyState === "complete"');
        assert.ok(await evaluer('!!document.querySelector("main [name=matricule]")'));
        assert.deepEqual(await largeur(), [390, 390]);
        await aller(urlQualifications);
        assert.ok(await evaluer('!!document.querySelector("main table") && document.querySelector("[data-ordre-matrice]").hidden'));
        console.log("Sans JavaScript : ajout autonome, matrice consultable et ordre officiel.");
    } else {
        await choisir("dark");
        await verifierFond("dark");
        await cliquer(ajout);
        await ouvert();
        await verifierFond("dark");
        const avant = await evaluer('document.activeElement.id');
        assert.equal(avant, "titre-dispo-dialogue");
        await capture("panneau-ajout-390-sombre");
        await touche("\uE00C");
        await attendre('!document.querySelector("#dispo-dialogue").open');
        assert.ok(await evaluer('document.activeElement.matches("a[data-ouvrir-dialogue]")'));
        await cliquer(ajout);
        await ouvert();
        for (const [nom, valeur] of Object.entries({
            matricule: comptes.agent.login, nom: "Fictif", prenom: "Vérification",
            email: "controle-c3@example.test",
        })) await saisir(`#dispo-dialogue [name=${nom}]`, valeur);
        await evaluer(`(() => {
            const grade = document.querySelector("#dispo-dialogue [name=grade]");
            grade.selectedIndex = 1;
            return true;
        })()`);
        await cliquer("#dispo-dialogue [type=submit]");
        await attendre('!!document.querySelector("#dispo-dialogue .errorlist")');
        assert.equal(await evaluer('document.querySelector("#dispo-dialogue [name=email]").value'), "controle-c3@example.test");
        assert.ok(await evaluer('document.activeElement.matches("[aria-invalid=true], [data-erreurs-formulaire]")'));
        await capture("panneau-erreur-390-sombre");
        await saisir("#dispo-dialogue [name=matricule]", "08973");
        await cliquer("#dispo-dialogue [type=submit]");
        await attendre('!!document.querySelector("[data-toast]") && !document.querySelector("#dispo-dialogue").open');
        assert.ok(await evaluer('document.querySelector("[data-toast]").textContent.includes("Agent créé")'));
        await saisir('[name=recherche]', "ARCHIPEL");
        await attendre('location.search.includes("ARCHIPEL") && document.querySelector("[data-compteur]").textContent.includes("1 résultat")');
        await saisir('[name=recherche]', "00702");
        await attendre('location.search.includes("00702") && document.querySelector("[data-compteur]").textContent.includes("1 résultat")');
        await saisir('[name=recherche]', "07029999");
        await attendre('!!document.querySelector(".dispo-etat-liste")');
        await aller("/agents/");

        await dimension(1440, 900);
        await cliquer('[data-tri="grade"]');
        await attendre(`!!document.querySelector('th[aria-sort="ascending"] [data-tri="grade"]')`);
        await evaluer(`(() => {
            const grade = document.querySelector(".recherche-annuaire [name=grade]");
            grade.selectedIndex = 1;
            grade.dispatchEvent(new Event("change", {bubbles: true}));
            return true;
        })()`);
        await attendre('!!document.querySelector("[data-criteres-actifs] button")');
        await cliquer("[data-criteres-actifs] button");
        await attendre('!location.search.includes("grade=") && document.querySelector("[data-criteres-actifs]").hidden');
        await aller("/referentiels/grades/?recherche=experimental");
        await cliquer(".dispo-actions-secondaires summary");
        await cliquer(`[href="/referentiels/grades/${refs.grade_archive}/reactiver/"]`);
        await ouvert();
        await capture("confirmation-1440-sombre");
        await touche("\uE00C");
        await attendre('!document.querySelector("#dispo-dialogue").open');
        assert.ok(await evaluer('document.activeElement.matches("[data-ouvrir-dialogue]")'));

        await choisir("light");
        await aller(urlQualifications);
        await attendre('!!document.querySelector("th[data-groupe-colonne] button:not([hidden])")');
        const officiel = await ordreColonnes();
        const groupesOfficiels = await ordreGroupes();
        assert.ok(groupesOfficiels.length >= 2);
        assert.equal(await evaluer('document.querySelector("#barre-lot").hidden'), true);
        await cliquer("button[data-basculer]:not([hidden])");
        await attendre('!document.querySelector("#barre-lot").hidden');
        const lot = await evaluer('document.querySelector("#total-lot").textContent');
        await evaluer('document.querySelector("th[data-ordre-groupe] [data-poignee]").focus(); true');
        await touche("\uE014");
        await sauve();
        const personnalises = await ordreGroupes();
        assert.notDeepEqual(personnalises, groupesOfficiels);
        assert.equal(await evaluer('document.querySelector("#total-lot").textContent'), lot);
        assert.ok(await evaluer(`(() => {
            const lire = (parent, selecteur) => [...parent.querySelectorAll(selecteur)].map(e => e.dataset.ordreColonne).join();
            return lire(document, "th[data-ordre-colonne]") === lire(document.querySelector("tbody tr"), "td[data-ordre-colonne]");
        })()`));
        await capture("matrice-lot-1440-clair");

        // Un second contexte a ses propres cookies et retrouve le choix enregistré.
        const premierContexte = contexte;
        const {userContext} = await bidi("browser.createUserContext", {});
        ({context: contexte} = await bidi("browsingContext.create", {type: "tab", userContext}));
        await dimension(390, 844);
        await connecter("admin");
        await aller(urlQualifications);
        await attendre('!!document.querySelector("th[data-ordre-groupe] button:not([hidden])")');
        assert.deepEqual(await ordreGroupes(), personnalises);
        assert.ok(await evaluer('document.querySelector("#barre-lot").hidden'));
        const paire = await lire(`(() => {
            const th = [...document.querySelectorAll("th[data-groupe-colonne]")];
            const index = th.findIndex((e, i) => e.dataset.groupeColonne === th[i + 1]?.dataset.groupeColonne);
            return [th[index].dataset.ordreColonne, th[index + 1].dataset.ordreColonne];
        })()`);
        const positionPoignee = id => `th[data-ordre-colonne="${id}"] [data-poignee]`;
        const points = await lire(`(() => {
            const debut = document.querySelector('${positionPoignee(paire[0])}');
            const fin = document.querySelector('${positionPoignee(paire[1])}');
            fin.scrollIntoView({block: "center", inline: "center"});
            return [debut, fin].map(e => {
                const cadre = e.getBoundingClientRect();
                return [Math.round(cadre.x + cadre.width / 2), Math.round(cadre.y + cadre.height / 2)];
            });
        })()`);
        // Les largeurs historiques peuvent placer la poignée sous les colonnes fixes à 390.
        // En paysage le geste tactile reste testable sans sortir du cadre défilable.
        if (points.some(([x]) => x < 175 || x > 385)) {
            await dimension(844, 390);
        }
        const [[x, y], [x2, y2]] = await lire(`(() => {
            const debut = document.querySelector('${positionPoignee(paire[0])}');
            const fin = document.querySelector('${positionPoignee(paire[1])}');
            fin.scrollIntoView({block: "center", inline: "center"});
            return [debut, fin].map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.x + r.width / 2), Math.round(r.y + r.height / 2)]; });
        })()`);
        await bidi("input.performActions", {context: contexte, actions: [{
            type: "pointer", id: "doigt", parameters: {pointerType: "touch"}, actions: [
                {type: "pointerMove", x, y}, {type: "pointerDown", button: 0},
                {type: "pointerMove", x: x2, y: y2, duration: 250},
                {type: "pointerUp", button: 0},
            ],
        }]});
        await sauve();
        const ordreApresToucher = await ordreColonnes();
        assert.ok(ordreApresToucher.indexOf(paire[0]) > ordreApresToucher.indexOf(paire[1]));
        await capture("matrice-tactile");
        const secondContexte = contexte;

        const {userContext: autre} = await bidi("browser.createUserContext", {});
        ({context: contexte} = await bidi("browsingContext.create", {type: "tab", userContext: autre}));
        await connecter("tech");
        await aller(urlQualifications);
        await attendre('!!document.querySelector("th[data-ordre-groupe] button:not([hidden])")');
        assert.deepEqual(await ordreGroupes(), groupesOfficiels);
        assert.deepEqual(await ordreColonnes(), officiel);
        await bidi("browsingContext.close", {context: contexte});
        contexte = secondContexte;
        await cliquer("[data-ordre-matrice] summary");
        await evaluer(`(() => {
            window.fetchAvantErreur = window.fetch;
            window.fetch = (url, options) => options?.method === "POST" && String(url).includes("/preferences/matrices/")
                ? Promise.resolve(new Response(JSON.stringify({erreur: "Le stockage des préférences est indisponible."}),
                    {status: 503, headers: {"Content-Type": "application/json"}}))
                : window.fetchAvantErreur(url, options);
            return true;
        })()`);
        await cliquer("[data-ordre-officiel]");
        await attendre('document.querySelector("[data-ordre-message]").textContent.includes("indisponible")');
        assert.deepEqual(await ordreColonnes(), ordreApresToucher);
        await evaluer('window.fetch = window.fetchAvantErreur; true');
        await cliquer("[data-ordre-reessayer]");
        await attendre('document.querySelector("[data-ordre-message]").textContent === "Ordre officiel restauré."');
        assert.deepEqual(await ordreColonnes(), officiel);
        await bidi("browsingContext.close", {context: contexte});
        contexte = premierContexte;
        await cliquer("#effacer-lot");
        await attendre('document.querySelector("#barre-lot").hidden');

        const routes = ["/agents/", "/agents/ajouter/", "/referentiels/grades/", urlQualifications,
            "/agents/fonctions/", "/habilitation/matrice/profils/", "/habilitation/matrice/individuelles/",
            "/habilitation/matrice/gestion/"];
        const anomalies = [];
        for (const [w, h] of [[1440, 900], [1920, 1080], [390, 844], [320, 740]]) {
            await dimension(w, h);
            for (const mode of ["light", "dark"]) {
                await choisir(mode);
                for (const route of routes) {
                    const navigation = await aller(route);
                    assert.equal(ressources.get(navigation.url), 200, route);
                    await verifierFond(mode);
                    const mesure = await largeur();
                    if (mesure[0] !== mesure[1]) anomalies.push([route, mode, ...mesure]);
                    if (w === 320 && route.endsWith("/individuelles/") && mode === "dark") {
                        await capture("habilitations-320-sombre");
                    }
                    if (w === 1920 && route === urlQualifications && mode === "light") {
                        await capture("qualifications-1920-clair");
                    }
                }
            }
        }
        assert.deepEqual(anomalies, []);
        await dimension(844, 390);
        await aller("/agents/ajouter/");
        await evaluer('document.documentElement.style.fontSize = "125%"; true');
        assert.deepEqual(await largeur(), [844, 844]);
        console.log(`${routes.length * 8} rendus sans débordement. Dialogue, erreurs de saisie, toast, filtres, clavier, toucher, lot et préférences multiappareil vérifiés.`);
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
