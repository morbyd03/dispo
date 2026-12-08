import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {setTimeout as pause} from "node:timers/promises";

const origine = "http://localhost:18463";
const dossierCaptures = process.argv[2];
const sansScript = process.argv.includes("--sans-js");
const journal = await fs.readFile("/tmp/dispo-sexies-c2-serveur.log", "utf8");
const {comptes, dispo, demandes} = JSON.parse(journal.match(/^SEXIES_FIXTURE (.+)$/m)[1]);
const profil = await fs.mkdtemp(path.join(os.tmpdir(), "dispo-sexies-c2-firefox-"));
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
const invites = [];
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
        if (message.method === "browsingContext.userPromptOpened") invites.push(message.params);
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
    await bidi("session.subscribe", {events: ["log.entryAdded", "network.beforeRequestSent", "network.responseCompleted", "browsingContext.userPromptOpened"]});
    ({context: contexte} = await bidi("browsingContext.create", {type: "tab"}));
    const cliquer = selecteur => evaluer(`document.querySelector(${JSON.stringify(selecteur)}).click(); true`);
    const focus = selecteur => evaluer(`document.querySelector(${JSON.stringify(selecteur)}).focus(); true`);
    const menu = '.dispo-barre-mobile [data-destination="menu_mobile"]';
    await dimension(320, 740);
    await connecter("agent");
    assert.deepEqual(await lire('[...document.querySelectorAll(".dispo-barre-mobile a")].map(lien => lien.dataset.destination)'),
        ["planning_hebdomadaire", "mes_disponibilites", "menu_mobile"]);

    if (sansScript) {
        await cliquer(menu);
        await attendre('location.pathname === "/menu/" && document.readyState === "complete"');
        assert.equal(await evaluer('document.querySelector(".dispo-page-menu h1").textContent'), "Menu");
        await cliquer("#dispo-compte summary");
        assert.ok(await evaluer('document.querySelector("#dispo-compte").open'));
        await cliquer('#dispo-compte a[href*="compte-securite"]');
        await attendre('location.search.includes("compte-securite") && document.readyState === "complete"');
        assert.ok(await evaluer('document.getElementById("compte-securite").open'));
        assert.deepEqual(await largeur(), [320, 320]);
        await dimension(1440, 900);
        assert.ok(await evaluer('document.querySelector(".dispo-sidebar").getBoundingClientRect().width > 200'));
        console.log("Sans JavaScript : barre et page Menu, sécurité dans le compte et navigation PC déployée.");
    } else {
        await dimension(1440, 900);
        await aller("/agents/");
        const tailleAvant = await evaluer('document.querySelector(".dispo-content").clientWidth');
        await focus(".dispo-replier");
        await touche("\uE007");
        assert.equal(await evaluer('document.querySelector(".dispo-replier").getAttribute("aria-expanded")'), "false");
        assert.ok(await evaluer('document.querySelector(".dispo-content").clientWidth') > tailleAvant);
        await aller("/agents/");
        assert.equal(await evaluer('document.documentElement.dataset.navigationCompacte'), "true");
        await attendre('document.querySelector(".dispo-replier").getAttribute("aria-expanded") === "false"');
        await cliquer(".dispo-replier");

        await focus("#dispo-compte summary");
        await touche("\uE007");
        assert.ok(await evaluer('document.querySelector("#dispo-compte").open'));
        await choisir("dark");
        await verifierFond("dark");
        await focus("#dispo-theme-toggle");
        await touche("\uE00C");
        assert.ok(await evaluer('!document.querySelector("#dispo-compte").open && document.activeElement.matches("#dispo-compte summary")'));
        assert.ok(await evaluer('document.activeElement.matches(":focus-visible")'));
        await aller("/agents/");
        assert.equal(await evaluer('document.querySelector("[data-preference-theme]").value'), "dark");
        await verifierFond("dark");

        await dimension(844, 390);
        await aller("/");
        assert.ok(await evaluer('document.querySelector(".dispo-barre-mobile").offsetHeight > 0'));
        assert.ok(await evaluer('document.querySelector(".dispo-sidebar").offsetWidth === 0'));
        assert.deepEqual(await largeur(), [844, 844]);
        await dimension(390, 844);
        await aller("/ajouter/");
        await focus("#id_debut_0");
        await touche("\uE014");
        const saisie = await evaluer(`(() => {
            const champ = document.querySelector("#id_debut_0");
            champ.value = "2026-12-10";
            champ.dispatchEvent(new Event("input", {bubbles: true}));
            return champ.value;
        })()`);
        assert.ok(saisie);
        await evaluer(`setTimeout(() => document.querySelector(${JSON.stringify(menu)}).click(), 0); true`);
        for (let i = 0; i < 80 && !invites.length; i++) await pause(50);
        assert.equal(invites.at(-1)?.type, "beforeunload");
        await bidi("browsingContext.handleUserPrompt", {context: contexte, accept: false});
        assert.equal(await evaluer("location.pathname"), "/ajouter/");
        assert.equal(await evaluer('document.querySelector("#id_debut_0").value'), saisie);
        await evaluer(`document.querySelector("#id_debut_0").form.reset();
            document.querySelector("#id_debut_0").dispatchEvent(new Event("input", {bubbles: true})); true`);
        await dimension(390, 430);
        await evaluer('document.documentElement.style.fontSize = "125%"; true');
        await attendre('document.querySelector(".dispo-barre-mobile").getBoundingClientRect().bottom <= innerHeight');
        assert.deepEqual(await largeur(), [390, 390]);
        assert.ok(await evaluer(`(() => {
            const bouton = document.querySelector(".dispo-formulaire button");
            bouton.scrollIntoView({block: "center"});
            return bouton.getBoundingClientRect().bottom <=
                document.querySelector(".dispo-barre-mobile").getBoundingClientRect().top;
        })()`));
        await evaluer('document.documentElement.style.removeProperty("font-size"); true');
        console.log("Fenêtre réduite à 390 × 430 et texte à 125 % : commande de formulaire accessible.");
        console.log("Menu compact persistant, apparence persistante, fermeture Échap et saisie conservée au refus de quitter.");

        const scenarios = {
            accueil: ["/", "agent", "mes_disponibilites"],
            planning: ["/planning/", "agent", "planning_hebdomadaire"],
            menu: ["/menu/", "agent", ""],
            annuaire: ["/agents/", "agent", "liste_agents"],
            fiche: [`/agents/${comptes.delegue.agent}/modifier/?retour=recherche%3DAgent`, "agent", "liste_agents"],
            demandes_personnelles: ["/profil/?rubrique=mes-demandes", "agent", "mon_profil"],
            ajout: ["/ajouter/", "agent", "mes_disponibilites"],
            copie: ["/copier-journee/", "agent", "mes_disponibilites"],
            qualifications: ["/agents/qualifications/", "admin", "matrices"],
            fonctions: ["/agents/fonctions/", "admin", "matrices"],
            habilitations: ["/habilitation/matrice/individuelles/", "admin", "liste_habilitations"],
            demandes: [`/agents/demandes/${demandes.lot}/`, "admin", "demandes_a_traiter"],
            journal: ["/journal/", "admin", "journal_actions"],
            referentiels: ["/referentiels/grades/", "admin", "referentiels"],
            menu_gestion: ["/menu/", "admin", ""],
        };
        const captures = new Set(["annuaire-1440-light", "menu_gestion-390-dark", "demandes-1440-dark",
            "habilitations-320-dark", "accueil-390-light", "qualifications-1920-light"]);
        if (dossierCaptures) await fs.mkdir(dossierCaptures, {recursive: true});
        const anomalies = [];
        for (const compte of ["agent", "admin"]) {
            if (compte === "admin") {
                await bidi("storage.deleteCookies", {});
                await connecter(compte);
            }
            for (const [w, h] of [[1440, 900], [1920, 1080], [390, 844], [320, 740]]) {
                await dimension(w, h);
                for (const mode of ["light", "dark"]) {
                    await choisir(mode);
                    for (const [nom, [route, role, actif]] of Object.entries(scenarios)) {
                        if (compte !== role) continue;
                        const navigation = await aller(route);
                        assert.equal(new URL(navigation.url).pathname, route.split("?")[0], nom);
                        assert.equal(ressources.get(navigation.url), 200, nom);
                        await verifierFond(mode);
                        const mesure = await largeur();
                        if (mesure[0] !== mesure[1]) anomalies.push([nom, mode, ...mesure]);
                        const actifs = await lire(`[...document.querySelectorAll(".dispo-sidebar a[aria-current]")].map(lien => lien.dataset.destination)`);
                        assert.deepEqual(actifs, actif ? [actif] : [], nom);
                        if (nom === "annuaire") {
                            assert.ok(await evaluer('!document.querySelector(".dispo-fil a, .dispo-titre-mobile > a")'));
                        }
                        const actifsMobiles = await lire(`[...document.querySelectorAll(".dispo-barre-mobile a[aria-current]")].map(lien => lien.dataset.destination)`);
                        const cible = ["mes_disponibilites", "planning_hebdomadaire"].includes(actif) ? actif : "menu_mobile";
                        assert.deepEqual(actifsMobiles, [cible], nom);
                        if (w < 800) {
                            assert.ok(await evaluer('[...document.querySelectorAll(".dispo-barre-mobile a")].every(lien => lien.offsetWidth >= 44 && lien.offsetHeight >= 44)'), nom);
                            assert.ok(await evaluer(`(() => {
                                const barre = document.querySelector(".dispo-barre-mobile");
                                const contenu = document.querySelector(".dispo-layout");
                                return parseFloat(getComputedStyle(contenu).paddingBottom) >= barre.offsetHeight;
                            })()`), nom);
                        }
                        if (w === 320 && ["qualifications", "habilitations"].includes(nom)) {
                            assert.ok(await evaluer(`(() => {
                                const cadre = document.querySelector(".conteneur-matrice");
                                cadre.scrollLeft = 160;
                                const resultat = cadre.scrollLeft > 0;
                                cadre.scrollLeft = 0;
                                return resultat;
                            })()`), nom);
                        }
                        if (captures.has(`${nom}-${w}-${mode}`)) {
                            await evaluer("document.fonts.ready.then(() => true)");
                            await capture(`${nom}-${w}-${mode}`);
                        }
                    }
                }
            }
        }
        assert.deepEqual(anomalies, []);
        await dimension(1440, 900);
        await aller(`/agents/demandes/${demandes.lot}/`);
        await cliquer(".dispo-replier");
        assert.ok(await evaluer(`(() => {
            const point = document.querySelector('.dispo-sidebar [data-destination="demandes_a_traiter"] .dispo-indicateur');
            return point.getBoundingClientRect().width > 0 && !!point.getAttribute("aria-label");
        })()`));
        await cliquer(".dispo-replier");
        await dimension(320, 740);
        await aller("/agents/qualifications/");
        await cliquer("button[data-basculer]:not([hidden])");
        await attendre('!document.querySelector("#barre-lot").hidden');
        assert.ok(await evaluer(`(() => {
            const lot = document.querySelector("#barre-lot");
            lot.scrollIntoView({block: "end"});
            return lot.getBoundingClientRect().bottom <= document.querySelector(".dispo-barre-mobile").getBoundingClientRect().top;
        })()`));
        console.log("Signal de demande en mode compact et barre de lot au-dessus de la navigation mobile.");
        assert.deepEqual([...ressources].filter(([url, statut]) => url.includes("/static/") && statut >= 400), []);
        console.log(`${Object.keys(scenarios).length * 8} rendus sans débordement, états actifs uniques, cibles tactiles et défilement interne vérifiés.`);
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
