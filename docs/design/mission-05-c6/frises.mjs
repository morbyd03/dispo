import {heure, heureComplete, semaine, statuts} from './frises-donnees.mjs';
import {lireValeurs, scenarios} from './frises-reglages.mjs';
import {contextes, scenarios as scenariosCommandes} from './commandes-reglages.mjs';

const parametres = new URLSearchParams(location.search);
const variante = ['actuel', 'b08', 'proposition'].includes(parametres.get('style')) ? parametres.get('style') : 'actuel';
// L'espace 02 réutilise la frise validée dans un habillage complet.
const espaceCommandes = parametres.get('espace') === 'commandes';
const scenarioCommandes = Object.hasOwn(scenariosCommandes, parametres.get('scenario')) ? parametres.get('scenario') : 'lecture';
const scenario = espaceCommandes ? contextes[scenarioCommandes].donnees :
    Object.hasOwn(scenarios, parametres.get('scenario')) ? parametres.get('scenario') : 'edition';
const b08 = variante === 'b08';
const sombre = parametres.get('theme') === 'dark';
const edition = !b08 && scenario !== 'lecture';
const racine = document.querySelector('#frises');
const domaine = location.origin;
const donnees = semaine(scenario);
const segments = new Map(donnees.jours.flatMap((jour, index) => jour.segments.map((segment) => [segment.id, {...segment, index}])));
const semaineInitiale = new Map([...segments].map(([id, segment]) => [id, {...segment}]));
let indexSelectionne = donnees.jourSelectionne;
let selection = edition ? donnees.segmentSelectionne : null;
let repere;
let glissement;

const calendrierCSS = '../../../app/planning/static/planning/css/';
const feuilles = b08 ? ['../mission-04-sexies-b/galerie.css'] :
    ['theme.css', 'navigation.css', 'composants.css', 'frise_civile.css', 'calendrier_personnel.css', 'editeur_hebdomadaire.css'].map((nom) => calendrierCSS + nom);
const chargement = Promise.all([...feuilles, 'frises.css', ...(espaceCommandes ? ['commandes.css'] : [])].map((href) => new Promise((ok, echec) => {
    const lien = document.createElement('link');
    lien.rel = 'stylesheet';
    lien.href = href;
    lien.addEventListener('load', ok, {once: true});
    lien.addEventListener('error', () => echec(new Error(`Feuille de styles indisponible · ${href}`)), {once: true});
    document.head.append(lien);
})));
document.documentElement.dataset.theme = b08 ? (sombre ? 'sombre' : 'clair') : (sombre ? 'dark' : 'light');
document.documentElement.dataset.variante = variante;
if (espaceCommandes) document.documentElement.dataset.espace = 'commandes';
document.body.className = b08 ? '' : 'dispo-authentifie dispo-calendrier-personnel';

const format = (options) => new Intl.DateTimeFormat('fr-FR', {timeZone: 'UTC', ...options});
const dateCourte = format({day: 'numeric', month: 'short'});
const dateLongue = format({day: 'numeric', month: 'long', year: 'numeric'});
const nomJour = format({weekday: 'long'});
const nomCourt = format({weekday: 'short'});
const moisCourt = format({month: 'short'});
const dateDe = (jour) => new Date(`${jour.date}T12:00:00Z`);
const premier = dateCourte.format(dateDe(donnees.jours[0]));
const dernier = dateLongue.format(dateDe(donnees.jours.at(-1)));
const periode = `${premier} – ${dernier}`;

const pct = (minutes) => `${minutes * 100 / 1440}%`;
const position = (debut, fin) => `--gauche:${pct(debut)};--largeur:${pct(fin - debut)};--depart:${pct(debut)};--duree:${pct(fin - debut)}`;
const sansDeclaration = variante === 'actuel' ? 'Non renseigné' : 'Non déclaré';
function etiquette(segment) {
    return `${statuts[segment.statut].titre} · ${heureComplete(segment)}${segment.provisoire ? ' · Modification provisoire' : ''}`;
}

function repereDate(jour, index) {
    const date = dateDe(jour);
    const aujourd = index === donnees.courant;
    const mentions = `${aujourd ? '<small>Aujourd’hui</small>' : ''}${jour.conflit ? '<small data-editeur-conflit-jour>Conflit</small>' : ''}
        ${jour.zone ? `<small class="frise-duree">${jour.heures} h · ${jour.zone.titre}${jour.heures === 25 ? '<span>1ʳᵉ en haut · 2ᵉ en bas</span>' : ''}</small>` : ''}`;
    const court = `${nomCourt.format(date)} ${date.getUTCDate()}`;
    if (b08) {
        return `<div class="day-caption" ${aujourd ? 'aria-current="date"' : ''}><strong>${court}</strong>
            ${aujourd ? '' : `<small>${moisCourt.format(date)}</small>`}${mentions}</div>`;
    }
    const titre = `<span class="jour-long">${nomJour.format(date)}</span><span class="jour-court">${court}</span>
        <time datetime="${jour.date}"><span class="jour-numero">${date.getUTCDate()} </span>${moisCourt.format(date)}</time>`;
    return `<h2 class="frise-date" id="date-${index}" ${aujourd ? 'aria-current="date"' : ''}>
        ${edition ? `<button type="button" class="frise-choix-jour" data-editeur-choix-jour="${index}" aria-pressed="false">${titre}</button>` : titre}
        ${mentions}<small class="frise-ancre${variante === 'proposition' ? ' calendrier-lecteur' : ''}" hidden>Date sélectionnée</small></h2>`;
}

function fragment(segment, jour, index) {
    const {couleur, texte} = statuts[segment.statut];
    const frontiere = jour.segments[index - 1]?.fin === segment.debut && !segment.niveau;
    const occurrence = segment.niveau ? ` frise-occurrence-${segment.niveau}` : '';
    const style = `${position(segment.debut, segment.fin)};--couleur-statut:${couleur};--texte-statut:${texte};--stat:${couleur};--stat-texte:${texte}`;
    const attributs = `data-segment="${segment.id}" data-statut="${segment.statut}" style="${style}" aria-label="${etiquette(segment)}"
        ${segment.niveau ? `data-occurrence="${segment.niveau}"` : ''} ${segment.provisoire ? 'data-editeur-provisoire' : ''}`;
    if (b08) {
        return `<button type="button" class="creneau${segment.fin - segment.debut < 63 ? ' court' : ''}${occurrence}${frontiere ? ' fragment-contigu' : ''}"
            ${attributs} title="${etiquette(segment)}"><span>${segment.statut}</span><small>${heure(segment.debut)}–${heure(segment.fin)}</small></button>`;
    }
    const balise = edition ? 'a' : 'span';
    return `<${balise} class="frise-segment${occurrence}${frontiere ? ' frise-frontiere' : ''}" ${attributs}
        ${edition ? 'href="#panneau" data-editeur-fragment' : 'tabindex="0" role="img"'}>
        <span class="frise-texte" aria-hidden="true"><strong>${segment.statut}</strong><span>${heure(segment.debut)}–${heure(segment.fin)}</span></span>
        ${edition ? '<span class="editeur-poignee editeur-poignee-debut" data-poignee="debut" aria-hidden="true"></span><span class="editeur-zone-deplacement" data-poignee="deplacement" aria-hidden="true"></span><span class="editeur-poignee editeur-poignee-fin" data-poignee="fin" aria-hidden="true"></span>' : ''}</${balise}>`;
}

function ligne(jour, index) {
    const segmentsJour = jour.segments.map((segment, positionSegment) => fragment(segment, jour, positionSegment)).join('');
    const attribution = jour.segments.length ? '' : `<p class="frise-etat etat-vide">${sansDeclaration}</p>`;
    const zone = jour.zone ? `<span class="frise-zone frise-${jour.zone.type}" style="${position(jour.zone.debut, jour.zone.fin)}"
        title="${jour.zone.titre} · 02:00–03:00" aria-label="${jour.zone.titre} · 02:00–03:00" role="img">${jour.zone.type === 'saut' ? 'Saut' : ''}</span>` : '';
    const estCourant = index === donnees.courant;
    const jourPasse = index < donnees.courant;
    const maintenant = estCourant ? `<span class="frise-heure-actuelle" style="--position-maintenant:${pct(donnees.maintenant)}" role="img"
        aria-label="Heure actuelle fictive · ${heure(donnees.maintenant)}" title="${heure(donnees.maintenant)}"></span>` : '';
    if (b08) {
        const repere = estCourant ? 'today' : jourPasse ? 'passe' : index > 4 ? 'weekend' : '';
        return `<section class="personal-row ${repere}" data-jour="${jour.date}" data-heures="${jour.heures}">${repereDate(jour, index)}
            <div class="frise ${repere}${jour.zone ? ' piste-transition' : ''}">
            ${estCourant || jourPasse ? `<i class="partie-passee" style="--passe:${estCourant ? pct(donnees.maintenant) : '100%'}" aria-hidden="true"></i>` : ''}
            ${attribution}${zone}${segmentsJour}</div></section>`;
    }
    return `<section class="frise-jour${estCourant ? ' frise-aujourdhui' : jourPasse ? ' frise-passee' : ''}${index > 4 ? ' frise-weekend' : ''}${jour.zone ? ' jour-transition' : ''}${jour.zone?.type === 'repetition' ? ' frise-jour-repetition' : ''}"
        data-jour="${jour.date}" data-heures="${jour.heures}" aria-labelledby="date-${index}" ${jour.conflit ? 'data-editeur-conflit' : ''}>
        ${repereDate(jour, index)}<div class="frise-piste frise-vide" data-piste="${index}">${attribution}${zone}
        ${variante === 'proposition' ? '<div class="intervalles-non-declares" aria-hidden="true"></div>' : ''}<div class="frise-disponibilites">${segmentsJour}</div>
        ${edition ? '<span class="frise-heure-cliquee" hidden aria-hidden="true"><span></span></span>' : ''}${maintenant}</div></section>`;
}

function axe() {
    const graduations = Array.from({length: 13}, (_, index) => {
        const h = index * 2;
        return `<span class="${h % 4 ? 'frise-heure-paire' : 'frise-heure-repere'}" style="--heure:${h};--pos:${pct(h * 60)}">${String(h).padStart(2, '0')}h</span>`;
    }).join('');
    return b08 ? `<div class="personal-row cal-hour-row" aria-hidden="true"><div class="day-caption">Jour</div><div class="axes">${graduations}</div></div>` :
        `<div class="frise-axe" aria-hidden="true"><span>Heure locale</span><div class="frise-heures">${graduations}</div></div>`;
}

function legende() {
    return Object.entries(statuts).map(([code, {titre, couleur}]) =>
        `<span class="calendrier-legende-statut"><i class="frise-echantillon" style="--couleur-statut:${couleur}" aria-hidden="true"></i> <strong>${code}</strong> ${titre}</span>`).join('') +
        `<span class="calendrier-legende-statut">${sansDeclaration}</span>` +
        (scenario === 'hiver' ? '<span>Heure répétée · deux niveaux</span>' : scenario === 'ete' ? '<span>Heure inexistante · motif orange</span>' : '');
}

function panneau() {
    return `<div class="editeur-hebdomadaire" data-editeur-hebdomadaire>
        <section class="dispo-surface editeur-panneau" id="panneau" aria-label="Éditeur hebdomadaire fictif">
          <div class="editeur-commandes">
            <button type="button" class="dispo-bouton dispo-bouton-principal" disabled>Ajouter un créneau</button>
            <button type="button" class="dispo-bouton" disabled>Insérer à l’heure cliquée</button>
            <button type="button" class="dispo-bouton" disabled>Supprimer</button>
            <p class="editeur-selection" id="selection" role="status"></p>
          </div>
          <div class="editeur-champs" id="bornes">
            ${['debut', 'fin'].map((borne) => `<div class="editeur-borne"><label for="${borne}">${borne === 'debut' ? 'Début' : 'Fin'}</label>
            <input id="${borne}" type="text" inputmode="numeric" maxlength="5" data-borne="${borne}">
            <input type="range" min="0" max="1440" step="5" data-curseur="${borne}" aria-label="${borne === 'debut' ? 'Curseur de début' : 'Curseur de fin'}"></div>`).join('')}
            <div class="editeur-statut"><h3>Statut</h3><div class="editeur-statuts" role="group" aria-label="Statut du créneau fictif">
            ${Object.entries(statuts).map(([code, {titre, couleur, texte}]) => `<button type="button" class="editeur-choix-statut" data-choix-statut="${code}"
                aria-label="${titre}" aria-pressed="false" style="--couleur-statut:${couleur};--texte-statut:${texte}"><span>${code}</span></button>`).join('')}
            </div></div>
          </div>
          ${scenario === 'conflit' ? '<p class="dispo-message dispo-ton-alerte" role="status">Conflit fictif · la journée du vendredi a été modifiée ailleurs.</p>' : ''}
          <p class="editeur-repli"><span>Déclarer avec le formulaire · Copier une journée</span></p>
        </section></div>`;
}

const semaineHTML = b08 ? `<section class="personal-week" aria-label="Semaine fictive">${axe()}${donnees.jours.map(ligne).join('')}</section>` :
    `<section class="dispo-surface calendrier-semaine frise-horizontale" aria-label="Semaine fictive du ${periode}">${axe()}
        <div class="frise-jours">${donnees.jours.map(ligne).join('')}</div></section>`;
const actionsHTML = edition ? `<div class="dispo-surface editeur-actions" role="group" aria-label="Actions de démonstration">
        <button type="button" class="dispo-bouton" disabled>Annuler l’action</button><button type="button" class="dispo-bouton" disabled>Rétablir</button>
        <output class="editeur-compteur" id="compteur"></output><button type="button" class="dispo-bouton" id="effacer-essai">Réinitialiser l’essai</button>
        <button type="button" class="dispo-bouton dispo-bouton-principal" disabled>Enregistrer</button></div>` : '';

// G8 : la proposition C6 ne comporte plus de légende ni de bouton Légende.
const cadre = b08 ? `<div class="section-head"><h1>Mes disponibilités</h1><span class="btn primaire">Déclarer</span></div>
    <div class="card cal-card"><div class="cal-controls"><div class="period-nav"><span class="btn secondaire">‹</span>
    <span class="period-date"><strong>${periode}</strong></span><span class="btn secondaire">›</span><span class="btn secondaire compact">Aujourd’hui</span></div></div>
    ${semaineHTML}
    <details class="legend"><summary>Légende</summary><div class="calendrier-legende">${legende()}</div></details></div>` :
    `<div class="calendrier-outils"><div class="calendrier-commandes calendrier-commandes-principales" aria-hidden="true">
    <span class="dispo-bouton">Aujourd’hui</span><span class="dispo-bouton">‹</span>
    <span class="calendrier-periode-semaine"><strong>${periode}</strong><span>Semaine personnelle</span></span><span class="dispo-bouton">›</span>
    <span class="dispo-bouton">Date</span><span class="dispo-bouton">Semaine</span><span class="dispo-bouton">Mois</span>${edition ? '<span class="dispo-bouton dispo-bouton-principal">+</span>' : ''}</div>
    ${variante === 'proposition' ? '' : `<div class="calendrier-legende">${legende()}<span class="dispo-bouton temoin-legende" aria-hidden="true">Légende</span></div>`}</div>
    <div class="calendrier-espace-editeur"><div class="calendrier-disposition${edition ? ' calendrier-disposition-editeur' : ''}">
    <div class="calendrier-contenu">${semaineHTML}</div></div>${edition ? panneau() : ''}</div>
    ${actionsHTML}`;

const habillage = espaceCommandes ? await import('./commandes.mjs') : null;
racine.innerHTML = habillage ? habillage.habiller({variante, scenario: scenarioCommandes, donnees, periode, semaine: semaineHTML,
    panneau: edition ? panneau() : '', actions: actionsHTML, legende: legende()}) :
    `<aside class="${b08 ? 'sidebar' : 'dispo-sidebar'} navigation-temoin" aria-hidden="true"><strong>diSPo</strong><small>Quotidien</small><span>Mes disponibilités</span></aside>
    <div class="colonne-temoin"><header class="${b08 ? 'topbar' : 'dispo-entete'} entete-temoin"><strong>Mes disponibilités</strong><span>${scenarios[scenario]} · Europe/Paris</span></header>
    <main class="${b08 ? 'frises-b08' : 'dispo-page dispo-operationnel calendrier-personnel calendrier-avec-semaine'}" aria-label="Frises PC · ${periode}">${cadre}</main></div>`;

const pret = habillage?.activer({variante, racine});
const pistes = [...racine.querySelectorAll('[data-piste]')];
const elements = new Map([...racine.querySelectorAll('[data-segment]')].map((element) => [element.dataset.segment, element]));

function selectionner() {
    for (const [index, piste] of pistes.entries()) {
        const ligne = piste.closest('.frise-jour');
        const choisie = index === indexSelectionne;
        if (variante === 'proposition') ligne.toggleAttribute('data-jour-selectionne', choisie);
        else ligne.classList.toggle('frise-selectionnee', choisie);
        ligne.querySelector('.frise-ancre').hidden = !choisie || index === donnees.courant;
        ligne.querySelector('[data-editeur-choix-jour]')?.setAttribute('aria-pressed', String(choisie));
        const marque = piste.querySelector('.frise-heure-cliquee');
        if (marque) {
            marque.hidden = index !== repere?.index;
            if (!marque.hidden) {
                marque.style.setProperty('--position-clic', pct(repere.minute));
                marque.toggleAttribute('data-pres-fin', repere.minute >= 1380);
                marque.dataset.occurrence = repere.occurrence ?? '';
                marque.firstElementChild.textContent = libelleRepere(repere);
            }
        }
    }
    if (!edition) return;
    for (const [id, element] of elements) {
        const choisi = id === selection;
        element.toggleAttribute('data-editeur-selectionne', choisi);
        if (choisi) element.setAttribute('aria-current', 'true');
        else element.removeAttribute('aria-current');
        const ajustable = choisi && editable(segments.get(id));
        for (const attribut of ['debut', 'fin']) element.toggleAttribute(`data-editeur-bord-${attribut}`, ajustable);
        element.toggleAttribute('data-editeur-futur', ajustable);
    }
    actualiserPanneau();
}

function editable(segment) {
    return segment && segment.index >= donnees.courant && segment.decalage === undefined &&
        (segment.index !== donnees.courant || segment.debut >= donnees.maintenant) && !donnees.jours[segment.index].conflit;
}

function actualiserPanneau() {
    const segment = segments.get(selection);
    racine.querySelector('#bornes').hidden = !segment;
    const date = dateLongue.format(dateDe(donnees.jours[indexSelectionne]));
    racine.querySelector('#selection').textContent = segment ? `${date} · ${etiquette(segment)}` : `${date}${repere ? ` · Repère ${libelleRepere(repere)}` : ''}`;
    if (segment) {
        for (const cle of ['debut', 'fin']) {
            const texte = racine.querySelector(`[data-borne="${cle}"]`);
            texte.value = heure(segment[cle]);
            texte.readOnly = !editable(segment);
            const curseur = racine.querySelector(`[data-curseur="${cle}"]`);
            curseur.value = segment[cle];
            curseur.disabled = !editable(segment);
        }
        for (const bouton of racine.querySelectorAll('[data-choix-statut]')) {
            bouton.setAttribute('aria-pressed', String(bouton.dataset.choixStatut === segment.statut));
            bouton.disabled = !editable(segment);
        }
    }
    const nombre = [...segments.values()].filter((item) => item.provisoire).length;
    racine.querySelector('#compteur').textContent = `${nombre} modification${nombre > 1 ? 's' : ''} fictive${nombre > 1 ? 's' : ''}`;
}

function dessinerIntervalles(index) {
    const support = pistes[index].querySelector('.intervalles-non-declares');
    if (!support) return;
    const plages = [...segments.values()].filter((item) => item.index === index);
    if (donnees.jours[index].zone) plages.push(donnees.jours[index].zone);
    plages.sort((a, b) => a.debut - b.debut);
    let finPrecedente = 0;
    support.innerHTML = [...plages, {debut: 1440, fin: 1440}].map(({debut, fin}) => {
        const lacune = debut > finPrecedente ? `<i style="${position(finPrecedente, debut)}"></i>` : '';
        finPrecedente = Math.max(fin, finPrecedente);
        return lacune;
    }).join('');
}

function avertirProjection() {
    racine.querySelector('.calendrier-semaine')?.dispatchEvent(new Event('calendrier:projection', {bubbles: true}));
}

function afficherSegment(segment) {
    const element = elements.get(segment.id);
    element.style.setProperty('--gauche', pct(segment.debut));
    element.style.setProperty('--largeur', pct(segment.fin - segment.debut));
    element.style.setProperty('--couleur-statut', statuts[segment.statut].couleur);
    element.style.setProperty('--texte-statut', statuts[segment.statut].texte);
    element.dataset.statut = segment.statut;
    element.setAttribute('aria-label', etiquette(segment));
    element.toggleAttribute('data-editeur-provisoire', Boolean(segment.provisoire));
    element.querySelector('.frise-texte strong').textContent = segment.statut;
    element.querySelector('.frise-texte > span').textContent = `${heure(segment.debut)}–${heure(segment.fin)}`;
    dessinerIntervalles(segment.index);
    actualiserPanneau();
}

function modifier(segment, modifications) {
    Object.assign(segment, modifications);
    const initial = semaineInitiale.get(segment.id);
    segment.provisoire = initial.provisoire || ['debut', 'fin', 'statut'].some((cle) => initial[cle] !== segment[cle]);
    afficherSegment(segment);
    avertirProjection();
}

function limites(segment) {
    const bornes = {min: segment.index === donnees.courant ? donnees.maintenant : 0, max: 1440};
    for (const voisin of segments.values()) {
        if (voisin.index !== segment.index || voisin.id === segment.id) continue;
        if (voisin.fin <= segment.debut) bornes.min = Math.max(bornes.min, voisin.fin);
        if (voisin.debut >= segment.fin) bornes.max = Math.min(bornes.max, voisin.debut);
    }
    return bornes;
}

const borner = (valeur, min, max) => Math.min(max, Math.max(min, valeur));
function ajusterBorne(segment, cle, valeur) {
    const {min, max} = limites(segment);
    modifier(segment, {[cle]: cle === 'debut' ? borner(valeur, min, segment.fin - 5) : borner(valeur, segment.debut + 5, max)});
}

function deplacerGlissement(evenement) {
    if (evenement.pointerId !== glissement?.pointeur) return;
    const {segment, mode, origine, largeur, debut, fin} = glissement;
    const delta = Math.round(((evenement.clientX - origine) / largeur * 1440) / 5) * 5;
    const {min, max} = limites(segment);
    if (mode === 'deplacement') {
        const debutAjuste = borner(debut + delta, min, max - fin + debut);
        modifier(segment, {debut: debutAjuste, fin: debutAjuste + fin - debut});
    } else ajusterBorne(segment, mode, (mode === 'debut' ? debut : fin) + delta);
}

function mesurerRepere(piste, evenement, index) {
    const cadre = piste.getBoundingClientRect();
    const minute = Math.floor((evenement.clientX - cadre.left) / cadre.width * 1440);
    if (!(minute >= 0 && minute < 1440)) return undefined;
    const zone = donnees.jours[index].zone;
    const dansZone = zone && minute >= zone.debut && minute < zone.fin;
    if (dansZone && zone.type === 'saut') return undefined;
    const occurrence = dansZone ? (evenement.clientY < cadre.top + cadre.height / 2 ? 1 : 2) : null;
    return {index, minute, occurrence};
}

function libelleRepere({minute, occurrence}) {
    return `${heure(minute)}${occurrence ? ` (${occurrence === 1 ? '1ʳᵉ' : '2ᵉ'})` : ''}`;
}

function appliquerReglages(source) {
    const valeurs = lireValeurs(source);
    const racineCSS = document.documentElement;
    const frise = racine.querySelector('.frise-horizontale');
    const dimensions = {ligne: 'ligne', creneau: 'creneau', marge: 'espace-creneau', arrondi: 'arrondi'};
    for (const [cle, nom] of Object.entries(dimensions)) frise.style.setProperty(`--frise-${nom}`, `${valeurs[cle]}px`);
    for (const cle of ['hauteur', 'fond', 'grille', 'courant', 'contour']) racineCSS.dataset[cle] = valeurs[cle];
    racineCSS.dataset.formatJour = valeurs.jour;
    avertirProjection();
}

if (variante === 'proposition') {
    appliquerReglages(Object.fromEntries(parametres));
    addEventListener('message', (evenement) => {
        if (evenement.source === parent && evenement.origin === domaine && evenement.data?.type === 'reglages-frises') {
            appliquerReglages(evenement.data.valeurs);
        }
    });
    pistes.forEach((_, index) => dessinerIntervalles(index));
}

if (!b08) selectionner();

if (edition) {
    racine.addEventListener('click', (evenement) => {
        const fragment = evenement.target.closest('[data-segment]');
        const jour = evenement.target.closest('[data-editeur-choix-jour]');
        const piste = evenement.target.closest('[data-piste]');
        const choix = evenement.target.closest('[data-choix-statut]');
        if (fragment) {
            evenement.preventDefault();
            selection = fragment.dataset.segment;
            indexSelectionne = segments.get(selection).index;
            repere = undefined;
            fragment.focus({preventScroll: true});
            selectionner();
            fragment.dispatchEvent(new Event('calendrier:fragment-selectionne', {bubbles: true}));
        } else if (jour || piste) {
            indexSelectionne = Number(jour ? jour.dataset.editeurChoixJour : piste.dataset.piste);
            repere = piste ? mesurerRepere(piste, evenement, indexSelectionne) : undefined;
            selection = null;
            selectionner();
        } else if (choix && editable(segments.get(selection))) {
            modifier(segments.get(selection), {statut: choix.dataset.choixStatut});
        }
    });
    racine.addEventListener('pointerdown', (evenement) => {
        const mode = evenement.target.closest('[data-poignee]')?.dataset.poignee;
        const element = evenement.target.closest('[data-segment]');
        const segment = segments.get(element?.dataset.segment);
        if (evenement.button !== 0 || !mode || !editable(segment)) return;
        evenement.preventDefault();
        racine.setPointerCapture(evenement.pointerId);
        glissement = {mode, segment, pointeur: evenement.pointerId, origine: evenement.clientX,
            largeur: pistes[segment.index].clientWidth, debut: segment.debut, fin: segment.fin};
    });
    racine.addEventListener('pointermove', deplacerGlissement);
    racine.addEventListener('lostpointercapture', () => { glissement = undefined; });
    racine.addEventListener('change', (evenement) => {
        const {borne, curseur} = evenement.target.dataset;
        const segment = segments.get(selection);
        if (!(borne || curseur) || !editable(segment)) return;
        const horaire = evenement.target.value.match(/^([01]\d|2[0-4]):([0-5]\d)$/);
        const minutes = curseur ? Number(evenement.target.value) : horaire && Number(horaire[1]) * 60 + Number(horaire[2]);
        if (minutes === null || minutes > 1440) actualiserPanneau();
        else ajusterBorne(segment, borne || curseur, minutes);
    });
    racine.querySelector('#effacer-essai').addEventListener('click', () => {
        for (const [id, initial] of semaineInitiale) {
            const segment = segments.get(id);
            if (segment.index !== initial.index || !editable(segment)) continue;
            Object.assign(segment, initial);
            afficherSegment(segment);
        }
        indexSelectionne = donnees.jourSelectionne;
        selection = donnees.segmentSelectionne;
        repere = undefined;
        selectionner();
        avertirProjection();
    });
}

try {
    await chargement;
    await pret;
    document.body.hidden = false;
    if (!b08) {
        const script = document.createElement('script');
        script.src = '../../../app/planning/static/planning/js/frise_civile.js';
        document.head.append(script);
    }
} catch (erreur) {
    racine.textContent = erreur.message;
    document.body.hidden = false;
}
