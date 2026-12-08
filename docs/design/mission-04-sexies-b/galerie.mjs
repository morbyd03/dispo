import {moi} from './donnees.mjs';
import {bibliotheque, exempleComplexe} from './bibliotheque.mjs';
import {disponibilites, planning} from './calendriers.mjs';
import {collectif, quitterCollectif} from './collectif.mjs';
import {$, $$, agent, annoncer, avatar, badge, bouton, champ, confirmation, droit, echapper, etat,
  fermerDialogue, icone, lien, message, mobile, nom, option, ouvrirDialogue, preference, reinitialiser, titre, toast, traiter} from './interface.mjs';
import {matrices} from './matrices.mjs';
import {accueil, annuaire, catalogue, couverture, demandes, etatErreur, fiche, importCsv, journal,
  preferencesNotifications, securite} from './pages.mjs';

const main = $('#contenu');
const lateral = $('#lateral');
const entete = $('#entete');
const bas = $('#navigation-mobile');
const centre = 'Centre de secours de Valmont';
const familles = [
  ['Quotidien', ['accueil', 'planning', 'dispos', 'couverture', 'demandes']],
  ['Centre', ['annuaire', 'traitement']],
  ['Gestion', ['agents', 'referentiels', 'matrices', 'habilitations', 'journal']],
  ['Galerie', ['bibliotheque', 'reglages']],
];
const entrees = {
  accueil: ['Accueil', 'house', '', accueil],
  planning: ['Planning', 'calendar-days', 'planning', planning],
  dispos: ['Mes disponibilités', 'clock-3', '', disponibilites],
  demandes: ['Mes demandes', 'clipboard-list', '', (r, c) => demandes(r, c)],
  annuaire: ['Annuaire', 'users', 'annuaire', (r, c) => annuaire(r, c)],
  traitement: ['Demandes à traiter', 'clipboard-list', () => droit('demandes-qualification') || droit('demandes-fonction') || droit('demandes-grade'),
    (r, c) => demandes(r, c, true)],
  agents: ['Gestion des agents', 'users', 'agents-lecture', (r, c) => annuaire(r, c, true)],
  referentiels: ['Référentiels', 'notebook-tabs', 'referentiels', (r, c, o) => catalogue(r, c, o.detail)],
  matrices: ['Matrices', 'layout-grid', () => droit('qualifications') || droit('fonctions'), (r, c, o) => {
    const choix = o.detail || (droit('qualifications') ? 'qualifications' : 'fonctions');
    if (!['qualifications', 'fonctions'].includes(choix)) return etatErreur(r, '404');
    if (!droit(choix)) return etatErreur(r, '403');
    matrices(r, c, choix);
  }],
  habilitations: ['Habilitations', 'shield-check', 'habilitations', (r, c, o) => {
    const choix = o.detail || 'profils';
    if (!['profils', 'droits', 'composition'].includes(choix)) return etatErreur(r, '404');
    matrices(r, c, choix, 'habilitations');
  }],
  journal: ['Journal', 'history', 'journal', journal],
  bibliotheque: ['Composants', 'book-open', '', bibliotheque],
  reglages: ['Réglages de la galerie', 'settings', '', reglages],
  profil: ['Mon profil', 'user-round', '', (r, c) => fiche(r, c, moi, true)],
  securite: ['Sécurité du compte', 'lock-keyhole', '', securite, 'profil'],
  notifications: ['Préférences de notifications', 'bell', '', preferencesNotifications, 'profil'],
  fiche: ['Fiche agent', 'user-round', 'annuaire', (r, c, o) => fiche(r, c, o.detail), 'annuaire'],
  copie: ['Copier des disponibilités', 'copy', '', (r, c) => collectif(r, c, true), 'dispos'],
  suppression: ['Suppression collective', 'trash-2', '', (r, c) => collectif(r, c, false), 'dispos'],
  couverture: ['Couverture', 'shield-check', '', couverture],
  menu: ['Menu', 'menu', '', menuMobile],
  etat: ['État de la galerie', 'circle-alert', '', (r, c, o) => etatErreur(r, o.detail), 'bibliotheque'],
  import: ['Importer des agents', 'file-up', 'importer', importCsv, 'agents'],
  'exemple-complexe': ['Demande groupée', 'clipboard-list', '', exempleComplexe, 'bibliotheque'],
  deconnexion: ['Session simulée terminée', 'log-out', '', deconnexion],
};
let route;
let origineFiche = 'annuaire';
let optionsRoute = {};
let saisiePerdue;
let surveillerAction;
const positions = new Map();
const morceauxRoute = () => {
  const sansDiese = location.hash.slice(1) || 'accueil';
  const [page, ...suffixes] = sansDiese.split('/');
  try {
    return {page, detail: decodeURIComponent(suffixes.join('/')), complete: sansDiese};
  } catch {
    return {page: 'etat', detail: '404', complete: sansDiese};
  }
};
const autorise = id => Object.hasOwn(entrees, id) && (
  typeof entrees[id][2] === 'function' ? entrees[id][2]() : droit(entrees[id][2])
);
const desDemandes = () => !etat.demandesVues && etat.demandes.some(item => item.etat === 'En attente' && traiter(item));
function parentActuel() {
  if (route.page === 'fiche') return origineFiche.split('/')[0];
  return entrees[route.page]?.[4];
}
function rubriqueActive() {
  const page = parentActuel() || route.page;
  return familles.some(([, ids]) => ids.includes(page)) ? page : '';
}
function etatTempsFutur(id) {
  return ['planning', 'dispos', 'couverture'].includes(id);
}
function lienNav(id, actif, variante = '', libelle = '') {
  const [texte, glyphe] = entrees[id];
  const actionnable = (id === 'traitement' || id === 'menu') && desDemandes();
  const affiche = libelle || texte;
  const accessible = affiche + (actionnable ? ' · Demandes actionnables non vues' : '');
  return `<a href="#${id}" class="nav-link" ${id === actif ? 'aria-current="page"' : ''}
    title="${echapper(accessible + (etatTempsFutur(id) ? ' · Simulation' : ''))}" aria-label="${echapper(accessible)}">${icone(glyphe)}
    <span>${affiche}</span>${actionnable ? '<i class="dot" aria-hidden="true"></i>' :
    variante === 'menu' && etatTempsFutur(id) ? '<small>Simulation</small>' : ''}</a>`;
}
function listeNavigation(actif, variante) {
  return familles.map(([libelle, destinations]) => {
    const visibles = destinations.filter(autorise);
    if (!visibles.length) return '';
    return `<section class="nav-group"><h2>${libelle}</h2>${visibles.map(id => lienNav(id, actif, variante)).join('')}</section>`;
  }).join('');
}
function marque() {
  const logo = etat.logoCentre ? '<img src="ressources/embleme.svg" alt="" width="42" height="42">' :
    `<span class="embleme-generique">${icone('shield-check')}</span>`;
  return `<a class="brand" href="#accueil" title="Accueil diSPo">${logo}
    <span><strong>diSPo</strong><small>${centre}</small></span></a>`;
}
function entetes() {
  const definition = entrees[route.page] || entrees.etat;
  const actif = rubriqueActive();
  const parent = parentActuel();
  const retourParent = route.page === 'fiche' ? origineFiche : parent;
  const libelle = route.page === 'fiche' && agent(route.detail) ? nom(agent(route.detail)) : definition[0];
  const notification = etat.preferencesNotifications && desDemandes();
  const useBack = parent || (route.page !== 'accueil' && !['planning', 'dispos', 'couverture', 'menu'].includes(route.page) ? 'menu' : '');
  const logo = marque();
  document.documentElement.dataset.theme = etat.theme;
  document.documentElement.classList.toggle('replie', etat.replie);
  document.title = (route.page === 'accueil' ? 'diSPo' : libelle + ' · diSPo') + ' · Galerie 04 sexies B';
  lateral.innerHTML = logo + `<nav aria-label="Rubriques">${listeNavigation(actif)}</nav><div class="sidebar-foot">
    <button class="btn neutre collapse" id="replier-menu" type="button" aria-expanded="${!etat.replie}" aria-label="${etat.replie ? 'Déployer' : 'Réduire'} le menu"
      title="${etat.replie ? 'Déployer' : 'Réduire'} le menu">${icone(etat.replie ? 'panel-left-open' : 'panel-left-close')}
      <span>${etat.replie ? 'Déployer' : 'Réduire le menu'}</span></button></div>`;
  entete.innerHTML = `<nav class="breadcrumb" aria-label="Fil d’Ariane">
    ${route.page === 'accueil' ? '<strong aria-current="page">Accueil</strong>' : `<a href="#accueil">Accueil</a>${icone('chevron-right')}
      ${parent && parent !== 'accueil' && autorise(parent) ? `<a href="#${retourParent}" data-retour="${retourParent}">${entrees[parent][0]}</a>${icone('chevron-right')}` : ''}
      <strong aria-current="page">${echapper(libelle)}</strong>`}</nav>
    <div class="mobile-header">${route.page === 'accueil' ? logo : `
      ${useBack ? `<a href="#${retourParent || useBack}" class="icon-btn" data-retour="${retourParent || useBack}" aria-label="Retour vers ${echapper(entrees[useBack][0])}">${icone('arrow-left')}</a>` : ''}
      <strong>${echapper(libelle)}</strong>`}</div>
    <div class="header-actions">
    ${route.page === 'deconnexion' ? '' : `<button type="button" class="icon-btn" id="ouvrir-notifications" aria-label="Notifications${notification ? ' non vues' : ''}" title="Notifications simulées">${icone('bell')}
      ${notification ? '<i class="dot" aria-hidden="true"></i>' : ''}</button>
    <button class="avatar-btn" type="button" id="ouvrir-compte" aria-label="Menu personnel de ${echapper(nom(agent(moi)))}" title="Menu personnel">
    ${avatar(agent(moi))}</button>`}</div>`;
  const ongletsMobiles = ['accueil', 'planning', 'dispos', 'couverture', 'menu'];
  const courantMobile = ongletsMobiles.includes(actif) ? actif : 'menu';
  bas.innerHTML = ongletsMobiles.filter(autorise).map(id => lienNav(id, courantMobile, 'barre',
    id === 'dispos' ? 'Mes dispos' : '')).join('');
  $('#replier-menu', lateral).onclick = () => {
    etat.replie = !etat.replie;
    preference('menu-replie', etat.replie);
    entetes();
    $('#replier-menu', lateral).focus({preventScroll: true});
  };
  const compte = $('#ouvrir-compte', entete);
  if (compte) compte.onclick = menuPersonnel;
  const notifs = $('#ouvrir-notifications', entete);
  if (notifs) notifs.onclick = notifications;
}
function menuMobile(racine) {
  racine.innerHTML = `${titre('Menu', 'Centre de secours de Valmont')}
    <div class="menu-list card">${listeNavigation('', 'menu')}
    <section class="nav-group"><h2>Compte personnel</h2>${lienNav('profil', '')}${lienNav('securite', '')}
    ${lienNav('notifications', '')}</section></div>`;
}
function themes(id) {
  return `<label class="field" for="${id}"><span class="field-label">Apparence</span><select id="${id}" data-apparence>
    ${[['systeme', 'Système'], ['clair', 'Clair'], ['sombre', 'Sombre']].map(([valeur, texte]) => option(valeur, texte, etat.theme)).join('')}</select></label>`;
}
function appliquerTheme(selecteur) {
  selecteur.onchange = () => {
    etat.theme = selecteur.value;
    preference('theme', etat.theme);
    document.documentElement.dataset.theme = etat.theme;
    annoncer('Apparence ' + selecteur.selectedOptions[0].textContent + ' appliquée.');
  };
}
function menuPersonnel() {
  const modale = ouvrirDialogue('Menu personnel', `<div class="menu-list">
    <div class="identity-inline">${avatar(agent(moi))}<div><strong>${echapper(nom(agent(moi)))}</strong><br><small>${centre}</small></div></div><hr>
    ${lien('Profil', 'profil', 'neutre', 'user-round')}${lien('Demandes personnelles', 'demandes', 'neutre', 'clipboard-list')}
    ${lien('Sécurité du compte', 'securite', 'neutre', 'lock-keyhole')}${lien('Préférences de notifications', 'notifications', 'neutre', 'bell')}
    <hr>${themes('theme-personnel')}<hr>
    ${bouton('Déconnexion', 'quitter-session', 'neutre', 'log-out')}</div>`, {classe: 'personnel'});
  appliquerTheme($('[data-apparence]', modale));
  $('[data-action="quitter-session"]', modale).onclick = () => {
    fermerDialogue();
    changerProfil('agent', 'deconnexion');
  };
}
function notifications() {
  const items = etat.preferencesNotifications ? etat.demandes.filter(item => item.etat === 'En attente' && traiter(item)) : [];
  const modale = ouvrirDialogue('Notifications simulées', `<div class="stack">${items.length ?
    items.map(item => `<article class="enriched-row">${icone('clipboard-list')}<div><strong>Demande · ${echapper(item.type)}</strong>
      <br><small>${echapper(nom(agent(item.agent)))}</small></div>${badge(item.etat, 'attention')}</article>`).join('') +
      lien('Ouvrir les demandes à traiter', 'traitement', 'secondaire', 'arrow-right') :
    message('info', 'Aucune notification à afficher')}
    </div>`, {classe: 'personnel'});
  modale.addEventListener('close', () => {
    if (items.length) {
      etat.demandesVues = true;
      entetes();
      $('#ouvrir-notifications', entete)?.focus({preventScroll: true});
    }
  }, {once: true});
}
function reglages(racine) {
  racine.innerHTML = `${titre('Réglages de la galerie', 'Données fictives · mission 04 sexies B')}
    <div class="stack"><section class="card stack"><h2>Habilitations simulées</h2>
      ${champ('profil-simulation', 'Ensemble de démonstration', `<select id="profil-simulation">
        ${[['agent', 'Agent'], ['referent', 'Référent'], ['administrateur', 'Administrateur']].map(([valeur, texte]) => option(valeur, texte, etat.profil)).join('')}
      </select>`)}
      <p class="muted">Ces ensembles de démonstration regroupent des habilitations granulaires. Le référent d’exemple gère les qualifications et peut consulter le contexte de gestion des agents.</p>
      </section><section class="card stack"><h2>Apparence de cet appareil</h2>${themes('theme-reglages')}
      <label class="check"><input type="checkbox" id="logo-fictif" ${etat.logoCentre ? 'checked' : ''}> Utiliser le logo fictif du centre</label>
      <label class="check"><input type="checkbox" id="preference-menu" ${etat.replie ? 'checked' : ''}> Réduire la navigation sur ordinateur</label>
      </section><section class="card stack"><h2>Réinitialiser la galerie</h2>
      <p class="muted">Les données fictives restent en mémoire. L’ordre personnel des matrices et les réglages d’apparence sont stockés dans ce navigateur.</p>
      <div class="actions">${bouton('Réinitialiser les données et préférences', 'reinitialiser', 'danger', 'refresh-cw')}</div></section>
      </div>`;
  $('#profil-simulation', racine).onchange = evenement => changerProfil(evenement.currentTarget.value);
  appliquerTheme($('[data-apparence]', racine));
  $('#logo-fictif', racine).onchange = evenement => {
    etat.logoCentre = evenement.currentTarget.checked;
    preference('logo-centre', etat.logoCentre);
    entetes();
  };
  $('#preference-menu', racine).onchange = evenement => {
    etat.replie = evenement.currentTarget.checked;
    preference('menu-replie', etat.replie);
    entetes();
  };
  $('[data-action="reinitialiser"]', racine).onclick = () => confirmation('Réinitialiser la galerie ?', 'Les changements et préférences fictifs seront effacés de ce navigateur.',
    'Réinitialiser', () => {
      reinitialiser();
      quitterCollectif();
      positions.clear();
      render({focus: '#profil-simulation'});
      toast('Galerie réinitialisée.');
    });
}
function changerProfil(profil, destination) {
  if (!['agent', 'referent', 'administrateur'].includes(profil)) return;
  etat.profil = profil;
  etat.agentDispos = moi;
  etat.demandesVues = false;
  etat.lots = {};
  quitterCollectif();
  if (destination) aller(destination);
  else render({conserver: true, focus: '#profil-simulation'});
  annoncer('Habilitations simulées : ' + profil + '.');
}
function deconnexion(racine) {
  racine.innerHTML = `${titre('Session simulée terminée')}<section class="card stack"><p>Les données fictives restent accessibles en ouvrant une session de la galerie.</p>
    <div class="actions">${lien('Revenir à la galerie', 'accueil', 'primaire', 'log-out')}</div></section>`;
}

function relever() {
  return {x: scrollX, y: scrollY, zones: $$('[data-scroll]', main).map(element =>
    [element.dataset.scroll, element.scrollLeft, element.scrollTop]), ouverts:
    $$('details[open]', main).map(element => [...element.classList].filter(cle => ['legend', 'slot-details'].includes(cle))[0]).filter(Boolean)};
}
function restaurer(position, horloge) {
  if (!position) return;
  for (const [cle, gauche, haut] of position.zones) {
    if (horloge && cle === 'jour-personnel') continue;
    const element = $('[data-scroll="' + cle + '"]', main);
    if (!element) continue;
    element.scrollLeft = gauche;
    element.scrollTop = haut;
  }
  for (const cle of position.ouverts) {
    const detail = $('details.' + cle, main);
    if (detail) detail.open = true;
  }
  scrollTo(position.x, position.y);
}
function render(options = {}) {
  const position = options.conserver ? relever() : options.position;
  saisiePerdue = null;
  surveillerAction?.disconnect();
  main.onclick = null;
  entetes();
  if (!Object.hasOwn(entrees, route.page)) etatErreur(main, '404');
  else if (!autorise(route.page)) etatErreur(main, '403');
  else entrees[route.page][3](main, contexte, {...options, detail: route.detail});
  main.dataset.page = route.page;
  const titrePage = $('.page-title h1', main);
  if (titrePage && titrePage.textContent === $('.mobile-header strong', entete)?.textContent) {
    titrePage.classList.add('titre-deja-affiche');
  }
  if (route.page === 'dispos') {
    const principal = $('[data-action="declarer"]', main);
    if (principal) {
      const raccourci = document.createElement('button');
      raccourci.type = 'button';
      raccourci.className = 'btn primaire declaration-entete';
      raccourci.innerHTML = icone('plus') + '<span>Déclarer</span>';
      raccourci.setAttribute('aria-label', 'Déclarer une disponibilité');
      raccourci.hidden = !mobile.matches;
      raccourci.onclick = () => principal.click();
      $('.header-actions', entete).prepend(raccourci);
      if (!mobile.matches) {
        surveillerAction = new IntersectionObserver(([entree]) => {
          raccourci.hidden = entree.isIntersecting || entree.boundingClientRect.top >= 100;
        }, {rootMargin: '-60px 0px 0px'});
        surveillerAction.observe(principal);
      }
    }
  }
  restaurer(position, options.horloge);
  if (options.focus) {
    const cible = options.focus === '[data-action="declarer"]' && route.page === 'dispos' && mobile.matches
      ? $('.declaration-entete', entete) || main : $(options.focus, main) || main;
    if (cible.matches('h1')) cible.tabIndex = -1;
    cible.focus({preventScroll: true});
  }
}
function aller(destination, options = {}) {
  if (saisiePerdue?.() && destination !== route?.complete) {
    confirmation('Abandonner la saisie ?', 'Les modifications en cours seront perdues.', 'Abandonner', () => {
      saisiePerdue = null;
      aller(destination, options);
    });
    return;
  }
  if (route?.complete === destination) return render({conserver: true, focus: 'h1'});
  optionsRoute = options;
  if (options.remplacer) {
    history.replaceState(null, '', '#' + destination);
    navigation();
  } else {
    location.hash = destination;
  }
}
function navigation() {
  const ancienne = route;
  const options = optionsRoute;
  optionsRoute = {};
  const nouvelle = morceauxRoute();
  if (ancienne) positions.set(ancienne.complete, relever());
  if (nouvelle.page === 'fiche' && ancienne && ancienne.page !== 'fiche') {
    origineFiche = autorise(ancienne.page) && ['planning', 'annuaire', 'agents', 'matrices', 'habilitations'].includes(ancienne.page)
      ? ancienne.complete : 'annuaire';
  }
  if (nouvelle.page === 'traitement' && autorise('traitement')) etat.demandesVues = true;
  if (nouvelle.page === 'dispos' && !options.conserverAgent && !['copie', 'suppression'].includes(ancienne?.page)) etat.agentDispos = moi;
  if (['copie', 'suppression'].includes(ancienne?.page) && ancienne.page !== nouvelle.page) quitterCollectif();
  route = nouvelle;
  const position = options.retour ? positions.get(route.complete) : undefined;
  if (!position) scrollTo(0, 0);
  render({position, horloge: route.page === 'dispos' && !position, focus: ancienne ? 'h1' : ''});
}

const contexte = {aller, render, changerProfil, compte: menuPersonnel, notifications,
  garderSaisie: verifier => { saisiePerdue = verifier; }};
window.addEventListener('beforeunload', evenement => {
  if (saisiePerdue?.()) evenement.preventDefault();
});
document.addEventListener('click', evenement => {
  const lienLocal = evenement.target.closest('a[href^="#"]');
  if (!lienLocal || evenement.button !== 0 || evenement.ctrlKey || evenement.metaKey || evenement.shiftKey || evenement.defaultPrevented) return;
  const destination = lienLocal.hash.slice(1);
  if (destination === 'contenu') {
    evenement.preventDefault();
    main.focus();
    return;
  }
  evenement.preventDefault();
  if ($('#dialogue').open) fermerDialogue();
  const retour = Boolean(lienLocal.dataset.retour) ||
    (['copie', 'suppression'].includes(route.page) && destination === 'dispos');
  const conserverAgent = retour && ['copie', 'suppression'].includes(route.page);
  aller(destination, {retour, conserverAgent});
});
let historiqueEnCours = false;
window.addEventListener('popstate', () => {
  historiqueEnCours = true;
});
window.addEventListener('hashchange', () => {
  if (historiqueEnCours && !Object.keys(optionsRoute).length) optionsRoute.retour = true;
  historiqueEnCours = false;
  navigation();
});
mobile.addEventListener('change', () => {
  if (!$('#dialogue').open) render({conserver: true, horloge: true});
});
navigation();
