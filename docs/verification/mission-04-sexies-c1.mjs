import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {setTimeout as pause} from "node:timers/promises";

const origine = "http://localhost:18462";
const dossierCaptures = process.argv[2];
const sansScript = process.argv.includes("--sans-js");
const journal = await fs.readFile("/tmp/dispo-sexies-c1-serveur.log", "utf8");
const {comptes, dispo, demandes} = JSON.parse(journal.match(/^SEXIES_FIXTURE (.+)$/m)[1]);
const profil = await fs.mkdtemp(path.join(os.tmpdir(), "dispo-sexies-c1-firefox-"));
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

async function systeme(mode) {
    await bidi("emulation.setMediaFeaturesOverride", {
        contexts: [contexte], features: {"prefers-color-scheme": mode},
    });
    await attendre(`matchMedia("(prefers-color-scheme: ${mode})").matches`);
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
    const session = await bidi("session.new", {capabilities: {alwaysMatch: {}}});
    console.log("Firefox", session.capabilities.browserVersion);
    await bidi("session.subscribe", {events: ["log.entryAdded", "network.beforeRequestSent", "network.responseCompleted"]});
    ({context: contexte} = await bidi("browsingContext.create", {type: "tab"}));
    await dimension(320, 740);
    await systeme("light");
    await aller("/connexion/");
    await verifierFond("light");
    await systeme("dark");
    await verifierFond("dark");

    if (sansScript) {
        assert.equal(await evaluer("document.documentElement.hasAttribute('data-theme')"), false);
        assert.equal(await evaluer("document.body.innerText.includes('Thème du système')"), true);
        await connecter("admin");
        await aller("/agents/qualifications/");
        await verifierFond("dark");
        assert.deepEqual(await largeur(), [320, 320]);
        console.log("Repli sans JavaScript en clair et sombre, connexion et matrice à 320 px.");
    } else {
        await choisir("light");
        await verifierFond("light");
        await aller("/connexion/");
        assert.equal(await evaluer("document.querySelector('[data-preference-theme]').value"), "light");
        await verifierFond("light");
        await choisir("system");
        assert.ok(await evaluer("localStorage.getItem('dispo-theme') === null"));
        await verifierFond("dark");
        await systeme("light");
        await verifierFond("light");

        await touche("\uE004");
        const focus = await lire(`[document.activeElement.id, getComputedStyle(document.activeElement).outlineStyle,
            document.activeElement.matches(":focus-visible")]`);
        assert.deepEqual(focus, ["id_password", "solid", true]);
        await bidi("input.performActions", {context: contexte, actions: [{
            type: "key", id: "clavier", actions: [
                {type: "keyDown", value: "\uE008"},
                {type: "keyDown", value: "\uE004"}, {type: "keyUp", value: "\uE004"},
                {type: "keyDown", value: "\uE004"}, {type: "keyUp", value: "\uE004"},
                {type: "keyUp", value: "\uE008"},
            ],
        }]});
        assert.ok(await evaluer("document.activeElement.id === 'dispo-theme-toggle' && document.activeElement.matches(':focus-visible')"));
        assert.ok(await evaluer("document.querySelector('[data-preference-theme]').offsetHeight >= 44"));
        assert.ok(await evaluer("document.querySelector('.dispo-icone').getBBox().width > 0"));
        await evaluer("document.fonts.ready.then(() => [...document.fonts].some(police => police.family === 'Inter' && police.status === 'loaded'))")
            .then(assert.ok);
        const routes = {
            connexion: ["/connexion/", "public"],
            accueil: ["/", "agent"],
            annuaire: ["/agents/", "agent"],
            fiche: [`/agents/${comptes.delegue.agent}/modifier/`, "agent"],
            profil: ["/profil/?rubrique=preferences", "agent"],
            ajout: ["/ajouter/", "agent"],
            suppression: [`/supprimer/${dispo}/`, "agent"],
            planning: ["/planning/", "agent"],
            qualifications: ["/agents/qualifications/", "admin"],
            habilitations: ["/habilitation/matrice/individuelles/", "admin"],
            demandes: ["/agents/demandes/", "admin"],
            decision: [`/agents/demandes/${demandes.lot}/`, "admin"],
            journal: ["/journal/", "admin"],
        };
        const captures = new Set(["connexion-390-dark", "accueil-1440-light", "annuaire-390-dark",
            "fiche-1440-dark", "qualifications-1920-light", "habilitations-320-dark", "demandes-1440-light"]);
        if (dossierCaptures) await fs.mkdir(dossierCaptures, {recursive: true});
        const debordements = [];
        for (const compte of ["public", "agent", "admin"]) {
            if (compte === "admin") await bidi("storage.deleteCookies", {});
            if (compte !== "public") await connecter(compte);
            if (compte === "agent") {
                await dimension(320, 740);
                await aller("/");
                await evaluer("document.querySelector('.dispo-menu-toggle').focus(); true");
                await touche("\uE007");
                assert.ok(await evaluer(`document.querySelector(".dispo-menu-toggle").getAttribute("aria-expanded") === "true"
                    && document.querySelector(".dispo-content").inert
                    && document.querySelector(".dispo-menu-fermer").getClientRects().length > 0`));
                await touche("\uE00C");
                assert.ok(await evaluer(`document.activeElement.matches(".dispo-menu-toggle")
                    && document.activeElement.getAttribute("aria-expanded") === "false"
                    && !document.querySelector(".dispo-content").inert`));
            }
            for (const [w, h] of [[1440, 900], [1920, 1080], [390, 844], [320, 740]]) {
                await dimension(w, h);
                for (const mode of ["light", "dark"]) {
                    await choisir(mode);
                    for (const [nom, [route, role]] of Object.entries(routes)) {
                        if (role !== compte) continue;
                        const navigation = await aller(route);
                        assert.equal(new URL(navigation.url).pathname, route.split("?")[0], nom);
                        assert.equal(ressources.get(navigation.url), 200, nom);
                        await verifierFond(mode);
                        const mesure = await largeur();
                        if (mesure[0] !== mesure[1]) debordements.push([nom, mode, ...mesure]);
                        if (w === 1920 && ["annuaire", "qualifications", "habilitations", "demandes", "journal"].includes(nom)) {
                            assert.ok(await evaluer(`document.querySelector("main").clientWidth
                                === document.querySelector(".dispo-content").clientWidth`), nom);
                        }
                        if (w === 320 && ["qualifications", "habilitations"].includes(nom)) {
                            assert.ok(await evaluer(`(() => {
                                const cadre = document.querySelector(".conteneur-matrice");
                                cadre.scrollLeft = 160;
                                const resultat = cadre.scrollLeft > 0;
                                cadre.scrollLeft = 0;
                                return resultat;
                            })()`));
                        }
                        if (captures.has(`${nom}-${w}-${mode}`)) {
                            await evaluer("document.fonts.ready.then(() => true)");
                            await capture(`${nom}-${w}-${mode}`);
                        }
                    }
                }
            }
        }
        assert.deepEqual(debordements, []);
        for (const motif of [/theme\.[\w.]*js$/, /theme\.[\w.]*css$/, /Inter\.[\w.]*ttf$/, /lucide\.[\w.]*svg$/]) {
            assert.ok([...ressources].some(([url, statut]) => motif.test(url) && statut >= 200 && statut < 400), String(motif));
        }
        assert.deepEqual([...ressources].filter(([url, statut]) => url.includes("/static/") && statut >= 400), []);
        console.log(`${Object.keys(routes).length * 8} rendus sans débordement, matrices à défilement interne, ressources collectées en HTTP, focus, cibles et icônes vérifiés.`);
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
