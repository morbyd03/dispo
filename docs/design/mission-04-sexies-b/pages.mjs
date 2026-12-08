import {aujourd, borne, dateCourte, dateLongue, formatDate, fonctions, grades, heure, jours, lundi,
  moi, qualifications} from './donnees.mjs';
import {plageJour} from './calendriers.mjs';
import {ouvrirDeclaration, pointStatut, puceStatut} from './declaration.mjs';
import {aucunResultat, baliseTri, brancherRecherche, controlesRecherche, criteres, filtrerAgents,
  qualificationValide, trisAgents} from './filtres.mjs';
import {$, $$, agent, alerteChamp, avatar, badge, bouton, champ, comparer, confirmation, demanderFermeture,
  droit, echapper, effacerErreurs, etat, fermerDialogue, icone, lien, message, nom, normaliser, option, ouvrirDialogue,
  titre, toast, traiter, vide, statut } from './interface.mjs';
import {debutAbsolu, finAbsolue} from './plages.mjs';

const simulation = `<span class="sim-label">${icone('info')} Données fictives</span>`;
const lignesCouverture = [
  ['succes', 'check', 'Satisfaisante', 'Exemple A · 08:00–12:00'],
  ['attention', 'triangle-alert', 'Fragile', 'Exemple B · 12:00–16:00', 'Alerte fictive · disponibilité d’une qualification à confirmer sur cette période.'],
  ['erreur', 'circle-alert', 'Insuffisante', 'Exemple C · 16:00–18:00', 'Lacune fictive · un exemple de capacité collective est signalé comme non assuré sur cette période.'],
  ['', 'circle-minus', 'Non évaluée', 'Exemple D · 18:00–24:00'],
];
const styleDemande = etat => ({'En attente': 'attention', Acceptée: 'succes', Refusée: 'erreur'})[etat] || 'neutre';

export function couvertureContenu(lignes = lignesCouverture, details = false) {
  return lignes.map(([ton, symbole, libelle, periode, observation]) => `<div class="coverage-line">
    <span class="coverage-icon ${ton}">${icone(symbole)}</span><div><strong>${libelle}</strong><br><small>${periode}</small>
    ${details && observation ? `<details class="coverage-detail"><summary>Détail de la période</summary><p>${observation}</p></details>` : ''}
    </div></div>`).join('');
}
export function couverture(racine) {
  racine.innerHTML = `${titre('Couverture opérationnelle', 'Illustration des missions 08 et 09')}
    <div class="stack coverage-layout"><section class="card stack"><div><h2>Bilan collectif fictif</h2>
    <small>Exemple A · 08:00–12:00</small></div>
    <div class="coverage-metrics"><div><strong>7</strong> Agents disponibles</div><div><strong>4</strong> Qualifications représentées</div></div>
    <small>Exemples indépendants du planning. L’évaluation des capacités relève des missions 08 et 09.</small></section>
    <section class="card"><h2>Capacités par période</h2>${couvertureContenu(lignesCouverture, true)}</section>
    <div class="actions">${lien('Voir le planning général', 'planning', 'secondaire', 'calendar-days')}</div></div>`;
}
export function accueil(racine, contexte) {
  const perso = etat.creneaux.filter(item => item.agent === moi && finAbsolue(item) > borne)
    .sort((a, b) => debutAbsolu(a) - debutAbsolu(b))[0];
  const courant = perso && debutAbsolu(perso) <= borne;
  const semaine = jours(lundi(aujourd));
  racine.innerHTML = `<section class="hero" aria-label="Accueil agent"><div>
    <div class="hero-date">${icone('calendar')} ${dateLongue(aujourd)}</div>
    <h1>Bonjour, ${echapper(agent(moi).prenom)}</h1>
    <p>Consultez votre semaine et déclarez vos disponibilités.</p>
    <div class="actions">${bouton('Déclarer', 'declarer-accueil', 'primaire', 'plus')}
    ${lien('Voir le planning', 'planning', 'secondaire', 'calendar-days')}</div></div>
    <div class="hero-status"><small>${courant ? 'Votre statut actuel' : 'Votre prochain créneau'}</small>
      ${perso ? `<strong class="status-inline">${puceStatut(perso.code)} ${echapper(statut(perso.code).nom)}</strong>
      <small>${perso.jour === aujourd ? 'Aujourd’hui' : dateCourte(perso.jour)} · ${heure(perso.debut)}–${heure(perso.fin)}</small>` :
      '<strong>Aucun créneau déclaré</strong>'}</div></section>
    <div class="dashboard"><section class="card"><div class="section-head"><div><h2>Mes disponibilités</h2>
      <p>${dateCourte(semaine[0])} – ${dateCourte(semaine.at(-1))}</p></div>${icone('clock-3')}</div>
      <div class="mini-week">${semaine.map(jour => {
        const codes = [...new Set(plageJour(moi, jour).map(item => item.code))];
        return `<a class="mini-day ${jour === aujourd ? 'today' : ''}" href="#dispos" data-jour-accueil="${jour}"
          aria-label="${dateLongue(jour)} · ${codes.length ? codes.map(code => statut(code).code).join(', ') : 'Non déclaré'}" ${jour === aujourd ? 'aria-current="date"' : ''}>
          <small>${formatDate(jour, {weekday: 'short'}).replace('.', '')}</small><strong>${formatDate(jour, {day: 'numeric'})}</strong>
          <span class="dots">${codes.map(pointStatut).join('')}</span></a>`;
      }).join('')}</div>
      ${lien('Ouvrir mon calendrier', 'dispos', 'neutre', 'arrow-right')}
      </section><section class="card"><div class="section-head"><div><h2>Couverture</h2><p>Aperçu illustratif</p></div>${icone('shield-check')}</div>
      ${couvertureContenu(lignesCouverture.slice(0, 3))}
      ${lien('Voir la couverture', 'couverture', 'neutre', 'arrow-right')}</section>
      <section class="card accueil-centre"><div class="section-head"><div><h2>Mon centre</h2><p>Centre de secours de Valmont</p></div>${icone('users')}</div>
        <div class="actions">${lien('Annuaire', 'annuaire', 'secondaire', 'users')}${lien('Mes demandes', 'demandes', 'secondaire', 'clipboard-list')}</div></section>
    </div>`;
  $('[data-action="declarer-accueil"]', racine).onclick = () => ouvrirDeclaration({apres: () => contexte.render({conserver: true, focus: '[data-action="declarer-accueil"]'})});
  for (const jour of $$('[data-jour-accueil]', racine)) jour.onclick = evenement => {
    evenement.preventDefault();
    etat.ancre = Number(jour.dataset.jourAccueil);
    contexte.aller('dispos');
  };
}

function nomFiche(a) {
  return `<a href="#fiche/${encodeURIComponent(a.id)}">${echapper(a.nom + ' ' + a.prenom)}</a>`;
}
function coordonneesAnnuaire(a) {
  if (a.inactif && !droit('agents-lecture')) return '';
  return `<div class="contacts-agent">
    ${a.telephone ? `<a href="tel:${echapper(a.telephone.replace(/\s/g, ''))}">${icone('smartphone')}<span>${echapper(a.telephone)}</span></a>` : ''}
    ${a.email ? `<a href="mailto:${echapper(a.email)}">${icone('mail')}<span>${echapper(a.email)}</span></a>` : ''}
  </div>`;
}
function actionsAgent(a, gestion) {
  return `<div class="row-actions">${lien('Consulter', 'fiche/' + encodeURIComponent(a.id), 'neutre compact')}
    ${gestion && droit('agents-ecriture') ? `<details class="kebab"><summary aria-label="Autres actions pour ${echapper(nom(a))}">${icone('ellipsis')}</summary>
    <div>${bouton('Modifier', 'modifier-agent/' + a.id, 'neutre', 'pencil')}
    ${a.id !== moi && a.id !== '00132' ? bouton(a.inactif ? 'Réactiver' : 'Désactiver', 'etat-agent/' + a.id, 'neutre', 'archive') : ''}</div></details>` : ''}</div>`;
}
function listeAgents(lignes, filtre, gestion) {
  if (!lignes.length) return aucunResultat();
  if (!gestion) return `<div class="enriched-list">${lignes.map(a => `<article class="enriched-row annuaire-row">${avatar(a)}
    <div class="annuaire-identite"><h3>${nomFiche(a)}</h3><small>${echapper(a.id)} · ${grades[a.grade]} · ${fonctions[a.fonction]}</small></div>
    ${coordonneesAnnuaire(a)}
    <a class="icon-btn" href="#fiche/${encodeURIComponent(a.id)}" aria-label="Consulter ${echapper(nom(a))}">${icone('chevron-right')}</a></article>`).join('')}</div>`;
  return `<table class="admin-table"><thead><tr>${trisAgents.map(([cle, libelle]) => baliseTri(cle, libelle, filtre)).join('')}<th scope="col">État</th>
    <th scope="col"><span class="sr">Actions</span></th></tr></thead><tbody>${lignes.map(a => `<tr>
      <th scope="row"><div class="identity-inline">${avatar(a, 'petit')}${nomFiche(a)}</div></th>
      <td data-titre="Matricule">${echapper(a.id)}</td><td data-titre="Grade">${grades[a.grade]}</td><td data-titre="Fonction">${fonctions[a.fonction]}</td>
      <td data-titre="État">${badge(a.inactif ? 'Désactivé' : 'Actif', a.inactif ? 'neutre' : 'succes')}</td><td>${actionsAgent(a, gestion)}</td></tr>`).join('')}</tbody></table>`;
}

function notifierJournal(categorie, action, cible, resultat = 'Enregistrée') {
  const d = new Date();
  etat.journal.unshift({jour: aujourd, heure: heure(d.getHours() * 60 + d.getMinutes()),
    categorie, action, agent: cible, auteur: nom(agent(moi)), resultat});
}
function panneauAgent(a, apres) {
  const creation = !a;
  const initial = a || {id: '', nom: '', prenom: '', email: '', grade: 0, fonction: 0};
  let sauvegarde;
  const lecture = () => [...formulaire.elements].filter(c => c.name).map(c => [c.name, c.value.trim()]);
  const modale = ouvrirDialogue(creation ? 'Ajouter un agent' : 'Modifier la fiche agent', `<form class="stack" id="edition-agent" novalidate>
    <div class="grid-2">${['prenom', 'nom', 'id', 'email'].map(cle => {
      const libelle = {prenom: 'Prénom', nom: 'Nom', id: 'Matricule', email: 'Adresse e-mail'}[cle];
      const lectureSeule = !creation && cle === 'email';
      return champ('edition-' + cle, libelle,
        `<input id="edition-${cle}" name="${cle}" type="${cle === 'email' ? 'email' : 'text'}" required
        value="${echapper(initial[cle])}" ${lectureSeule ? 'readonly aria-readonly="true"' : ''}>`,
      !lectureSeule, lectureSeule ? 'Le changement d’adresse suit la procédure personnelle.' : '');
    }).join('')}</div>
    ${champ('edition-grade', 'Grade', `<select name="grade" id="edition-grade">${grades.map((grade, i) => option(i, grade, initial.grade)).join('')}</select>`, true)}
    ${champ('edition-fonction', 'Fonction', `<select name="fonction" id="edition-fonction">${fonctions.map((f, i) => option(i, f, initial.fonction)).join('')}</select>`, true)}
    <div data-erreur-agent></div><div class="actions dialog-actions"><button type="button" class="btn secondaire" data-annuler>Annuler</button>
    <button type="submit" class="btn primaire">${creation ? 'Ajouter' : 'Enregistrer'}</button></div></form>`,
  {classe: 'panneau', sale: () => JSON.stringify(lecture()) !== sauvegarde});
  const formulaire = $('#edition-agent', modale);
  sauvegarde = JSON.stringify(lecture());
  $('#edition-prenom', modale).focus();
  $('[data-annuler]', modale).onclick = demanderFermeture;
  formulaire.onsubmit = evenement => {
    evenement.preventDefault();
    effacerErreurs(formulaire);
    const valeurs = Object.fromEntries(lecture());
    const erreurs = [];
    for (const controle of ['prenom', 'nom', 'id', 'email']) {
      if (!valeurs[controle]) erreurs.push([controle, 'Ce champ est obligatoire.']);
    }
    if (valeurs.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(valeurs.email)) erreurs.push(['email', 'Saisissez une adresse e-mail valide.']);
    if (etat.agents.some(item => item !== a && normaliser(item.email) === normaliser(valeurs.email))) erreurs.push(['email', 'Cette adresse est déjà utilisée.']);
    if (etat.agents.some(item => item !== a && normaliser(item.id) === normaliser(valeurs.id))) erreurs.push(['id', 'Ce matricule est déjà utilisé.']);
    if (!creation && valeurs.id !== initial.id) erreurs.push(['id', 'Le changement de matricule est hors scénario de ce panneau.']);
    if (erreurs.length) {
      for (const [cle, texte] of erreurs) alerteChamp($('#edition-' + cle, modale), texte);
      $('#edition-' + erreurs[0][0], modale).focus();
      return;
    }
    $('button[type="submit"]', formulaire).disabled = true;
    const enregistrement = {...valeurs, grade: Number(valeurs.grade), fonction: Number(valeurs.fonction)};
    if (creation) etat.agents.push({...enregistrement, qualifs: [], inactif: false});
    else Object.assign(a, enregistrement);
    notifierJournal('Agents', creation ? 'Agent ajouté' : 'Fiche modifiée', nom(enregistrement));
    sauvegarde = JSON.stringify(lecture());
    fermerDialogue();
    apres();
    toast(creation ? 'Agent ajouté.' : 'Fiche enregistrée.');
  };
}
export function annuaire(racine, contexte, gestion = false) {
  const cle = gestion ? 'agents' : 'annuaire';
  const filtre = criteres(cle);
  const inclureInactifs = droit('agents-lecture');
  if (!inclureInactifs) filtre.inactifs = false;
  racine.innerHTML = `${titre(gestion ? 'Gestion des agents' : 'Annuaire du centre',
    gestion ? 'Identité, grade et état des comptes' : 'Retrouvez les agents du centre de secours de Valmont.',
    gestion && droit('agents-ecriture') ? bouton('Ajouter un agent', 'ajouter-agent', 'primaire', 'plus') +
      (droit('importer') ? lien('Importer un CSV', 'import', 'secondaire', 'file-up') : '') : '')}
    <div class="stack">${controlesRecherche(cle, filtre, {tris: trisAgents, inactifs: inclureInactifs, triClasse: gestion ? 'mobile-seulement' : ''})}
    <section class="card results-card" aria-label="Agents" id="annuaire-resultats"></section></div>`;
  const resultats = $('#annuaire-resultats', racine);
  const mettreAJour = brancherRecherche(racine, filtre, () => {
    const lignes = filtrerAgents(etat.agents, filtre);
    resultats.innerHTML = listeAgents(lignes, filtre, gestion);
    return lignes.length;
  });
  const actionAjout = $('[data-action="ajouter-agent"]', racine);
  if (actionAjout) actionAjout.onclick = () => panneauAgent(null, mettreAJour);
  resultats.onclick = evenement => {
    const cible = evenement.target.closest('button[data-action]');
    if (!cible || !droit('agents-ecriture')) return;
    const [action, id] = cible.dataset.action.split('/');
    const a = agent(id);
    if (!a) return;
    if (action === 'modifier-agent') panneauAgent(a, mettreAJour);
    if (action === 'etat-agent' && id !== moi && id !== '00132') {
      const verbe = a.inactif ? 'Réactiver' : 'Désactiver';
      confirmation(verbe + ' le compte ?', 'Compte de ' + nom(a) + ' dans la galerie.', verbe, () => {
        a.inactif = !a.inactif;
        notifierJournal('Agents', 'Compte ' + (a.inactif ? 'désactivé' : 'réactivé'), nom(a));
        mettreAJour();
        toast('État du compte enregistré.');
      });
    }
  };
}

export function fiche(racine, contexte, id = moi, perso = false) {
  const a = agent(id);
  if (!a) return etatErreur(racine, '404');
  if (a.id === moi && !perso) {
    contexte.aller('profil', {remplacer: true});
    return;
  }
  racine.innerHTML = `${titre(perso ? 'Mon profil' : nom(a), perso ? 'Identité et informations opérationnelles' : 'Fiche agent',
    droit('agents-ecriture') ? bouton('Modifier', 'modifier-fiche', 'secondaire', 'pencil') : '')}
    <div class="stack"><section class="card profile-card"><div class="identity-inline">${avatar(a, 'grand')}<div><h2>${echapper(nom(a))}</h2>
      <small>Matricule ${echapper(a.id)}</small></div>${badge(a.inactif ? 'Désactivé' : 'Actif', a.inactif ? '' : 'succes')}</div>
      <dl class="facts"><div><dt>Grade</dt><dd>${grades[a.grade]}</dd></div><div><dt>Fonction</dt><dd>${fonctions[a.fonction]}</dd></div>
      ${perso || droit('agents-lecture') ? `<div><dt>Adresse e-mail</dt><dd>${echapper(a.email)}</dd></div>` : ''}</dl></section>
      ${perso || droit('qualifications') ? `<section class="card"><h2>Qualifications</h2>${a.qualifs.length ?
      a.qualifs.map(q => `<div class="enriched-row"><div><strong>${qualifications[q.id]}</strong>
        ${q.fin != null ? `<br><small>Fin de validité · ${dateCourte(q.fin)}</small>` : ''}</div>
        ${badge(qualificationValide(q, aujourd) ? 'Valide' : 'Expirée', qualificationValide(q, aujourd) ? 'succes' : 'attention')}</div>`).join('') :
      '<p class="muted">Aucune qualification enregistrée.</p>'}</section>` : ''}
      <div class="actions">${perso ? lien('Mes demandes', 'demandes', 'secondaire', 'clipboard-list') +
      lien('Sécurité du compte', 'securite', 'secondaire', 'lock-keyhole') : ''}
      ${!perso && droit('autrui') && !a.inactif ? bouton('Ouvrir ses disponibilités', 'ouvrir-autrui', 'secondaire', 'calendar-days') : ''}</div></div>`;
  const modifier = $('[data-action="modifier-fiche"]', racine);
  if (modifier) modifier.onclick = () => panneauAgent(a, () => contexte.render({conserver: true, focus: '[data-action="modifier-fiche"]'}));
  const calendrier = $('[data-action="ouvrir-autrui"]', racine);
  if (calendrier) calendrier.onclick = () => {
    etat.agentDispos = id;
    contexte.aller('dispos', {conserverAgent: true});
  };
}

const referentiels = {
  grades: ['Grades', grades], fonctions: ['Fonctions', fonctions], qualifications: ['Qualifications', qualifications],
  categories: ['Catégories', ['Intervention', 'Appui']], statuts: ['Statuts de disponibilité', []],
};
function contrasteStatut(fond) {
  const canaux = fond.slice(1).match(/../g).map(valeur => Number.parseInt(valeur, 16) / 255)
    .map(valeur => valeur <= .04045 ? valeur / 12.92 : ((valeur + .055) / 1.055) ** 2.4);
  const luminance = .2126 * canaux[0] + .7152 * canaux[1] + .0722 * canaux[2];
  return luminance > .179 ? '#000000' : '#ffffff';
}
export function catalogue(racine, contexte, type) {
  const cle = Object.hasOwn(referentiels, type) ? type : 'grades';
  const [libelle, exemples] = referentiels[cle];
  const estStatut = cle === 'statuts';
  const items = estStatut ? etat.statuts : etat.catalogue[cle] ??= exemples.map(nom => ({nom, archive: false}));
  const ordonnes = estStatut ? [...items].sort((a, b) => (a.ordre ?? items.indexOf(a) + 1) - (b.ordre ?? items.indexOf(b) + 1)) : items;
  racine.innerHTML = `${titre('Référentiels', 'Configuration du centre · données fictives', bouton('Ajouter', 'ajouter-ref', 'primaire', 'plus'))}
    <div class="stack"><nav class="tabs" aria-label="Choisir un référentiel">${Object.entries(referentiels).map(([id, [texte]]) =>
      `<a href="#referentiels/${id}" ${cle === id ? 'aria-current="page"' : ''}>${texte}</a>`).join('')}</nav>
    <section class="card" id="edition-ref" hidden></section>
    <section class="card"><div class="section-head"><h2>${libelle}</h2>${simulation}</div>
    <table class="admin-table"><thead><tr><th scope="col">Nom</th><th scope="col">État</th>${estStatut ? '<th scope="col">Mobilisable</th>' : ''}<th scope="col"><span class="sr">Actions</span></th></tr>
      </thead><tbody>${ordonnes.map(item => {
      const index = items.indexOf(item);
      return `<tr><th scope="row">${estStatut ? puceStatut(item.id) + ' ' : ''}${echapper(item.nom)}</th>
      <td data-titre="État">${badge(item.archive ? 'Archivé' : 'Actif', item.archive ? 'neutre' : 'succes')}</td>
      ${estStatut ? `<td data-titre="Mobilisable">${item.mobilisable ? 'Oui' : 'Non'}</td>` : ''}
      <td><div class="row-actions">${bouton('Modifier', 'edit-ref/' + index, 'neutre compact', 'pencil')}
      <details class="kebab"><summary aria-label="Autres actions pour ${echapper(item.nom)}">${icone('ellipsis')}</summary><div>
      ${bouton(item.archive ? 'Réactiver' : 'Archiver', 'archive-ref/' + index, 'neutre', 'archive')}</div></details></div></td></tr>`; }).join('')}
    </tbody></table></section></div>`;
  const panneau = $('#edition-ref', racine);
  function editer(index) {
    const item = items[index];
    panneau.hidden = false;
    panneau.innerHTML = `<form class="stack" id="form-ref" novalidate><h2>${item ? 'Modifier' : 'Ajouter'}</h2>
      ${champ('ref-nom', 'Nom', `<input id="ref-nom" value="${echapper(item?.nom)}" required>`, true)}
      ${estStatut ? `<div class="grid-2">
        ${champ('ref-code', 'Code', `<input id="ref-code" maxlength="16" value="${echapper(item?.code)}" required>`, true)}
        ${champ('ref-fond', 'Couleur', `<input id="ref-fond" type="color" value="${item?.fond || '#707b8b'}">`, true)}
        ${champ('ref-ordre', 'Ordre d’affichage', `<input id="ref-ordre" type="number" min="1" step="1" value="${item?.ordre ?? (item ? index + 1 : items.length + 1)}" required>`, true)}
        <label class="check"><input id="ref-mobilisable" type="checkbox" ${item?.mobilisable ? 'checked' : ''}> Mobilisable</label>
      </div>` : ''}
      <div class="actions"><button type="button" class="btn secondaire" data-annuler-ref>Annuler</button>
      <button type="submit" class="btn primaire">Enregistrer</button></div></form>`;
    const saisie = $('#ref-nom', panneau);
    const cote = () => Array.from($$('input', panneau), input => input.type === 'checkbox' ? input.checked : input.value);
    const initial = JSON.stringify(cote());
    contexte.garderSaisie(() => !panneau.hidden && JSON.stringify(cote()) !== initial);
    const fermer = () => {
      panneau.hidden = true;
      panneau.replaceChildren();
      $('[data-action="ajouter-ref"]', racine).focus();
    };
    $('[data-annuler-ref]', panneau).onclick = () => {
      if (JSON.stringify(cote()) === initial) fermer();
      else confirmation('Abandonner la saisie ?', 'Les modifications de ce formulaire seront perdues.', 'Abandonner', fermer);
    };
    $('#form-ref', panneau).onsubmit = evenement => {
      evenement.preventDefault();
      effacerErreurs(evenement.currentTarget);
      const texte = saisie.value.trim();
      if (!texte || items.some(autre => autre !== item && normaliser(autre.nom) === normaliser(texte))) {
        alerteChamp(saisie, !texte ? 'Saisissez un nom.' : 'Ce nom est déjà utilisé.');
        saisie.focus();
        return;
      }
      const changement = {nom: texte};
      if (estStatut) {
        const code = $('#ref-code', panneau);
        const ordre = $('#ref-ordre', panneau);
        const codeValide = code.value.trim().toUpperCase();
        if (!/^[A-Z0-9][A-Z0-9_-]*$/.test(codeValide) || items.some(autre => autre !== item && autre.code.toUpperCase() === codeValide)) {
          alerteChamp(code, 'Saisissez un code unique avec des lettres, chiffres, tirets ou tirets bas.');
          code.focus();
          return;
        }
        if (!ordre.value || !ordre.validity.valid) {
          alerteChamp(ordre, 'Saisissez un entier positif.');
          ordre.focus();
          return;
        }
        const fond = $('#ref-fond', panneau).value;
        Object.assign(changement, {code: codeValide, fond, texte: contrasteStatut(fond), ordre: Number(ordre.value),
          mobilisable: $('#ref-mobilisable', panneau).checked});
      }
      const enregistrer = () => {
        $('button[type="submit"]', panneau).disabled = true;
        if (item) Object.assign(item, changement);
        else items.push({...changement, id: 'statut-' + items.length, archive: false});
        if (estStatut) items.forEach((entree, i) => { entree.ordre ??= i + 1; });
        if (estStatut) items.sort((a, b) => a.ordre - b.ordre);
        notifierJournal('Configuration', item ? 'Référentiel modifié' : 'Entrée de référentiel ajoutée', texte);
        contexte.render({conserver: true, focus: '[data-action="ajouter-ref"]'});
        toast('Référentiel enregistré.');
      };
      if (estStatut && item && etat.creneaux.some(plage => plage.code === item.id)) {
        confirmation('Modifier le statut utilisé ?', 'La mise à jour sera visible sur les créneaux existants de la galerie.',
          'Confirmer les modifications', enregistrer, 'primaire');
      } else {
        enregistrer();
      }
    };
    saisie.focus();
  }
  racine.onclick = evenement => {
    const cible = evenement.target.closest('[data-action]');
    if (!cible) return;
    const [action, index] = cible.dataset.action.split('/');
    if (action === 'ajouter-ref') editer(-1);
    if (action === 'edit-ref') editer(Number(index));
    if (action === 'archive-ref') {
      const item = items[Number(index)];
      const verbe = item.archive ? 'Réactiver' : 'Archiver';
      confirmation(verbe + ' cette entrée ?', item.nom, verbe, () => {
        item.archive = !item.archive;
        contexte.render({conserver: true, focus: '[data-action="ajouter-ref"]'});
        toast(verbe === 'Archiver' ? 'Entrée archivée.' : 'Entrée réactivée.');
      });
    }
  };
}

function carteDemande(item, gestion) {
  return `<article class="card demande ${item.etat === 'En attente' ? 'attente' : ''}"><div class="section-head"><div><h2>${echapper(item.type)}</h2>
    <small>${gestion ? echapper(nom(agent(item.agent))) + ' · ' : ''}${dateCourte(item.date)}</small></div>${badge(item.etat, styleDemande(item.etat))}</div>
    <div class="comparison"><div><small>Avant</small><p>${echapper(item.avant)}</p></div>
    <div><small>Après</small><p>${echapper(item.apres)}</p></div></div>
    ${item.motif ? `<details><summary>Commentaire de décision</summary><p>${echapper(item.motif)}</p></details>` : ''}
    ${gestion && item.etat === 'En attente' ? `<div class="actions">
      ${bouton('Accepter', 'accepter/' + item.id, 'positive', 'check')}${bouton('Refuser', 'refuser/' + item.id, 'danger', 'x')}
      </div>` : ''}</article>`;
}
const typesDemandes = [
  ['Grade', 'Changement de grade'], ['Fonction', 'Ajout de fonction'], ['Fonction', 'Retrait de fonction'],
  ['Qualification', 'Ajout de qualification'], ['Qualification', 'Retrait de qualification'], ['Qualification', 'Modification de validité'],
];
export function demandes(racine, contexte, gestion = false) {
  const liste = etat.demandes.filter(item => gestion ? traiter(item) : item.agent === moi);
  const attente = liste.filter(item => item.etat === 'En attente').sort((a, b) => a.date - b.date);
  const historique = liste.filter(item => item.etat !== 'En attente').sort((a, b) => b.date - a.date);
  racine.innerHTML = `${titre(gestion ? 'Demandes à traiter' : 'Mes demandes',
    gestion ? 'Demandes accessibles avec vos habilitations simulées' : 'Suivez les demandes adressées au centre.',
    gestion ? '' : bouton('Nouvelle demande', 'nouvelle-demande', 'primaire', 'plus'))}
    <div class="stack"><section class="card" id="form-demande" hidden></section>
      ${attente.length ? `<div class="stack demandes-liste">${attente.map(item => carteDemande(item, gestion)).join('')}</div>` :
        `<section class="card">${vide('Aucune demande en attente', '', 'clipboard-list')}</section>`}
      <details class="card"><summary>Historique (${historique.length})</summary><div class="stack historique demandes-liste">
      ${historique.length ? historique.map(item => carteDemande(item, false)).join('') : '<p class="muted">Aucune demande traitée.</p>'}</div></details></div>`;
  const ajouter = $('[data-action="nouvelle-demande"]', racine);
  if (ajouter) ajouter.onclick = () => {
    if (!$('#form-demande', racine).hidden) {
      $('#demande-type', racine).focus();
      return;
    }
    const panneau = $('#form-demande', racine);
    panneau.hidden = false;
    panneau.innerHTML = `<form class="stack" novalidate><h2>Nouvelle demande</h2>
      ${champ('demande-type', 'Type de demande', `<select id="demande-type">${typesDemandes.map(([, libelle], i) => option(i, libelle, 0)).join('')}</select>`, true)}
      ${champ('demande-detail', 'Modification demandée', '<textarea id="demande-detail" required></textarea>', true)}
      <div class="actions"><button type="button" class="btn secondaire" data-annuler-demande>Annuler</button>
      <button type="submit" class="btn primaire">Envoyer la demande</button></div></form>`;
    $('#demande-type', panneau).focus();
    const texte = $('#demande-detail', panneau);
    contexte.garderSaisie(() => !panneau.hidden && Boolean(texte.value.trim()));
    $('[data-annuler-demande]', panneau).onclick = () => {
      const revenir = () => { panneau.hidden = true; panneau.replaceChildren(); ajouter.focus(); };
      if (texte.value.trim()) confirmation('Abandonner la demande ?', 'Le texte saisi sera effacé.', 'Abandonner', revenir);
      else revenir();
    };
    $('form', panneau).onsubmit = evenement => {
      evenement.preventDefault();
      effacerErreurs(evenement.currentTarget);
      if (!texte.value.trim()) {
        alerteChamp(texte, 'Décrivez la modification demandée.');
        texte.focus();
        return;
      }
      const [type, action] = typesDemandes[Number($('#demande-type', panneau).value)];
      $('button[type="submit"]', panneau).disabled = true;
      etat.demandes.push({id: Math.max(...etat.demandes.map(item => item.id)) + 1, agent: moi, type,
        avant: 'Situation actuelle', apres: action + ' · ' + texte.value.trim(), etat: 'En attente', date: aujourd});
      etat.demandesVues = false;
      notifierJournal('Demandes', 'Demande déposée', nom(agent(moi)), 'En attente');
      contexte.render({conserver: true, focus: '[data-action="nouvelle-demande"]'});
      toast('Demande envoyée.');
    };
  };
  if (!gestion) return;
  for (const decision of $$('[data-action^="accepter/"], [data-action^="refuser/"]', racine)) decision.onclick = () => {
    const [action, id] = decision.dataset.action.split('/');
    const item = attente.find(d => d.id === Number(id));
    if (!item || !traiter(item)) return;
    const refus = action === 'refuser';
    const verbe = refus ? 'Refuser' : 'Accepter';
    const soi = item.agent === moi;
    const modale = ouvrirDialogue(verbe + ' la demande', `<form class="stack" novalidate>
      <p>${echapper(item.type)} · ${echapper(nom(agent(item.agent)))}</p>
      ${champ('decision-motif', refus ? 'Motif du refus' : 'Commentaire', '<textarea id="decision-motif"></textarea>', refus)}
      ${soi ? '<label class="check"><input type="checkbox" id="decision-propre"> Je confirme que je traite ma propre demande.</label>' : ''}
      <div data-erreur-decision></div><div class="actions dialog-actions">
      <button type="submit" class="btn ${refus ? 'danger' : 'positive'}">${verbe}</button></div></form>`);
    $('form', modale).onsubmit = evenement => {
      evenement.preventDefault();
      effacerErreurs(evenement.currentTarget);
      const saisie = $('#decision-motif', modale);
      if (refus && !saisie.value.trim()) {
        alerteChamp(saisie, 'Saisissez le motif du refus.');
        saisie.focus();
        return;
      }
      if (soi && !$('#decision-propre', modale).checked) {
        $('[data-erreur-decision]', modale).innerHTML = message('erreur', 'Confirmez le traitement de votre propre demande.');
        $('#decision-propre', modale).focus();
        return;
      }
      $('button[type="submit"]', modale).disabled = true;
      item.etat = refus ? 'Refusée' : 'Acceptée';
      item.motif = saisie.value.trim();
      notifierJournal('Demandes', (refus ? 'Demande refusée' : 'Demande acceptée') + (soi ? ' · auto-traitement' : ''), nom(agent(item.agent)), item.etat);
      modale.close();
      contexte.render({conserver: true, focus: 'h1'});
      toast(refus ? 'Demande refusée.' : 'Demande acceptée.');
    };
  };
}

const champsJournal = [['categorie', 'Catégorie', ['Demandes', 'Agents', 'Fonctions', 'Qualifications', 'Configuration']],
  ['resultat', 'Résultat', ['En attente', 'Acceptée', 'Refusée', 'Enregistrée']]];
const triJournal = [['jour', 'Date'], ['categorie', 'Catégorie'], ['action', 'Action'], ['agent', 'Agent'], ['auteur', 'Auteur'], ['resultat', 'Résultat']];
export function journal(racine) {
  const filtre = criteres('journal', {tri: 'jour', sens: -1});
  for (const [cle] of champsJournal) filtre[cle] ??= '';
  racine.innerHTML = `${titre('Journal des actions', 'Activité du centre · historique fictif')}
    <div class="stack">${controlesRecherche('journal', filtre, {champs: champsJournal, inactifs: false,
      placeholder: 'Action, auteur ou agent', objet: 'dans le journal', tris: triJournal, triClasse: 'mobile-seulement'})}
    <section class="card results-card" id="journal-resultats" aria-label="Événements"></section></div>`;
  const resultat = $('#journal-resultats', racine);
  brancherRecherche(racine, filtre, () => {
    const lignes = etat.journal.filter(item => normaliser([item.action, item.agent, item.auteur, item.categorie].join(' ')).includes(normaliser(filtre.q.trim())) &&
      champsJournal.every(([cle, , liste]) => filtre[cle] === '' || item[cle] === liste[Number(filtre[cle])]))
      .sort((a, b) => filtre.sens * comparer(a[filtre.tri], b[filtre.tri]) || b.jour - a.jour || comparer(b.heure, a.heure));
    resultat.innerHTML = lignes.length ? `<table class="admin-table"><thead><tr>${triJournal.map(([cle, texte]) => baliseTri(cle, texte, filtre)).join('')}</tr></thead>
      <tbody>${lignes.map(item => `<tr><td data-titre="Date">${dateCourte(item.jour)} · ${item.heure}</td>
      <td data-titre="Catégorie">${badge(item.categorie, 'info')}</td><th scope="row"><details><summary>${echapper(item.action)}</summary>
      <small>${echapper(item.auteur)} · ${echapper(item.agent)}</small></details></th>
      <td data-titre="Agent">${echapper(item.agent)}</td><td data-titre="Auteur">${echapper(item.auteur)}</td>
      <td data-titre="Résultat">${badge(item.resultat, styleDemande(item.resultat))}</td></tr>`).join('')}</tbody></table>` : aucunResultat();
    return lignes.length;
  }, {champs: champsJournal});
}

export function importCsv(racine, contexte) {
  racine.innerHTML = `${titre('Importer des agents', 'Exemple de parcours CSV · simulation sur lignes fictives')}
    <section class="card stack"><h2>Fichier d’exemple</h2><p>Le scénario contient un ajout et une mise à jour administrative.</p>
    <div class="actions">${lien('Annuler', 'agents')}${bouton('Charger le fichier fictif', 'charger-csv', 'primaire', 'file-up')}</div></section>`;
  $('[data-action="charger-csv"]', racine).onclick = () => {
    racine.innerHTML = `${titre('Vérifier les modifications', 'Exemple.csv · 2 lignes')}
      <div class="stack"><section class="card"><h2>1 ajout, 1 modification</h2>
      <div class="comparison"><div><small>Avant</small><p>Matricule 00621 absent</p><p>00073 · Caporal</p></div>
      <div><small>Après</small><p>00621 · Alex Colin</p><p>00073 · Sergent</p></div></div></section>
      <div class="actions">${lien('Annuler', 'agents')}${bouton('Confirmer les modifications', 'confirmer-csv', 'primaire', 'check')}</div></div>`;
    $('h1', racine).tabIndex = -1;
    $('h1', racine).focus();
    $('[data-action="confirmer-csv"]', racine).onclick = evenement => {
      evenement.currentTarget.disabled = true;
      if (!agent('00621')) etat.agents.push({id: '00621', prenom: 'Alex', nom: 'Colin', email: 'alex.colin@exemple.invalid',
        grade: 0, fonction: 0, qualifs: [], inactif: false});
      agent('00073').grade = 2;
      notifierJournal('Agents', 'Import CSV fictif', '2 lignes');
      contexte.aller('agents');
      toast('Import fictif appliqué.');
    };
  };
}

const erreurs = {
  '403': ['Accès interdit', 'Les habilitations de cette session ne permettent pas d’accéder à cette page.', 'lock-keyhole'],
  '404': ['Page introuvable', 'La destination demandée est introuvable dans la galerie.', 'search'],
  '500': ['Erreur serveur', 'Le service simulé a rencontré une erreur.', 'circle-alert'],
  'reseau': ['Connexion indisponible', 'Rétablissez la connexion pour actualiser les informations.', 'wifi-off'],
};
export function etatErreur(racine, code) {
  const [libelle, texte, glyphe] = erreurs[code] || erreurs['404'];
  racine.innerHTML = `${titre(libelle)}<section class="card stack">${vide(libelle, texte, glyphe)}
    <div class="actions">${lien('Retour à l’accueil', 'accueil', 'secondaire', 'house')}
    ${lien('Bibliothèque de composants', 'bibliotheque', 'neutre', 'layout-grid')}</div></section>`;
}

export function securite(racine) {
  racine.innerHTML = `${titre('Sécurité du compte', 'Exemple sur un compte fictif')}
    <section class="card stack"><h2>Sessions</h2><p>Appareil actuel · Firefox</p>
    <p id="autre-session" ${etat.sessionRevoquee ? 'hidden' : ''}>Autre appareil fictif · Smartphone</p>
    <div class="actions"><button class="btn danger" data-revoquer ${etat.sessionRevoquee ? 'disabled' : ''}>${icone('lock-keyhole')} Révoquer les autres sessions</button></div></section>`;
  $('[data-revoquer]', racine).onclick = () => confirmation('Révoquer les autres sessions ?', 'Le compte fictif sera déconnecté de l’autre appareil.',
    'Révoquer', () => { etat.sessionRevoquee = true; securite(racine); toast('Session fictive révoquée.'); });
}

export function preferencesNotifications(racine) {
  racine.innerHTML = `${titre('Préférences de notifications', 'Simulation locale')}
    <form class="card stack"><label class="check"><input type="checkbox" id="notif-demandes" ${etat.preferencesNotifications ? 'checked' : ''}>
      Afficher les notifications de demandes dans la galerie</label><div class="actions"><button type="submit" class="btn primaire">Enregistrer</button></div></form>`;
  $('form', racine).onsubmit = evenement => {
    evenement.preventDefault();
    etat.preferencesNotifications = $('#notif-demandes', racine).checked;
    toast('Préférences enregistrées.');
  };
}
