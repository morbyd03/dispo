import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {setTimeout as pause} from "node:timers/promises";

const origine = "http://localhost:18466";
const dossierCaptures = process.argv[2];
const sansScript = process.argv.includes("--sans-js");
const journal = await fs.readFile("/tmp/dispo-sexies-d-serveur.log", "utf8");
const {comptes, refs, demandes, dispo} = JSON.parse(journal.match(/^SEXIES_FIXTURE (.+)$/m)[1]);
const profil = await fs.mkdtemp(path.join(os.tmpdir(), "dispo-sexies-d-firefox-"));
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
    const verifier = async (nom, route, statut = 200) => {
        const {url} = await aller(route);
        assert.equal(ressources.get(url), statut, nom + " " + route);
        assert.equal(new URL(url).pathname, new URL(route, origine).pathname, nom);
        return largeur();
    };
    const demandesURL = "/agents/demandes/";
    const annuaire = "/agents/";
    const journalURL = "/journal/";
    const routesPubliques = [
        ["connexion", "/connexion/"],
        ["recuperation", "/mot-de-passe-oublie/"],
        ["lien-envoye", "/mot-de-passe-oublie/email-envoye/"],
        ["lien-invalide", "/reinitialisation/MA/invalide/"],
        ["recuperation-terminee", "/reinitialisation/terminee/"],
    ];
    const routesAdmin = [
        ["annuaire", annuaire], ["annuaire-vide", annuaire + "?recherche=Introuvable"],
        ["annuaire-desactives", annuaire + "?desactives=on"],
        ["fiche", annuaire + comptes.agent.agent + "/modifier/"],
        ["fiche-desactivee", annuaire + comptes.inactif.agent + "/modifier/"], ["creation", "/agents/ajouter/"],
        ["profil", "/profil/"], ["photo", "/profil/"], ["telephone", "/profil/?edition=telephone#identite"],
        ["qualifications-personnelles", "/profil/?rubrique=qualifications#qualifications"],
        ["fonctions-personnelles", "/profil/?rubrique=fonctions#fonctions"],
        ["securite", "/profil/?rubrique=compte-securite#compte-securite"],
        ["mot-de-passe", "/profil/mot-de-passe/"], ["courriel", "/profil/compte/adresse-e-mail/"],
        ["demandes-personnelles", "/profil/?rubrique=mes-demandes#mes-demandes"],
        ["demande-personnelle", "/profil/demander/qualification/"],
        ["grades-archives", "/referentiels/grades/?etat=archives"],
        ["grades-ajouter", "/referentiels/grades/ajouter/"],
        ["grade-restaurer", `/referentiels/grades/${refs.grade_archive}/reactiver/`],
        ["fonctions-catalogue", "/referentiels/fonctions/"],
        ["qualifications-catalogue", "/referentiels/qualifications/"],
        ["categories", "/referentiels/categories-qualifications/"],
        ["statuts", "/referentiels/"], ["statut-ajouter", "/referentiels/statuts/ajouter/"],
        ["statut-archiver", `/referentiels/statuts/${refs.statut}/archiver/`],
        ["import", "/agents/importer/"], ["export", "/agents/exporter/"],
        ["demandes", demandesURL], ["dossier", demandesURL + demandes.lot + "/"],
        ["historique", demandesURL + demandes.partielle + "/"],
        ["journal", journalURL], ["journal-vide", journalURL + "?recherche=Introuvable"],
        ["matrice-fonctions", "/agents/fonctions/"], ["matrice-qualifications", "/agents/qualifications/"],
        ["matrice-profils", "/habilitation/matrice/profils/"],
        ["matrice-droits", "/habilitation/matrice/individuelles/"],
        ["matrice-gestion", "/habilitation/matrice/gestion/"],
        ["profil-habilitation", `/habilitation/${refs.profil}/`],
        ["titulaires", `/habilitation/${refs.profil}/titulaires/`],
        ["disponibilites", "/"], ["disponibilite-autonome", "/ajouter/"], ["copie", "/copier-journee/"],
        ["planning", "/planning/"], ["menu", "/menu/"], ["page-introuvable", "/inexistante-d/", 404],
    ];
    if (dossierCaptures && !sansScript) await fs.mkdir(dossierCaptures, {recursive: true});
    await dimension(390, 844);
    await aller("/connexion/");
    if (sansScript) {
        await verifier("recuperation", "/mot-de-passe-oublie/");
        await connecter("admin");
        await verifier("ajout autonome", "/agents/ajouter/");
        assert.ok(await evaluer('!!document.querySelector("main [name=matricule]")'));
        assert.deepEqual(await verifier("journal", journalURL), [390, 390]);
        assert.ok(await evaluer('!!document.querySelector(".journal-tri-mobile a")'));
        assert.deepEqual(await verifier("matrice", "/agents/qualifications/"), [390, 390]);
        assert.ok(await evaluer('!!document.querySelector("main table") && document.querySelector("[data-ordre-matrice]").hidden'));
        console.log("Sans JavaScript : récupération, formulaire autonome, journal et ordre officiel de matrice vérifiés.");
    } else {
        const dimensions = [[1440, 900], [1920, 1080], [390, 844], [320, 740]];
        const anomalies = [];
        async function mesurages(routes) {
            for (const [w, h] of dimensions) {
                await dimension(w, h);
                for (const mode of ["light", "dark"]) {
                    await choisir(mode);
                    for (const [nom, route, statut] of routes) {
                        const mesure = await verifier(nom, route, statut);
                        await verifierFond(mode);
                        if (mesure[0] !== mesure[1]) anomalies.push([nom, route, mode, w, mesure[1]]);
                        if ((w === 390 && mode === "dark" && ["connexion", "annuaire", "creation", "journal", "matrice-qualifications"].includes(nom)) ||
                            (w === 1920 && mode === "light" && ["fiche", "export", "dossier", "statuts"].includes(nom))) await capture(`${nom}-${w}-${mode}`);
                    }
                    // Les erreurs autonomes possèdent également le sélecteur. Revenir
                    // sur une page régulière pour fixer le mode suivant.
                    await aller(routes[0][1]);
                }
            }
        }
        await mesurages(routesPubliques);
        await connecter("admin");
        await mesurages(routesAdmin);
        assert.deepEqual(anomalies, []);

        await dimension(390, 844);
        await aller(annuaire);
        assert.ok(await evaluer(`[...document.querySelectorAll("a[href^='tel:'], a[href^='mailto:']")]
            .some(a => a.closest("tr").querySelector("a.annuaire-fiche") && a.getBoundingClientRect().height >= 43)`));
        await cliquer("a[data-ouvrir-dialogue='panneau']");
        await attendre('!!document.querySelector("#dispo-dialogue[open] [data-formulaire-dialogue]")');
        await touche("\uE00C");
        await attendre('!document.querySelector("#dispo-dialogue").open');
        assert.ok(await evaluer('document.activeElement.matches("[data-ouvrir-dialogue]")'));
        await aller(journalURL);
        assert.ok(await evaluer('getComputedStyle(document.querySelector(".journal-table tr[role=row]:last-child")).display !== "table-row"'));
        await cliquer(".journal-tri-mobile summary");
        await cliquer(".journal-tri-mobile ul a");
        await attendre('location.search.includes("tri=")');
        await aller(demandesURL + demandes.lot + "/");
        await cliquer('a[href^="#decision-"]');
        assert.ok(await evaluer('location.hash.startsWith("#decision-")'));
        await aller("/agents/qualifications/");
        await attendre('!!document.querySelector("th [data-poignee]:not([hidden])")');
        await cliquer("button[data-basculer]:not([hidden])");
        await attendre('!document.querySelector("#barre-lot").hidden');
        const lot = await evaluer('document.querySelector("#total-lot").textContent');
        await focus("th[data-ordre-groupe] [data-poignee]");
        await touche("\uE014");
        await attendre('document.querySelector("[data-ordre-message]").textContent === "Ordre enregistré."');
        assert.equal(await evaluer('document.querySelector("#total-lot").textContent'), lot);
        await cliquer("#envoyer-lot");
        await attendre('!!document.querySelector("#enregistrer-apercu-qualifications")');
        assert.deepEqual(await largeur(), [390, 390]);
        await capture("apercu-collectif-390-sombre");
        await cliquer('button[form="annuler-apercu-qualifications"]');
        await attendre('!!document.querySelector("th [data-poignee]:not([hidden])")');
        await cliquer("[data-ordre-matrice] summary");
        await cliquer("[data-ordre-officiel]");
        await attendre('document.querySelector("[data-ordre-message]").textContent === "Ordre officiel restauré."');

        await aller("/agents/importer/");
        const fichier = path.join(profil, "import-fictif.csv");
        async function importer(contenu) {
            await fs.writeFile(fichier, contenu);
            const {result: champFichier} = await bidi("script.evaluate", {
                expression: 'document.querySelector("input[type=file]")',
                target: {context: contexte}, awaitPromise: false,
            });
            await bidi("input.setFiles", {context: contexte, element: {sharedId: champFichier.sharedId}, files: [fichier]});
            await cliquer("form[enctype] [type=submit]");
        }
        await importer("matricule;nom\n00702;Archipel\n");
        await attendre('!!document.querySelector("main .errorlist")');
        assert.deepEqual(await largeur(), [390, 390]);
        await capture("import-erreurs-390-sombre");
        await importer("matricule;nom;prenom;grade;email\n000543;Fictif;Variation;SAP1;variation@example.test\n");
        await attendre('document.querySelector("main h1").textContent.includes("Prévisualisation")');
        assert.ok(await evaluer('document.querySelector("main").textContent.includes("000543")'));
        assert.deepEqual(await largeur(), [390, 390]);
        await capture("import-apercu-390-sombre");
        await cliquer('button[form="annuler-import"]');
        await attendre('!!document.querySelector("input[type=file]")');

        await dimension(844, 390);
        await aller("/agents/ajouter/");
        await evaluer('document.documentElement.style.fontSize = "125%"; true');
        assert.deepEqual(await largeur(), [844, 844]);
        assert.ok(await evaluer('!!document.querySelector("main button[type=submit]")'));

        const {userContext} = await bidi("browser.createUserContext", {});
        ({context: contexte} = await bidi("browsingContext.create", {type: "tab", userContext}));
        await dimension(320, 740);
        await connecter("agent");
        assert.deepEqual(await verifier("annuaire agent", annuaire), [320, 320]);
        assert.equal(await evaluer('!!document.querySelector("a[data-ouvrir-dialogue=panneau]")'), false);
        await verifier("accès direct administratif refusé", "/agents/qualifications/", 403);
        assert.deepEqual(await verifier("modifier une disponibilité", `/modifier/${dispo}/`), [320, 320]);
        assert.ok(await evaluer('document.title.startsWith("Modifier une disponibilité")'));
        console.log(`${(routesPubliques.length + routesAdmin.length) * 8} rendus sans débordement. Contacts, dialogue, journal, lot, clavier, décision, paysage et refus d’accès vérifiés.`);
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
