import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {setTimeout as pause} from 'node:timers/promises';

const url = process.argv[2] || 'http://127.0.0.1:18480/';
const dossier = process.argv.slice(3).find(argument => !argument.startsWith('--'));
const cible = process.argv.includes('--cible');
const correctif = process.argv.includes('--correctif');
const largeurs = process.argv.includes('--largeurs');
const profil = await fs.mkdtemp(path.join(os.tmpdir(), 'dispo-b08-firefox-'));
const firefox = spawn('firefox', ['--headless', '--no-remote', '--profile', profil, '--remote-debugging-port', '0', 'about:blank']);
const erreurs = [];
const appelsExternes = new Set();
const enCours = new Map();
let socket;
let contexte;
let sequence = 0;
let traceFirefox = '';

function bidi(method, params = {}) {
  return new Promise((ok, erreur) => {
    const id = ++sequence;
    const delai = setTimeout(() => erreur(new Error(method + ' sans réponse')), 12000);
    enCours.set(id, {ok, erreur, delai});
    socket.send(JSON.stringify({id, method, params}));
  });
}
async function ev(expression) {
  const reponse = await bidi('script.evaluate', {expression, target: {context: contexte}, awaitPromise: true});
  if (reponse.type === 'exception') {
    throw new Error(reponse.exceptionDetails.exception?.value?.[0]?.[1]?.value || reponse.exceptionDetails.text + ' → ' + expression);
  }
  return reponse.result.value;
}
async function attendre(expression) {
  for (let tentative = 0; tentative < 45; tentative++) {
    if (await ev(expression)) return;
    if (erreurs.length) throw new Error(erreurs.join('\n'));
    await pause(45);
  }
  throw new Error('Condition absente : ' + expression + ' · ' + await ev('document.body.innerText.slice(0, 400)'));
}
async function viewport(width, height) {
  await bidi('browsingContext.setViewport', {context: contexte, viewport: {width, height}, devicePixelRatio: 1});
  await ev('new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok(true))))');
}
const el = selecteur => 'document.querySelector(' + JSON.stringify(selecteur) + ')';
const clic = selecteur => ev(el(selecteur) + '.click(); true');
const existe = selecteur => ev('!!' + el(selecteur));
const texte = (selecteur, fragment) => ev(el(selecteur) + '.textContent.includes(' + JSON.stringify(fragment) + ')');
async function navigation(route) {
  await ev('location.hash = ' + JSON.stringify('#' + route) + '; true');
  await attendre('location.hash === ' + JSON.stringify('#' + route) + ' && !!document.querySelector("main h1")');
  await pause(55);
}
async function champ(selecteur, valeur) {
  return ev(`(() => {const e=${el(selecteur)}; e.value=${JSON.stringify(valeur)};
    e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true})); return e.value})()`);
}
const action = commande => clic('[data-action="' + commande + '"]');
async function profiler(profil) {
  await navigation('reglages');
  await champ('#profil-simulation', profil);
}
async function theme(choix) {
  await ev(`import('./interface.mjs').then(({etat, preference}) => {
    etat.theme = '${choix}'; preference('theme', etat.theme); document.documentElement.dataset.theme = etat.theme; return true;
  })`);
}
async function tailleCorrecte(label) {
  const mesure = JSON.parse(await ev('JSON.stringify([innerWidth, document.documentElement.scrollWidth])'));
  assert.equal(mesure[0], mesure[1], 'Débordement : ' + label + ' ' + mesure.join(' / '));
}
function luminance(couleur) {
  const canaux = couleur.match(/\d+(?:\.\d+)?/g).slice(0, 3).map(texte => Number(texte) / 255)
    .map(valeur => valeur <= .04045 ? valeur / 12.92 : ((valeur + .055) / 1.055) ** 2.4);
  return canaux[0] * .2126 + canaux[1] * .7152 + canaux[2] * .0722;
}
async function contrastes(selecteurs) {
  const ratios = [];
  for (const [selecteur, support] of selecteurs) {
    const [texte, fond] = JSON.parse(await ev(`JSON.stringify([getComputedStyle(${el(selecteur)}).color,
      getComputedStyle(${el(support || selecteur)}).backgroundColor])`));
    const [a, b] = [luminance(texte), luminance(fond)].sort((x, y) => y - x);
    const ratio = (a + .05) / (b + .05);
    assert.ok(ratio >= 4.5, selecteur + ' · contraste ' + ratio.toFixed(2));
    ratios.push(ratio.toFixed(2));
  }
  return ratios.join(', ');
}
async function figement(selecteur) {
  const resultat = JSON.parse(await ev(`JSON.stringify((()=>{const cadre=${el(selecteur)};
    cadre.scrollLeft = 104; cadre.scrollTop = 90;
    const origine=cadre.getBoundingClientRect();
    return [cadre.scrollLeft, cadre.scrollTop, cadre.scrollHeight - cadre.clientHeight,
      cadre.querySelector('tbody .fixed-name').getBoundingClientRect().left - origine.left,
      cadre.querySelector('thead').getBoundingClientRect().top - origine.top]})())`));
  assert.ok(resultat[0] > 0 && (resultat[1] > 0 || resultat[2] <= 1), 'Défilements internes · ' + resultat.join(', '));
  assert.ok(Math.abs(resultat[3]) <= 2 && Math.abs(resultat[4]) <= 2, 'Repères figés · ' + resultat.join(', '));
}
async function capture(nom) {
  if (!dossier) return;
  await fs.mkdir(dossier, {recursive: true});
  await ev('document.getElementById("notifications").replaceChildren(); document.fonts.ready.then(() => true)');
  const {data} = await bidi('browsingContext.captureScreenshot', {context: contexte});
  await fs.writeFile(path.join(dossier, nom + '.png'), Buffer.from(data, 'base64'));
}
async function clavier(valeur) {
  await bidi('input.performActions', {context: contexte, actions: [{type: 'key', id: 'clavier', actions: [
    {type: 'keyDown', value: valeur}, {type: 'keyUp', value: valeur},
  ]}]});
}
async function geste(type, points) {
  const [debut, ...reste] = points;
  await bidi('input.performActions', {context: contexte, actions: [{type: 'pointer', id: 'pointeur-' + type, parameters: {pointerType: type},
    actions: [{type: 'pointerMove', x: debut[0], y: debut[1]}, {type: 'pointerDown', button: 0},
      ...reste.map(([x, y]) => ({type: 'pointerMove', duration: 160, x, y})),
      {type: 'pause', duration: 55}, {type: 'pointerUp', button: 0}]}]});
}
async function milieu(selecteur, x = .5, y = .5) {
  return JSON.parse(await ev(`JSON.stringify((()=>{const r=${el(selecteur)}.getBoundingClientRect();
    return [Math.floor(r.x + r.width * ${x}), Math.floor(r.y + r.height * ${y})]})())`));
}
async function monte(selecteur) {
  await ev(el(selecteur) + '.scrollIntoView({block:"center",inline:"nearest"});true');
}
const estOuvert = () => attendre('document.getElementById("dialogue").open');
const estFerme = () => attendre('!document.getElementById("dialogue").open');
async function fermer() {
  await clavier('\uE00C');
  await estFerme();
}
const jour = delta => ev(`import('./donnees.mjs').then(m=>m.aujourd+${delta})`);
async function dateAncre(delta) {
  await action('date-directe');
  await champ('#saut-date-valeur', await ev(`import('./donnees.mjs').then(m=>m.isoDate(m.aujourd+${delta}))`));
  await clic('#saut-date button[type="submit"]');
  await estFerme();
}
async function surfaceMobile(selecteur, minimum) {
  const mesure = JSON.parse(await ev(`JSON.stringify((()=>{
    const r=${el(selecteur)}.getBoundingClientRect();
    const bas=document.querySelector('.bottom').getBoundingClientRect().top;
    return {haut:Math.round(r.top),bas:Math.round(r.bottom),hauteur:Math.round(Math.min(bas,r.bottom)-r.top),
      barre:Math.round(bas),page:scrollY};
  })())`));
  assert.equal(mesure.page, 0, 'La page doit ouvrir sans défilement');
  assert.ok(mesure.hauteur >= minimum && mesure.bas <= mesure.barre + 2, JSON.stringify(mesure));
  return mesure;
}

async function recetteLargeurs() {
  const largeur = selecteur => ev(`${el(selecteur)}.getBoundingClientRect().width`);
  const colonnes = selecteur => ev(`getComputedStyle(${el(selecteur)}).gridTemplateColumns.split(' ').length`);
  const pages = ['accueil', 'couverture', 'annuaire', 'journal', 'referentiels', 'demandes',
    'traitement', 'agents', 'reglages', 'bibliotheque', 'planning', 'dispos', 'matrices', 'habilitations/droits'];
  await viewport(1920, 1080);
  await profiler('administrateur');
  for (const reduit of [false, true]) {
    if (reduit) await clic('#replier-menu');
    for (const page of pages) {
      await navigation(page);
      assert.equal(await largeur('main'), await largeur('.shell'), page);
      assert.ok(await largeur('main') > (reduit ? 1800 : 1600));
      await tailleCorrecte(page);
    }
  }
  await clic('#replier-menu');
  await navigation('accueil');
  assert.equal(await colonnes('.dashboard'), 3);
  await capture('r10-accueil-1920');
  await navigation('couverture');
  assert.equal(await colonnes('.coverage-layout'), 2);
  assert.ok(await largeur('.coverage-metrics') <= 34 * 14 + 1);
  await capture('r10-couverture-1920');
  await navigation('traitement');
  assert.ok(await colonnes('.demandes-liste') > 1);
  assert.equal(await ev('document.querySelectorAll(".demandes-liste > .demande.attente").length'), 3);
  await capture('r10-demandes-1920');
  await navigation('annuaire');
  assert.ok(await colonnes('.enriched-list') > 1);
  await champ('[data-recherche]', 'elodie 00042');
  assert.ok(await largeur('.annuaire-row') < await largeur('.enriched-list') * .6);
  assert.ok(await texte('[data-compteur]', '1 résultat'));
  await action('vider-filtres');
  await capture('r10-annuaire-1920');
  await navigation('referentiels');
  await action('ajouter-ref');
  assert.ok(await largeur('#edition-ref') <= 760);
  await navigation('agents');
  await action('ajouter-agent');
  await estOuvert();
  assert.ok(await largeur('#dialogue') <= 520);
  await fermer();
  for (const page of ['fiche/00042', 'profil', 'securite', 'notifications', 'exemple-complexe']) {
    await navigation(page);
    assert.ok(await largeur('main') <= 1050, page);
  }
  await viewport(1440, 900);
  for (const [page, grille] of [['couverture', '.coverage-layout'], ['annuaire', '.enriched-list'], ['traitement', '.demandes-liste']]) {
    await navigation(page);
    assert.equal(await colonnes(grille), 2);
    await tailleCorrecte(page);
  }
  await viewport(320, 740);
  await profiler('agent');
  for (const [page, grille] of [['accueil', '.dashboard'], ['couverture', '.coverage-layout'], ['demandes', '.demandes-liste']]) {
    await navigation(page);
    assert.equal(await colonnes(grille), 1);
    await tailleCorrecte(page);
  }
  await navigation('annuaire');
  assert.equal(await ev('getComputedStyle(document.querySelector(".enriched-list")).display'), 'block');
  await tailleCorrecte('Annuaire mobile');
  await navigation('planning');
  const planning = await surfaceMobile('.planning-scroll', 400);
  await navigation('dispos');
  const dispos = await surfaceMobile('.jour-personnel', 460);
  assert.equal(await ev('document.querySelectorAll(".bottom a").length'), 5);
  console.log(`B-R10 : 14 routes en pleine largeur à 1920 px, menu déployé puis réduit. Colonnes vérifiées à 1440 px et exceptions de saisie mesurées. Mobile à 320 px : ${planning.hauteur} px de planning et ${dispos.hauteur} px de calendrier personnel visibles.`);
}

async function recetteCorrectif() {
  for (const [largeur, hauteur] of [[1440, 900], [1920, 1080], [390, 844], [320, 740], [740, 390]]) {
    await viewport(largeur, hauteur);
    const petit = largeur < 1000;
    for (const choix of ['clair', 'sombre']) {
      await theme(choix);
      await navigation('planning');
      if (petit) {
        await clic('[data-vue="jour"]');
        const p = await surfaceMobile('.planning-scroll', hauteur < 500 ? 105 : 400);
        assert.ok(await ev(`document.querySelector('.planning-table tbody tr').getBoundingClientRect().top < ${p.barre}`));
        assert.equal(await ev('document.querySelector("#filtres-planning").hidden'), true);
        if (largeur === 320 && choix === 'clair') {
          await capture('correctif-planning-320-clair');
          await figement('.planning-scroll');
        }
        console.log(`Planning ${largeur} × ${hauteur} ${choix} : ${p.hauteur} px visibles, début à y=${p.haut}.`);
      }
      for (const vue of ['jour', 'semaine', 'mois']) {
        await clic(`[data-vue="${vue}"]`);
        assert.equal(await ev('document.querySelectorAll(".ligne-personnelle").length'), 1);
        assert.ok(await texte('.ligne-personnelle .marque-moi', 'Moi'));
        const ligne = JSON.parse(await ev(`JSON.stringify((()=>{
          const lignes=[...document.querySelectorAll('.planning-table tbody tr')];
          const personnelle=document.querySelector('.ligne-personnelle');
          const couleur=e=>getComputedStyle(e).backgroundColor;
          const plage=personnelle.querySelector('.creneau');
          const temoin=document.createElement('span');temoin.style.color=plage?.style.getPropertyValue('--stat') || 'transparent';
          document.body.append(temoin);const identique=!plage || couleur(plage)===getComputedStyle(temoin).color;temoin.remove();
          return [lignes.indexOf(personnelle), couleur(personnelle.cells[0])!==couleur(lignes[0].cells[0]),
            couleur(personnelle.querySelector('.frise'))!==couleur(lignes[0].querySelector('.frise')), identique];
        })())`));
        assert.ok(ligne[0] > 0 && ligne.slice(1).every(Boolean), JSON.stringify(ligne));
        await tailleCorrecte('Planning ' + vue);
      }
      await navigation('dispos');
      await tailleCorrecte('Mes disponibilités');
      if (petit) {
        const p = await surfaceMobile('.jour-personnel', hauteur < 500 ? 150 : 460);
        console.log(`Mes dispos ${largeur} × ${hauteur} ${choix} : ${p.hauteur} px visibles, début à y=${p.haut}.`);
        const onglets = JSON.parse(await ev(`JSON.stringify([...document.querySelectorAll('.bottom a')].map(e=>[e.innerText,e.offsetWidth,e.offsetHeight]))`));
        assert.deepEqual(onglets.map(item => item[0]), ['Accueil', 'Planning', 'Mes dispos', 'Couverture', 'Menu']);
        assert.ok(onglets.every(([, w, h]) => w >= 44 && h >= 44));
      }
      await navigation('annuaire');
      await tailleCorrecte('Annuaire');
      assert.equal(await ev('document.querySelector(".annuaire-row [href^=tel]").getAttribute("href")'), 'tel:+12025550101');
      assert.equal(await ev('document.querySelector(".annuaire-row [href^=mailto]").getAttribute("href")'), 'mailto:elodie.bernard@exemple.invalid');
      assert.ok(await existe('.annuaire-row [href="#fiche/00042"]'));
      assert.ok(!await existe('[data-filtre="inactifs"]'));
      if (largeur === 390 && choix === 'sombre') await capture('correctif-annuaire-390-sombre');
      await navigation('couverture');
      await tailleCorrecte('Couverture');
      assert.ok(await texte('main', 'Bilan collectif fictif'));
      await clic('.coverage-detail summary');
      assert.ok(await existe('.coverage-detail[open]'));
      if (petit) assert.ok(await existe('.bottom [href="#couverture"][aria-current]'));
      else assert.ok(await existe('.sidebar [href="#couverture"][aria-current]'));
    }
  }
  await viewport(1920, 1080);
  await profiler('administrateur');
  for (const route of ['planning', 'dispos', 'matrices', 'matrices/fonctions', 'habilitations/droits', 'agents', 'journal']) {
    await navigation(route);
    assert.ok(await ev('document.querySelector(".shell").clientWidth - document.querySelector("main").clientWidth < 4'));
    await tailleCorrecte(route);
  }
  await navigation('matrices');
  assert.ok(await ev('parseFloat(getComputedStyle(document.querySelector(".matrix-scroll")).maxHeight) > 800'));
  await clic('#replier-menu');
  assert.ok(await ev('document.querySelector("main").getBoundingClientRect().width > 1800'));
  await clic('#replier-menu');
  await theme('clair');
  await capture('correctif-matrice-1920-clair');
  await navigation('annuaire');
  await action('ouvrir-filtres');
  await clic('[data-filtre="inactifs"]');
  assert.ok(await existe('.annuaire-row [href="#fiche/00507"]'));
  await clic('[data-filtre="inactifs"]');

  await viewport(390, 844);
  await profiler('agent');
  await navigation('planning');
  await clic('[data-vue="jour"]');
  await action('ouvrir-filtres');
  assert.ok(await ev('document.activeElement.matches("[data-recherche]")'));
  await champ('[data-recherche]', '00042');
  await clavier('\uE00C');
  assert.ok(await existe('[aria-expanded="false"][data-action="ouvrir-filtres"]'));
  assert.ok(await texte('[data-criteres-actifs]', '00042'));
  assert.equal(await existe('.ligne-personnelle'), false);
  await clic('[data-effacer="q"]');
  await champ('[data-zoom]', '6');
  await figement('.planning-scroll');
  await champ('[data-zoom]', '12');
  await champ('[data-zoom]', '24');
  await action('infos-calendrier');
  await estOuvert();
  assert.ok(await texte('#dialogue', 'Non déclaré'));
  await fermer();
  await action('ouvrir-filtres');
  await action('reseau');
  assert.ok(await texte('#actualisation-planning', 'Données anciennes'));
  await action('reseau');
  await action('ouvrir-filtres');
  await action('actualiser');

  await navigation('dispos');
  await dateAncre(1);
  const lendemain = await jour(1);
  await theme('sombre');
  await clic('[data-vue="semaine"]');
  await surfaceMobile('.semaine-mobile', 500);
  assert.equal(await ev('document.querySelectorAll("[data-jour-synthese]").length'), 7);
  assert.ok(await existe(`[data-jour-cal="${lendemain}"][aria-pressed="true"]`));
  const proportion = JSON.parse(await ev(`JSON.stringify((()=>{
    const piste=document.querySelector('[data-jour-synthese="${lendemain}"] .frise');
    return [piste.querySelector('.creneau').getBoundingClientRect().height/piste.getBoundingClientRect().height, 10/24];
  })())`));
  assert.ok(Math.abs(proportion[0] - proportion[1]) < .002);
  await ev('document.querySelector(".semaine-mobile").scrollTop = 130; true');
  assert.ok(await ev('Math.abs(document.querySelector(".day-strip").getBoundingClientRect().top - document.querySelector(".semaine-mobile").getBoundingClientRect().top) < 3'));
  await capture('correctif-semaine-390-sombre');
  assert.ok(await ev(`(()=>{const cadre=document.querySelector('.semaine-mobile');
    cadre.scrollTop=cadre.scrollHeight;
    return cadre.querySelector('.axes span:last-child').getBoundingClientRect().bottom <= cadre.getBoundingClientRect().bottom;
  })()`));
  const [colonneX] = await milieu(`[data-jour-cal="${lendemain}"]`);
  const [, milieuFrise] = await milieu('.semaine-mobile');
  await geste('touch', [[colonneX, milieuFrise]]);
  assert.ok(await existe(`.jour-personnel [data-date="${lendemain}"]`));
  assert.ok(await ev(`(()=>{const cadre=document.querySelector('.jour-personnel');
    cadre.scrollTop=cadre.scrollHeight;
    const axe=cadre.querySelector('.axes');
    const fin=axe.lastElementChild.getBoundingClientRect().bottom <= cadre.getBoundingClientRect().bottom;
    cadre.scrollTop=0;
    return fin && axe.firstElementChild.getBoundingClientRect().top >= cadre.getBoundingClientRect().top;
  })()`));
  await clic('.cal-actions summary');
  for (const commande of ['copier', 'supprimer-lot']) {
    assert.ok(await ev(el(`.cal-actions [data-action="${commande}"]`) + '.getBoundingClientRect().height >= 44'));
  }
  await clic('.cal-actions summary');
  await geste('touch', [await milieu('.declaration-entete')]);
  await estOuvert();
  const statut = id => `.statut-option:has(input[value="${id}"])`;
  const presets = JSON.parse(await ev('JSON.stringify([...document.querySelectorAll(".statut-option")].map(e=>[getComputedStyle(e).color,getComputedStyle(e).backgroundColor,e.offsetHeight]))'));
  const ratios = presets.map(([fg,bg,h]) => {
    assert.ok(h >= 44);
    const [a,b] = [luminance(fg), luminance(bg)].sort((x,y)=>y-x);
    return (a+.05)/(b+.05);
  });
  assert.ok(ratios.every(ratio => ratio >= 4.5));
  await geste('touch', [await milieu(statut('CONV'))]);
  assert.equal(await ev('document.querySelector("input[name=statut]:checked").value'), 'CONV');
  assert.ok(await ev(`getComputedStyle(document.querySelector('${statut('CONV')} .statut-coche')).visibility === 'visible'`));
  assert.ok(await texte('[data-statut-libelle]', 'Convention'));
  await capture('correctif-statuts-390-sombre');
  await clic('#declaration button[type="submit"]');
  await estFerme();
  await clic('.jour-personnel [data-plage$="|CONV"]');
  await estOuvert();
  assert.equal(await ev('document.querySelector("input[name=statut]:checked").value'), 'CONV');
  await ev('document.querySelector("input[name=statut]:checked").focus();true');
  await clavier('\uE014');
  assert.equal(await ev('document.querySelector("input[name=statut]:checked").value'), 'INDISPO');
  await clic('#declaration button[type="submit"]');
  await estFerme();
  assert.ok(await existe('.jour-personnel [data-plage$="|INDISPO"]'));
  assert.ok(await ev('document.querySelector(".jour-personnel .frise").scrollHeight > 800'));
  console.log('Correctif : contacts autorisés, largeur PC, cinq onglets, filtres et zoom, semaine personnelle, statut tactile et clavier, contraste minimal ' +
    Math.min(...ratios).toFixed(2) + ':1.');
}

try {
  const port = await new Promise((ok, non) => {
    const delai = setTimeout(() => non(new Error('Firefox BiDi indisponible · ' + traceFirefox)), 10000);
    const ecouter = donnees => {
      traceFirefox += donnees.toString();
      const resultat = traceFirefox.match(/WebDriver BiDi listening on ws:\/\/[^:]+:(\d+)/);
      if (resultat) { clearTimeout(delai); ok(resultat[1]); }
    };
    firefox.stdout.on('data', ecouter);
    firefox.stderr.on('data', ecouter);
    firefox.once('error', non);
  });
  socket = new WebSocket('ws://127.0.0.1:' + port + '/session');
  await new Promise((ok, non) => { socket.onopen = ok; socket.onerror = non; });
  socket.onmessage = ({data}) => {
    const reponse = JSON.parse(data);
    if (reponse.method === 'log.entryAdded' && (reponse.params.type === 'javascript' || reponse.params.level === 'error')) {
      erreurs.push(reponse.params.text);
    }
    if (reponse.method === 'network.beforeRequestSent') {
      const origine = reponse.params.request.url;
      if (/^https?:/.test(origine) && new URL(origine).origin !== new URL(url).origin) appelsExternes.add(origine);
    }
    const demande = enCours.get(reponse.id);
    if (!demande) return;
    enCours.delete(reponse.id);
    clearTimeout(demande.delai);
    if (reponse.error) demande.erreur(new Error(reponse.message));
    else demande.ok(reponse.result);
  };
  await bidi('session.new', {capabilities: {}});
  ({context: contexte} = await bidi('browsingContext.create', {type: 'tab'}));
  await bidi('session.subscribe', {events: ['log.entryAdded', 'network.beforeRequestSent'], contexts: [contexte]});
  await viewport(1440, 900);
  await bidi('browsingContext.navigate', {context: contexte, url, wait: 'complete'});
  await attendre('document.querySelector("h1")?.textContent?.includes("Bonjour")');
  if (largeurs) {
    await recetteLargeurs();
    assert.deepEqual(erreurs, []);
    assert.equal(appelsExternes.size, 0);
    console.log('Zéro erreur JavaScript et zéro appel HTTP externe.');
  } else if (correctif) {
    await recetteCorrectif();
    assert.deepEqual(erreurs, []);
    assert.equal(appelsExternes.size, 0);
    console.log('Zéro erreur JavaScript et zéro appel HTTP externe.');
  } else if (cible) {
    await viewport(740, 390);
    await navigation('planning');
    assert.ok(await existe('.vue-jour'));
    assert.equal(await ev('getComputedStyle(document.querySelector(".bottom")).display'), 'grid');
    await tailleCorrecte('Planning en paysage');
    await navigation('dispos');
    assert.ok(await existe('.jour-personnel .vertical'));
    await action('declarer');
    await estOuvert();
    assert.equal(await ev('getComputedStyle(document.querySelector(".bottom")).visibility'), 'hidden');
    await champ('#debut-heure', '0807');
    assert.equal(await ev('document.querySelector("#debut-heure").value'), '08:07');
    await clavier('\uE00C');
    await clic('[data-abandonner]');
    await estFerme();
    await viewport(390, 844);
    await dateAncre(1);
    await theme('sombre');
    await ev('document.querySelector(".jour-personnel").scrollTop = 315; true');
    await capture('03-disponibilites-390-sombre');
    await viewport(320, 740);
    await profiler('administrateur');
    await navigation('habilitations/composition');
    await action('nouveau-profil');
    assert.equal(await ev('document.querySelector("#dialogue").open'), false);
    await clic('#profil-ajout button[type="submit"]');
    assert.equal(await ev('document.querySelector("#profil-nom").getAttribute("aria-invalid")'), 'true');
    await champ('#profil-nom', 'Équipe <fictive>');
    await clic('#profil-ajout button[type="submit"]');
    assert.ok(await texte('.matrix-table', 'Équipe <fictive>'));
    await navigation('habilitations/profils');
    assert.equal(await ev('document.querySelectorAll("[data-col-box]").length'), 6);
    assert.equal(await ev('document.querySelectorAll("[data-col-box]")[3].textContent.trim()'), 'Équipe <fictive>');
    await tailleCorrecte('Profil ajouté');
    await navigation('reglages');
    await theme('sombre');
    await action('reinitialiser');
    await clic('[data-annuler]');
    assert.equal(await ev('document.documentElement.dataset.theme'), 'sombre');
    await action('reinitialiser');
    await clic('[data-confirmer]');
    assert.equal(await ev('document.documentElement.dataset.theme'), 'systeme');
    assert.equal(await ev('document.querySelector("#profil-simulation").value'), 'agent');
    assert.deepEqual(erreurs, []);
    assert.equal(appelsExternes.size, 0);
    console.log('Passe ciblée réussie : paysage 740 × 390, saisie horaire compacte, F1 profil, nouveau profil en fin de catégorie, réinitialisation et largeur à 320.');
  } else {
    await theme('clair');
    await tailleCorrecte('Accueil PC');
    await capture('01-accueil-1440-clair');

    assert.equal(await ev('document.querySelectorAll(".sidebar [aria-current=page]").length'), 1);
    assert.equal(await existe('.sidebar a[href="#agents"]'), false);
    await navigation('agents');
    assert.ok(await texte('h1', 'Accès interdit'));
    await navigation('annuaire');
    await champ('[data-recherche]', 'elodie 00042');
    assert.ok(await texte('[data-compteur]', '1 résultat'));
    await clic('#annuaire-resultats h3 a');
    await attendre('location.hash === "#fiche/00042"');
    await clic('.breadcrumb [data-retour]');
    await attendre('location.hash === "#annuaire"');
    assert.equal(await ev('document.querySelector("[data-recherche]").value'), 'elodie 00042');
    await clic('[data-effacer="q"]');
    await action('ouvrir-filtres');
    await champ('[data-filtre="grade"]', '3');
    assert.ok(await texte('[data-compteur]', '2 résultats'));
    await action('vider-filtres');
    assert.ok(await texte('[data-compteur]', '10 résultats'));
    await clic('#replier-menu');
    assert.ok(await ev('document.documentElement.classList.contains("replie")'));
    await clic('#replier-menu');
    await clic('#ouvrir-compte');
    await estOuvert();
    await champ('#theme-personnel', 'sombre');
    assert.equal(await ev('document.documentElement.dataset.theme'), 'sombre');
    await champ('#theme-personnel', 'systeme');
    assert.equal(await ev('document.documentElement.dataset.theme'), 'systeme');
    assert.ok(await ev('getComputedStyle(document.documentElement).colorScheme === (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")'));
    await fermer();
    console.log('Navigation, menu personnel, thèmes, recherche, filtres, contexte et refus d’accès.');

    await navigation('dispos');
    assert.ok(await existe('.personal-week'));
    assert.equal(await ev('document.querySelectorAll(".personal-week [data-piste]").length'), 7);
    await dateAncre(4);
    const ancre4 = await jour(4);
    const piste = `.personal-week [data-date="${ancre4}"]`;
    await monte(piste);
    await geste('mouse', [await milieu(piste, .12), await milieu(piste, .20)]);
    await estOuvert();
    assert.ok(await texte('#titre-dialogue', 'Déclarer'));
    assert.match(await ev('document.querySelector("#debut-heure").value'), /^\d\d:(00|15|30|45)$/);
    await fermer();
    await dateAncre(1);
    const ancre1 = await jour(1);
    await clic(`.personal-week [data-date="${ancre1}"] .creneau`);
    await estOuvert();
    assert.ok(await texte('#titre-dialogue', 'Modifier'));
    await champ('#fin-heure', '18:03');
    await clavier('\uE00C');
    assert.equal(await ev('document.querySelector(".garde").hidden'), false);
    await clic('[data-garder]');
    await clic('#declaration button[type="submit"]');
    await estFerme();
    assert.ok(await ev(`[...document.querySelectorAll('${'.personal-week [data-date="' + ancre1 + '"] .creneau'}')].some(b=>b.title.includes('18:03'))`));
    await navigation('bibliotheque');
    await action('demo-recouvrement');
    await estOuvert();
    await clic('.overlap summary');
    assert.ok(await texte('.overlap', '08:00–12:00'));
    assert.ok(await texte('.overlap', '12:00–14:00'));
    assert.ok(await texte('.overlap', '14:00–18:03'));
    await clic('#declaration button[type="submit"]');
    await estFerme();
    await action('demo-nuit');
    await champ('#fin-heure', '24:01');
    await clic('#declaration button[type="submit"]');
    assert.equal(await ev('document.querySelector("#fin-heure").getAttribute("aria-invalid")'), 'true');
    await champ('#fin-heure', '06:17');
    assert.equal(await texte('#declaration', 'découpage'), false);
    await clic('#declaration button[type="submit"]');
    await estFerme();
    await action('demo-conflit');
    await clic('#declaration button[type="submit"]');
    assert.ok(await texte('[data-erreur-declaration]', 'Les données ont changé'));
    await fermer();
    console.log('Calendrier personnel PC, glisser, modification, abandon, minute exacte, nuit, recouvrement et conflit.');

    await navigation('planning');
    assert.ok(await existe('.vue-semaine'));
    assert.equal(await ev('document.querySelectorAll(".planning-date").length'), 7);
    await champ('[data-recherche]', '00042');
    assert.ok(await texte('[data-compteur]', '1 résultat'));
    await clic('[data-vue="jour"]');
    assert.ok(await existe('.vue-jour'));
    await champ('[data-zoom]', '6');
    assert.equal(await ev('document.querySelector("[data-zoom]").value'), '6');
    await champ('[data-zoom]', '12');
    await champ('[data-zoom]', '24');
    const mesures = JSON.parse(await ev(`JSON.stringify((()=>{const p=document.querySelector('[data-piste]');const b=p.querySelector('.creneau');
      const [, , d, f] = b.dataset.plage.split('|'); return [b.getBoundingClientRect().width/p.getBoundingClientRect().width,(f-d)/1440]})())`));
    assert.ok(Math.abs(mesures[0] - mesures[1]) < .002);
    await clic('[data-vue="mois"]');
    assert.ok(await existe('.vue-mois .cellule-mois .vertical'));
    await clic('.cellule-mois');
    await estOuvert();
    await action('vue-jour-detail');
    await estFerme();
    assert.ok(await existe('.vue-jour'));
    assert.equal(await ev('document.querySelector("[data-recherche]").value'), '00042');
    await action('reseau');
    assert.ok(await texte('#actualisation-planning', 'Données anciennes'));
    await action('reseau');
    await action('actualiser');
    await action('vider-filtres');
    await clic('[data-vue="semaine"]');
    await capture('02-planning-1440-clair');
    console.log('Planning 3 vues, zoom 24/12/6, proportions, détail mensuel, critères conservés et réseau simulé.');

    await profiler('referent');
    assert.ok(await existe('.sidebar [href="#matrices"]'));
    assert.ok(await existe('.sidebar [href="#traitement"] .dot'));
    assert.equal(await existe('.sidebar [href="#habilitations"]'), false);
    assert.equal(await existe('.sidebar [href="#journal"]'), false);
    await navigation('dispos');
    assert.equal(await ev('document.querySelector("#agent-dispos").value'), '00127');
    await champ('#agent-dispos', '00042');
    assert.ok(await texte('.message.attention', 'Élodie Bernard'));
    await action('declarer');
    assert.ok(await texte('#declaration', 'Élodie Bernard'));
    await fermer();
    await navigation('traitement');
    assert.equal(await ev('document.querySelectorAll(".demande.attente").length'), 1);
    assert.equal(await existe('.sidebar [href="#traitement"] .dot'), false);
    await action('refuser/1');
    await clic('#dialogue button[type="submit"]');
    assert.equal(await ev('document.querySelector("#decision-motif").getAttribute("aria-invalid")'), 'true');
    await fermer();
    await navigation('matrices');
    assert.equal(await existe('.lot-bar'), false);
    await clic('[data-cellule="00042:q0"]');
    assert.ok(await existe('.lot-bar'));
    await monte('[data-poignee="q0"]');
    await geste('mouse', [await milieu('[data-poignee="q0"]'), await milieu('[data-col-box="q2"]')]);
    assert.equal(await ev('document.querySelector("[data-col-box]").dataset.colBox'), 'q2');
    assert.ok(await existe('[data-cle-cellule="00042:q0"].prepare'));
    await ev(el('[data-poignee="q2"]') + '.focus();true');
    await clavier('\uE014');
    assert.equal(await ev('document.querySelector("[data-col-box]").dataset.colBox'), 'q0');
    await geste('mouse', [await milieu('[data-poignee="intervention"]'), await milieu('[data-groupe-box="appui"]')]);
    assert.equal(await ev('document.querySelector("[data-groupe-box]").dataset.groupeBox'), 'appui');
    await action('reorganiser');
    await estOuvert();
    await action('ordre-officiel');
    await estFerme();
    assert.equal(await ev('document.querySelector("[data-groupe-box]").dataset.groupeBox'), 'intervention');
    assert.ok(await existe('[data-cle-cellule="00042:q0"].prepare'));
    await action('verifier-lot');
    assert.equal(await ev('document.querySelector("[data-confirmer-lot]").disabled'), true);
    await clic('[data-retraits]');
    await clic('[data-confirmer-lot]');
    assert.equal(await existe('.lot-bar'), false);
    console.log('Référent, autrui, files filtrées, déplacement souris des colonnes et groupes, clavier, ordre officiel, lot et retraits.');

    await profiler('administrateur');
    await navigation('agents');
    await clic('[data-trier="grade"]');
    assert.equal(await ev('document.querySelector("[aria-sort]").getAttribute("aria-sort")'), 'ascending');
    await clic('[data-trier="grade"]');
    assert.equal(await ev('document.querySelector("[aria-sort]").getAttribute("aria-sort")'), 'descending');
    await action('ajouter-agent');
    await estOuvert();
    await clic('#edition-agent button[type="submit"]');
    assert.equal(await ev('document.querySelector("#edition-id").getAttribute("aria-invalid")'), 'true');
    for (const [cle, valeur] of Object.entries({id: '00001', prenom: 'Zoé', nom: 'Blanc', email: 'zoe.blanc@exemple.invalid'})) {
      await champ('#edition-' + cle, valeur);
    }
    await clic('#edition-agent button[type="submit"]');
    await estFerme();
    await champ('[data-recherche]', '00001');
    assert.ok(await texte('[data-compteur]', '1 résultat'));
    await navigation('habilitations/droits');
    assert.ok(await existe('[data-heritage]'));
    await clic('[data-heritage]');
    await estOuvert();
    assert.ok(await texte('#titre-dialogue', 'Sources'));
    await fermer();

    await viewport(390, 844);
    await theme('sombre');
    await navigation('menu');
    assert.ok(await existe('main a[href="#journal"]'));
    assert.deepEqual(JSON.parse(await ev('JSON.stringify([...document.querySelectorAll(".bottom a")].map(e=>e.innerText))')),
      ['Accueil', 'Planning', 'Mes dispos', 'Couverture', 'Menu']);
    await navigation('dispos');
    assert.ok(await existe('.jour-personnel .vertical'));
    assert.equal(await ev('document.querySelectorAll(".day-strip button").length'), 7);
    await dateAncre(1);
    await clic(`[data-jour-cal="${ancre1}"]`);
    assert.equal(await ev(`document.querySelector('[data-jour-cal="${ancre1}"]').getAttribute('aria-pressed')`), 'true');
    await tailleCorrecte('Calendrier personnel mobile');
    await capture('03-disponibilites-390-sombre');
    await action('declarer');
    await estOuvert();
    assert.equal(await ev('getComputedStyle(document.querySelector(".bottom")).visibility'), 'hidden');
    await clic('[data-roues="debut"] summary');
    await attendre('document.querySelector("#debut-roue-minute-0") !== null');
    await monte('[data-roues="debut"] [data-wheel="minute"]');
    const avantRoues = await ev('document.querySelector("#debut-heure").value');
    await geste('touch', [await milieu('[data-roues="debut"] [data-wheel="minute"]', .5, .82),
      await milieu('[data-roues="debut"] [data-wheel="minute"]', .5, .15)]);
    await attendre('document.querySelector("#debut-heure").value !== ' + JSON.stringify(avantRoues));
    await tailleCorrecte('Roue à 390');
    await capture('04-roues-390-sombre');
    await clic('[data-roues="debut"] [data-terminer-roues]');
    await clavier('\uE00C');
    await clic('[data-abandonner]');
    await estFerme();
    await navigation('copie');
    assert.ok(await existe('[data-calendrier="source"]'));
    assert.equal(await existe('[data-calendrier="destination"]'), false);
    const source = `[data-calendrier="source"] [data-selection-jour="${ancre1}"]`;
    await clic(source);
    await action('collectif-suite');
    assert.ok(await existe('[data-calendrier="destination"]'));
    const dest = `[data-calendrier="destination"] [data-selection-jour="${await jour(5)}"]`;
    if (!await existe(dest)) await action('mois-suivant');
    await clic(dest);
    await action('collectif-suite');
    assert.ok(await texte('h1', 'Vérifier'));
    await action('collectif-confirmer');
    await attendre('location.hash === "#dispos"');
    await navigation('suppression');
    await clic(`[data-selection-jour="${ancre1}"]`);
    await action('collectif-suite');
    assert.ok(await texte('h1', 'Vérifier'));
    assert.ok(await existe('[data-action="collectif-confirmer"]'));
    await action('collectif-confirmer');
    await attendre('location.hash === "#dispos"');
    await navigation('planning');
    await clic('[data-vue="jour"]');
    assert.ok(await existe('.vue-jour'));
    await figement('.planning-scroll');
    await navigation('matrices/qualifications');
    await figement('.matrix-scroll');
    await ev('document.querySelector(".matrix-scroll").scrollTo(0,0); true');
    await monte('[data-poignee="q0"]');
    const [sx, sy] = await milieu('[data-poignee="q0"]');
    await geste('touch', [[sx, sy], [325, sy]]);
    assert.equal(await ev('document.querySelector("[data-col-box]").dataset.colBox'), 'q2');
    console.log('Mobile : menu, frise verticale et bandeau, roues au toucher synthétique, copie et suppression, déplacement tactile.');

    await viewport(1440, 900);
    await navigation('referentiels/statuts');
    await action('edit-ref/0');
    await champ('#ref-nom', 'Présence d’essai');
    await champ('#ref-code', 'EXA1');
    await clic('#form-ref button[type="submit"]');
    await estOuvert();
    await clic('[data-confirmer]');
    assert.ok(await texte('tbody', 'EXA1'));
    await navigation('dispos');
    await action('declarer');
    assert.ok(await existe('#statut-dispo input[aria-label="EXA1 · Présence d’essai"]'));
    await fermer();
    await navigation('reglages');
    await clic('#logo-fictif');
    assert.ok(await existe('.sidebar .embleme-generique'));
    await clic('#logo-fictif');
    assert.ok(await existe('.sidebar .brand img'));

    await profiler('agent');
    await navigation('planning');
    await clic('[data-vue="jour"]');
    const court = JSON.parse(await ev(`import('./interface.mjs').then(({etat})=>JSON.stringify(
      etat.creneaux.find(p=>p.agent!== '00127' && p.fin-p.debut===7)))`));
    await dateAncre(court.jour - await jour(0));
    await clic('.slot-details summary');
    const plageCourte = '[data-detail][data-plage="' + [court.agent, court.jour, court.debut, court.fin, court.code].join('|') + '"]';
    await clic(plageCourte);
    await estOuvert();
    assert.ok(await texte('#dialogue', '20:07–20:14'));
    assert.ok(await texte('#dialogue', 'Consultation seule'));
    await fermer();
    await navigation('bibliotheque');
    for (const choix of ['clair', 'sombre']) {
      await theme(choix);
      const ratios = await contrastes([
        ['.library-card .muted, .page-title p', 'html'],
        ['[data-action="demo-ajouter"]'],
        ['#composant-etats .message.succes'], ['#composant-etats .message.info'],
        ['#composant-etats .message.attention'], ['#composant-etats .message.erreur'],
      ]);
      console.log('Contrastes ' + choix + ' (texte secondaire, action primaire, quatre messages) : ' + ratios);
    }
    console.log('Figement mesuré, thème système, créneau court en lecture seule, statut configurable et emblème de remplacement.');
    await profiler('administrateur');

    const routes = ['accueil', 'menu', 'dispos', 'planning', 'couverture', 'annuaire', 'fiche/00042', 'profil',
      'agents', 'referentiels', 'matrices', 'matrices/fonctions', 'habilitations/droits', 'habilitations/composition',
      'demandes', 'traitement', 'journal', 'bibliotheque', 'reglages', 'import', 'etat/500', 'referentiels/statuts', 'copie', 'suppression'];
    for (const [largeur, hauteur] of [[1440, 900], [390, 844], [320, 740]]) {
      await viewport(largeur, hauteur);
      for (const choix of ['clair', 'sombre']) {
        await theme(choix);
        for (const route of routes) {
          await navigation(route);
          await tailleCorrecte(route + ' ' + choix);
        }
      }
    }
    await viewport(320, 740);
    await theme('clair');
    await navigation('matrices');
    await clic('[data-cellule="00042:q0"]');
    await capture('05-matrice-320-clair');
    const taille = JSON.parse(await ev('JSON.stringify([...document.querySelectorAll(".bottom a")].map(e=>[e.offsetWidth,e.offsetHeight]))'));
    assert.ok(taille.every(([w, h]) => w >= 44 && h >= 44), JSON.stringify(taille));
    await navigation('couverture');
    assert.ok(await texte('main', 'Non évaluée'));
    assert.equal(await existe('main .status-chip'), false);
    assert.deepEqual(erreurs, []);
    assert.equal(appelsExternes.size, 0);
    console.log(`${routes.length * 6} rendus sans débordement (${routes.length} routes × 3 formats × 2 thèmes), cibles de navigation ≥ 44 px ; 0 erreur JavaScript, 0 appel HTTP externe.`);
  }
} finally {
  socket?.close();
  firefox.kill('SIGTERM');
  if (firefox.exitCode === null) await Promise.race([new Promise(ok => firefox.once('exit', ok)), pause(1500)]);
  await fs.rm(profil, {recursive: true, force: true});
}
