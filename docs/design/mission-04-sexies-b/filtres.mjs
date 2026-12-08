import {aujourd, fonctions, grades, qualifications} from './donnees.mjs';
import {$, $$, bouton, champ, comparer, echapper, etat, icone, normaliser, option, vide} from './interface.mjs';

export function criteres(cle, options = {}) {
  return etat.criteres[cle] ??= {q: '', grade: '', fonction: '', qualif: '', inactifs: false,
    tri: options.tri || 'nom', sens: options.sens || 1, ouvert: false, autres: {}};
}
export function qualificationValide(qualification, jour) {
  return (qualification.debut === null || qualification.debut <= jour) &&
    (qualification.fin === null || qualification.fin >= jour);
}
export function etatQualification(qualification, archive = false) {
  if (archive) return 'Archivée';
  if (qualification?.fin != null && qualification.fin < aujourd) return 'Expirée';
  if (qualification?.debut != null && qualification.debut > aujourd) return 'Validité future';
  if (qualification?.fin != null && qualification.fin <= aujourd + 30) return 'Expire bientôt';
  return 'Valide';
}
export function filtrerAgents(lignes, filtre, jour = aujourd) {
  const mots = normaliser(filtre.q).trim().split(/\s+/).filter(Boolean);
  return lignes.filter(a => {
    const texte = normaliser([a.nom, a.prenom, a.id].join(' '));
    return (filtre.inactifs || !a.inactif) && mots.every(mot => texte.includes(mot)) &&
      (filtre.grade === '' || a.grade === Number(filtre.grade)) &&
      (filtre.fonction === '' || a.fonction === Number(filtre.fonction)) &&
      (filtre.qualif === '' || a.qualifs.some(q => q.id === Number(filtre.qualif) && qualificationValide(q, jour)));
  }).sort((a, b) => filtre.sens * comparer(
    filtre.tri === 'nom' ? a.nom + ' ' + a.prenom : a[filtre.tri],
    filtre.tri === 'nom' ? b.nom + ' ' + b.prenom : b[filtre.tri],
  ) || comparer(a.nom, b.nom) || comparer(a.id, b.id));
}

const catalogues = [
  ['grade', 'Grade', grades], ['fonction', 'Fonction', fonctions], ['qualif', 'Qualification valide', qualifications],
];
export const trisAgents = [['nom', 'Nom'], ['id', 'Matricule'], ['grade', 'Grade'], ['fonction', 'Fonction']];
export function baliseTri(cle, libelle, filtre) {
  const actif = filtre.tri === cle;
  return `<th scope="col" ${actif ? `aria-sort="${filtre.sens === 1 ? 'ascending' : 'descending'}"` : ''}>
    <button class="sort" type="button" data-trier="${cle}">${echapper(libelle)}${icone(actif ? filtre.sens === 1 ? 'arrow-up' : 'arrow-down' : 'arrow-up-down')}</button></th>`;
}
export function appliquerTri(filtre, cle, sens) {
  filtre.sens = sens ?? (filtre.tri === cle ? -filtre.sens : 1);
  filtre.tri = cle;
}
export function triSelect(filtre, choix = trisAgents, classe = '') {
  return `<label class="tri-select ${classe}"><span>Trier par</span><select data-tri-select aria-label="Trier par">
    ${choix.flatMap(([cle, texte]) => [1, -1].map(sens => option(cle + ':' + sens, texte + (sens === -1 ? ' ↓' : ' ↑'), filtre.tri + ':' + filtre.sens))).join('')}
  </select></label>`;
}
export function controlesRecherche(cle, filtre, options = {}) {
  const champs = options.champs ?? catalogues;
  const recherche = `<label class="search"><span class="sr">Rechercher ${options.objet || 'un agent'}</span>${icone('search')}
    <input type="search" data-recherche value="${echapper(filtre.q)}" placeholder="${options.placeholder || 'Nom, prénom ou matricule'}"></label>`;
  const tri = options.tris ? triSelect(filtre, options.tris, options.triClasse) : '';
  const compteur = '<small data-compteur role="status" aria-live="polite"></small>';
  const ouvrir = options.compact ? `<button type="button" class="btn secondaire" data-action="ouvrir-filtres"
    aria-label="Recherche et filtres">${icone('list-filter')}<span class="filtres-libelle">Recherche et filtres</span>
    <span class="filtres-court" aria-hidden="true">Filtres</span></button>` : bouton('Filtres', 'ouvrir-filtres', 'secondaire', 'list-filter');
  return `<section class="filter card ${options.compact ? 'filter-operationnel' : ''}" aria-label="Recherche et filtres">
    <div class="filter-top">
      ${options.compact ? '' : recherche}
      ${ouvrir}
      ${options.compact ? compteur + (options.actions || '') : tri}
    </div>
    <div class="filter-body" id="filtres-${cle}" ${filtre.ouvert ? '' : 'hidden'}>
      ${options.compact ? recherche : ''}
      ${champs.map(([id, libelle, valeurs]) => champ(cle + '-' + id, libelle,
        `<select id="${cle}-${id}" data-filtre="${id}">
          ${option('', 'Tous', filtre[id])}${valeurs.map((item, index) => option(index, item, filtre[id])).join('')}</select>`)).join('')}
      ${options.inactifs === false ? '' : `<label class="check"><input type="checkbox" data-filtre="inactifs" ${filtre.inactifs ? 'checked' : ''}> Inclure les comptes désactivés</label>`}
      ${options.compact ? tri + (options.actionsPanneau || '') : ''}
    </div>
    <div class="filter-status"><div data-criteres-actifs class="actions"></div>${options.compact ? '' : compteur}</div>
  </section>`;
}
export function brancherRecherche(racine, filtre, dessiner, options = {}) {
  const recherche = $('[data-recherche]', racine);
  const ouverture = $('[data-action="ouvrir-filtres"]', racine);
  const panneau = $('.filter-body', racine);
  const actifs = $('[data-criteres-actifs]', racine);
  const champs = options.champs ?? catalogues;
  ouverture.setAttribute('aria-controls', panneau.id);
  ouverture.setAttribute('aria-expanded', String(filtre.ouvert));
  function mettreAJour() {
    const resultat = dessiner();
    $('[data-compteur]', racine).textContent = resultat + (resultat > 1 ? ' résultats' : ' résultat');
    const valeurs = champs.filter(([cle]) => filtre[cle] !== '').map(([cle, _, liste]) => [cle, liste[Number(filtre[cle])]]);
    if (filtre.inactifs) valeurs.push(['inactifs', 'Comptes désactivés inclus']);
    if (filtre.q) valeurs.unshift(['q', 'Recherche « ' + filtre.q + ' »']);
    actifs.innerHTML = valeurs.map(([cle, libelle]) =>
      `<button class="chip" type="button" data-effacer="${cle}" aria-label="Retirer le filtre ${echapper(libelle)}">${echapper(libelle)} ${icone('x')}</button>`).join('') +
      (valeurs.length ? bouton('Réinitialiser', 'vider-filtres', 'neutre compact') : '');
  }
  recherche.oninput = () => {
    filtre.q = recherche.value;
    mettreAJour();
  };
  const ouvrir = ouvert => {
    filtre.ouvert = ouvert;
    ouverture.setAttribute('aria-expanded', String(filtre.ouvert));
    panneau.hidden = !filtre.ouvert;
  };
  ouverture.onclick = () => {
    ouvrir(!filtre.ouvert);
    if (filtre.ouvert && options.compact) recherche.focus({preventScroll: true});
  };
  if (options.compact) panneau.onkeydown = evenement => {
    if (evenement.key !== 'Escape') return;
    evenement.preventDefault();
    ouvrir(false);
    ouverture.focus({preventScroll: true});
  };
  for (const controle of $$('[data-filtre]', panneau)) {
    controle.onchange = () => {
      filtre[controle.dataset.filtre] = controle.type === 'checkbox' ? controle.checked : controle.value;
      mettreAJour();
    };
  }
  const tri = $('[data-tri-select]', racine);
  if (tri) {
    tri.onchange = () => {
      const [cle, sens] = tri.value.split(':');
      appliquerTri(filtre, cle, Number(sens));
      mettreAJour();
    };
  }
  actifs.onclick = evenement => {
    const cible = evenement.target.closest('button');
    if (!cible) return;
    if (cible.dataset.effacer) {
      const cle = cible.dataset.effacer;
      filtre[cle] = typeof filtre[cle] === 'boolean' ? false : '';
    } else {
      for (const cle of ['q', 'grade', 'fonction', 'qualif', ...champs.map(([id]) => id)]) filtre[cle] = '';
      filtre.inactifs = false;
    }
    recherche.value = filtre.q;
    for (const controle of $$('[data-filtre]', panneau)) {
      if (controle.type === 'checkbox') controle.checked = filtre[controle.dataset.filtre];
      else controle.value = filtre[controle.dataset.filtre];
    }
    mettreAJour();
    (panneau.hidden && options.compact ? ouverture : recherche).focus({preventScroll: true});
  };
  racine.onclick = evenement => {
    const cible = evenement.target.closest('[data-trier]');
    if (!cible) return;
    appliquerTri(filtre, cible.dataset.trier);
    if (tri) tri.value = filtre.tri + ':' + filtre.sens;
    mettreAJour();
    $(`[data-trier="${filtre.tri}"]`, racine)?.focus({preventScroll: true});
  };
  mettreAJour();
  return mettreAJour;
}

export const aucunResultat = () => vide('Aucun résultat', 'Modifiez la recherche ou retirez un filtre.');
