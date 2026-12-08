import {agentsInitiaux, aujourd, creneauxInitiaux, demandesInitiales, journalInitial, moi, statuts as statutsInitiaux} from './donnees.mjs';

export const $ = (selecteur, parent = document) => parent.querySelector(selecteur);
export const $$ = (selecteur, parent = document) => [...parent.querySelectorAll(selecteur)];
export function echapper(valeur = '') {
  return String(valeur).replace(/[&<>"']/g, caractere => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[caractere]);
}
export const normaliser = valeur => String(valeur).normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();
export const comparer = new Intl.Collator('fr', {sensitivity: 'base', numeric: true}).compare;
export const selection = (valeur, actuelle) => String(valeur) === String(actuelle) ? ' selected' : '';
export const option = (valeur, libelle, actuelle) => `<option value="${echapper(valeur)}"${selection(valeur, actuelle)}>${echapper(libelle)}</option>`;
export const mobile = matchMedia('(max-width: 760px) and (orientation: portrait), (max-width: 950px) and (max-height: 540px), (max-width: 650px)');
export const icone = (nom, classe = '') => `<svg class="icone ${classe}" aria-hidden="true" focusable="false"><use href="ressources/lucide.svg#${nom}"></use></svg>`;
export const bouton = (libelle, commande, style = 'secondaire', symbole = '') =>
  `<button type="button" class="btn ${style}" data-action="${commande}">${symbole ? icone(symbole) : ''}<span>${echapper(libelle)}</span></button>`;
export const boutonIcone = (libelle, commande, symbole) =>
  `<button type="button" class="icon-btn" data-action="${commande}" aria-label="${echapper(libelle)}" title="${echapper(libelle)}">${icone(symbole)}</button>`;
export const lien = (libelle, route, style = 'secondaire', symbole = '') =>
  `<a class="btn ${style}" href="#${route}">${symbole ? icone(symbole) : ''}<span>${echapper(libelle)}</span></a>`;
export const titre = (texte, aide = '', actions = '') =>
  `<div class="page-title"><div><h1>${echapper(texte)}</h1>${aide ? `<p>${echapper(aide)}</p>` : ''}</div>${actions ? `<div class="actions">${actions}</div>` : ''}</div>`;
export const badge = (texte, type = 'neutre') => `<span class="badge ${type}">${echapper(texte)}</span>`;
const iconMessage = {succes: 'check', info: 'info', attention: 'triangle-alert', erreur: 'circle-alert'};
export const message = (type, texte, detail = '') =>
  `<div class="message ${type}" role="${type === 'erreur' ? 'alert' : 'status'}">${icone(iconMessage[type])}<div><strong>${echapper(texte)}</strong>${detail ? `<div>${detail}</div>` : ''}</div></div>`;
export const vide = (texte, detail = '', symbole = 'search') =>
  `<div class="empty">${icone(symbole)}<h2>${echapper(texte)}</h2>${detail ? `<p>${echapper(detail)}</p>` : ''}</div>`;
export const avatar = (agent, taille = '') => `<span class="avatar ${taille}" aria-hidden="true">${echapper(agent.prenom[0] + agent.nom[0])}</span>`;
export const nom = agent => agent ? agent.prenom + ' ' + agent.nom : 'Agent';
export const champ = (id, libelle, controle, obligatoire = false, aide = '') =>
  `<div class="field"><label for="${id}">${libelle}${obligatoire ? ' <span class="required">(obligatoire)</span>' : ''}</label>${controle}${aide ? `<small>${aide}</small>` : ''}<p class="field-error" id="erreur-${id}" hidden></p></div>`;

const prefixe = 'dispo-sexies-b:';
export function lirePreference(cle, valeur) {
  try {
    return JSON.parse(localStorage.getItem(prefixe + cle)) ?? valeur;
  } catch {
    return valeur;
  }
}
export function preference(cle, valeur) {
  try {
    localStorage.setItem(prefixe + cle, JSON.stringify(valeur));
  } catch {
    // Une politique du navigateur peut désactiver la persistance.
  }
}

function etatInitial() {
  const agents = agentsInitiaux();
  return {
    agents, statuts: statutsInitiaux.map(item => ({...item, id: item.code})), creneaux: creneauxInitiaux(agents), demandes: demandesInitiales(), journal: journalInitial(),
    theme: lirePreference('theme', 'systeme'), replie: lirePreference('menu-replie', false),
    logoCentre: lirePreference('logo-centre', true),
    profil: 'agent', ancre: aujourd, agentDispos: moi, vue: null, vuePersonnelle: 'jour', zoom: 24,
    criteres: {}, lots: {}, matrices: {}, catalogue: {}, horsLigne: false,
    actualisation: new Date(), preferencesNotifications: true, demandesVues: false, sessionRevoquee: false,
  };
}
export const etat = etatInitial();
export const statut = id => etat.statuts.find(item => item.id === id);
export const agent = id => etat.agents.find(item => item.id === id);
export function reinitialiser() {
  try {
    for (const cle of Object.keys(localStorage)) {
      if (cle.startsWith(prefixe)) localStorage.removeItem(cle);
    }
  } catch {
    // La simulation est quand même réinitialisée en mémoire.
  }
  Object.assign(etat, etatInitial());
}

export const profils = {
  agent: ['annuaire', 'planning'],
  referent: ['annuaire', 'planning', 'autrui', 'agents-lecture', 'qualifications', 'demandes-qualification'],
  administrateur: ['annuaire', 'planning', 'autrui', 'agents-lecture', 'agents-ecriture', 'qualifications', 'fonctions',
    'demandes-qualification', 'demandes-fonction', 'demandes-grade', 'referentiels', 'habilitations', 'journal', 'importer'],
};
export const droit = permission => !permission || profils[etat.profil].includes(permission);
export const traiter = demande => droit('demandes-' + normaliser(demande.type)) &&
  (demande.agent !== moi || droit('agents-ecriture'));

const dialogue = $('#dialogue');
let focusAvant;
let onClose;
let formulaireSensible;
export function fermerDialogue() {
  if (dialogue.open) dialogue.close();
}
export function demanderFermeture() {
  if (!formulaireSensible?.()) {
    fermerDialogue();
    return;
  }
  const garde = $('.garde', dialogue);
  garde.hidden = false;
  $('[data-garder]', garde).focus();
}
export function ouvrirDialogue(titreDialogue, contenu, options = {}) {
  if (!dialogue.open) focusAvant = document.activeElement;
  onClose = options.fermeture;
  formulaireSensible = options.sale;
  dialogue.className = options.classe || '';
  dialogue.innerHTML = `<div class="dialog-layout"><header class="dialog-head"><h2 id="titre-dialogue">${echapper(titreDialogue)}</h2>
    <button class="icon-btn" type="button" data-fermer aria-label="Fermer">${icone('x')}</button></header>
    <div class="dialog-body">${contenu}</div>
    <div class="garde message attention" hidden role="alert"><div><strong>Abandonner la saisie ?</strong>
    <div class="actions"><button type="button" class="btn secondaire" data-garder>Continuer la saisie</button>
    <button type="button" class="btn danger" data-abandonner>Abandonner</button></div></div></div></div>`;
  if (!dialogue.open) dialogue.showModal();
  $('[data-fermer]', dialogue).onclick = demanderFermeture;
  $('[data-abandonner]', dialogue).onclick = fermerDialogue;
  $('[data-garder]', dialogue).onclick = () => {
    $('.garde', dialogue).hidden = true;
    $('[data-fermer]', dialogue).focus();
  };
  return dialogue;
}
dialogue.addEventListener('cancel', evenement => {
  evenement.preventDefault();
  demanderFermeture();
});
dialogue.addEventListener('close', () => {
  if (dialogue.open) return;
  onClose?.();
  formulaireSensible = null;
  if (focusAvant?.isConnected && document.activeElement === document.body) focusAvant.focus({preventScroll: true});
});
export function confirmation(titreDialogue, texte, libelle, appliquer, style = 'danger') {
  const modale = ouvrirDialogue(titreDialogue, `<p>${echapper(texte)}</p><div class="actions dialog-actions">
    <button type="button" class="btn secondaire" data-annuler autofocus>Annuler</button>
    <button type="button" class="btn ${style}" data-confirmer>${echapper(libelle)}</button></div>`);
  $('[data-annuler]', modale).onclick = fermerDialogue;
  $('[data-confirmer]', modale).onclick = evenement => {
    evenement.currentTarget.disabled = true;
    fermerDialogue();
    appliquer();
  };
  $('[data-annuler]', modale).focus();
}
export function alerteChamp(champSaisi, texte) {
  const erreur = document.getElementById('erreur-' + champSaisi.id);
  if (!erreur) return;
  champSaisi.setAttribute('aria-invalid', 'true');
  champSaisi.setAttribute('aria-describedby', erreur.id);
  erreur.textContent = texte;
  erreur.hidden = false;
}
export function effacerErreurs(formulaire) {
  for (const champSaisi of $$('[aria-invalid]', formulaire)) {
    champSaisi.removeAttribute('aria-invalid');
    champSaisi.removeAttribute('aria-describedby');
  }
  for (const erreur of $$('.field-error', formulaire)) erreur.hidden = true;
}
export function annoncer(texte) {
  $('#annonces').textContent = texte;
}
export function toast(texte, type = 'succes') {
  const conteneur = $('#notifications');
  const element = document.createElement('div');
  element.className = 'toast message ' + type;
  element.innerHTML = `${icone(iconMessage[type])}<strong>${echapper(texte)}</strong>
    <button class="icon-btn" type="button" aria-label="Fermer le message">${icone('x')}</button>`;
  conteneur.replaceChildren(element);
  annoncer(texte);
  const retirer = () => element.remove();
  let delai = setTimeout(retirer, 6500);
  element.onpointerenter = element.onfocusin = () => clearTimeout(delai);
  element.onpointerleave = element.onfocusout = () => { delai = setTimeout(retirer, 3500); };
  $('button', element).onclick = retirer;
}
export function heureActualisation() {
  return new Intl.DateTimeFormat('fr-FR', {hour: '2-digit', minute: '2-digit', second: '2-digit'}).format(etat.actualisation);
}
