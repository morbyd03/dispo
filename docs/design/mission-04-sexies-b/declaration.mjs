import {JOUR, aujourd, borne, dateCourte, dateLongue, formatDate, heure, isoDate, jours, lireDate, lireHeure,
  moi} from './donnees.mjs';
import {debutAbsolu, finAbsolue, projeter, retirer} from './plages.mjs';
import {$, $$, agent, alerteChamp, annoncer, champ, demanderFermeture, droit, echapper, effacerErreurs,
  etat, fermerDialogue, icone, message, mobile, nom, ouvrirDialogue, toast, statut } from './interface.mjs';

export const styleStatut = code => {
  const item = statut(code);
  return item ? `--stat:${item.fond};--stat-texte:${item.texte}` : '';
};
export const puceStatut = code => `<span class="status-chip" style="${styleStatut(code)}">${echapper(statut(code).code)}</span>`;
export const pointStatut = code => `<i class="status-dot" style="${styleStatut(code)}" aria-hidden="true"></i>`;
export const libellePlage = plage => `${statut(plage.code).code} · ${statut(plage.code).nom} · ${heure(plage.debut)}–${heure(plage.fin)}`;
export const editable = (id, absolu) => (id === moi || droit('autrui')) && !agent(id)?.inactif && absolu > borne;

export function legende(plages) {
  const codes = new Set(plages.map(plage => plage.code));
  return `<details class="legend"><summary>Légende des statuts</summary><ul>${etat.statuts.filter(item => !item.archive || codes.has(item.id)).map(item =>
    `<li>${puceStatut(item.id)} ${echapper(item.nom)}${item.archive ? ' · Archivé' : ''}</li>`).join('')}
    <li><span class="sample non-declare"></span> Non déclaré</li></ul></details>`;
}

function borneInitiale(absolu, fin = false) {
  const minutes = absolu % JOUR;
  const jour = Math.floor(absolu / JOUR);
  return fin && minutes === 0 ? [jour - 1, '24:00'] : [jour, heure(minutes)];
}
function blocBornes(cle, titre, absolu, fin) {
  const [jour, temps] = borneInitiale(absolu, fin);
  return `<fieldset class="date-block"><legend>${titre}</legend><div class="date-fields">
    ${champ(cle + '-date', 'Date', `<input id="${cle}-date" type="date" value="${isoDate(jour)}" required>`, true)}
    ${champ(cle + '-heure', 'Heure', `<input id="${cle}-heure" type="text" inputmode="numeric" placeholder="HH:MM" maxlength="5" value="${temps}" required>`, true)}
    </div>${mobile.matches ? `<details class="selector" data-roues="${cle}"><summary>${icone('clock-3')} Sélecteur tactile</summary>
      <div class="wheel-shortcuts"><button type="button" class="btn secondaire" data-jour="-1" aria-label="Jour précédent">${icone('chevron-left')}</button>
      <button type="button" class="btn neutre" data-date-rapide="0">Aujourd’hui</button>
      <button type="button" class="btn neutre" data-date-rapide="1">Demain</button>
      <button type="button" class="btn secondaire" data-jour="1" aria-label="Jour suivant">${icone('chevron-right')}</button></div>
      <div class="wheel-grid">
        <div><small>Date</small><div class="wheel" tabindex="0" role="listbox" aria-label="Date" data-wheel="date"></div></div>
        <div><small>Heure</small><div class="wheel" tabindex="0" role="listbox" aria-label="Heure" data-wheel="heure"></div></div>
        <div><small>Minute</small><div class="wheel" tabindex="0" role="listbox" aria-label="Minute" data-wheel="minute"></div></div>
      </div>
      <div class="wheel-shortcuts"><button type="button" class="btn secondaire" data-pas="-5">−5 min</button>
      <button type="button" class="btn secondaire" data-pas="5">+5 min</button>
      <button type="button" class="btn neutre" data-terminer-roues>Fermer le sélecteur</button></div>
      </details>` : ''}</fieldset>`;
}
const TAILLE_ROUE = 44;
function brancherRoues(formulaire, racine, recalculer) {
  const cle = racine.dataset.roues;
  const jour = $('#' + cle + '-date', formulaire);
  const temps = $('#' + cle + '-heure', formulaire);
  const fin = cle === 'fin';
  const roues = $$('[data-wheel]', racine);
  const temporisations = new WeakMap();
  const positionsPosees = new WeakMap();
  let premiereOuverture = true;
  let centreDates = lireDate(jour.value);

  function ecrireTemps(h, m) {
    temps.value = heure(h === 24 ? JOUR : h * 60 + m);
  }
  function selectionner(roue, index) {
    const item = roue.children[index];
    if (!item) return;
    if (item.getAttribute('aria-selected') === 'true') return;
    const valeur = Number(item.dataset.valeur);
    const minutes = lireHeure(temps.value, fin) || 0;
    if (roue.dataset.wheel === 'date') jour.value = isoDate(valeur);
    if (roue.dataset.wheel === 'heure') {
      ecrireTemps(valeur, minutes % 60);
      if (valeur === 24) placer(roues[2], 0);
    }
    if (roue.dataset.wheel === 'minute') {
      const h = Math.floor(minutes / 60) === 24 && valeur ? 23 : Math.floor(minutes / 60);
      ecrireTemps(h, valeur);
      if (h === 23 && minutes === JOUR) placer(roues[1], h);
    }
    marquer(roue, index);
    recalculer();
  }
  function marquer(roue, index) {
    for (const [i, item] of [...roue.children].entries()) item.setAttribute('aria-selected', String(i === index));
    roue.setAttribute('aria-activedescendant', roue.children[index].id);
  }
  function placer(roue, index) {
    const pos = index * TAILLE_ROUE;
    clearTimeout(temporisations.get(roue));
    positionsPosees.set(roue, pos);
    roue.scrollTop = pos;
    marquer(roue, index);
  }
  function remplir(roue, valeurs, selection, formater) {
    roue.innerHTML = valeurs.map((valeur, i) => `<div id="${cle}-roue-${roue.dataset.wheel}-${i}" role="option" aria-selected="false"
      data-valeur="${valeur}">${formater(valeur)}</div>`).join('');
    placer(roue, Math.max(0, valeurs.indexOf(selection)));
  }
  function dessiner() {
    centreDates = lireDate(jour.value) || aujourd;
    const minutes = lireHeure(temps.value, fin) || 0;
    remplir(roues[0], jours(centreDates - 15, 31), centreDates, d => formatDate(d, {weekday: 'short', day: 'numeric', month: 'short'}));
    remplir(roues[1], jours(0, fin ? 25 : 24), Math.floor(minutes / 60), n => String(n).padStart(2, '0'));
    remplir(roues[2], jours(0, 60), minutes % 60, n => String(n).padStart(2, '0'));
  }
  racine.ontoggle = () => {
    if (racine.open) {
      dessiner();
      premiereOuverture = false;
    }
  };
  for (const roue of roues) {
    let glissement;
    let clicGlisse = false;
    roue.addEventListener('pointerdown', evenement => {
      if (evenement.pointerType !== 'touch') return;
      glissement = {id: evenement.pointerId, y: evenement.clientY, depart: roue.scrollTop, actif: false};
    });
    roue.addEventListener('pointermove', evenement => {
      if (glissement?.id !== evenement.pointerId) return;
      const delta = glissement.y - evenement.clientY;
      if (!glissement.actif && Math.abs(delta) < 6) return;
      if (!glissement.actif) {
        glissement.actif = true;
        roue.setPointerCapture(evenement.pointerId);
        roue.classList.add('wheel-moving');
      }
      roue.scrollTop = glissement.depart + delta;
    });
    function terminerGlissement(evenement) {
      if (glissement?.id !== evenement.pointerId) return;
      const actif = glissement.actif;
      glissement = null;
      if (!actif) return;
      const index = Math.max(0, Math.min(roue.children.length - 1, Math.round(roue.scrollTop / TAILLE_ROUE)));
      roue.classList.remove('wheel-moving');
      selectionner(roue, index);
      placer(roue, index);
      clicGlisse = true;
      setTimeout(() => { clicGlisse = false; }, 250);
    }
    roue.addEventListener('pointerup', terminerGlissement);
    roue.addEventListener('pointercancel', terminerGlissement);
    roue.addEventListener('scroll', () => {
      if (glissement?.actif || positionsPosees.get(roue) === roue.scrollTop) return;
      clearTimeout(temporisations.get(roue));
      temporisations.set(roue, setTimeout(() => {
        if (racine.open && !premiereOuverture) selectionner(roue, Math.round(roue.scrollTop / TAILLE_ROUE));
      }, 100));
    }, {passive: true});
    roue.onclick = evenement => {
      if (clicGlisse) return;
      const item = evenement.target.closest('[role="option"]');
      if (!item) return;
      const index = [...roue.children].indexOf(item);
      selectionner(roue, index);
      placer(roue, index);
    };
    roue.onkeydown = evenement => {
      const pas = {ArrowUp: -1, ArrowDown: 1, PageUp: -5, PageDown: 5}[evenement.key];
      if (!pas && evenement.key !== 'Home' && evenement.key !== 'End') return;
      evenement.preventDefault();
      const dernier = roue.children.length - 1;
      const index = evenement.key === 'Home' ? 0 : evenement.key === 'End' ? dernier :
        Math.max(0, Math.min(dernier, Math.round(roue.scrollTop / TAILLE_ROUE) + pas));
      selectionner(roue, index);
      placer(roue, index);
    };
  }
  racine.addEventListener('click', evenement => {
    const cible = evenement.target.closest('button');
    if (!cible) return;
    if (cible.hasAttribute('data-terminer-roues')) {
      racine.open = false;
      $('summary', racine).focus();
      return;
    }
    if (cible.dataset.dateRapide) jour.value = isoDate(aujourd + Number(cible.dataset.dateRapide));
    if (cible.dataset.jour) jour.value = isoDate((lireDate(jour.value) || aujourd) + Number(cible.dataset.jour));
    if (cible.dataset.pas) {
      const nouvelle = (lireHeure(temps.value, fin) || 0) + Number(cible.dataset.pas);
      if (nouvelle < 0 || nouvelle > JOUR || (!fin && nouvelle === JOUR)) {
        const decalage = nouvelle < 0 ? -1 : 1;
        jour.value = isoDate((lireDate(jour.value) || aujourd) + decalage);
        temps.value = heure((nouvelle + JOUR) % JOUR);
      } else {
        temps.value = heure(nouvelle);
      }
    }
    dessiner();
    recalculer();
  });
  jour.addEventListener('change', () => { if (racine.open) dessiner(); });
  temps.addEventListener('change', () => { if (racine.open) dessiner(); });
}

function lignePlages(plages) {
  return plages.length ? plages.map(item => `<li>${puceStatut(item.code)} <span>${dateCourte(item.jour)} · ${heure(item.debut)}–${heure(item.fin)}</span></li>`).join('') :
    '<li>Non déclaré</li>';
}
function lecture(formulaire) {
  const debutDate = $('#debut-date', formulaire);
  const finDate = $('#fin-date', formulaire);
  const debutHeure = $('#debut-heure', formulaire);
  const finHeure = $('#fin-heure', formulaire);
  const code = formulaire.elements.statut.value;
  const debut = lireDate(debutDate.value) * JOUR + lireHeure(debutHeure.value);
  const fin = lireDate(finDate.value) * JOUR + lireHeure(finHeure.value, true);
  const erreurs = [];
  if (!debutDate.value) erreurs.push([debutDate, 'Choisissez une date de début.']);
  if (!finDate.value) erreurs.push([finDate, 'Choisissez une date de fin.']);
  if (!Number.isFinite(lireHeure(debutHeure.value))) erreurs.push([debutHeure, 'Saisissez une heure au format HH:MM de 00:00 à 23:59.']);
  if (!Number.isFinite(lireHeure(finHeure.value, true))) erreurs.push([finHeure, 'Saisissez une heure au format HH:MM de 00:00 à 24:00.']);
  if (Number.isFinite(debut) && Number.isFinite(fin)) {
    if (fin <= debut) erreurs.push([finHeure, 'La fin doit être postérieure au début.']);
    else if (fin <= borne) erreurs.push([finHeure, 'Cette plage est écoulée. Seule la partie future est modifiable.']);
    if (fin - debut > 366 * JOUR) erreurs.push([finDate, 'La simulation accepte une plage de 366 jours maximum.']);
  }
  return {debut, fin, code, erreurs};
}
export function consulterPlage(plage, planner) {
  const meme = plage.agent === moi;
  const auteur = meme ? 'Moi' : nom(agent(plage.agent));
  const autorise = planner && editable(plage.agent, finAbsolue(plage));
  const modale = ouvrirDialogue('Détail du créneau', `<div class="stack"><p><strong>${echapper(auteur)}</strong> · ${dateLongue(plage.jour)}</p>
    <div class="status-inline">${puceStatut(plage.code)} ${echapper(statut(plage.code).nom)}</div>
    <p>${heure(plage.debut)}–${heure(plage.fin)}</p>
    <p class="muted">${autorise ? 'Ce créneau est modifiable.' : 'Consultation seule'}</p>
    ${autorise ? '<button type="button" class="btn primaire" data-modifier-plage>Modifier</button>' : ''}</div>`);
  const modifier = $('[data-modifier-plage]', modale);
  if (modifier) modifier.onclick = planner;
}

export function ouvrirDeclaration({id = moi, initiale, debut, fin, code, apres = () => {}, conflit = false} = {}) {
  if (initiale && !editable(id, finAbsolue(initiale))) {
    consulterPlage(initiale);
    return;
  }
  if (!editable(id, borne + 1)) return;
  const maintenant = Math.ceil(borne / 15) * 15;
  const ancre = etat.ancre * JOUR + 480;
  debut = Math.max(borne, debut ?? (initiale ? debutAbsolu(initiale) : Math.max(maintenant, ancre)));
  fin ??= initiale ? finAbsolue(initiale) : debut + 60;
  const autoriseSansArchive = etat.statuts.filter(item => !item.archive);
  code = (code && autoriseSansArchive.some(item => item.id === code) ? code : initiale?.code) ?? autoriseSansArchive[0]?.id;
  if (!code) {
    ouvrirDialogue('Aucun statut actif', '<p>Réactivez un statut dans le référentiel pour déclarer une disponibilité.</p>');
    return;
  }
  const archives = etat.statuts.filter(item => !item.archive || item.id === initiale?.code);
  let sauvegarde;
  let supprime = false;
  const valeurs = () => [...formulaire.querySelectorAll('input:not([type="radio"]), input:checked')].map(element => element.value).join('|');
  const modale = ouvrirDialogue(initiale ? 'Modifier la disponibilité' : 'Déclarer une disponibilité', `
    <form class="stack" id="declaration" novalidate>
      <p class="muted">Pour ${echapper(nom(agent(id)))}${id !== moi ? ' · déclaration pour autrui' : ''}</p>
      <fieldset id="statut-dispo" class="statut-choix">
        <legend>Statut <span class="required">(obligatoire)</span></legend>
        <div class="statut-options">${archives.map(item => {
          const libelle = item.code + ' · ' + item.nom + (item.archive ? ' (archivé)' : '');
          return `<label class="statut-option" title="${echapper(libelle)}" style="${styleStatut(item.id)}">
            <input class="sr" type="radio" name="statut" value="${echapper(item.id)}" aria-label="${echapper(libelle)}" required ${item.id === code ? 'checked' : ''}>
            ${icone('check', 'statut-coche')}<span>${echapper(item.code)}</span></label>`;
        }).join('')}</div>
        <small data-statut-libelle></small>
      </fieldset>
      ${blocBornes('debut', 'Début', debut, false)}
      ${blocBornes('fin', 'Fin', fin, true)}
      <div data-recouvrement></div><div data-erreur-declaration></div>
      <div class="actions dialog-actions">
        ${initiale ? `<button type="button" class="btn danger" data-supprimer-plage>${icone('trash-2')} Supprimer</button>` : ''}
        <button type="button" class="btn secondaire" data-annuler>Annuler</button>
        <button type="submit" class="btn primaire">${icone('check')} Enregistrer</button>
      </div><div data-confirmation-suppression hidden class="message attention"><div><strong>Supprimer cette disponibilité ?</strong>
        <p>La partie future sera retirée du calendrier.</p><div class="actions">
        <button type="button" class="btn secondaire" data-garder-plage>Annuler</button>
        <button type="button" class="btn danger" data-confirmer-suppression>Supprimer</button></div></div></div>
    </form>`, {classe: 'fiche-mobile declaration', sale: () => !supprime && valeurs() !== sauvegarde});
  const formulaire = $('#declaration', modale);
  sauvegarde = valeurs();
  const apercu = $('[data-recouvrement]', formulaire);
  const erreurAction = $('[data-erreur-declaration]', formulaire);
  function recalculer() {
    const {debut: premier, fin: dernier, code: choisi, erreurs} = lecture(formulaire);
    const choisiStatut = statut(choisi);
    $('[data-statut-libelle]', formulaire).textContent = choisiStatut.nom + (choisiStatut.archive ? ' · Archivé' : '');
    const ouvert = $('details', apercu)?.open;
    if (erreurs.length) {
      apercu.innerHTML = '';
      return;
    }
    const projection = projeter(etat.creneaux, id, Math.max(borne, premier), dernier, choisi, initiale, borne);
    let impactees = projection.impactees;
    if (initiale && choisi !== initiale.code && debutAbsolu(initiale) < dernier && finAbsolue(initiale) > premier) {
      impactees = [...impactees, initiale];
    }
    if (!impactees.length) {
      apercu.innerHTML = '';
      return;
    }
    const debutImpact = Math.min(premier, ...impactees.map(debutAbsolu));
    const finImpact = Math.max(dernier, ...impactees.map(finAbsolue));
    const concerne = liste => liste.filter(item => item.agent === id && debutAbsolu(item) < finImpact && finAbsolue(item) > debutImpact)
      .sort((a, b) => debutAbsolu(a) - debutAbsolu(b));
    apercu.innerHTML = `<details class="overlap message attention" ${ouvert ? 'open' : ''}>
      <summary>${icone('triangle-alert')} Recouvrement · voir l’aperçu</summary>
      <div class="grid-2"><div><h3>Avant</h3><ul>${lignePlages(concerne(etat.creneaux))}</ul></div>
      <div><h3>Après</h3><ul>${lignePlages(concerne(projection.apres))}</ul></div></div></details>`;
  }
  for (const roue of $$('[data-roues]', formulaire)) brancherRoues(formulaire, roue, recalculer);
  formulaire.oninput = evenement => {
    const saisie = evenement.target;
    if (saisie.id.endsWith('-heure') && /^\d{4}$/.test(saisie.value)) {
      saisie.value = saisie.value.slice(0, -2) + ':' + saisie.value.slice(-2);
    }
    effacerErreurs(formulaire);
    recalculer();
  };
  $('[data-annuler]', formulaire).onclick = demanderFermeture;
  formulaire.onsubmit = evenement => {
    evenement.preventDefault();
    effacerErreurs(formulaire);
    const saisie = lecture(formulaire);
    if (saisie.erreurs.length) {
      for (const [controle, texte] of saisie.erreurs) alerteChamp(controle, texte);
      saisie.erreurs[0][0].focus();
      return;
    }
    if (etat.horsLigne || conflit) {
      erreurAction.innerHTML = etat.horsLigne
        ? message('erreur', 'Connexion indisponible', 'La saisie reste ouverte. Rétablissez la connexion simulée pour enregistrer. <button type="button" class="btn secondaire" data-reconnecter>Rétablir la connexion</button>')
        : message('erreur', 'Les données ont changé', 'Vérifiez l’aperçu actualisé et enregistrez de nouveau.');
      const retablir = $('[data-reconnecter]', erreurAction);
      if (retablir) retablir.onclick = () => { etat.horsLigne = false; erreurAction.replaceChildren(); annoncer('Connexion simulée rétablie.'); };
      conflit = false;
      recalculer();
      return;
    }
    const correction = saisie.debut < borne;
    $('button[type="submit"]', formulaire).disabled = true;
    etat.creneaux = projeter(etat.creneaux, id, Math.max(borne, saisie.debut), saisie.fin, saisie.code, initiale, borne).apres;
    sauvegarde = valeurs();
    etat.actualisation = new Date();
    fermerDialogue();
    apres();
    toast(correction ? 'Disponibilité enregistrée à partir de l’heure actuelle.' : 'Disponibilité enregistrée.');
  };
  if (initiale) {
    const bloc = $('[data-confirmation-suppression]', formulaire);
    $('[data-supprimer-plage]', formulaire).onclick = () => {
      bloc.hidden = false;
      $('[data-garder-plage]', bloc).focus();
    };
    $('[data-garder-plage]', bloc).onclick = () => {
      bloc.hidden = true;
      $('[data-supprimer-plage]', formulaire).focus();
    };
    $('[data-confirmer-suppression]', bloc).onclick = evenement => {
      if (etat.horsLigne) {
        erreurAction.innerHTML = message('erreur', 'Connexion indisponible', 'La suppression n’a pas été appliquée.');
        return;
      }
      evenement.currentTarget.disabled = true;
      etat.creneaux = retirer(etat.creneaux, id, [[debutAbsolu(initiale), finAbsolue(initiale)]], borne);
      supprime = true;
      fermerDialogue();
      apres();
      toast('Disponibilité supprimée.');
    };
  }
  recalculer();
  (mobile.matches ? $('[data-fermer]', modale) : $('input[name="statut"]:checked', formulaire)).focus({preventScroll: true});
}
