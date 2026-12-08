import fs from 'node:fs/promises';
import { spawn } from 'node:child_process';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const dossier = fileURLToPath(new URL('../', import.meta.url));
const options = new Set(process.argv.slice(2));
const portAudit = process.env.SEXIES_PORT ?? '18460';
if (!['18460','18461'].includes(portAudit)) throw Error('Port hors audit');
const base = 'http://localhost:' + portAudit;
const serveur = process.env.SEXIES_JOURNAL_SERVEUR ?? '/tmp/dispo-sexies-a-serveur.log';
const config = JSON.parse((await fs.readFile(serveur, 'utf8')).match(/^SEXIES_FIXTURE (.+)$/m)[1]);
const mot = 'DiSPo-Sexies-A-Seulement-Fictif!27';
const attendre = ms => new Promise(resolve => setTimeout(resolve, ms));
const source = await fs.readFile(new URL('interfaces.txt', import.meta.url), 'utf8');
const interfaces = source.trim().split('\n').filter(ligne => !ligne.startsWith('#')).map(ligne => {
    const [id, famille, type, compte, mode, route, nom, but, droits, gabarits, etats] = ligne.split('|');
    return { id, famille, type, compte, mode, route, nom, but, droits, gabarits, etats };
});
const parId = Object.fromEntries(interfaces.map(fiche => [fiche.id, fiche]));
const format = [
    [1440, 900, 'clair'], [1440, 900, 'sombre'],
    [390, 844, 'clair'], [390, 844, 'sombre'],
    [320, 740, 'clair'], [320, 740, 'sombre'],
];
const paire = [format[0], format[5]];
const autrePaire = [format[3], format[4]];
const morceaux = [];
const preuves = [];
const erreurs = [];
const reponses = new Map();
const modeParcours = options.has('parcours');
const modeSansJS = options.has('sans-js');
const temporaire = await fs.mkdtemp(path.join(os.tmpdir(), 'dispo-sexies-a-firefox-'));
const args = ['--headless', '--no-remote', '--profile', temporaire, '--remote-debugging-port', '0', 'about:blank'];
if (modeSansJS) await fs.writeFile(path.join(temporaire, 'user.js'), 'user_pref("javascript.enabled", false);\n');
const firefox = spawn('firefox', args, { stdio: ['ignore', 'pipe', 'pipe'] });
let websocket;
let contexte;

try {
    const port = await new Promise((ok, non) => {
        const timer = setTimeout(() => non(Error('Firefox BiDi indisponible')), 10000);
        const lire = donnees => {
            const resultat = donnees.toString().match(/WebDriver BiDi listening on ws:\/\/[^:]+:(\d+)/);
            if (resultat) { clearTimeout(timer); ok(resultat[1]); }
        };
        firefox.stdout.on('data', lire);
        firefox.stderr.on('data', lire);
        firefox.once('error', non);
    });
    websocket = new WebSocket(`ws://127.0.0.1:${port}/session`);
    await new Promise((ok, non) => { websocket.onopen = ok; websocket.onerror = non; });
    const attente = new Map();
    let compteur = 0;
    websocket.onmessage = ({ data }) => {
        const m = JSON.parse(data);
        if (m.method === 'network.responseCompleted') {
            const { context, navigation, response } = m.params;
            if (context && navigation) reponses.set(response.url, response.status);
        }
        const rappel = attente.get(m.id);
        if (!rappel) return;
        attente.delete(m.id);
        clearTimeout(rappel.timer);
        if (m.error) rappel.non(Error(m.message));
        else rappel.ok(m.result);
    };
    function bidi(method, params) {
        return new Promise((ok, non) => {
            const id = ++compteur;
            const timer = setTimeout(() => {
                attente.delete(id);
                non(Error(`Firefox ne répond pas à ${method}`));
            }, 20000);
            attente.set(id, {ok, non, timer});
            websocket.send(JSON.stringify({id, method, params}));
        });
    }
    await bidi('session.new', {capabilities: {alwaysMatch: {unhandledPromptBehavior: {beforeUnload: 'accept'}}}});
    await bidi('session.subscribe', {events: ['network.responseCompleted']});
    async function nouvelOnglet() {
        const ancien = contexte;
        if (modeSansJS && ancien) await bidi('storage.deleteCookies', {});
        const contexteUtilisateur = modeSansJS ? {} : await bidi('browser.createUserContext', {});
        ({context: contexte} = await bidi('browsingContext.create', {type: 'tab', ...contexteUtilisateur}));
        if (ancien) await bidi('browsingContext.close', {context: ancien});
    }
    await nouvelOnglet();
    async function ev(expression) {
        const r = await bidi('script.evaluate', {expression, target: {context: contexte}, awaitPromise: true});
        if (r.type === 'exception') throw Error(r.exceptionDetails.exception?.value ?? r.exceptionDetails.text);
        return r.result.value;
    }
    const lire = expression => ev(`JSON.stringify(${expression})`).then(JSON.parse);
    const lireAsync = expression => ev(`(async()=>JSON.stringify(await (${expression})))()`).then(JSON.parse);
    async function go(url) {
        if (!url.startsWith('/')) throw Error('Route hors audit');
        return bidi('browsingContext.navigate', {context: contexte, url: base + url, wait: 'complete'});
    }
    async function attendreSi(expression, delai = 4800) {
        const fin = Date.now() + delai;
        while (Date.now() < fin) {
            try { if (await ev(expression)) return; } catch {}
            await attendre(80);
        }
        throw Error(`Condition absente · ${expression} · ${await ev('document.title')}`);
    }
    const selecteur = sel => `document.querySelector(${JSON.stringify(sel)})`;
    const click = sel => ev(`${selecteur(sel)}.click(); true`);
    const centrer = sel => ev(`${selecteur(sel)}.scrollIntoView({block:'center'}); true`);
    const existe = sel => ev(`!!${selecteur(sel)}`);
    function remplir(sel, valeur) {
        return ev(`(() => {
            const champ = ${selecteur(sel)};
            champ.value = ${JSON.stringify(valeur)};
            champ.dispatchEvent(new Event('input',{bubbles:true}));
            champ.dispatchEvent(new Event('change',{bubbles:true}));
            return true;
        })()`);
    }
    async function soumettre(sel) {
        await ev(`(() => {const e=${selecteur(sel)}; setTimeout(() => e.form ? e.form.requestSubmit(e.type === 'submit' ? e : undefined) : e.requestSubmit(), 20); return true})()`);
        await attendre(165);
        await attendreSi("document.readyState === 'complete'");
    }
    async function connecter(cle, technique = false) {
        await nouvelOnglet();
        if (cle === 'public') return;
        await go(technique ? '/admin/login/' : '/connexion/');
        await remplir('input[name=username]', config.comptes[cle].login);
        await remplir('input[name=password]', mot);
        if (modeSansJS) {
            await ev("document.querySelector('input[name=password]').focus();true");
            await touche('\uE007');
        } else {
            await soumettre('input[name=password]');
        }
        await attendreSi("!location.pathname.endsWith('/connexion/') && !location.pathname.endsWith('/login/')");
    }
    function route(chaine) {
        return chaine.replace(/\{([^}]+)\}/g, (_, cle) => {
            if (cle === 'dispo') return config.dispo;
            const [type, nom] = cle.split(':');
            if (type === 'ref') return config.refs[nom];
            if (type === 'dem') return config.demandes[nom];
            if (type === 'user') return config.comptes[nom].user;
            return config.comptes[type].agent;
        });
    }
    async function taille(largeur, hauteur, theme) {
        await bidi('browsingContext.setViewport', {context: contexte, viewport: {width: largeur, height: hauteur}, devicePixelRatio: 1});
        if (theme) {
            const valeur = theme === 'sombre' ? 'dark' : 'light';
            await ev(`(() => {
                const valeur = '${valeur}';
                const choix = document.querySelector('[data-preference-theme]');
                if (choix && !${modeSansJS}) {
                    choix.value = valeur;
                    choix.dispatchEvent(new Event('change',{bubbles:true}));
                } else {
                    localStorage.setItem('dispo-theme', valeur);
                    localStorage.setItem('theme', valeur);
                    document.documentElement.dataset.theme = valeur;
                    const bouton = document.querySelector('#dispo-theme-toggle');
                    bouton?.setAttribute('aria-checked', String(valeur === 'dark'));
                }
                return true;
            })()`);
        }
    }
    const mesurer = () => lire(`(() => {
        const visible = e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden';
        const court = e => (e.innerText || e.getAttribute('aria-label') || e.getAttribute('title') || e.value || '').trim().replace(/\\s+/g,' ').slice(0, 135);
        const chemin = e => e.tagName.toLowerCase() + (e.id ? '#'+e.id : '') + (typeof e.className === 'string' && e.className ? '.'+e.className.trim().split(/\\s+/).slice(0,2).join('.') : '');
        const couleurs = e => {
            if (!e) return null;
            const style = getComputedStyle(e);
            let fond = style.backgroundColor, parent = e;
            while ((fond === 'rgba(0, 0, 0, 0)' || fond === 'transparent') && parent.parentElement) {
                parent = parent.parentElement;
                fond = getComputedStyle(parent).backgroundColor;
            }
            return [style.color,fond,style.fontSize,court(e),style.fontWeight];
        };
        const visibles = [...document.querySelectorAll('body *')].filter(visible);
        const repere = document.querySelector('main') ?? document.body;
        const racine = document.documentElement;
        const actif = [...new Set([...document.querySelectorAll('.dispo-navigation [aria-current=page], [data-groupe-navigation] a[aria-current=page], .dispo-nav a.active, .dispo-nav a.active')].map(court))];
        const propres = [...repere.querySelectorAll('button,a,input:not([type=hidden]),select,summary,textarea')].filter(visible);
        return {
            url: (location.pathname.startsWith('/reinitialisation/') && !location.pathname.includes('terminee') ? '/reinitialisation/<lien-fictif>/' : location.pathname + location.search + location.hash),
            titre: document.title, fenetre: [innerWidth,innerHeight], theme: racine.dataset.theme || '',
            largeur: Math.max(racine.scrollWidth,document.body.scrollWidth), hauteur: racine.scrollHeight,
            defilement: Math.round(scrollY), actif,
            titres: [...repere.querySelectorAll('h1,h2,h3')].filter(visible).slice(0,18).map(e => [e.tagName,court(e)]),
            resume: repere.innerText.trim().replace(/\\s+/g,' ').slice(0,430),
            conteneurs: visibles.filter(e => (e.scrollWidth-e.clientWidth>5 || e.scrollHeight-e.clientHeight>20)
              && /auto|scroll/.test(getComputedStyle(e).overflowX+' '+getComputedStyle(e).overflowY)
              && e.clientWidth > 40).slice(0,10).map(e => [chemin(e),e.clientWidth,e.scrollWidth,e.clientHeight,e.scrollHeight]),
            fixes: visibles.filter(e => ['fixed','sticky'].includes(getComputedStyle(e).position) &&
              (e.matches('header,nav,aside') || e.id || e.classList.length) && !e.closest('tr')).slice(0,12)
              .map(e => [chemin(e),getComputedStyle(e).position,Math.round(e.getBoundingClientRect().height)]),
            debordants: visibles.filter(e => e.getBoundingClientRect().right > innerWidth+2 && !e.parentElement?.closest('[class*=table], [class*=matrice], [class*=fc-]'))
              .slice(0,12).map(e => [chemin(e),Math.round(e.getBoundingClientRect().right)]),
            actions: propres.slice(0,16).map(e => [chemin(e),court(e),Math.round(e.getBoundingClientRect().height)]),
            controlesSansLibelle: propres.filter(e => e.matches('input:not([type=submit]):not([type=button]),select,textarea')
                && !e.labels?.length && !e.getAttribute('aria-label') && !e.getAttribute('aria-labelledby') && !e.title)
                .slice(0,14).map(e => [chemin(e),e.name]),
            contrastes: [couleurs(repere.querySelector('h1')), couleurs([...repere.querySelectorAll('p')].find(visible)),
                couleurs([...repere.querySelectorAll('.bouton-agents-principal,.btn-primary,.dispo-form-button,button[type=submit],input[type=submit]')].find(visible))],
            imagesCassees: [...repere.querySelectorAll('img')].filter(e => e.complete && !e.naturalWidth && visible(e)).length,
        };
    })()`);
    async function serie(id, etat = 'initial', formats = paire, {ajuster, plein = false, repartir = true} = {}) {
        const chemin = `captures/${id}/`;
        await fs.mkdir(dossier + chemin, {recursive: true});
        for (const [largeur, hauteur, theme] of formats) {
            await taille(largeur, hauteur, theme);
            if (repartir) await ev('scrollTo(0,0); true');
            if (ajuster) await ajuster(largeur, theme);
            await attendre(60);
            const mesure = await mesurer();
            if (mesure.fenetre[0] !== largeur || mesure.fenetre[1] !== hauteur) throw Error('Viewport différent');
            if (mesure.theme !== (theme === 'sombre' ? 'dark' : 'light')) throw Error('Thème différent');
            const urlCapture = await ev('location.href');
            const statut = reponses.get(urlCapture) ?? reponses.get(urlCapture.split('#')[0]) ?? null;
            const nom = `${etat}-${largeur}x${hauteur}-${theme}`;
            const fichier = chemin + nom + '.png';
            const {data} = await bidi('browsingContext.captureScreenshot', {context: contexte, origin: 'viewport'});
            await fs.writeFile(dossier + fichier, Buffer.from(data, 'base64'));
            let entiere = '';
            if (plein && !mesure.defilement && mesure.hauteur > hauteur + 180 && mesure.hauteur <= 9500 && (theme === 'clair' && largeur === 1440 || theme === 'sombre' && largeur === 390)) {
                entiere = chemin + nom + '-entiere.png';
                const {data: document} = await bidi('browsingContext.captureScreenshot', {context: contexte, origin: 'document'});
                await fs.writeFile(dossier + entiere, Buffer.from(document, 'base64'));
            }
            morceaux.push({id, etat, largeur, hauteur, theme, fichier, entiere, statut, mesure});
        }
        console.log(id, etat, formats.length);
    }
    async function relever(id, action) {
        try {
            await action();
        } catch (e) {
            erreurs.push({id, probleme: e.message.slice(0,500)});
            console.error(id, e.message);
        }
    }
    async function ressource(fiche) {
        const observation = await lireAsync(`fetch(${JSON.stringify(route(fiche.route.replace(/^GET /,'')))}, {redirect:'manual'}).then(async r=>({
            status: r.status, type:r.headers.get('content-type'), allow:r.headers.get('allow'), attachement:!!r.headers.get('content-disposition'), redirect:r.type==='opaqueredirect'
        }))`);
        preuves.push({id: fiche.id, controle: 'HTTP dans la session Firefox', resultat: observation});
        console.log(fiche.id, JSON.stringify(observation));
    }
    async function touche(cle) {
        await bidi('input.performActions',{context:contexte,actions:[{id:'clavier',type:'key',actions:[
            {type:'keyDown',value:cle},{type:'keyUp',value:cle},
        ]}]});
    }
    const page = id => go(route(parId[id].route));
    const noter = (id, controle, resultat) => preuves.push({id, controle, resultat});

    if (!modeParcours && !modeSansJS) {
        const roles = [...new Set(interfaces.filter(i => ['6', '2', 'http'].includes(i.mode)).map(i => i.compte))];
        for (const cle of roles) {
            if ([...options].some(o => o.startsWith('compte=')) && !options.has('compte=' + cle)) continue;
            await connecter(cle);
            for (const fiche of interfaces.filter(i => i.compte === cle && ['6', '2', 'http'].includes(i.mode))) {
                await relever(fiche.id, async () => {
                    if (fiche.mode === 'http') return ressource(fiche);
                    await taille(1440, 900);
                    await page(fiche.id);
                    const statut = reponses.get((await ev('location.href')).split('#')[0]);
                    const attendu = fiche.id === 'ERR-01' ? 403 : ['ERR-02','ERR-03'].includes(fiche.id) ? 404 : 200;
                    if (statut && statut !== attendu) throw Error(`HTTP ${statut} attendu ${attendu}`);
                    if (cle !== 'public' && (await ev('location.pathname') === '/connexion/')) throw Error('Connexion requise');
                    await serie(fiche.id, 'initial', fiche.mode === '6' ? format : paire, {
                        plein: fiche.mode === '6',
                        ajuster: fiche.route.includes('#') ? async largeur => {
                            if (largeur < 800) {
                                const id = fiche.route.split('#')[1];
                                if (await existe(`#${id} > summary`)) await centrer(`#${id} > summary`);
                            }
                        } : undefined,
                    });
                });
            }
        }
    }
    if (modeParcours || modeSansJS) {
        const { parcourir } = await import('./parcours.mjs');
        await parcourir({options, config, serveur, base, mot, format, paire, autrePaire, route,
            ev, lire, lireAsync, go, page, existe, click, centrer, remplir, soumettre, taille, serie,
            attendreSi, attendre, connecter, relever, touche, noter, selecteur, bidi,
            contexte: () => contexte});
    }
} finally {
    const suffixe = modeSansJS ? 'sans-js' : modeParcours
        ? [...options].find(o => o.startsWith('lot='))?.slice(4) ?? 'parcours'
        : [...options].find(o => o.startsWith('compte='))?.slice(7) ?? 'initial';
    await fs.writeFile(dossier + `donnees/mesures-${suffixe}.json`, JSON.stringify({captures: morceaux, controles: preuves, echecs: erreurs})+'\n');
    websocket?.close();
    firefox.kill('SIGTERM');
    await new Promise(ok => {
        if (firefox.exitCode !== null) ok();
        else { firefox.once('exit',ok); setTimeout(ok,1500).unref(); }
    });
    await fs.rm(temporaire, {recursive:true, force:true});
}
