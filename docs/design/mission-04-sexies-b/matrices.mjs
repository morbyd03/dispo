import {dateCourte, fonctions, isoDate, lireDate, qualifications} from './donnees.mjs';
import {aucunResultat, brancherRecherche, controlesRecherche, criteres, etatQualification, filtrerAgents} from './filtres.mjs';
import {$, $$, agent, alerteChamp, annoncer, badge, bouton, champ, confirmation, droit, echapper, effacerErreurs, etat, icone, lirePreference,
  message, nom, ouvrirDialogue, preference, titre, toast} from './interface.mjs';

const col = (id, libelle, options = {}) => ({id, libelle, ...options});
const groupe = (id, libelle, colonnes) => ({id, libelle, colonnes});
const structure = {
  qualifications: [
    groupe('intervention', 'Intervention', [col('q0', qualifications[0], {q: 0}), col('q2', qualifications[2], {q: 2})]),
    groupe('appui', 'Appui', [col('q1', qualifications[1], {q: 1}), col('q3', qualifications[3], {q: 3}), col('q4', 'Ancienne conduite', {archive: true})]),
  ],
  fonctions: [
    groupe('terrain', 'Opérationnel', [col('f0', fonctions[0], {f: 0}), col('f1', fonctions[1], {f: 1}), col('f3', fonctions[3], {f: 3})]),
    groupe('suivi', 'Coordination', [col('f2', fonctions[2], {f: 2}), col('f4', 'Ancien adjoint', {archive: true})]),
  ],
  profils: [
    groupe('delegations', 'Profils ordinaires', [col('p0', 'Référent diSPo'), col('p1', 'Gestionnaire qualifications'), col('p2', 'Gestionnaire personnel')]),
    groupe('proteges', 'Profils protégés', [col('p3', 'Ancien référent', {archive: true}), col('p4', 'Administrateurs diSPo', {reserve: true})]),
  ],
  droits: [
    groupe('agents', 'Gestion des agents', [col('d0', 'Consulter les fiches'), col('d1', 'Modifier les informations')]),
    groupe('qualifications', 'Qualifications', [col('d2', 'Consulter les qualifications'), col('d3', 'Attribuer les qualifications'), col('d5', 'Retirer les qualifications')]),
    groupe('journal', 'Journal', [col('d4', 'Consulter le journal')]),
  ],
};
structure.composition = structure.droits;

const profilsComposition = [
  {id: 'p0', nom: 'Référent diSPo', droits: ['d0']},
  {id: 'p1', nom: 'Gestionnaire qualifications', droits: ['d0', 'd2', 'd3']},
  {id: 'p2', nom: 'Gestionnaire personnel', droits: ['d0', 'd1', 'd2']},
  {id: 'p3', nom: 'Ancien référent', droits: [], archive: true},
  {id: 'p4', nom: 'Administrateurs diSPo', droits: ['d0', 'd1', 'd2', 'd3', 'd4', 'd5'], reserve: true},
];
const titres = {
  qualifications: 'Qualifications', fonctions: 'Fonctions', profils: 'Profils attribués',
  droits: 'Habilitations individuelles', composition: 'Gestion des profils',
};
function codesProfil(a, c) {
  const operation = etat.matrices['habilitations-profils']?.[a + ':' + c];
  return operation?.detient ?? Boolean(({p0: ['00403', '00304'], p1: ['00304'], p2: ['00042'], p3: ['00165'], p4: ['00132']})[c]?.includes(a));
}
function initiale(type, a, c) {
  if (type === 'qualifications') {
    const qualification = a.qualifs.find(q => q.id === c.q);
    const detient = Boolean(qualification) || (c.archive && a.id === '00165');
    return {detient, qualification};
  }
  if (type === 'fonctions') return {detient: c.f === a.fonction || (c.archive && a.id === '00165')};
  if (type === 'profils') return {detient: Boolean(codesProfil(a.id, c.id))};
  if (type === 'composition') return {detient: a.droits.includes(c.id)};
  const composition = etat.matrices['habilitations-composition'] ?? {};
  const sources = tousProfils().filter(profil => !profil.archive && codesProfil(a.id, profil.id) &&
    (composition[profil.id + ':' + c.id]?.detient ?? profil.droits.includes(c.id)));
  const detient = (a.id === '00304' && ['d0', 'd2'].includes(c.id)) || (a.id === '00271' && c.id === 'd4');
  return {detient, sources};
}
function ordreValide(officiel, memorise) {
  return [...new Set(memorise.filter(id => officiel.includes(id)).concat(officiel))];
}
function modeleOrdre(type) {
  const definition = definitionMatrice(type);
  const cle = 'ordre-' + etat.profil + '-' + type;
  const perso = lirePreference(cle, {groupes: [], colonnes: {}});
  const groupes = ordreValide(definition.map(item => item.id), perso.groupes);
  const colonnes = Object.fromEntries(definition.map(item =>
    [item.id, ordreValide(item.colonnes.map(c => c.id), perso.colonnes[item.id] ?? [])]));
  return {groupes, colonnes, enregistrer: () => preference(cle, {groupes, colonnes}),
    restaurer: () => preference(cle, {groupes: [], colonnes: {}})};
}
const entreeLot = (id, c) => id + ':' + c;
function definitionMatrice(type) {
  if (type !== 'profils') return structure[type];
  return structure.profils.map(item => item.id === 'delegations' ? {...item, colonnes: [...item.colonnes,
    ...tousProfils().filter(profil => profil.id.startsWith('perso')).map(profil => col(profil.id, profil.nom, {archive: profil.archive})),
  ]} : item);
}
const colonnesCatalogue = type => definitionMatrice(type).flatMap(item => item.colonnes);
const colonne = (type, id) => colonnesCatalogue(type).find(c => c.id === id);
const tousProfils = () => etat.matrices.profilsCatalogue ??= structuredClone(profilsComposition);

function designationValeur(valeurs, archive = false) {
  return valeurs.detient ? etatQualification(valeurs.qualification, archive) : 'Non attribuée';
}
function cellule(type, a, c, lot, valeurs) {
  const cle = entreeLot(a.id, c.id);
  const base = initiale(type, a, c);
  const initial = {...base, detient: valeurs[cle]?.detient ?? base.detient, qualification: valeurs[cle]?.qualification ?? base.qualification};
  const change = lot[cle];
  const etatLu = change || initial;
  const quali = type === 'qualifications';
  const bloque = c.reserve || a.reserve || a.inactif || (type === 'droits' && a.id === '00132') || c.archive || a.archive;
  const libelle = quali ? designationValeur(etatLu, c.archive) : etatLu.detient ? (type === 'droits' ? 'Droit direct' : 'Attribué') : 'Absent';
  const datesPreparees = change && quali && initial.detient && etatLu.detient;
  const aspect = change ? 'prepare ' + (datesPreparees ? 'expire' : etatLu.detient ? 'ajout' : 'retrait') :
    quali && ['Expirée', 'Expire bientôt'].includes(libelle) ? 'expire' : etatLu.detient ? 'detient' : 'absent';
  const glyphe = datesPreparees || libelle === 'Validité future' ? 'clock-3' :
    libelle === 'Expire bientôt' || libelle === 'Expirée' ? 'triangle-alert' :
    etatLu.detient ? 'check' : change ? 'x' : 'circle-minus';
  const complet = a.nom + (a.prenom ? ' ' + a.prenom : '') + ' · ' + c.libelle + ' · ' + libelle +
    (initial.sources?.length ? ' · Hérité' : '') + (bloque ? ' · Lecture seule' : '') + (change ? ' · Modification préparée' : '');
  const dateValide = etatLu.qualification?.fin;
  return `<td class="matrix-cell ${aspect}" data-cle-cellule="${echapper(cle)}">
    ${bloque ? `<span title="${echapper(complet)}" aria-label="${echapper(complet)}" class="cell-state">
      ${icone(glyphe)} <span>${echapper(libelle)}</span>${icone(c.archive ? 'archive' : 'lock-keyhole')}</span>` :
      `<button type="button" class="btn cell-state" data-cellule="${echapper(cle)}" aria-label="${echapper(complet)}">
      ${icone(glyphe)} <span>${echapper(libelle)}</span></button>`}
    ${quali && etatLu.detient ? `<div class="matrix-validite">
      ${dateValide != null ? `<small>Fin ${dateCourte(dateValide)}</small>` : ''}
      ${!bloque ? `<button type="button" class="btn neutre compact" data-validite="${echapper(cle)}">
        ${icone('calendar')} Dates</button>` : ''}</div>` : ''}
    ${initial.sources?.length ? `<button type="button" class="btn neutre compact heritage" data-heritage="${echapper(cle)}"
      aria-label="Droit hérité : ${echapper(initial.sources.map(p => p.nom).join(', '))}">${icone('shield-check')} Hérité</button>` : ''}
    </td>`;
}

function tableau(type, lignes, filtre, ordre, lot, valeurs) {
  if (!lignes.length) return aucunResultat();
  const categories = ordre.groupes.map(id => definitionMatrice(type).find(item => item.id === id));
  const colonnes = categories.flatMap(g => ordre.colonnes[g.id].map(id => colonne(type, id)));
  return `<div class="scroll-grid matrix-scroll" data-scroll="matrice" tabindex="0" role="region" aria-label="Matrice ${titres[type]}">
  <table class="matrix-table"><thead><tr>
    <th class="fixed-name" rowspan="2" scope="col" ${type === 'composition' ? '' : `aria-sort="${filtre.sens === 1 ? 'ascending' : 'descending'}"`}>${type === 'composition' ? 'Profil' :
      `<button class="sort" type="button" data-trier="nom" aria-label="Trier par nom">${icone(filtre.sens === 1 ? 'arrow-up' : 'arrow-down')} Agents</button>`}</th>
    ${categories.map(g => `<th scope="colgroup" colspan="${g.colonnes.length}" data-groupe-box="${g.id}">
      <button type="button" class="grip" data-poignee="${g.id}" data-type="groupe" title="Déplacer la catégorie ${g.libelle}"
        aria-label="Déplacer la catégorie ${g.libelle}">${icone('grip-horizontal')}</button><span>${g.libelle}</span></th>`).join('')}
    </tr><tr>${categories.flatMap(g => ordre.colonnes[g.id].map(id => {
      const c = colonne(type, id);
      return `<th scope="col" data-col-box="${id}" data-categorie="${g.id}">
        <button type="button" class="grip" data-poignee="${id}" data-type="colonne" data-categorie="${g.id}"
          title="Déplacer ${echapper(c.libelle)}" aria-label="Déplacer ${echapper(c.libelle)}">${icone('grip-vertical')}</button>
        <span>${echapper(c.libelle)}${c.archive ? ' · Archivé' : ''}</span></th>`;
    })).join('')}</tr></thead><tbody>
    ${lignes.map(a => `<tr><th class="fixed-name" scope="row">
      ${type === 'composition' ? echapper(a.nom) + (a.reserve ? '<small>Réservé</small>' : a.archive ? '<small>Archivé</small>' : '') :
        `<a href="#fiche/${encodeURIComponent(a.id)}">${echapper(a.nom + ' ' + a.prenom)}</a><small>${echapper(a.id)}</small>`}
      </th>${colonnes.map(c => cellule(type, a, c, lot, valeurs)).join('')}</tr>`).join('')}
    </tbody></table></div>`;
}

function placer(liste, origine, arrivee) {
  if (origine === arrivee || !liste.includes(arrivee)) return false;
  const cible = liste.indexOf(arrivee);
  liste.splice(liste.indexOf(origine), 1);
  liste.splice(cible, 0, origine);
  return true;
}
function brancherDeplacements(cadre, type, ordre, dessiner) {
  let drag;
  let trame;
  function infos(poignee) {
    const {poignee: id, type, categorie} = poignee.dataset;
    const groupeActif = type === 'groupe';
    return {id, groupeActif, categorie, liste: groupeActif ? ordre.groupes : ordre.colonnes[categorie]};
  }
  function appliquer(info, cible, garderFocus = true) {
    if (!placer(info.liste, info.id, cible)) return;
    ordre.enregistrer();
    dessiner();
    if (garderFocus) $(`[data-poignee="${info.id}"]`)?.focus({preventScroll: true});
    annoncer('Déplacement enregistré dans l’ordre personnel.');
  }
  function marquerCible() {
    if (!drag?.active) return;
    const bout = document.elementFromPoint(drag.x, drag.y);
    const enTete = bout?.closest(drag.groupeActif ? '[data-groupe-box]' : '[data-col-box]');
    const valide = enTete && cadre.contains(enTete) && (drag.groupeActif || drag.categorie === enTete.dataset.categorie);
    $('.drop-target', cadre)?.classList.remove('drop-target');
    if (valide) {
      enTete.classList.add('drop-target');
      drag.cible = drag.groupeActif ? enTete.dataset.groupeBox : enTete.dataset.colBox;
    } else {
      drag.cible = null;
    }
  }
  function defiler() {
    if (!drag?.active) return;
    const rectangle = cadre.getBoundingClientRect();
    const largeurNom = $('.fixed-name', cadre)?.offsetWidth || 72;
    if (drag.x > rectangle.right - 42) cadre.scrollLeft += 13;
    else if (drag.x < rectangle.left + largeurNom + 24) cadre.scrollLeft -= 13;
    marquerCible();
    trame = requestAnimationFrame(defiler);
  }
  cadre.addEventListener('pointerdown', evenement => {
    const poignee = evenement.target.closest('[data-poignee]');
    if (!poignee || evenement.button !== 0) return;
    drag = {...infos(poignee), poignee, pointeur: evenement.pointerId, depart: evenement.clientX,
      x: evenement.clientX, y: evenement.clientY, active: false};
    poignee.setPointerCapture(evenement.pointerId);
  });
  cadre.addEventListener('pointermove', evenement => {
    if (!drag || drag.pointeur !== evenement.pointerId) return;
    drag.x = evenement.clientX;
    drag.y = evenement.clientY;
    if (!drag.active && Math.abs(evenement.clientX - drag.depart) >= 5) {
      drag.active = true;
      drag.poignee.classList.add('dragging');
      defiler();
    }
  });
  function arreter(evenement) {
    if (!drag || evenement.pointerId !== drag.pointeur) return;
    cancelAnimationFrame(trame);
    const courant = drag;
    drag = null;
    courant.poignee.classList.remove('dragging');
    $('.drop-target', cadre)?.classList.remove('drop-target');
    if (evenement.type === 'pointerup' && courant.active && courant.cible) appliquer(courant, courant.cible);
  }
  cadre.addEventListener('pointercancel', arreter);
  cadre.addEventListener('pointerup', arreter);
  cadre.addEventListener('keydown', evenement => {
    const poignee = evenement.target.closest('[data-poignee]');
    if (!poignee || !['ArrowLeft', 'ArrowRight'].includes(evenement.key)) return;
    evenement.preventDefault();
    const info = infos(poignee);
    appliquer(info, info.liste[info.liste.indexOf(info.id) + (evenement.key === 'ArrowLeft' ? -1 : 1)]);
  });
  return appliquer;
}

export function matrices(racine, contexte, type, espace = 'matrices') {
  const estProfil = type === 'composition';
  const cle = espace + '-' + type;
  const definition = definitionMatrice(type);
  const ordre = modeleOrdre(type);
  const filtre = criteres(cle);
  const lot = etat.lots[cle] ??= {};
  const valeurs = etat.matrices[cle] ??= {};
  let previsualiser = false;
  const espaces = espace === 'habilitations' ? ['profils', 'droits', 'composition'] :
    ['qualifications', 'fonctions'].filter(choix => droit(choix));
  racine.innerHTML = `${titre(espace === 'habilitations' ? 'Profils et habilitations' : 'Matrices du centre',
    'L’ordre personnel est enregistré dans ce navigateur pour le profil simulé.',
    bouton('Réorganiser', 'reorganiser', 'secondaire', 'columns-3') +
    (estProfil ? bouton('Ajouter un profil', 'nouveau-profil', 'primaire', 'plus') : ''))}
    <div class="stack"><nav class="tabs" aria-label="Choisir une matrice">${espaces.map(choix => `<a
      href="#${espace}/${choix}" ${choix === type ? 'aria-current="page"' : ''}>${titres[choix]}</a>`).join('')}</nav>
    ${estProfil ? '' : controlesRecherche(cle, filtre)}
    ${estProfil ? '<section id="edition-profil" class="card" hidden></section>' : ''}
    <section class="card matrix-card" aria-label="${titres[type]}"><h2>${titres[type]}</h2>
      <details class="legend"><summary>Légende de la matrice</summary><ul>
      <li>${icone('check')} Détenu ou attribué</li><li>${icone('circle-minus')} Absent</li>
      <li>${icone('shield-check')} Droit hérité</li><li>${icone('lock-keyhole')} Lecture seule</li>
      <li>${badge('Préparé', 'attention')} Modification à vérifier</li>${type === 'qualifications' ? '<li>Valide, Expire bientôt, Expirée, Validité future, Archivée</li>' : ''}</ul>
      <p class="muted">Glissez une poignée. Au clavier, utilisez les flèches gauche et droite sur une poignée, ou ouvrez Réorganiser.</p></details>
      <div id="matrix-resultats"></div>
    </section><div id="matrix-lot" aria-live="polite"></div></div>`;
  const resultats = $('#matrix-resultats', racine);
  const barre = $('#matrix-lot', racine);
  let deplacer;
  let lignesAffichees = [];
  function lignes() {
    return estProfil ? tousProfils() : filtrerAgents(etat.agents, filtre);
  }
  const valeursCellule = cleCellule => {
    const [id, cid] = cleCellule.split(':');
    const a = estProfil ? tousProfils().find(item => item.id === id) : agent(id);
    return {a, c: colonne(type, cid)};
  };
  function listeLot() {
    return Object.entries(lot).map(([id, apres]) => {
      const {a, c} = valeursCellule(id);
      const avant = valeurs[id] || initiale(type, a, c);
      const dire = donnees => donnees.detient && donnees.qualification ? designationValeur(donnees) +
        (donnees.qualification.fin ? ' · jusqu’au ' + dateCourte(donnees.qualification.fin) : '') :
        donnees.detient ? 'Attribué' : 'Absent';
      return {id, a, c, avant, apres, libelle: a.prenom ? nom(a) : a.nom, dire};
    });
  }
  function majBarre() {
    const cles = Object.keys(lot);
    const ids = new Set(lignesAffichees.map(a => a.id));
    const masques = cles.filter(cle => !ids.has(cle.split(':')[0]));
    barre.className = cles.length ? 'lot-bar card' : '';
    barre.innerHTML = cles.length ? `<div><strong>${cles.length} modification${cles.length > 1 ? 's' : ''} préparée${cles.length > 1 ? 's' : ''}</strong>
      ${masques.length ? `<div class="muted">${masques.length} masquée(s) par les filtres</div>` : ''}</div>
      <div class="actions">${bouton('Annuler le lot', 'annuler-lot', 'neutre')}
        ${masques.length ? bouton('Afficher le lot', 'voir-lot') : bouton('Vérifier les modifications', 'verifier-lot', 'primaire', 'check')}</div>` : '';
    if (!cles.length) return;
    $('[data-action="annuler-lot"]', barre).onclick = () => confirmation('Annuler le lot', 'Les modifications préparées seront abandonnées.',
      'Annuler le lot', () => { cles.forEach(id => delete lot[id]); dessiner(); $('[data-action="reorganiser"]', racine).focus(); });
    const afficher = $('[data-action="voir-lot"]', barre);
    if (afficher) afficher.onclick = () => {
      Object.assign(filtre, {q: '', grade: '', fonction: '', qualif: '', inactifs: true});
      contexte.render({conserver: true, focus: '[data-action="verifier-lot"]'});
    };
    const verifier = $('[data-action="verifier-lot"]', barre);
    if (verifier) verifier.onclick = afficherApercu;
  }
  function afficherApercu() {
    previsualiser = true;
    const modifications = listeLot();
    const retraits = type === 'qualifications' && modifications.some(item => item.avant.detient && !item.apres.detient);
    const apercu = `${titre('Vérifier les modifications', titres[type])}<section class="stack" id="apercu-matrice">
      ${modifications.map(item => `<article class="card"><h3>${echapper(item.libelle)} · ${echapper(item.c.libelle)}</h3>
        <div class="comparison"><div><small>Avant</small><p>${echapper(item.dire(item.avant))}</p></div>
        <div><small>Après</small><p>${echapper(item.dire(item.apres))}</p></div></div></article>`).join('')}
      ${retraits ? `<label class="check">${icone('triangle-alert')}<input type="checkbox" data-retraits> Confirmer explicitement le retrait des qualifications.</label>` : ''}
      <div class="actions">${bouton('Corriger les modifications', 'corriger-lot', 'secondaire', 'arrow-left')}
        <button type="button" class="btn primaire" data-confirmer-lot ${retraits ? 'disabled' : ''}>${icone('check')} Confirmer les modifications</button></div>
      </section>`;
    racine.innerHTML = apercu;
    const h1 = $('h1', racine);
    h1.tabIndex = -1;
    h1.focus();
    $('[data-action="corriger-lot"]', racine).onclick = () => contexte.render({conserver: true, focus: '[data-action="verifier-lot"]'});
    const confirmer = $('[data-confirmer-lot]', racine);
    const consentement = $('[data-retraits]', racine);
    if (consentement) consentement.onchange = () => { confirmer.disabled = !consentement.checked; };
    confirmer.onclick = () => {
      if (!previsualiser) return;
      confirmer.disabled = true;
      for (const [id, apres] of Object.entries(lot)) {
        const {a, c} = valeursCellule(id);
        if (type === 'qualifications' && c.q !== undefined) {
          a.qualifs = a.qualifs.filter(q => q.id !== c.q);
          if (apres.detient) a.qualifs.push(apres.qualification ?? {id: c.q, debut: null, fin: null});
        }
        valeurs[id] = apres;
        delete lot[id];
      }
      contexte.render({conserver: true, focus: '[data-action="reorganiser"]'});
      toast('Modifications enregistrées.');
    };
  }
  function redessinerCellule(commande, id) {
    dessiner();
    $([`[data-${commande}="${CSS.escape(id)}"]`, `[data-cellule="${CSS.escape(id)}"]`].join(','), resultats)?.focus({preventScroll: true});
  }
  function datesQualification(id) {
    const {a, c} = valeursCellule(id);
    const situation = lot[id] || valeurs[id] || initiale(type, a, c);
    const qualification = situation.qualification;
    const modale = ouvrirDialogue('Dates de validité', `<form class="stack" id="dates-qualif"><p>${echapper(nom(a))} · ${c.libelle}</p>
      ${champ('qualification-debut', 'Début de validité', `<input type="date" id="qualification-debut" value="${qualification?.debut != null ? isoDate(qualification.debut) : ''}">`)}
      ${champ('qualification-fin', 'Fin de validité', `<input type="date" id="qualification-fin" value="${qualification?.fin != null ? isoDate(qualification.fin) : ''}">`)}
      <div data-erreur></div><div class="actions dialog-actions"><button type="submit" class="btn primaire">Préparer les dates</button></div></form>`, {classe: 'fiche-mobile'});
    $('#dates-qualif', modale).onsubmit = evenement => {
      evenement.preventDefault();
      const debut = lireDate($('#qualification-debut', modale).value);
      const fin = lireDate($('#qualification-fin', modale).value);
      if (debut > fin) {
        $('[data-erreur]', modale).innerHTML = message('erreur', 'La fin précède le début de validité.');
        return;
      }
      lot[id] = {...situation, qualification: {id: c.q, debut: Number.isFinite(debut) ? debut : null, fin: Number.isFinite(fin) ? fin : null}};
      modale.close();
      redessinerCellule('validite', id);
    };
  }
  function dessiner() {
    const ancien = $('[data-scroll="matrice"]', resultats);
    const position = [ancien?.scrollLeft || 0, ancien?.scrollTop || 0];
    lignesAffichees = lignes();
    resultats.innerHTML = tableau(type, lignesAffichees, filtre, ordre, lot, valeurs);
    const cadre = $('[data-scroll="matrice"]', resultats);
    if (cadre) {
      cadre.scrollLeft = position[0];
      cadre.scrollTop = position[1];
      deplacer = brancherDeplacements(cadre, type, ordre, dessiner);
    }
    for (const boutonCellule of $$('[data-cellule]', resultats)) boutonCellule.onclick = () => {
      const id = boutonCellule.dataset.cellule;
      const {a, c} = valeursCellule(id);
      const base = valeurs[id] || initiale(type, a, c);
      if (lot[id]) delete lot[id];
      else lot[id] = {...base, detient: !base.detient};
      redessinerCellule('cellule', id);
    };
    for (const boutonDates of $$('[data-validite]', resultats)) boutonDates.onclick = () => datesQualification(boutonDates.dataset.validite);
    for (const boutonSource of $$('[data-heritage]', resultats)) boutonSource.onclick = () => {
      const {a, c} = valeursCellule(boutonSource.dataset.heritage);
      const sources = initiale(type, a, c).sources;
      ouvrirDialogue('Sources du droit hérité', `<p>${echapper(nom(a))} · ${c.libelle}</p>
        <ul>${sources.map(p => `<li>${echapper(p.nom)}</li>`).join('')}</ul>`);
    };
    majBarre();
    return lignesAffichees.length;
  }
  if (estProfil) dessiner();
  else brancherRecherche(racine, filtre, dessiner);

  $('[data-action="reorganiser"]', racine).onclick = () => {
    const modale = ouvrirDialogue('Réorganiser la matrice', `<div class="stack"><p>Les colonnes restent dans leur catégorie. Cet ordre personnel est simulé dans ce navigateur.</p>
      <div id="ordre-matrice"></div><div class="actions">${bouton('Rétablir l’ordre officiel', 'ordre-officiel', 'secondaire', 'refresh-cw')}</div></div>`,
    {classe: 'panneau'});
    const parent = $('#ordre-matrice', modale);
    function ranger() {
      const ligne = (item, groupeId, i, taille) => `<div class="order-row"><span>${echapper(item.libelle)}</span><div class="actions">
        ${[-1, 1].map(s => `<button type="button" class="icon-btn" data-ordre="${item.id}" data-categorie="${groupeId}" data-pas="${s}"
        aria-label="Déplacer ${echapper(item.libelle)} vers le ${s < 0 ? 'haut' : 'bas'}" ${i + s < 0 || i + s >= taille ? 'disabled' : ''}>${icone(s < 0 ? 'arrow-up' : 'arrow-down')}</button>`).join('')}</div></div>`;
      parent.innerHTML = ordre.groupes.map((gid, i) => {
        const g = definition.find(item => item.id === gid);
        return `<section class="order-group">${ligne(g, '', i, ordre.groupes.length)}
        ${ordre.colonnes[gid].map((id, j, liste) => ligne(colonne(type, id), gid, j, liste.length)).join('')}</section>`;
      }).join('');
    }
    ranger();
    parent.onclick = evenement => {
      const controle = evenement.target.closest('[data-ordre]');
      if (!controle) return;
      const {ordre: id, categorie, pas} = controle.dataset;
      const liste = categorie ? ordre.colonnes[categorie] : ordre.groupes;
      const cible = liste[liste.indexOf(id) + Number(pas)];
      if (deplacer) deplacer({id, liste}, cible, false);
      else if (placer(liste, id, cible)) ordre.enregistrer();
      ranger();
      const alternatives = $$(`[data-ordre="${id}"]`, parent);
      (alternatives.find(item => item.dataset.pas === pas && !item.disabled) || alternatives.find(item => !item.disabled))?.focus();
    };
    $('[data-action="ordre-officiel"]', modale).onclick = () => {
      ordre.restaurer();
      modale.close();
      contexte.render({conserver: true, focus: '[data-action="reorganiser"]'});
      toast('Ordre officiel rétabli.');
    };
  };
  if (estProfil) $('[data-action="nouveau-profil"]', racine).onclick = () => {
    const panneau = $('#edition-profil', racine);
    if (!panneau.hidden) {
      $('#profil-nom', panneau).focus();
      return;
    }
    panneau.hidden = false;
    panneau.innerHTML = `<form class="stack" id="profil-ajout" novalidate><h2>Ajouter un profil</h2>
      ${champ('profil-nom', 'Nom du profil', '<input id="profil-nom" required>', true)}
      ${champ('profil-desc', 'Description', '<textarea id="profil-desc"></textarea>')}
      <div class="actions">${bouton('Annuler', 'annuler-profil')}
        <button type="submit" class="btn primaire">Ajouter le profil</button></div></form>`;
    const libelle = $('#profil-nom', panneau);
    const description = $('#profil-desc', panneau);
    const sale = () => !panneau.hidden && Boolean(libelle.value || description.value);
    contexte.garderSaisie(sale);
    const masquer = () => {
      panneau.hidden = true;
      panneau.replaceChildren();
      $('[data-action="nouveau-profil"]', racine).focus();
    };
    $('[data-action="annuler-profil"]', panneau).onclick = () => {
      if (sale()) confirmation('Abandonner la saisie ?', 'Le nouveau profil sera abandonné.', 'Abandonner', masquer);
      else masquer();
    };
    $('#profil-ajout', panneau).onsubmit = evenement => {
      evenement.preventDefault();
      effacerErreurs(evenement.currentTarget);
      const nom = libelle.value.trim();
      if (!nom || tousProfils().some(p => p.nom.localeCompare(nom, 'fr', {sensitivity: 'base'}) === 0)) {
        alerteChamp(libelle, nom ? 'Ce nom est déjà utilisé.' : 'Saisissez un nom.');
        libelle.focus();
        return;
      }
      $('button[type="submit"]', evenement.currentTarget).disabled = true;
      tousProfils().push({id: 'perso' + tousProfils().length, nom, description: description.value.trim(), droits: []});
      masquer();
      dessiner();
      toast('Profil ajouté à la simulation.');
    };
    libelle.oninput = () => effacerErreurs($('#profil-ajout', panneau));
    libelle.focus();
  };
}
