// Recette locale de la galerie, avec Node 22+ et Firefox (WebDriver BiDi).
// Affiche les mesures CSS en JSON sur stdout. Les diagnostics sont sur stderr.
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {mkdtemp, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {setTimeout as pause} from 'node:timers/promises';
import {fileURLToPath} from 'node:url';
import {formats, scenarios} from './matrices-reglages.mjs';

const port = Number(process.env.DISPO_C62F_PORT || 18488);
const origine = `http://127.0.0.1:${port}`;
const url = origine + '/docs/design/mission-05-c6/#matrices';
const profil = await mkdtemp(join(tmpdir(), 'dispo-c62f-'));
let serveur;
let firefox;
let socket;
let contexte;
let sequence = 0;
const enCours = new Map(), erreurs = [], requetesExternes = [];
const donnees = {formats: [], comparaison1280x600: [], charge: [], archives1280x600: [], activationsEmulees: []};
const correctionsSeulement = process.argv.includes('--corrections');
// --mesures : mesures ciblées de la proposition, pages autonomes, sans la campagne complète.
const mesuresSeulement = process.argv.includes('--mesures');

function commande(executable, argumentsCommande) {
    const enfant = spawn(executable, argumentsCommande, {stdio: ['ignore', 'pipe', 'pipe']});
    const suivi = {enfant, journal: '', fini: false};
    for (const flux of [enfant.stderr, enfant.stdout]) flux.on('data', (data) => { suivi.journal += data; });
    enfant.on('error', (erreur) => { suivi.journal += erreur.message; suivi.fini = true; });
    enfant.on('exit', () => { suivi.fini = true; });
    return suivi;
}

async function sortie(suivi, motif) {
    for (let i = 0; i < 120; i++) {
        const correspondance = suivi.journal.match(motif);
        if (correspondance) return correspondance;
        if (suivi.fini) break;
        await pause(75);
    }
    throw new Error(suivi.journal || 'Le processus n’a pas annoncé sa disponibilité.');
}

function bidi(method, params = {}) {
    return new Promise((ok, echec) => {
        const id = ++sequence;
        const delai = setTimeout(() => { enCours.delete(id); echec(new Error(method + ' expiré')); }, 15000);
        enCours.set(id, {ok, echec, delai});
        socket.send(JSON.stringify({id, method, params}));
    });
}

async function evaluer(expression) {
    const r = await bidi('script.evaluate', {expression, awaitPromise: true, target: {context: contexte}});
    assert.equal(r.type, 'success', JSON.stringify(r));
    return r.result.value;
}
async function attendre(expression) {
    for (let i = 0; i < 75; i++) {
        if (await evaluer(expression)) return;
        await pause(65);
    }
    throw new Error('Délai dépassé · ' + expression);
}

const q = (selecteur, document = 'document') => `${document}.querySelector(${JSON.stringify(selecteur)})`;
const cadre = (variante) => q(`iframe[data-variante="${variante}"]`);
const prop = cadre('proposition') + '.contentDocument';
const clic = (s, doc) => evaluer(`${q(s, doc)}.click(); true`);
const valeur = (s, v, doc, type = 'change') => evaluer(`(() => {
    const champ = ${q(s, doc)};
    champ.value = ${JSON.stringify(v)};
    champ.dispatchEvent(new champ.ownerDocument.defaultView.Event(${JSON.stringify(type)}, {bubbles:true}));
    return champ.value;
})()`);
const attendreMode = (mode) => attendre(`[...document.querySelectorAll('iframe')].every(c => new URL(c.src).searchParams.get('scenario') === '${mode}'
    && c.contentDocument?.querySelector('#m-grille table tbody') && !c.contentDocument.body.hidden)`);
const attendreMesures = (dimension, theme) => attendre(`document.querySelector('#theme').value === '${theme}'
    && [...document.querySelectorAll('iframe')].every(c => c.contentWindow.innerWidth + 'x' + c.contentWindow.innerHeight === '${dimension}'
       && c.contentDocument.documentElement.dataset.theme === '${theme}' && c.closest('.rendu').querySelector('[data-mesures]').textContent.includes('px'))`);
const peinture = () => evaluer('new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok(true))))');
const changerReglage = (nom, valeurDuReglage) => valeur(`[data-reglage="${nom}"]`, valeurDuReglage, 'document', 'input');
const touche = (selecteur, key) => evaluer(`${q(selecteur, prop)}.dispatchEvent(new (${cadre('proposition')}.contentWindow.KeyboardEvent)('keydown',
    {key:${JSON.stringify(key)}, bubbles:true, cancelable:true})); true`);

// Firefox headless sans affichage ne donne jamais le focus système au document : Entrée parvient
// au bouton (keydown) sans déclencher son activation native. La touche réelle est toujours envoyée ;
// l'activation n'est émulée qu'en l'absence de focus, et chaque émulation est consignée.
async function activerAuClavier(documentCible, etiquette) {
    await bidi('input.performActions', {context: contexte, actions: [{type: 'key', id: 'recette', actions: [
        {type: 'keyDown', value: '\uE007'}, {type: 'keyUp', value: '\uE007'},
    ]}]});
    await peinture();
    if (await evaluer(`${documentCible}.hasFocus()`)) return;
    donnees.activationsEmulees.push(etiquette);
    await evaluer(`${documentCible}.activeElement.click(); true`);
}

async function mesurerContexte(famille, etiquette) {
    await peinture();
    const mesure = await evaluer(`JSON.stringify([...document.querySelectorAll('.rendu')].map(r => ({
        variante: r.querySelector('iframe').dataset.variante, texte: r.querySelector('[data-mesures]').textContent,
        lot: r.querySelector('iframe').contentDocument.querySelector('#bilan-lot')?.textContent,
        commandes: r.querySelector('iframe').contentDocument.querySelector('.m-outils')?.dataset.commandes,
        debordement: r.querySelector('iframe').contentDocument.documentElement.scrollWidth >
            r.querySelector('iframe').contentWindow.innerWidth + 1
    })))`);
    donnees[famille].push({etiquette, mesures: JSON.parse(mesure)});
}

async function mesurerArchives(etendu) {
    const mesure = await evaluer(`JSON.stringify((() => {
        const doc = ${prop};
        const reference = ${cadre('actuel')}.contentDocument;
        const grille = doc.querySelector('#m-grille');
        const ligne = doc.querySelector('#agent-00042');
        const largeurArchives = ligne.querySelector('[data-col="archives"]').getBoundingClientRect().width;
        const archives = [...grille.querySelectorAll('tbody tr[data-ligne] td[data-col="archives"]')];
        const compter = () => {
            const rectangle = grille.getBoundingClientRect();
            const entete = grille.querySelector('thead').getBoundingClientRect();
            const haut = Math.max(0, rectangle.top + grille.clientTop, entete.bottom);
            const bas = Math.min(doc.defaultView.innerHeight, rectangle.top + grille.clientTop + grille.clientHeight);
            const lignes = [...grille.querySelectorAll('tbody tr[data-ligne]')].filter((tr) => {
                const rect = tr.getBoundingClientRect();
                return rect.top >= haut - .5 && rect.bottom <= bas + .5;
            }).length;
            return {lignes, hauteurLigneArchives: ligne.getBoundingClientRect().height, hauteurUtile: Math.max(0, bas - haut)};
        };
        grille.scrollTop = 0;
        const apres = compter();
        const originaux = archives.map((cellule) => cellule.innerHTML);
        // Le rendu actuel conserve le détail qui occupait auparavant chaque cellule C6.
        // Seul le contenu des cellules est remplacé, dans la même grille et au même réglage.
        archives.forEach((cellule) => {
            const source = reference.getElementById(cellule.parentElement.id)?.querySelector('[data-col="archives"]');
            if (source) cellule.innerHTML = source.innerHTML;
        });
        const avant = compter();
        archives.forEach((cellule, i) => { cellule.innerHTML = originaux[i]; });
        return {largeurArchives, avant, apres, gainLignes: apres.lignes - avant.lignes};
    })())`);
    const resultat = JSON.parse(mesure);
    assert.ok(resultat.apres.hauteurLigneArchives < resultat.avant.hauteurLigneArchives, JSON.stringify(resultat));
    assert.ok(resultat.gainLignes >= 0);
    donnees.archives1280x600.push({mode: etendu ? 'étendu' : 'normal', ...resultat});
}

async function verifierCorrections() {
    await valeur('#dimensions', '1280x600');
    await attendreMesures('1280x600', 'light');
    await clic('[data-rendu="b"]');
    await touche('[data-largeur="archives"]', 'Home');
    assert.equal(await evaluer(`${q('[data-largeur="archives"]', prop)}.getAttribute('aria-valuenow')`), '108');
    await mesurerArchives(false);
    await clic('[data-action="etendre"]', prop);
    await peinture();
    await mesurerArchives(true);
    await clic('[data-action="etendre"]', prop);

    const commandeArchives = '[data-action="archives"][data-ligne="00042"]';
    await evaluer(`${q(commandeArchives, prop)}.focus(); true`);
    assert.equal(await evaluer(`${prop}.activeElement === ${q(commandeArchives, prop)}`), true);
    await activerAuClavier(prop, 'Archives 00042 · Entrée');
    await attendre(`${q('#m-dialogue', prop)}.open && ${q('#titre-dialogue', prop)}.textContent === 'Qualifications archivées'`);
    assert.equal(await evaluer(`${prop}.querySelectorAll('#m-dialogue .qualification-archivee').length`), 5);
    assert.match(await evaluer(`${q('#contenu-dialogue', prop)}.textContent`), /Lecture seule/);
    await clic('#m-dialogue [data-action="fermer"]', prop);
    await attendre(`${prop}.activeElement === ${q(commandeArchives, prop)}`);

    // Changer de largeur par le titre tactile, à 320 px.
    await valeur('#dimensions', '320x568');
    await attendreMesures('320x568', 'light');
    await clic('.m-entete-tactile[data-col="identite"]', prop);
    const largeurAvant = await evaluer(`${q('#m-largeur-colonne', prop)}.value`);
    await clic('#m-dialogue [data-action="palier-largeur"][data-pas="-24"]', prop);
    assert.notEqual(await evaluer(`${q('#m-largeur-colonne', prop)}.value`), largeurAvant);
    await clic('#m-dialogue [data-action="fermer"]', prop);

    await changerReglage('taille', '100');
    await attendre(`${prop}.querySelectorAll('thead th.m-entete-metier').length === 100`);
    await clic('[data-action="cellule"][data-col="secours"][data-ligne="00042"]', prop);
    await clic('[data-action="options"]', prop);
    await clic('#m-options [data-action="colonnes"]', prop);
    const groupe = '[data-groupe-reglage="intervention"]';
    await valeur('#recherche-colonnes', 'intervention et secours', prop, 'input');
    await attendre(`${q(groupe + ' details', prop)}.open`);
    await clic('[data-visibilite="secours"]', prop);
    assert.equal(await evaluer(`${q(groupe + ' [data-visibilite-groupe]', prop)}.indeterminate`), true);
    assert.equal(await evaluer(`${q(groupe + ' [data-compte-colonnes]', prop)}.textContent`), '3/4 visibles');
    assert.match(await evaluer(`${q('#information-lot', prop)}.textContent`), /colonnes masquées/);
    await valeur('#recherche-colonnes', 'Appui aux équipes', prop, 'input');
    await clic('[data-visibilite-groupe="domaine-essai-1"]', prop);
    await attendre(`${prop}.querySelectorAll('thead th.m-entete-metier').length === 89`);
    await clic('#m-dialogue [data-action="fermer"]', prop);
    await clic('[data-action="afficher-colonnes-lot"]', prop);
    await attendre(`${prop}.querySelectorAll('thead th.m-entete-metier').length === 90`);
    await attendre(`JSON.parse(localStorage.getItem('dispo-galerie-c6-v1')).matrices.parMatrice.qualifications.masquees.includes('essai-1')`);
    await bidi('browsingContext.reload', {context: contexte, wait: 'complete'});
    await attendreMode('qualifications');
    await attendre(`${prop}.querySelectorAll('thead th.m-entete-metier').length === 90`);
    await attendre(`${q('#bilan-lot', prop)}.textContent.includes('1 en attente')`);

    await clic('[data-action="options"]', prop);
    await clic('#m-options [data-action="retablir-affichage"]', prop);
    await clic('#m-dialogue [data-action="visibilite-defaut"]', prop);
    await attendre(`${prop}.querySelectorAll('thead th.m-entete-metier').length === 100`);
    assert.equal(await evaluer(`${q('[data-largeur="identite"]', prop)}.getAttribute('aria-valuenow')`), '92');
    await clic('[data-action="options"]', prop);
    await clic('#m-options [data-action="retablir-affichage"]', prop);
    await clic('#m-dialogue [data-action="affichage-defaut"]', prop);
    assert.equal(await evaluer(`${q('[data-largeur="identite"]', prop)}.getAttribute('aria-valuenow')`), '108');
}

async function verifierGalerie() {
    assert.equal(await evaluer('document.querySelector("#dimensions").length'), formats.length);

    for (const mode of Object.keys(scenarios)) {
        await valeur('#scenario', mode);
        await attendreMode(mode);
        for (const dimension of formats) {
            await valeur('#dimensions', dimension);
            for (const theme of ['light', 'dark']) {
                await valeur('#theme', theme);
                await attendreMesures(dimension, theme);
                await mesurerContexte('formats', {mode, dimension, theme});
                assert.equal(donnees.formats.at(-1).mesures.find((m) => m.variante === 'proposition').debordement, false);
            }
        }
        await valeur('#dimensions', '1280x600');
        await valeur('#theme', 'light');
        await changerReglage('jeu', 'lot');
        await attendre(`[...document.querySelectorAll('iframe')].every(c => !c.contentDocument?.querySelector('.m-lot')?.hidden
            && new URL(c.src).searchParams.get('jeu') === 'lot')`);
        await attendreMesures('1280x600', 'light');
        await clic('[data-rendu="b"]');
        await mesurerContexte('comparaison1280x600', {mode, etat: 'compact automatique, lot'});
        await clic('[data-action="options"]', prop);
        await clic('[data-action="commandes"]', prop);
        await valeur('#choix-commandes', 'developpe', prop);
        await clic('#m-dialogue [data-action="fermer"]', prop);
        await mesurerContexte('comparaison1280x600', {mode, etat: 'développé, lot'});
        await clic('[data-action="etendre"]', prop);
        await mesurerContexte('comparaison1280x600', {mode, etat: 'étendu, lot'});
        await clic('[data-action="etendre"]', prop);
        await clic('[data-action="options"]', prop);
        await clic('[data-action="compacter"]', prop);
        await mesurerContexte('comparaison1280x600', {mode, etat: 'colonnes compactées, lot'});
        await clic('[data-action="options"]', prop);
        await clic('#m-options [data-action="retablir-affichage"]', prop);
        await clic('#m-dialogue [data-action="largeurs-defaut"]', prop);
        await changerReglage('jeu', 'courant');
        await attendre(`${prop}?.querySelector('.m-lot')?.hidden`);
    }

    await valeur('#scenario', 'qualifications');
    await attendreMode('qualifications');
    await valeur('#dimensions', '320x568');
    await attendreMesures('320x568', 'light');
    await clic('[data-action="dates"][data-col="secours"][data-ligne="00042"]', prop);
    await valeur('#date-debut', '2026-01-01', prop, 'input');
    await valeur('#date-fin', '2027-01-01', prop, 'input');
    await clic('[data-action="preparer-dates"]', prop);
    await attendre(`${q('#bilan-lot', prop)}.textContent.includes('1 en attente')`);
    await clic('[data-action="options"]', prop);
    await clic('#m-options [data-action="colonnes"]', prop);
    await clic('[data-visibilite="secours"]', prop);
    assert.match(await evaluer(`${q('#information-lot', prop)}.textContent`), /colonnes masquées/);
    await clic('#m-dialogue [data-action="fermer"]', prop);
    await clic('[data-action="afficher-colonnes-lot"]', prop);
    assert.ok(await evaluer(`Boolean(${q('[data-action="dates"][data-col="secours"]', prop)})`));
    await clic('[data-action="presentation"]', prop);
    assert.equal(await evaluer(`${q('#m-fiche', prop)}.hidden`), false);
    await clic('[data-action="presentation"]', prop);
    await evaluer(`window.grilleC62F = ${q('#m-grille', prop)}; true`);
    await clic('[data-action="etendre"]', prop);
    await clic('[data-action="dates"][data-col="secours"][data-ligne="00042"]', prop);
    await clic('#m-dialogue [data-action="fermer"]', prop);
    assert.equal(await evaluer(`${prop}.documentElement.hasAttribute('data-etendu')`), true);
    await evaluer(`${prop}.dispatchEvent(new (${cadre('proposition')}.contentWindow.KeyboardEvent)('keydown', {key:'Escape', bubbles:true})); true`);
    await attendre(`!${prop}.documentElement.hasAttribute('data-etendu')`);
    assert.equal(await evaluer(`window.grilleC62F === ${q('#m-grille', prop)}`), true);

    for (const taille of ['30', '60', '100']) {
        await changerReglage('taille', taille);
        await attendre(`${prop}.querySelectorAll('thead th.m-entete-metier').length === ${taille}`);
        const durees = await evaluer(`new Promise(ok => {
            const cadre = ${cadre('proposition')};
            const grille = cadre.contentDocument.querySelector('#m-grille');
            const mesures = [];
            let precedent;
            function pas(temps) {
                if (precedent !== undefined) mesures.push(temps - precedent);
                precedent = temps;
                grille.scrollLeft += 80;
                grille.scrollTop += 12;
                if (mesures.length < 24) cadre.contentWindow.requestAnimationFrame(pas);
                else { grille.scrollLeft = grille.scrollTop = 0; ok(JSON.stringify(mesures)); }
            }
            cadre.contentWindow.requestAnimationFrame(pas);
        })`);
        donnees.charge.push({taille: Number(taille), durees: JSON.parse(durees)});
    }
    await clic('[data-action="options"]', prop);
    await clic('#m-options [data-action="colonnes"]', prop);
    await valeur('#recherche-colonnes', 'Appui aux équipes', prop, 'input');
    assert.equal(await evaluer(`${q('#m-dialogue [data-groupe-reglage="domaine-essai-1"]', prop)}.hidden`), false);
    await clic('[data-visibilite-groupe="domaine-essai-1"]', prop);
    await attendre(`${prop}.querySelectorAll('thead th.m-entete-metier').length === 90`);
    await clic('#m-dialogue [data-action="fermer"]', prop);
    await changerReglage('evolution', 'evolue');
    await attendre(`Boolean(${q('thead th[data-col="nouvelle-2027"]', prop)})`);

    await evaluer(`window.syntheseC62F = new Promise(ok => {
        const creer = URL.createObjectURL, clicNatif = HTMLAnchorElement.prototype.click;
        try {
            URL.createObjectURL = (texte) => { ok(texte.text()); return 'blob:recette-c6'; };
            HTMLAnchorElement.prototype.click = () => {};
            document.querySelector('#exporter').click();
        } finally { URL.createObjectURL = creer; HTMLAnchorElement.prototype.click = clicNatif; }
    }); true`);
    const exporte = await evaluer('window.syntheseC62F');
    for (const titre of ['## Matrices', '### Qualifications', 'Colonnes masquées', '## Frises et calendriers PC',
        '## Calendriers mobiles', '## Composants administratifs']) assert.ok(exporte.includes(titre), titre);

    for (const [espace, fichier] of [['frises-pc', 'frises.html'], ['commandes', 'frises.html'],
        ['calendriers-mobiles', 'mobiles.html'], ['administration', 'admin.html']]) {
        await evaluer(`location.hash = '${espace}'; true`);
        await attendre(`[...document.querySelectorAll('iframe')].some(c => c.src.includes('${fichier}'))`);
    }
}

// Pages autonomes, stockage effacé avant chaque mesure.
const pageMatrices = origine + '/docs/design/mission-05-c6/matrices.html';
async function ouvrirMatrice(largeur, hauteur, parametres) {
    await bidi('browsingContext.setViewport', {context: contexte, viewport: {width: largeur, height: hauteur}, devicePixelRatio: 1});
    await bidi('browsingContext.navigate', {context: contexte, url: `${pageMatrices}?${parametres}`, wait: 'complete'});
    await evaluer('localStorage.clear(); sessionStorage.clear(); true');
    await bidi('browsingContext.navigate', {context: contexte, url: `${pageMatrices}?${parametres}&recette=1`, wait: 'complete'});
    await attendre(`document.querySelector('#m-grille tbody tr') && !document.body.hidden`);
    await peinture();
}
const mesurerGrille = async () => JSON.parse(await evaluer(`JSON.stringify((() => {
    const g = document.querySelector('#m-grille'), r = g.getBoundingClientRect(), entete = g.querySelector('thead').getBoundingClientRect();
    const haut = Math.max(r.top, entete.bottom), bas = Math.min(innerHeight, r.bottom);
    const lignes = [...g.querySelectorAll('tbody tr[data-ligne]:not([data-creation])')];
    const hauteurs = lignes.map((l) => Math.round(l.getBoundingClientRect().height));
    const fixe = [...g.querySelectorAll('thead tr:last-child th[data-identification]')].reduce((t, e) => t + e.getBoundingClientRect().width, 0);
    return {debut: Math.round(r.top), lignes: lignes.filter((l) => { const b = l.getBoundingClientRect(); return b.top >= haut - .5 && b.bottom <= bas + .5; }).length,
        ligneMin: Math.min(...hauteurs), ligneMax: Math.max(...hauteurs),
        colonnes: [...g.querySelectorAll('thead th.m-entete-metier')].filter((e) => { const b = e.getBoundingClientRect();
            return b.width > 0 && b.left >= r.left + fixe - .5 && b.right <= r.right + .5; }).length,
        debordement: document.documentElement.scrollWidth > innerWidth + 1};
})())`));

async function verifierMesures() {
    donnees.mesures = [];
    const tailles = [[1280, 600], [1366, 768], [1024, 768], [320, 568], [390, 844]];
    const style = 'proposition';
    for (const [largeur, hauteur] of tailles) for (const mode of Object.keys(scenarios))
    for (const taille of ['reference', '100']) for (const theme of (largeur === 1280 || largeur === 390) && taille === 'reference' ? ['light', 'dark'] : ['light']) {
        await ouvrirMatrice(largeur, hauteur, `scenario=${mode}&style=${style}&taille=${taille}&theme=${theme}`);
        if (theme === 'dark') await evaluer(`document.documentElement.dataset.theme = 'dark'; true`);
        const normal = await mesurerGrille();
        await clic('[data-action="etendre"]');
        await peinture();
        const etendu = await mesurerGrille();
        await clic('[data-action="etendre"]');
        await clic('#m-options [data-action="compacter"]');
        await peinture();
        const compact = await mesurerGrille();
        donnees.mesures.push({format: `${largeur}x${hauteur}`, mode, taille, theme, normal, etendu, compact});
    }

    // Action collective : la fin de validité saisie est reprise dans le lot.
    await ouvrirMatrice(1280, 600, 'scenario=qualifications&style=proposition');
    await evaluer(`[...document.querySelectorAll('tbody [data-action="selection"]')].slice(0, 2).forEach((c) => c.click()); true`);
    await clic('[data-action="collectif"]');
    await attendre(`document.querySelector('#m-dialogue').open && document.querySelector('#fin-collectif')`);
    await valeur('#cible-collective', 'incendie');
    await valeur('#action-collective', 'attribution');
    await valeur('#fin-collectif', '2028-12-31');
    await clic('[data-action="collectif-appliquer"]');
    await attendre(`[...document.querySelectorAll('td[data-modifiee][data-col="incendie"]')].some((c) => c.textContent.includes('31/12/2028'))`);
}

try {
    serveur = commande('python3', [fileURLToPath(new URL('servir.py', import.meta.url)), '--port', String(port)]);
    await sortie(serveur, /http:\/\/127\.0\.0\.1:/);
    firefox = commande(process.env.DISPO_C62F_FIREFOX || 'firefox',
        ['--headless', '--no-remote', '--profile', profil, '--remote-debugging-port', '0', 'about:blank']);
    const [, adresse] = await sortie(firefox, /WebDriver BiDi listening on (ws:\/\/[^\s]+)/);
    socket = new WebSocket(adresse + '/session');
    await new Promise((ok, echec) => {
        socket.addEventListener('open', ok, {once: true});
        socket.addEventListener('error', echec, {once: true});
    });
    socket.addEventListener('message', ({data}) => {
        const message = JSON.parse(data);
        const appel = enCours.get(message.id);
        if (appel) {
            enCours.delete(message.id);
            clearTimeout(appel.delai);
            if (message.type === 'error') appel.echec(new Error(JSON.stringify(message)));
            else appel.ok(message.result);
        }
        if (message.method === 'log.entryAdded' && message.params.level === 'error') erreurs.push(message.params.text);
        if (message.method === 'network.beforeRequestSent') {
            const adresse = message.params.request.url;
            if (/^https?:/.test(adresse) && !adresse.startsWith(origine + '/')) requetesExternes.push(adresse);
        }
    });
    await bidi('session.new', {capabilities: {alwaysMatch: {acceptInsecureCerts: false}}});
    await bidi('session.subscribe', {events: ['log.entryAdded', 'network.beforeRequestSent']});
    contexte = (await bidi('browsingContext.getTree')).contexts[0].context;
    await bidi('browsingContext.setViewport', {context: contexte, viewport: {width: 1440, height: 900}, devicePixelRatio: 1});
    await bidi('browsingContext.navigate', {context: contexte, url, wait: 'complete'});
    await attendreMode('qualifications');
    if (correctionsSeulement) await verifierCorrections();
    else if (mesuresSeulement) await verifierMesures();
    else await verifierGalerie();
    assert.deepEqual(erreurs, []);
    assert.deepEqual(requetesExternes, []);
    process.stdout.write(JSON.stringify(donnees, null, 2) + '\n');
} finally {
    socket?.close();
    for (const suivi of [firefox, serveur]) {
        if (!suivi || suivi.fini) continue;
        suivi.enfant.kill();
        await Promise.race([new Promise((ok) => suivi.enfant.once('exit', ok)), pause(1200)]);
    }
    await rm(profil, {recursive: true, force: true});
}
