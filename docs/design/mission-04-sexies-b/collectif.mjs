import {JOUR, aujourd, borne, date, dateCourte, dateLongue, decalageMois, heure, jours,
  joursMois, lireDate, lundi, moi, mois, semaineISO} from './donnees.mjs';
import {friseApercu, plageJour} from './calendriers.mjs';
import {puceStatut} from './declaration.mjs';
import {debutAbsolu, finAbsolue, projectionCopie, retirer} from './plages.mjs';
import {$, $$, agent, badge, bouton, boutonIcone, champ, droit, echapper, etat, icone, lien, message,
  mobile, nom, option, titre, toast, statut } from './interface.mjs';

let brouillon;
export function quitterCollectif() {
  brouillon = null;
}
const crochet = jour => `<span aria-hidden="true">${date(jour).getUTCDate()}</span>`;

function calendrierSelection(cle, libelle, ancre, selection, minimum, semaineAncre = false) {
  const moisCourant = joursMois(ancre);
  const premier = lundi(moisCourant[0]);
  const dernier = lundi(moisCourant.at(-1)) + 6;
  const grille = jours(premier, dernier - premier + 1);
  const semaines = grille.filter(jour => lundi(jour) === jour);
  return `<section class="card picker" data-calendrier="${cle}" aria-label="${libelle}">
    <div class="section-head"><h2>${libelle}</h2>${badge(selection.size + (selection.size > 1 ? ' jours' : ' jour'))}</div>
    <div class="picker-head">${boutonIcone('Mois précédent', 'mois-precedent', 'chevron-left')}
      <strong>${mois(ancre)}</strong>${boutonIcone('Mois suivant', 'mois-suivant', 'chevron-right')}</div>
    <div class="picker-grid" aria-label="Sélection par jour ou semaine">
      <small>Sem.</small>${['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim'].map(item => `<small>${item}</small>`).join('')}
      ${semaines.map(debut => {
        const unite = semaineAncre ? [debut] : jours(debut).filter(jour => jour >= minimum);
        const active = unite.length && unite.every(jour => selection.has(jour));
        return `<button type="button" class="picker-week" data-semaine="${debut}" ${!unite.length || unite[0] < minimum ? 'disabled' : ''}
          aria-pressed="${Boolean(active)}" aria-label="${semaineAncre ? 'Ancrer la semaine ' : 'Sélectionner la semaine '}${semaineISO(debut).numero}">${semaineISO(debut).numero}</button>
          ${jours(debut).map(jour => `<button type="button" class="${moisCourant.includes(jour) ? '' : 'hors-mois'} ${jour === aujourd ? 'today' : ''}"
            data-selection-jour="${jour}" aria-label="${dateLongue(jour)}" aria-pressed="${selection.has(jour)}" ${jour < minimum ? 'disabled' : ''}>${crochet(jour)}</button>`).join('')}`;
      }).join('')}
    </div>
    ${selection.size ? `<details class="picker-selection"><summary>Jours sélectionnés</summary><div class="actions">
      ${[...selection].sort((a, b) => a - b).map(jour => `<button type="button" class="chip" data-selection-jour="${jour}"
        aria-label="Retirer le ${dateLongue(jour)}">${dateCourte(jour)} ${icone('x')}</button>`).join('')}</div></details>` : ''}
    </section>`;
}
function listePlages(plages) {
  return plages.length ? `<ul class="plain-list">${plages.map(item => `<li>${puceStatut(item.code)} ${heure(item.debut)}–${heure(item.fin)}</li>`).join('')}</ul>` :
    '<small>Non déclaré</small>';
}
function comparaison(id, jour, avant, apres) {
  return `<article class="card stack"><div class="section-head"><h3>${dateLongue(jour)}</h3>
    ${avant.length ? badge(apres.length ? 'Journée remplacée' : 'Journée vidée', 'attention') : badge(apres.length ? 'Journée renseignée' : 'Journée vide')}</div>
    <div class="grid-2"><div><strong>Avant</strong>${friseApercu(id, jour, avant)}${listePlages(avant)}</div>
    <div><strong>Après</strong>${friseApercu(id, jour, apres)}${listePlages(apres)}</div></div></article>`;
}
function projectionSuppression(id, selection, intervalle) {
  const periodes = [...selection].map(jour => [jour * JOUR, (jour + 1) * JOUR]);
  if (intervalle) periodes.push(intervalle);
  const apres = retirer(etat.creneaux, id, periodes, borne);
  const joursImpactes = [...new Set(etat.creneaux.filter(item => item.agent === id &&
    periodes.some(([debut, fin]) => debutAbsolu(item) < fin && finAbsolue(item) > Math.max(borne, debut))).map(item => item.jour))];
  return {apres, jours: joursImpactes.sort((a, b) => a - b)};
}
function alternerEnsemble(ensemble, valeurs) {
  const enlever = valeurs.every(valeur => ensemble.has(valeur));
  for (const valeur of valeurs) {
    if (enlever) ensemble.delete(valeur);
    else ensemble.add(valeur);
  }
}

export function collectif(racine, contexte, copie) {
  const id = droit('autrui') ? etat.agentDispos : moi;
  brouillon ??= {sources: new Set(), destinations: new Set(), retraits: new Set(),
    source: etat.ancre, destination: Math.max(aujourd + 1, etat.ancre), retrait: Math.max(aujourd, etat.ancre),
    etape: 0, remplacants: {}, debut: '', fin: '', erreur: '', parPeriode: false};
  const b = brouillon;
  const mobileActif = mobile.matches;
  const rendre = focus => contexte.render({conserver: true, focus});
  const apercu = b.etape === 2;
  const aider = copie ? 'Dupliquer un motif de journées. Chaque journée de destination sélectionnée est remplacée.' :
    'Sélectionnez les journées ou une période. Seule la partie future peut être supprimée.';
  racine.innerHTML = `${titre(apercu ? 'Vérifier les modifications' : copie ? 'Copier des disponibilités' : 'Suppression collective', aider)}
    <div class="stack">${id !== moi ? message('attention', 'Calendrier de ' + nom(agent(id))) : ''}
      ${copie && mobileActif ? `<ol class="steps">${['Source', 'Destination', 'Aperçu'].map((nomEtape, i) =>
        `<li ${i === b.etape ? 'aria-current="step"' : ''}>${nomEtape}</li>`).join('')}</ol>` : ''}
      <div id="collectif-contenu"></div>
      <div id="collectif-erreur">${b.erreur ? message('erreur', b.erreur) : ''}</div>
      <div class="actions" id="collectif-actions"></div></div>`;
  const contenu = $('#collectif-contenu', racine);
  const actions = $('#collectif-actions', racine);
  function lireIntervalle() {
    const debut = Date.parse(b.debut);
    const fin = Date.parse(b.fin);
    if (!Number.isFinite(debut) || !Number.isFinite(fin) || fin <= debut) return null;
    return [lireDate(b.debut.slice(0, 10)) * JOUR + Number(b.debut.slice(11, 13)) * 60 + Number(b.debut.slice(14, 16)),
      lireDate(b.fin.slice(0, 10)) * JOUR + Number(b.fin.slice(11, 13)) * 60 + Number(b.fin.slice(14, 16))];
  }
  function erreur(texte) {
    b.erreur = texte;
    $('#collectif-erreur', racine).innerHTML = message('erreur', texte);
  }
  if (!apercu) {
    if (copie) {
      contenu.className = 'grid-2';
      contenu.innerHTML = (b.etape === 0 || !mobileActif ?
        calendrierSelection('source', 'Jours sources', b.source, b.sources, -Infinity) : '') +
        (b.etape === 1 || !mobileActif ?
        calendrierSelection('destination', 'Dates de départ', b.destination, b.destinations, aujourd + 1, true) : '');
    } else {
      contenu.className = 'stack';
      contenu.innerHTML = `<div class="segmented" aria-label="Sélection de suppression">
        <button type="button" data-mode-retrait="jours" aria-pressed="${!b.parPeriode}">Journées</button>
        <button type="button" data-mode-retrait="periode" aria-pressed="${b.parPeriode}">Période</button></div>
        ${b.parPeriode ? `<section class="card grid-2">
          ${champ('retrait-debut', 'Début', `<input type="datetime-local" value="${echapper(b.debut)}" id="retrait-debut">`, true)}
          ${champ('retrait-fin', 'Fin', `<input type="datetime-local" value="${echapper(b.fin)}" id="retrait-fin">`, true)}
          </section>` : calendrierSelection('retrait', 'Journées à supprimer', b.retrait, b.retraits, aujourd)}`;
      for (const controle of $$('[data-mode-retrait]', contenu)) controle.onclick = () => {
        b.parPeriode = controle.dataset.modeRetrait === 'periode';
        b.erreur = '';
        rendre('[data-mode-retrait="' + controle.dataset.modeRetrait + '"]');
      };
      for (const cle of ['debut', 'fin']) {
        const input = $('#retrait-' + cle, contenu);
        if (input) input.oninput = () => { b[cle] = input.value; };
      }
    }
    for (const calendrier of $$('[data-calendrier]', contenu)) {
      const cle = calendrier.dataset.calendrier;
      const selection = {source: b.sources, destination: b.destinations, retrait: b.retraits}[cle];
      calendrier.onclick = evenement => {
        const cible = evenement.target.closest('button');
        if (!cible || cible.disabled) return;
        let focus;
        if (cible.dataset.selectionJour) {
          alternerEnsemble(selection, [Number(cible.dataset.selectionJour)]);
          focus = '[data-selection-jour="' + cible.dataset.selectionJour + '"]';
        }
        if (cible.dataset.semaine) {
          const jour = Number(cible.dataset.semaine);
          alternerEnsemble(selection, cle === 'destination' ? [jour] :
            jours(jour).filter(j => cle !== 'retrait' || j >= aujourd));
          focus = '[data-semaine="' + jour + '"]';
        }
        if (cible.dataset.action) {
          b[cle] = decalageMois(b[cle], cible.dataset.action === 'mois-suivant' ? 1 : -1);
          focus = '[data-action="' + cible.dataset.action + '"]';
        }
        b.erreur = '';
        rendre('[data-calendrier="' + cle + '"] ' + focus);
      };
    }
    actions.innerHTML = lien('Annuler', 'dispos', 'secondaire', 'arrow-left') +
      (copie && mobileActif && b.etape === 1 ? bouton('Retour à la source', 'collectif-retour') : '') +
      bouton(copie && mobileActif && b.etape === 0 ? 'Choisir la destination' : 'Vérifier les modifications',
        'collectif-suite', 'primaire', 'arrow-right');
    const retour = $('[data-action="collectif-retour"]', actions);
    if (retour) retour.onclick = () => { b.etape = 0; b.erreur = ''; rendre('[data-action="collectif-suite"]'); };
    $('[data-action="collectif-suite"]', actions).onclick = () => {
      if (copie) {
        if (!b.sources.size) return erreur('Sélectionnez au moins un jour source.');
        if (mobileActif && b.etape === 0) {
          b.etape = 1;
          b.erreur = '';
          rendre('[data-calendrier="destination"] button');
          return;
        }
        if (!b.destinations.size) return erreur('Sélectionnez une date de départ.');
        if (!projectionCopie(etat.creneaux, id, b.sources, b.destinations)) return erreur('Deux motifs se recouvrent. Modifiez les dates de départ.');
      } else {
        const intervalle = b.parPeriode ? lireIntervalle() : null;
        if (b.parPeriode && (!intervalle || intervalle[1] <= borne)) return erreur('Saisissez une période valide avec une partie future.');
        if (!b.parPeriode && !b.retraits.size) return erreur('Sélectionnez au moins une journée.');
      }
      b.erreur = '';
      b.etape = 2;
      rendre('h1');
    };
    return;
  }
  contenu.className = 'stack';
  let appliquer;
  if (copie) {
    const projection = projectionCopie(etat.creneaux, id, b.sources, b.destinations);
    const archives = [...new Set([...projection.values()].flat().filter(item => statut(item.code).archive).map(item => item.code))];
    if (archives.length) contenu.innerHTML = `<div class="card stack">${message('attention', 'Statuts archivés dans la source',
      'Choisissez un statut actif pour chaque remplacement.')}${archives.map(code => champ('remplacement-' + code, 'Remplacer ' + code,
        `<select data-remplacement="${code}" id="remplacement-${code}">${option('', 'Choisir', b.remplacants[code])}
        ${etat.statuts.filter(item => !item.archive).map(item => option(item.id, item.code + ' · ' + item.nom, b.remplacants[code])).join('')}</select>`, true)).join('')}</div>`;
    const resultats = new Map([...projection].map(([jour, plages]) => [jour, plages.map(item => ({...item, code: b.remplacants[item.code] || item.code}))]));
    contenu.innerHTML += `<p>${resultats.size} journée${resultats.size > 1 ? 's' : ''} de destination</p>` +
      [...resultats].sort((a, b) => a[0] - b[0]).map(([jour, plages]) => comparaison(id, jour, plageJour(id, jour), plages)).join('');
    for (const controle of $$('[data-remplacement]', contenu)) controle.onchange = () => {
      b.remplacants[controle.dataset.remplacement] = controle.value;
      rendre('#' + controle.id);
    };
    appliquer = () => {
      if (archives.some(code => !b.remplacants[code])) return false;
      etat.creneaux = etat.creneaux.filter(item => item.agent !== id || !resultats.has(item.jour)).concat(...resultats.values());
      return true;
    };
  } else {
    const projection = projectionSuppression(id, b.parPeriode ? [] : b.retraits, b.parPeriode ? lireIntervalle() : null);
    contenu.innerHTML = projection.jours.length ?
      projection.jours.map(jour => comparaison(id, jour, plageJour(id, jour), projection.apres.filter(item => item.agent === id && item.jour === jour))).join('') :
      message('info', 'Aucune disponibilité future à supprimer', 'Modifiez la sélection pour retirer des créneaux.');
    if (projection.jours.length) appliquer = () => {
      etat.creneaux = projection.apres;
      return true;
    };
  }
  actions.innerHTML = bouton('Corriger la sélection', 'collectif-retour', 'secondaire', 'arrow-left') +
    (appliquer ? bouton(copie ? 'Confirmer les modifications' : 'Confirmer la suppression',
      'collectif-confirmer', copie ? 'primaire' : 'danger', copie ? 'check' : 'trash-2') : '');
  $('[data-action="collectif-retour"]', actions).onclick = () => {
    b.etape = copie && mobileActif ? 1 : 0;
    b.erreur = '';
    rendre('h1');
  };
  const confirmer = $('[data-action="collectif-confirmer"]', actions);
  if (confirmer) confirmer.onclick = () => {
    if (etat.horsLigne) return erreur('Connexion indisponible. La sélection est conservée.');
    if (!appliquer()) return erreur('Sélectionnez tous les statuts de remplacement.');
    confirmer.disabled = true;
    etat.actualisation = new Date();
    contexte.aller('dispos', {conserverAgent: true, retour: true});
    toast(copie ? 'Disponibilités copiées.' : 'Disponibilités supprimées.');
  };
}
