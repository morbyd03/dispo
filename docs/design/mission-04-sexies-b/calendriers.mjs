import {JOUR, aujourd, borne, date, dateCourte, dateLongue, decalageMois, finDeSemaine, formatDate, heure,
  isoDate, jours, joursMois, lireDate, lundi, minuteActuelle, moi, mois, semaineISO} from './donnees.mjs';
import {consulterPlage, editable, legende, libellePlage, ouvrirDeclaration, pointStatut, puceStatut, styleStatut} from './declaration.mjs';
import {brancherRecherche, controlesRecherche, criteres, filtrerAgents, trisAgents, aucunResultat} from './filtres.mjs';
import {$, $$, agent, annoncer, bouton, boutonIcone, champ, droit, echapper, etat, heureActualisation, icone, message,
  mobile, nom, option, ouvrirDialogue, titre, toast, statut } from './interface.mjs';
import {dansPeriode, finAbsolue} from './plages.mjs';

export const plageJour = (id, jour) => etat.creneaux.filter(item => item.agent === id && item.jour === jour)
  .sort((a, b) => a.debut - b.debut);

const fleches = (avant, apres) => boutonIcone(avant, 'periode-avant', 'chevron-left') + boutonIcone(apres, 'periode-apres', 'chevron-right');
const nomJour = jour => formatDate(jour, {weekday: 'short'}).replace('.', '');
const numeroJour = jour => date(jour).getUTCDate();
const repereJour = jour => [jour < aujourd ? 'passe' : '', jour === aujourd ? 'today' : '', finDeSemaine(jour) ? 'weekend' : ''].join(' ');
const periodeSemaine = jour => {
  const {numero, an} = semaineISO(jour);
  return `Semaine ${numero} · ${an}`;
};

export function bandeauJours(ancre, id = moi, forcer = false) {
  return `<div class="day-strip ${forcer ? '' : 'mobile-seulement'}" aria-label="Jours de la semaine">${jours(lundi(ancre)).map(jour => {
    const codes = [...new Set(plageJour(id, jour).map(plage => plage.code))];
    const label = dateLongue(jour) + (jour === aujourd ? ' · Aujourd’hui' : '') +
      (codes.length ? ' · ' + codes.map(code => statut(code).code).join(', ') : ' · Non déclaré');
    return `<button type="button" class="${repereJour(jour)}" data-jour-cal="${jour}" aria-pressed="${jour === ancre}"
      ${jour === aujourd ? 'aria-current="date"' : ''} aria-label="${echapper(label)}" title="${echapper(label)}">
      <small>${nomJour(jour)}</small><strong>${numeroJour(jour)}</strong><span class="dots">${codes.map(pointStatut).join('')}</span></button>`;
  }).join('')}</div>`;
}

function barreCalendrier(vue, planning) {
  const ancre = etat.ancre;
  const mobileActif = mobile.matches;
  const descriptif = vue === 'semaine' ? `${dateCourte(lundi(ancre))} – ${dateCourte(lundi(ancre) + 6)}` :
    vue === 'mois' ? mois(ancre) : mobileActif ? formatDate(ancre, {weekday: 'short', day: 'numeric', month: 'short'}) : dateLongue(ancre);
  const unite = {semaine: 'Semaine', jour: 'Jour', mois: 'Mois'}[vue];
  const dates = unite + (vue === 'semaine' ? ' précédente' : ' précédent');
  const suivantes = unite + (vue === 'semaine' ? ' suivante' : ' suivant');
  const navigationDates = mobileActif ?
    boutonIcone(dates, 'periode-avant', 'chevron-left') : fleches(dates, suivantes);
  return `<div class="cal-controls">
    <div class="period-nav">
      ${navigationDates}
      <button class="period-date" type="button" data-action="date-directe" title="Aller à une date" aria-label="Aller à une date · ${dateLongue(ancre)}">
        ${icone('calendar')}<span><strong>${descriptif}</strong><small>${vue === 'mois' ? 'Aller à une date' : periodeSemaine(ancre)}</small></span></button>
      ${mobileActif ? boutonIcone(suivantes, 'periode-apres', 'chevron-right') +
        boutonIcone('Aujourd’hui', 'aujourd', 'calendar-days') : bouton('Aujourd’hui', 'aujourd', 'secondaire compact')}
    </div>
    ${planning || mobileActif ? `<div class="actions cal-modes">
      <div class="segmented" aria-label="${planning ? 'Vue du planning' : 'Vue du calendrier personnel'}">
        ${(planning ? ['jour', 'semaine', 'mois'] : ['jour', 'semaine']).map(item =>
        `<button type="button" data-vue="${item}" aria-pressed="${item === vue}">${item[0].toUpperCase() + item.slice(1)}</button>`).join('')}</div>
      ${planning && vue === 'jour' ? `<label class="zoom-label"><span>Zoom</span><select data-zoom aria-label="Zoom temporel">
        ${[24, 12, 6].map(item => option(item, item + ' h', etat.zoom)).join('')}</select></label>` : ''}
      ${mobileActif && planning ? boutonIcone('Légende et horaires détaillés', 'infos-calendrier', 'info') : ''}
    </div>` : ''}
  </div>`;
}

function axes(heures, axe = 'horizontal') {
  return `<div class="axes ${axe}" aria-hidden="true">${heures.map(temps => `<span style="--pos:${temps / JOUR * 100}%">${heure(temps)}</span>`).join('')}</div>`;
}
const segments = (pas, max = JOUR) => jours(0, Math.floor(max / pas) + 1).map(i => i * pas);

function clePlage(item) {
  return [item.agent, item.jour, item.debut, item.fin, item.code].join('|');
}
function cliquerCreneau(item, sauvegarder, detail = false) {
  const ouvre = () => ouvrirDeclaration({id: item.agent, initiale: item, apres: sauvegarder});
  if (!editable(item.agent, finAbsolue(item))) consulterPlage(item);
  else if (detail) consulterPlage(item, ouvre);
  else ouvre();
}
function frise(id, jour, liste, orientation = 'horizontal', interaction = true, compacte = false) {
  const avant = jour === aujourd ? minuteActuelle / JOUR * 100 : 0;
  const futur = editable(id, (jour + 1) * JOUR);
  return `<div class="frise ${orientation} ${repereJour(jour)} ${compacte ? 'compacte' : ''} ${interaction ? '' : 'lecture'}"
    ${interaction ? `data-piste data-agent="${echapper(id)}" data-date="${jour}"` : ''}>
    ${avant ? `<i class="partie-passee" style="--passe:${avant}%"></i>` : ''}
    ${interaction && futur ? `<button type="button" class="ajout-piste sr" data-zone-vide
      aria-label="Déclarer pour ${echapper(nom(agent(id)))} le ${dateLongue(jour)}">${icone('plus')}</button>` : ''}
    ${liste.map(item => {
      const mini = item.fin - item.debut < (compacte ? 180 : 63);
      const style = `${styleStatut(item.code)};--depart:${item.debut / JOUR * 100}%;--duree:${(item.fin - item.debut) / JOUR * 100}%`;
      const label = `${dateLongue(item.jour)} · ${libellePlage(item)}`;
      return interaction ?
        `<button type="button" class="creneau ${mini ? 'court' : ''}" style="${style}" data-plage="${echapper(clePlage(item))}"
          title="${echapper(label)}" aria-label="${echapper(label)}"><span>${echapper(statut(item.code).code)}</span>${compacte ? '' : `<small>${heure(item.debut)}–${heure(item.fin)}</small>`}</button>` :
        `<i class="creneau" style="${style}" title="${echapper(label)}" aria-hidden="true"></i>`;
    }).join('')}</div>`;
}

export function friseApercu(id, jour, plages) {
  return frise(id, jour, plages, 'horizontal', false, true);
}
export function detailsPlages(liste, grouper = false) {
  if (!liste.length) return '<p class="muted">Non déclaré sur cette période.</p>';
  const items = liste.map(item => `<li><button type="button" class="btn neutre" data-plage="${echapper(clePlage(item))}" data-detail>
    ${puceStatut(item.code)}<span>${grouper ? echapper(nom(agent(item.agent))) + ' · ' : ''}${dateCourte(item.jour)} · ${heure(item.debut)}–${heure(item.fin)}</span>
    ${icone('chevron-right')}</button></li>`).join('');
  return `<details class="slot-details"><summary>Consulter les horaires détaillés</summary><ul>${items}</ul></details>`;
}

function selectionHoraire(piste, evenement) {
  const cadre = piste.getBoundingClientRect();
  const vertical = piste.classList.contains('vertical');
  const proportion = vertical ? (evenement.clientY - cadre.top) / cadre.height : (evenement.clientX - cadre.left) / cadre.width;
  return Math.min(JOUR - 15, Math.max(0, Math.floor(proportion * JOUR / 15) * 15));
}
function ouvrirZone(piste, debut, fin, apres) {
  const id = piste.dataset.agent;
  const jour = Number(piste.dataset.date);
  const debutJour = jour * JOUR;
  if (!editable(id, debutJour + JOUR)) return;
  const borneFuture = debutJour === aujourd ? Math.ceil(minuteActuelle / 15) * 15 : 0;
  const premier = Math.max(borneFuture, debut);
  if (premier >= JOUR || (fin && fin <= borneFuture)) return;
  ouvrirDeclaration({id, debut: debutJour + premier,
    fin: debutJour + (fin ? Math.max(fin, premier + 15) : Math.min(JOUR, premier + 60)), apres});
}

function brancherPistes(racine, sauvegarder, glisser = false) {
  let drag;
  let ignorerClic = false;
  function annulerDrag() {
    drag?.marque?.remove();
    drag = null;
  }
  racine.onclick = evenement => {
    const action = evenement.target.closest('[data-plage]');
    if (action) {
      const item = etat.creneaux.find(plage => clePlage(plage) === action.dataset.plage);
      if (item) cliquerCreneau(item, sauvegarder, action.hasAttribute('data-detail'));
      return;
    }
    const piste = evenement.target.closest('[data-piste]');
    if (!piste || ignorerClic) return;
    if (evenement.target.closest('[data-zone-vide]')) {
      ouvrirZone(piste, Number(piste.dataset.date) === aujourd ? minuteActuelle : 480, null, sauvegarder);
    } else if (evenement.detail !== 0) {
      const debut = selectionHoraire(piste, evenement);
      if (Number(piste.dataset.date) * JOUR + debut < borne) return;
      ouvrirZone(piste, debut, null, sauvegarder);
    }
  };
  if (!glisser) return;
  racine.onpointerdown = evenement => {
    const piste = evenement.target.closest('[data-piste]');
    if (!piste || evenement.button !== 0 || evenement.pointerType === 'touch' || evenement.target.closest('button')) return;
    if (!editable(piste.dataset.agent, (Number(piste.dataset.date) + 1) * JOUR)) return;
    drag = {piste, x: evenement.clientX, debut: selectionHoraire(piste, evenement), id: evenement.pointerId};
  };
  racine.onpointermove = evenement => {
    if (!drag || drag.id !== evenement.pointerId || (!drag.marque && Math.abs(evenement.clientX - drag.x) < 5)) return;
    if (!drag.marque) {
      drag.marque = document.createElement('span');
      drag.marque.className = 'range-ghost';
      drag.piste.append(drag.marque);
      racine.setPointerCapture(evenement.pointerId);
    }
    const autre = selectionHoraire(drag.piste, evenement);
    drag.premier = Math.min(drag.debut, autre);
    drag.dernier = Math.max(drag.debut, autre) + 15;
    drag.marque.style.setProperty('--depart', drag.premier / JOUR * 100 + '%');
    drag.marque.style.setProperty('--duree', (drag.dernier - drag.premier) / JOUR * 100 + '%');
    drag.marque.textContent = heure(drag.premier) + '–' + heure(drag.dernier);
  };
  racine.onpointerleave = () => { if (!drag?.marque) annulerDrag(); };
  racine.onpointercancel = annulerDrag;
  racine.onpointerup = evenement => {
    if (!drag || drag.id !== evenement.pointerId) return;
    if (drag.marque) {
      ignorerClic = true;
      ouvrirZone(drag.piste, drag.premier, drag.dernier, sauvegarder);
      setTimeout(() => { ignorerClic = false; }, 0);
    }
    annulerDrag();
  };
}

function brancherDates(racine, contexte, vue, personnel) {
  const aller = (jour, defilement = false, focus = '') => {
    if (!Number.isFinite(jour)) return;
    etat.ancre = jour;
    contexte.render({conserver: true, horloge: defilement, focus});
  };
  for (const boutonJour of $$('[data-jour-cal], [data-jour-synthese]', racine)) {
    boutonJour.onclick = () => {
      const jour = Number(boutonJour.dataset.jourCal ?? boutonJour.dataset.jourSynthese);
      if (personnel && vue === 'semaine' && mobile.matches) {
        etat.vuePersonnelle = 'jour';
        aller(jour, jour === aujourd, '[data-jour-cal="' + jour + '"]');
      } else {
        aller(jour, personnel && jour === aujourd, '[data-jour-cal="' + jour + '"]');
      }
    };
  }
  for (const boutonVue of $$('[data-vue]', racine)) {
    boutonVue.onclick = () => {
      const cible = boutonVue.dataset.vue;
      if (personnel) etat.vuePersonnelle = cible;
      else etat.vue = cible;
      contexte.render({conserver: true, horloge: personnel && cible === 'jour', focus: '[data-vue="' + cible + '"]'});
    };
  }
  const zoom = $('[data-zoom]', racine);
  if (zoom) zoom.onchange = () => {
    const defilement = $('[data-scroll="planning"]', racine);
    const proportion = (defilement?.scrollLeft || 0) / (24 / etat.zoom);
    etat.zoom = Number(zoom.value);
    contexte.render({conserver: true, focus: '[data-zoom]'});
    const nouveau = $('[data-scroll="planning"]');
    if (nouveau) nouveau.scrollLeft = proportion * (24 / etat.zoom);
  };
  for (const [action, direction] of [['periode-avant', -1], ['periode-apres', 1], ['semaine-avant', -7], ['semaine-apres', 7]]) {
    const controle = $('[data-action="' + action + '"]', racine);
    if (!controle) continue;
    controle.onclick = () => {
      const delta = Math.abs(direction) === 7 ? direction : direction * (vue === 'semaine' ? 7 : 1);
      const jour = vue === 'mois' ? decalageMois(etat.ancre, direction) : etat.ancre + delta;
      aller(jour, false, '[data-action="' + action + '"]');
    };
  }
  $('[data-action="aujourd"]', racine).onclick = () => aller(aujourd, personnel, '[data-action="aujourd"]');
  $('[data-action="date-directe"]', racine).onclick = () => {
    const dialogue = ouvrirDialogue('Aller à une date', `<form class="stack" id="saut-date">${champ('saut-date-valeur', 'Date',
      `<input type="date" id="saut-date-valeur" required value="${isoDate(etat.ancre)}">`, true)}
      <div class="actions dialog-actions"><button type="submit" class="btn primaire">Afficher la date</button></div></form>`,
    {classe: 'fiche-mobile'});
    $('#saut-date', dialogue).onsubmit = evenement => {
      evenement.preventDefault();
      dialogue.close();
      aller(lireDate($('#saut-date-valeur', dialogue).value), false, '[data-action="date-directe"]');
    };
    $('#saut-date-valeur', dialogue).focus();
  };
}

function personalJour(id, jour, liste) {
  return `<div class="jour-personnel" data-scroll="jour-personnel" tabindex="0" role="region" aria-label="Frise journalière verticale">
    <div class="jour-vertical">${axes(segments(60), 'vertical')}${frise(id, jour, liste, 'vertical')}</div></div>`;
}
function personalSemaine(id, premier) {
  return `<div class="personal-week" role="region" aria-label="Calendrier hebdomadaire personnel">
    <div class="personal-row cal-hour-row"><div class="day-caption">Jour</div>${axes(segments(120))}</div>
    ${jours(premier).map(jour => `<div class="personal-row ${repereJour(jour)}"><div class="day-caption"
      ${jour === aujourd ? 'aria-current="date"' : ''}><strong>${nomJour(jour)} ${numeroJour(jour)}</strong>
      <small>${jour === aujourd ? 'Aujourd’hui' : formatDate(jour, {month: 'short'})}</small></div>
      ${frise(id, jour, plageJour(id, jour))}</div>`).join('')}</div>`;
}
function semaineMobile(id, ancre) {
  const dates = jours(lundi(ancre));
  return `<div class="semaine-mobile" data-scroll="semaine-personnelle" tabindex="0" role="region" aria-label="Calendrier hebdomadaire personnel vertical">
    ${bandeauJours(ancre, id, true)}
    <div class="semaine-vertical">${axes(segments(120), 'vertical')}${dates.map(jour =>
      `<div class="jour-synthese" data-jour-synthese="${jour}">${frise(id, jour, plageJour(id, jour), 'vertical', false, true)}</div>`).join('')}</div>
    </div>`;
}

function brancherInfos(racine, sauvegarder) {
  const acces = $('[data-action="infos-calendrier"]', racine);
  if (!acces) return;
  acces.onclick = () => {
    const contenu = $('.cal-details', racine);
    if (!contenu) return;
    const menu = acces.closest('details');
    if (menu) {
      menu.open = false;
      $('summary', menu).focus({preventScroll: true});
    }
    const dialogue = ouvrirDialogue('Légende et horaires', contenu.innerHTML, {classe: 'fiche-mobile'});
    for (const details of $$('details', dialogue)) details.open = true;
    brancherPistes($('.dialog-body', dialogue), sauvegarder);
  };
}

export function disponibilites(racine, contexte, options) {
  const id = droit('autrui') ? etat.agentDispos : moi;
  const jour = etat.ancre;
  const mobileActif = mobile.matches;
  const vue = mobileActif ? etat.vuePersonnelle : 'semaine';
  const pl = vue === 'jour' ? plageJour(id, jour) : dansPeriode(etat.creneaux, [id], lundi(jour), lundi(jour) + 6)
    .sort((a, b) => a.jour - b.jour || a.debut - b.debut);
  const declarer = bouton('Déclarer', 'declarer', 'primaire', 'plus');
  const collectives = bouton('Copier', 'copier', 'secondaire', 'copy') + bouton('Suppression collective', 'supprimer-lot', 'secondaire', 'trash-2');
  const selecteurAgent = droit('autrui') ? `<div class="autrui-select">${champ('agent-dispos', 'Calendrier de',
    `<select id="agent-dispos">${etat.agents.filter(a => !a.inactif).map(a => option(a.id, a.id === moi ? 'Moi · ' + nom(a) : nom(a), id)).join('')}</select>`)}</div>` : '';
  racine.innerHTML = `${mobileActif ? `<h1 class="sr">Mes disponibilités</h1><div hidden>${declarer}</div>` :
    titre('Mes disponibilités', 'Simulation mission 05', declarer + collectives)}
    <div class="stack op-cal">
    ${mobileActif ? '' : selecteurAgent}
    ${id !== moi ? message('attention', 'Calendrier de ' + nom(agent(id))) : ''}
    <section class="card cal-card" aria-label="Calendrier personnel · simulation mission 05">
      <div class="cal-entete">${barreCalendrier(vue, false)}
        ${mobileActif ? `<details class="kebab cal-actions"><summary aria-label="Actions du calendrier" title="Actions du calendrier">${icone('ellipsis')}</summary>
          <div>${collectives}${bouton('Légende et horaires', 'infos-calendrier', 'secondaire', 'info')}${selecteurAgent}</div></details>` : ''}</div>
      ${vue === 'jour' ? bandeauJours(jour, id, true) : ''}
      <div id="frises-personnelles">${vue === 'jour' ? personalJour(id, jour, pl) :
        mobileActif ? semaineMobile(id, jour) : personalSemaine(id, lundi(jour))}
        <div class="cal-details">${detailsPlages(pl)}${legende(pl)}</div></div></section>
    </div>`;
  const sauver = () => contexte.render({conserver: true, focus: '[data-action="declarer"]'});
  brancherDates(racine, contexte, vue, true);
  brancherPistes($('#frises-personnelles', racine), sauver, !mobileActif);
  brancherInfos(racine, sauver);
  $('[data-action="declarer"]', racine).onclick = () => ouvrirDeclaration({id, apres: sauver});
  $('[data-action="copier"]', racine).onclick = () => contexte.aller('copie');
  $('[data-action="supprimer-lot"]', racine).onclick = () => contexte.aller('suppression');
  const selecteur = $('#agent-dispos', racine);
  if (selecteur) selecteur.onchange = () => {
    etat.agentDispos = selecteur.value;
    contexte.render({conserver: true, focus: '#agent-dispos'});
  };
  if (vue === 'jour' && jour === aujourd && options.horloge) {
    const conteneur = $('.jour-personnel', racine);
    conteneur.scrollTop = Math.max(0, conteneur.scrollHeight * minuteActuelle / JOUR - 60);
  }
}

function celluleMois(a, jour, plages) {
  const texte = plages.length ? plages.map(libellePlage).join(' ; ') : 'Non déclaré';
  return `<td class="${repereJour(jour)}"><button type="button" class="cellule-mois" data-mois-jour="${jour}" data-mois-agent="${a.id}"
      aria-label="${echapper(nom(a) + ' · ' + dateLongue(jour) + ' · ' + texte)}" title="${echapper(texte)}">
      ${frise(a.id, jour, plages, 'vertical', false, true)}</button></td>`;
}
function tableauPlanning(agents, vue, ancre) {
  if (!agents.length) return aucunResultat() + `<div class="cal-details">${legende([])}</div>`;
  const dates = vue === 'mois' ? joursMois(ancre) : vue === 'semaine' ? jours(lundi(ancre)) : [ancre];
  const affiches = dansPeriode(etat.creneaux, agents.map(a => a.id), dates[0], dates.at(-1));
  const index = new Map();
  for (const item of affiches) {
    const cle = item.agent + ':' + item.jour;
    if (!index.has(cle)) index.set(cle, []);
    index.get(cle).push(item);
  }
  const pas = vue === 'jour' ? etat.zoom === 24 ? 120 : etat.zoom === 12 ? 60 : 30 : 360;
  const frequences = new Map();
  for (const a of agents) {
    const cle = nom(a).toLocaleLowerCase('fr');
    frequences.set(cle, (frequences.get(cle) || 0) + 1);
  }
  return `<div class="planning-scroll scroll-grid" data-scroll="planning" tabindex="0" role="region" aria-label="Frises du planning général">
    <table class="planning-table vue-${vue}" style="--zoom:${24 / etat.zoom}"><thead><tr>
      <th scope="col" class="fixed-name">Agents</th>
      ${dates.map(jour => `<th scope="col" class="planning-date ${repereJour(jour)}" ${jour === aujourd ? 'aria-current="date"' : ''}>
        <span>${nomJour(jour)} ${numeroJour(jour)}</span>${vue === 'mois' ? '' : axes(segments(pas))}</th>`).join('')}
    </tr></thead><tbody>${agents.map(a => `<tr ${a.id === moi ? 'class="ligne-personnelle"' : ''}>
      <th scope="row" class="fixed-name"><a href="#fiche/${encodeURIComponent(a.id)}">${echapper(a.nom + ' ' + a.prenom)}</a>
        <small><span class="${frequences.get(nom(a).toLocaleLowerCase('fr')) > 1 ? '' : 'matricule-planning'}">${echapper(a.id)}</span>
          ${a.id === moi ? '<span class="marque-moi">Moi</span>' : ''}${a.inactif ? '<span>Désactivé</span>' : ''}</small></th>
      ${dates.map(jour => {
        const plages = (index.get(a.id + ':' + jour) || []).sort((x, y) => x.debut - y.debut);
        return vue === 'mois' ? celluleMois(a, jour, plages) : `<td class="${repereJour(jour)}">${frise(a.id, jour, plages, 'horizontal', true, vue === 'semaine')}</td>`;
      }).join('')}</tr>`).join('')}</tbody></table></div>
    <div class="cal-details">${detailsPlages(affiches.sort((a, b) => a.jour - b.jour || a.debut - b.debut), true)}${legende(affiches)}</div>`;
}

function detailMois(boutonCellule, contexte) {
  const jour = Number(boutonCellule.dataset.moisJour);
  const id = boutonCellule.dataset.moisAgent;
  const liste = plageJour(id, jour);
  const modale = ouvrirDialogue('Disponibilités de la journée', `<div class="stack">
    <p><strong>${echapper(nom(agent(id)))}</strong> · ${dateLongue(jour)}</p>
    ${friseApercu(id, jour, liste)}
    ${liste.length ? `<ul class="plain-list">${liste.map(item => `<li>${puceStatut(item.code)} ${heure(item.debut)}–${heure(item.fin)} · ${echapper(statut(item.code).nom)}</li>`).join('')}</ul>` : '<p>Non déclaré</p>'}
    <div class="actions">${bouton('Ouvrir la vue jour', 'vue-jour-detail', 'primaire', 'calendar')}</div>
    </div>`);
  $('[data-action="vue-jour-detail"]', modale).onclick = () => {
    modale.close();
    etat.ancre = jour;
    etat.vue = 'jour';
    contexte.render({conserver: true, focus: '[data-vue="jour"]'});
  };
}

export function planning(racine, contexte) {
  const ancre = etat.ancre;
  const vue = etat.vue || (mobile.matches ? 'jour' : 'semaine');
  const filtre = criteres('planning');
  const mobileActif = mobile.matches;
  const actualiser = mobileActif ? boutonIcone('Actualiser', 'actualiser', 'refresh-cw') :
    bouton('Actualiser', 'actualiser', 'secondaire', 'refresh-cw');
  const reseau = bouton(etat.horsLigne ? 'Rétablir la connexion' : 'Simuler une perte de connexion',
    'reseau', 'neutre', etat.horsLigne ? 'refresh-cw' : 'wifi-off');
  const horodatage = '<small id="heure-planning"></small>';
  racine.innerHTML = `${mobileActif ? '<h1 class="sr">Planning général</h1>' : titre('Planning général', 'Simulation mission 06', actualiser)}
    <div class="stack op-cal">
    ${mobileActif ? '' : horodatage}
    ${controlesRecherche('planning', filtre, {tris: trisAgents, compact: mobileActif,
      actions: horodatage + actualiser, actionsPanneau: reseau})}
    <div id="actualisation-planning" ${etat.horsLigne ? '' : 'hidden'}></div>
    <section class="card cal-card" aria-label="Calendrier collectif · simulation mission 06">${barreCalendrier(vue, true)}
    ${bandeauJours(ancre)}<div id="planning-resultats"></div></section>
    ${mobileActif ? '' : `<div class="actions">${reseau}</div>`}</div>`;
  const resultats = $('#planning-resultats', racine);
  function dessiner() {
    const ancien = $('[data-scroll="planning"]', resultats);
    const gauche = ancien?.scrollLeft ?? null;
    const haut = $('[data-scroll="planning"]', resultats)?.scrollTop || 0;
    const agents = filtrerAgents(etat.agents, filtre, ancre);
    resultats.innerHTML = tableauPlanning(agents, vue, ancre);
    const cadre = $('[data-scroll="planning"]', resultats);
    if (cadre) {
      const piste = $('.frise.horizontal', cadre);
      cadre.scrollLeft = gauche ?? (mobileActif && vue === 'jour' && piste ? piste.clientWidth / 4 : 0);
      cadre.scrollTop = haut;
    }
    brancherPistes(resultats, () => {
      dessiner();
      afficherActualisation();
      $('[data-scroll="planning"]', resultats)?.focus({preventScroll: true});
    });
    for (const cellule of $$('[data-mois-jour]', resultats)) cellule.onclick = () => detailMois(cellule, contexte);
    return agents.length;
  }
  brancherRecherche(racine, filtre, dessiner, {compact: mobileActif});
  brancherDates(racine, contexte, vue, false);
  brancherInfos(racine, () => {
    dessiner();
    afficherActualisation();
    $('[data-scroll="planning"]', resultats)?.focus({preventScroll: true});
  });
  function afficherActualisation() {
    $('#heure-planning', racine).innerHTML = `<time title="Dernière actualisation à ${heureActualisation()}">${heureActualisation()}</time>`;
    const avertissement = $('#actualisation-planning', racine);
    avertissement.hidden = !etat.horsLigne;
    avertissement.innerHTML = etat.horsLigne
      ? message('attention', 'Données anciennes · connexion indisponible', 'Dernière actualisation à ' + heureActualisation() + '.') : '';
  }
  afficherActualisation();
  $('[data-action="actualiser"]', racine).onclick = () => {
    if (etat.horsLigne) {
      annoncer('Connexion indisponible. Les données affichées sont anciennes.');
      return;
    }
    etat.actualisation = new Date();
    afficherActualisation();
    toast('Planning actualisé.');
  };
  $('[data-action="reseau"]', racine).onclick = () => {
    etat.horsLigne = !etat.horsLigne;
    if (!etat.horsLigne) etat.actualisation = new Date();
    contexte.render({conserver: true, focus: '[data-action="reseau"]'});
  };
}
