// Espace 03 · calendriers mobiles. Trois rendus :
// - actuel : reproduction statique des gabarits mobiles de l'application, avec ses feuilles ;
// - b08 : la galerie B08 originale, ouverte sur « Mes disponibilités » ;
// - proposition : maquette interactive C6 (G7, G16, G8 appliqué, C6-O03, C6-O04, G17).
import {agents, aujourdhui, dateSelectionnee, decaler, ecartJours, formatHeure, heure, heuresCiviles, journee,
    lundi, maintenant, semaineISO, statuts, utc} from './mobiles-donnees.mjs';
import {contextes, destinationsVues, lireDestinations, lireValeurs, scenarios} from './mobiles-reglages.mjs';
import {miniCalendrier, ouvrirSelecteur} from './selecteur-roues.mjs';

const parametres = new URLSearchParams(location.search);
const variante = ['actuel', 'b08', 'proposition'].includes(parametres.get('style')) ? parametres.get('style') : 'actuel';
const scenario = Object.hasOwn(scenarios, parametres.get('scenario')) ? parametres.get('scenario') : 'semaine';
const contexte = contextes[scenario];
const sombre = parametres.get('theme') === 'dark';
const app = '../../../app/planning/static/planning/';
const racine = document.querySelector('#mobiles');

const format = (options) => new Intl.DateTimeFormat('fr-FR', {timeZone: 'UTC', ...options});
const dateLongue = format({weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'});
const jourMois = format({weekday: 'short', day: 'numeric', month: 'short'});
const jourMoisAnnee = format({weekday: 'short', day: 'numeric', month: 'short', year: 'numeric'});
const moisAnnee = format({month: 'long', year: 'numeric'});
const moisCourt = format({month: 'short'});
const nomCourt = format({weekday: 'short'});
const majuscule = (texte) => texte.charAt(0).toUpperCase() + texte.slice(1);
const pct = (minutes, total = 1440) => `${minutes * 100 / total}%`;
const icone = (nom) => `<svg class="dispo-icone" aria-hidden="true" focusable="false"><use href="${app}vendor/lucide/lucide.svg#${nom}"></use></svg>`;
const centre = 'Centre de secours de Valmont';
const agentCible = agents.find((item) => item.id === 'martin');
const ancreScenario = contexte.transition ? '2026-10-25' : dateSelectionnee;

// B08 : la galerie originale, sans modification ; seul son thème est aligné sur la galerie C6.
if (variante === 'b08') {
    try { localStorage.setItem('dispo-sexies-b:theme', JSON.stringify(sombre ? 'sombre' : 'clair')); } catch { /* thème système */ }
    location.replace('../mission-04-sexies-b/index.html#dispos');
}

function charger(feuilles) {
    return Promise.all(feuilles.map((href) => new Promise((ok, echec) => {
        const lien = document.createElement('link');
        lien.rel = 'stylesheet';
        lien.href = href;
        lien.addEventListener('load', ok, {once: true});
        lien.addEventListener('error', () => echec(new Error(`Feuille de styles indisponible · ${href}`)), {once: true});
        document.head.append(lien);
    })));
}
function script(src) {
    return new Promise((ok, echec) => {
        const element = document.createElement('script');
        element.src = src;
        element.addEventListener('load', ok, {once: true});
        element.addEventListener('error', () => echec(new Error(`Script indisponible · ${src}`)), {once: true});
        document.head.append(element);
    });
}

const feuillesApp = ['theme.css', 'navigation.css', 'composants.css', 'calendrier_personnel.css', 'calendrier_personnel_mobile.css',
    'mini_calendrier.css', 'declaration_disponibilite.css'].map((nom) => `${app}css/${nom}`);
document.documentElement.dataset.theme = sombre ? 'dark' : 'light';
document.documentElement.dataset.variante = variante;
document.documentElement.lang = 'fr';

// ---------------------------------------------------------------------------
// Mesures discrètes, affichées par la galerie hors du rendu simulé.
function envoyer(message) {
    if (parent !== window) parent.postMessage(message, location.origin);
}
function mesurer() {
    const calendrier = document.querySelector('[data-mesure="calendrier"]');
    const hauteur = calendrier ? Math.round(Math.min(calendrier.getBoundingClientRect().bottom, innerHeight) - Math.max(calendrier.getBoundingClientRect().top, 0)) : null;
    const cibles = [...document.querySelectorAll('[data-mesure="commandes"] :is(a, button, summary), .dispo-barre-mobile a, .m-navigation a')]
        .filter((element) => element.getClientRects().length).map((element) => Math.round(Math.min(element.getBoundingClientRect().width, element.getBoundingClientRect().height)));
    envoyer({type: 'mesures-mobiles', mesures: {cadre: `${innerWidth} × ${innerHeight}`, calendrier: hauteur, cible: cibles.length ? Math.min(...cibles) : null,
        debordement: document.documentElement.scrollWidth > innerWidth}});
}

// ---------------------------------------------------------------------------
// Application actuelle · reproduction statique de mes_disponibilites.html (mobile).
function segmentsActuel(jourIso, agent) {
    const {segments, zone} = journee(jourIso, agent);
    const zoneHTML = zone ? `<span class="frise-zone frise-${zone.type}" role="img" style="--gauche: ${pct(zone.debut)}; --largeur: ${pct(zone.fin - zone.debut)}"
        aria-label="${zone.titre}${zone.type === 'repetition' ? ' · 1ʳᵉ à gauche, 2ᵉ à droite' : ''}"></span>` : '';
    return zoneHTML + `<div class="frise-disponibilites">${segments.map((segment) => {
        const {couleur, texte, titre} = statuts[segment.statut];
        return `<button type="button" data-detail-frise class="frise-segment${segment.niveau ? ` frise-occurrence-${segment.niveau}` : ''}"
            style="--gauche: ${pct(segment.debut)}; --largeur: ${pct(segment.fin - segment.debut)}; --couleur-statut: ${couleur}; --texte-statut: ${texte}"
            aria-label="${segment.statut} · ${titre} · ${dateLongue.format(utc(jourIso))} · ${heure(segment.debut)}–${heure(segment.fin)}">
            <span class="frise-texte" aria-hidden="true"><strong>${segment.statut}</strong> <span>${heure(segment.debut)}–${heure(segment.fin)}</span></span></button>`;
    }).join('')}</div>`;
}
function miniFriseActuel(jourIso, agent) {
    return `<span class="mini-frise-personnelle" aria-hidden="true"><span class="mini-frise-disponibilites">${journee(jourIso, agent).segments.map((segment) =>
        `<span class="mini-frise-segment" style="--gauche: ${pct(segment.debut)}; --largeur: ${pct(segment.fin - segment.debut)}; --couleur-statut: ${statuts[segment.statut].couleur}"></span>`).join('')}</span></span>`;
}
function friseMobileActuel(vue, ancre, agent) {
    const jours = vue === 'jour' ? [ancre] : Array.from({length: 7}, (_, index) => decaler(lundi(ancre), index));
    const bandeau = Array.from({length: 7}, (_, index) => decaler(lundi(ancre), index)).map((jour) =>
        `<a href="#"${jour === ancre ? ' aria-current="date"' : ''}${jour === aujourdhui ? ' class="calendrier-bandeau-aujourd-hui"' : ''} aria-label="${dateLongue.format(utc(jour))}">
        <span class="calendrier-bandeau-nom">${nomCourt.format(utc(jour)).replace('.', '')}</span><time datetime="${jour}">${utc(jour).getUTCDate()}</time>
        ${vue === 'jour' ? miniFriseActuel(jour, agent) : ''}</a>`).join('');
    const zone = journee(ancre, agent).zone;
    return `<section class="calendrier-mobile calendrier-mobile-${vue}" data-calendrier-mobile data-vue="${vue}" data-densite="${vue === 'jour' ? 'detaillee' : 'compacte'}" data-mesure="calendrier">
        <nav class="calendrier-bandeau${vue === 'jour' ? '' : ' frise-mobile-reperes'}" aria-label="Ouvrir une journée">${bandeau}</nav>
        ${vue === 'jour' && zone ? `<p class="frise-mobile-transition">25 h · ${zone.titre} · 1ʳᵉ à gauche, 2ᵉ à droite</p>` : ''}
        <div class="frise-mobile-defilement" data-frise-mobile tabindex="0" role="region" aria-label="Axe vertical des heures"><div class="frise-mobile-grille">
        <div class="frise-mobile-heures" aria-hidden="true">${Array.from({length: 25}, (_, h) => `<span style="--heure: ${h}"${h % 2 ? '' : ' class="frise-heure-paire"'}>${String(h).padStart(2, '0')}h</span>`).join('')}</div>
        ${jours.map((jour) => {
            const index = (utc(jour).getUTCDay() + 6) % 7;
            const classes = ['frise-mobile-piste', jour === aujourdhui ? 'frise-aujourdhui' : jour < aujourdhui ? 'frise-passee' : '',
                jour === ancre ? 'frise-mobile-active' : '', index >= 5 ? 'frise-mobile-weekend' : '', 'frise-vide'].filter(Boolean).join(' ');
            return `<div class="${classes}"${jour === aujourdhui ? ` style="--minute-courante: ${maintenant}"` : ''}>${segmentsActuel(jour, agent)}</div>`;
        }).join('')}</div></div></section>`;
}
function moisActuel(ancre, agent, declarer) {
    const premier = `${ancre.slice(0, 8)}01`;
    const lignes = [];
    for (let debut = lundi(premier); debut.slice(0, 7) <= ancre.slice(0, 7); debut = decaler(debut, 7)) {
        lignes.push(`<div class="calendrier-mois-ligne" role="row"><div class="calendrier-mois-semaine" role="rowheader"><a href="#">${semaineISO(debut).numero}</a></div>
            ${Array.from({length: 7}, (_, index) => {
                const jour = decaler(debut, index);
                const classes = ['calendrier-mois-jour', jour.slice(0, 7) !== ancre.slice(0, 7) && 'calendrier-mois-hors', index >= 5 && 'calendrier-mois-weekend',
                    jour < aujourdhui && 'calendrier-mois-passe', jour === aujourdhui && 'calendrier-mois-aujourdhui', jour === ancre && 'calendrier-mois-selection'].filter(Boolean).join(' ');
                return `<div role="cell" class="${classes}"><span class="calendrier-lecteur">${dateLongue.format(utc(jour))}</span>
                    <a class="calendrier-mois-lien calendrier-mois-lien-mobile" href="#" aria-label="${dateLongue.format(utc(jour))}"></a>
                    <time datetime="${jour}" aria-hidden="true">${utc(jour).getUTCDate()}</time>${miniFriseActuel(jour, agent)}
                    <div class="calendrier-mois-heures" aria-hidden="true"><span>00h</span><span>12h</span><span>24h</span></div></div>`;
            }).join('')}</div>`);
    }
    return `<section class="dispo-surface calendrier-mois" aria-label="Calendrier de ${moisAnnee.format(utc(ancre))}" tabindex="0" data-mesure="calendrier">
        <div class="calendrier-mois-grille" role="table"><div class="calendrier-mois-ligne calendrier-mois-entete" role="row">
        ${['Sem.', 'Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim'].map((texte) => `<span role="columnheader">${texte}</span>`).join('')}</div>${lignes.join('')}</div>
        ${declarer ? `<div class="calendrier-declaration-mois">${declarer}</div>` : ''}</section>`;
}
// _commandes_calendrier_mobile.html, légende et détail des créneaux compris (référence d'origine).
function optionsActuel(vue, ancre, agent, ouvert, copier) {
    const jours = vue === 'jour' ? [ancre] : Array.from({length: 7}, (_, index) => decaler(lundi(ancre), index));
    const details = jours.map((jour) => {
        const segments = journee(jour, agent).segments;
        return segments.length ? `<p><strong>${majuscule(format({weekday: 'long', day: 'numeric', month: 'short'}).format(utc(jour)))}</strong></p><ul>${segments.map((segment) =>
            `<li><a href="#">${segment.statut} · ${statuts[segment.statut].titre} · ${heure(segment.debut)}–${heure(segment.fin)}</a></li>`).join('')}</ul>` : '';
    }).join('');
    return `<details class="calendrier-options"${ouvert ? ' open' : ''}><summary class="dispo-bouton" aria-label="Options du calendrier" title="Options du calendrier">${icone('ellipsis')}</summary>
        <div class="dispo-surface calendrier-menu calendrier-menu-mobile"><div class="calendrier-options-navigation">
        <a class="dispo-bouton" href="#">Aujourd’hui</a><button type="button" class="dispo-bouton">Choisir une date</button>
        <nav aria-label="Vues du calendrier">${['Jour', 'Semaine', 'Mois'].map((libelle) => `<a class="dispo-bouton" href="#"${libelle.toLowerCase() === vue ? ' aria-current="page"' : ''}>${libelle}</a>`).join('')}</nav>
        ${vue === 'mois' ? '' : `<button type="button" class="dispo-bouton" data-basculer-densite>${vue === 'jour' ? 'Affichage compact' : 'Affichage détaillé'}</button>`}</div>
        ${copier ? `<a class="dispo-bouton calendrier-options-copie" href="#">${icone('copy')} Copier une journée</a>` : ''}
        <details class="calendrier-details-mobile"><summary>Détail des créneaux</summary>${details || '<p class="calendrier-details-vides">Aucune déclaration accessible.</p>'}</details>
        <details class="calendrier-options-legende"><summary>Légende</summary>${Object.entries(statuts).map(([code, {titre, couleur}]) =>
            `<p><span class="frise-echantillon" style="--couleur-statut: ${couleur}"></span> ${code} · ${titre} · ${code === 'IND' ? 'Indisponibilité' : 'Disponibilité'}</p>`).join('')}
            <p>Fond neutre · Non renseigné</p><p>Fond ombré · Consultation non autorisée</p></details></div></details>`;
}
function barreActuelle(vue, ancre) {
    const libelle = vue === 'jour' ? majuscule(format({weekday: 'long', day: 'numeric', month: 'short'}).format(utc(ancre))) :
        vue === 'mois' ? majuscule(moisAnnee.format(utc(ancre))) : `${utc(lundi(ancre)).getUTCDate()}–${utc(decaler(lundi(ancre), 6)).getUTCDate()} ${moisCourt.format(utc(ancre))}`;
    return `<nav class="calendrier-barre-temporelle" aria-label="Navigation dans le calendrier" data-geste-vue data-mesure="commandes"><div class="calendrier-barre-periode">
        <a class="dispo-bouton dispo-bouton-neutre" href="#" aria-label="Période précédente">${icone('chevron-left')}</a>
        <button type="button" class="dispo-bouton calendrier-mini-bouton" aria-expanded="false"><span class="calendrier-libelle-periode">${libelle}</span>${icone('calendar-days')}<span class="calendrier-lecteur"> · Choisir une date</span></button>
        <a class="dispo-bouton dispo-bouton-neutre" href="#" aria-label="Période suivante">${icone('chevron-right')}</a></div>
        <div class="calendrier-indicateurs-vue" role="group" aria-label="Vues du calendrier" data-vue-active="${vue}">
        ${['jour', 'semaine', 'mois'].map((cle) => `<a href="#" data-lien-vue="${cle}" aria-label="${majuscule(cle)}"${cle === vue ? ' aria-current="page"' : ''}></a>`).join('')}</div></nav>`;
}
const plusActuel = `<a class="dispo-bouton dispo-bouton-principal calendrier-plus" href="#" aria-label="Déclarer une disponibilité" title="Déclarer une disponibilité">${icone('plus')}</a>`;
function navigationActuelle(actif) {
    return `<nav class="dispo-barre-mobile" aria-label="Navigation mobile">${[['Planning', 'calendar-days'], ['Mes dispos', 'clock-3'], ['Menu', 'menu']].map(([titre, nom]) =>
        `<a class="dispo-nav-lien" href="#" title="${titre}"${titre === actif ? ' aria-current="page"' : ''}>${icone(nom)}<span class="dispo-nav-texte">${titre}</span></a>`).join('')}</nav>`;
}
function enteteActuel(contenu, {titre, retour} = {}) {
    return `<header class="dispo-entete"><nav class="dispo-fil" aria-label="Fil d’Ariane"><span aria-current="page">${titre ?? 'Mes disponibilités'}</span></nav>
        <div class="dispo-titre-mobile">${retour ? `<a class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" href="#" aria-label="Retour · Mes disponibilités">${icone('arrow-left')}</a><span>${titre}</span>` :
        `<a class="dispo-marque" href="#" aria-label="diSPo · ${centre}"><img src="${app}logo_dispo.svg" width="40" height="40" alt=""><span class="dispo-marque-texte"><strong>diSPo</strong><small>${centre}</small></span></a>`}</div>
        ${contenu}<details class="dispo-compte"><summary class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" aria-label="Menu personnel" title="Menu personnel">${icone('user-round')}</summary></details></header>`;
}
function selecteurActuel(autrui) {
    return autrui ? `<div class="calendrier-outils"><div class="calendrier-commandes calendrier-commandes-principales"><div class="calendrier-agent-actif calendrier-cible">
        <span class="calendrier-contexte-autrui">${autrui === 'gestion' ? 'Gestion d’autrui' : 'Consultation d’autrui'}</span>
        <div class="calendrier-selecteur"><div class="calendrier-combobox"><input type="text" role="combobox" aria-expanded="false"
        aria-label="Calendrier de · rechercher par nom, prénom ou matricule" value="${agentCible.nom} · ${agentCible.matricule}" autocomplete="off">
        <span class="calendrier-selecteur-icone">${icone('chevron-down')}</span></div></div></div></div></div>` : '';
}
function formulaireActuel(modification) {
    const borne = (nom, titre, date, temps) => `<fieldset data-borne="${nom}"><legend>${titre}</legend><div class="declaration-borne">
        <div class="declaration-champ"><label>Date</label><div class="declaration-controle"><button type="button" class="dispo-bouton declaration-selecteur declaration-date" aria-label="Date de ${titre.toLowerCase()} · ${jourMoisAnnee.format(utc(date))}">
        <span data-date-affichee>${jourMoisAnnee.format(utc(date))}</span>${icone('calendar-days')}</button></div></div>
        <div class="declaration-champ"><label for="heure-${nom}">Heure</label><div class="declaration-controle"><input id="heure-${nom}" type="text" inputmode="numeric" placeholder="HH:MM" value="${temps}">
        <button type="button" class="dispo-bouton declaration-selecteur dispo-bouton-neutre" aria-label="Choisir l’heure" aria-expanded="false">${icone('clock-3')}</button></div></div></div></fieldset>`;
    return `<main class="dispo-page dispo-formulaire declaration-disponibilite"><header><h1 tabindex="-1">${modification ? 'Modifier une disponibilité' : 'Déclarer une disponibilité'}</h1></header>
        <form class="dispo-surface declaration-saisie" data-mesure="calendrier">${borne('debut', 'Début', dateSelectionnee, modification ? '08:30' : '')}${borne('fin', 'Fin', dateSelectionnee, modification ? '16:30' : '')}
        <p class="declaration-aide">Par exemple 6:53 ou 653. Pour terminer à minuit, saisissez 24:00.</p>
        <fieldset><legend>Statut</legend><div class="dispo-tuiles-statuts declaration-statuts">${Object.entries(statuts).map(([code, {titre, couleur, texte}]) =>
            `<label class="declaration-statut"><input type="radio" name="statut" aria-label="${code} · ${titre}"${modification && code === 'DISP' ? ' checked' : ''}>
            <span class="dispo-tuile-statut" style="--couleur-statut:${couleur};--texte-statut:${texte}">${code}</span></label>`).join('')}</div></fieldset>
        <div class="declaration-actions"><button type="button" class="dispo-bouton dispo-bouton-principal">Enregistrer</button><a class="dispo-bouton dispo-bouton-neutre" href="#">Annuler</a>
        ${modification ? '<a class="declaration-supprimer" href="#">Supprimer</a>' : ''}</div></form></main>`;
}
function rendreActuel() {
    document.body.className = 'dispo-authentifie dispo-calendrier-personnel dispo-avec-barre';
    const agent = contexte.autrui ? 'martin' : 'moi';
    if (contexte.formulaire) {
        racine.innerHTML = `<div class="dispo-layout"><div class="dispo-colonne">${enteteActuel('', {titre: contexte.formulaire === 'modification' ? 'Modifier une disponibilité' : 'Ajouter une disponibilité', retour: true})}
            <div class="dispo-content" id="dispo-contenu">${formulaireActuel(contexte.formulaire === 'modification')}</div></div></div>${navigationActuelle('Mes dispos')}`;
        return;
    }
    const vue = contexte.vue;
    const contenu = vue === 'mois' ? moisActuel(ancreScenario, agent, contexte.modifier ? plusActuel : '') : friseMobileActuel(vue, ancreScenario, agent);
    const classes = `dispo-page dispo-operationnel calendrier-personnel calendrier-avec-surface ${vue === 'mois' ? 'calendrier-avec-mois' : 'calendrier-avec-frise-mobile'}${contexte.autrui ? ' calendrier-avec-selecteur' : ''}`;
    racine.innerHTML = `<div class="dispo-layout"><div class="dispo-colonne">${enteteActuel(optionsActuel(vue, ancreScenario, agent, contexte.menu, contexte.modifier))}
        <div class="dispo-content" id="dispo-contenu"><main id="calendrier-page" class="${classes}"><h1 class="calendrier-lecteur">Mes disponibilités</h1>
        <div class="calendrier-cadre">${selecteurActuel(contexte.autrui)}<div class="calendrier-disposition"><div class="calendrier-contenu">${contenu}</div></div>
        ${contexte.modifier && vue !== 'mois' ? `<div class="calendrier-declaration-mobile">${plusActuel}</div>` : ''}${barreActuelle(vue, ancreScenario)}</div></main></div></div></div>
        ${navigationActuelle('Mes dispos')}`;
}

// ---------------------------------------------------------------------------
// Proposition C6.
let valeurs = lireValeurs();
let destinations = lireDestinations();
// C6-O03 : sélecteur Jour / Semaine / Mois masquable, préférence commune aux trois vues, visible par défaut.
let selecteurMasque = false;
const selecteurVisible = () => valeurs.barre !== 'compacte' && !selecteurMasque;
const nomsVues = {jour: 'Jour', semaine: 'Semaine', mois: 'Mois'};
const suiteLecture = (vue) => destinations[vue] === 'actuelle' ? '' : ` · Ouvrir la vue ${nomsVues[destinations[vue]]}`;
const etat = {
    vue: contexte.vue,
    ancre: ancreScenario,
    agent: contexte.autrui ? 'martin' : 'moi',
    densite: {jour: 'detaillee', semaine: 'compacte'},
    menu: Boolean(contexte.menu),
    formulaire: null,
    annonce: '',
};
let demonterDates = () => {};
let focusApres = null;

const autrui = () => etat.agent !== 'moi';
const peutModifier = () => !autrui() || contexte.autrui !== 'consultation';
const agentCourant = () => agents.find((item) => item.id === etat.agent);
const dansAnnee = (jourIso) => jourIso.slice(0, 4) === aujourdhui.slice(0, 4);

function libellePeriode() {
    const ancre = utc(etat.ancre);
    if (etat.vue === 'mois') return majuscule(moisAnnee.format(ancre));
    if (etat.vue === 'jour') return majuscule((dansAnnee(etat.ancre) ? jourMois : jourMoisAnnee).format(ancre));
    const debut = lundi(etat.ancre);
    const fin = decaler(debut, 6);
    const plage = debut.slice(0, 7) === fin.slice(0, 7) ? `${utc(debut).getUTCDate()}–${utc(fin).getUTCDate()} ${moisCourt.format(utc(fin))}` :
        `${utc(debut).getUTCDate()} ${moisCourt.format(utc(debut))} – ${utc(fin).getUTCDate()} ${moisCourt.format(utc(fin))}`;
    const {numero, annee} = semaineISO(etat.ancre);
    return `${valeurs.periode === 'numero' ? `S${numero} · ` : ''}${plage}${dansAnnee(fin) ? '' : ` ${annee}`}`;
}
function lecturePeriode() {
    if (etat.vue === 'mois') return moisAnnee.format(utc(etat.ancre));
    if (etat.vue === 'jour') return dateLongue.format(utc(etat.ancre));
    const {numero, annee} = semaineISO(etat.ancre);
    return `semaine ${numero} de ${annee}, du ${dateLongue.format(utc(lundi(etat.ancre)))} au ${dateLongue.format(utc(decaler(lundi(etat.ancre), 6)))}`;
}

const bouton = (action, contenu, attributs = '', classe = 'dispo-bouton') => `<button type="button" class="${classe}" data-action="${action}" ${attributs}>${contenu}</button>`;
const declarer = (classe) => bouton('declarer', icone('plus'), 'aria-label="Déclarer une disponibilité" title="Déclarer une disponibilité"', `dispo-bouton dispo-bouton-principal ${classe}`);
const optionsBouton = () => bouton('menu', icone('ellipsis'), `aria-label="Options du calendrier" title="Options du calendrier" aria-expanded="${etat.menu}" aria-controls="m-menu"`, 'dispo-bouton m-options');

function chipAgent() {
    const agent = agentCourant();
    const mode = contexte.autrui === 'consultation' ? 'Consultation' : 'Gestion';
    return `<button type="button" class="dispo-bouton m-agent${autrui() ? ' m-agent-autrui' : ''}" data-action="agent"
        aria-label="${autrui() ? `${mode} d’autrui · ${agent.nom} · ${agent.matricule}` : 'Mon calendrier'} · Changer d’agent">
        ${icone(autrui() ? (mode === 'Gestion' ? 'pencil' : 'eye') : 'user-round')}<span>${autrui() ? agent.court : 'Moi'}</span>${icone('chevron-down')}</button>`;
}
function entete() {
    const selecteur = contexte.autrui && valeurs.agent === 'entete' ? chipAgent() : '';
    const titre = etat.formulaire ? `${bouton('retour', icone('arrow-left'), 'aria-label="Retour au calendrier" title="Retour au calendrier"', 'dispo-bouton dispo-bouton-neutre dispo-bouton-icone')}
        <h1 class="m-titre">${etat.formulaire.type === 'modification' ? 'Modifier une disponibilité' : 'Déclarer une disponibilité'}</h1>` :
        `<a class="m-marque${selecteur ? ' m-marque-compacte' : ''}" href="#" aria-label="diSPo · ${centre} · Mes disponibilités"><img src="${app}logo_dispo.svg" width="32" height="32" alt="">
        <span><strong>diSPo</strong><small>${centre}</small></span></a><h1 class="calendrier-lecteur">Mes disponibilités</h1>`;
    return `<header class="m-entete">${titre}<span class="m-espace"></span>${etat.formulaire ? '' : selecteur}
        ${!etat.formulaire && valeurs.options === 'entete' && valeurs.barre !== 'compacte' ? optionsBouton() : ''}
        <button type="button" class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" aria-label="Menu personnel" title="Menu personnel">${icone('user-round')}</button></header>`;
}
function ligneAgent() {
    if (!contexte.autrui || valeurs.agent !== 'ligne' || etat.formulaire) return '';
    const agent = agentCourant();
    return `<div class="m-ligne-agent"><span class="m-contexte">${autrui() ? (contexte.autrui === 'gestion' ? 'Gestion d’autrui' : 'Consultation d’autrui') : 'Mon calendrier'}</span>
        <button type="button" class="dispo-bouton m-agent-ligne" data-action="agent" aria-label="Calendrier de ${agent.nom} · Changer d’agent">${agent.nom} · ${agent.matricule}${icone('chevron-down')}</button></div>`;
}
function vuesHTML() {
    const libelles = {jour: ['Jour', 'J'], semaine: ['Semaine', 'S'], mois: ['Mois', 'M']};
    return `<div class="m-vues m-vues-${valeurs.vues}" role="group" aria-label="Vue du calendrier">${Object.entries(libelles).map(([cle, [mot, lettre]]) =>
        bouton(`vue-${cle}`, valeurs.vues === 'points' ? '<span class="m-point" aria-hidden="true"></span>' : valeurs.vues === 'lettres' ? `<span aria-hidden="true">${lettre}</span>` : mot,
            `aria-pressed="${cle === etat.vue}" aria-label="${mot}" title="${mot}"`, 'dispo-bouton m-vue')).join('')}</div>`;
}
function barre() {
    if (etat.formulaire) return '';
    const periode = `<div class="m-periode">${bouton('precedent', icone('chevron-left'), 'aria-label="Période précédente" title="Période précédente"', 'dispo-bouton dispo-bouton-neutre m-fleche')}
        <button type="button" class="dispo-bouton m-libelle-periode" id="m-dates-calendrier-bouton" aria-controls="m-dates-calendrier" aria-expanded="false"
        aria-label="${majuscule(lecturePeriode())} · Aller à une date"><span>${libellePeriode()}</span>${icone('calendar-days')}</button>
        ${bouton('suivant', icone('chevron-right'), 'aria-label="Période suivante" title="Période suivante"', 'dispo-bouton dispo-bouton-neutre m-fleche')}</div>`;
    const options = valeurs.options === 'barre' || valeurs.barre === 'compacte' ? optionsBouton() : '';
    const plus = valeurs.declarer === 'barre' && peutModifier() ? declarer('m-declarer-barre') : '';
    const fin = options || plus ? `<div class="m-fin-barre">${options}${plus}</div>` : '';
    const contenu = valeurs.barre === 'compacte' ? `${periode}${fin}` :
        valeurs.barre === 'deux' ? `<div class="m-ligne-barre">${periode}${fin}</div>${selecteurVisible() ? vuesHTML() : ''}` : `${periode}${selecteurVisible() ? vuesHTML() : ''}${fin}`;
    return `<nav class="m-barre m-barre-${valeurs.barre}" aria-label="Navigation dans le calendrier" data-mesure="commandes" data-geste-vue>${contenu}</nav>`;
}

// Position d'un créneau sur l'axe civil ; l'heure répétée occupe deux niveaux côte à côte.
function creneau(segment, jourIso, classe) {
    const {couleur, texte, titre} = statuts[segment.statut];
    const occurrence = segment.niveau ? ` · ${segment.niveau === 1 ? '1ʳᵉ' : '2ᵉ'} occurrence` : '';
    const lecture = `${segment.statut} · ${titre} · ${dateLongue.format(utc(jourIso))} · ${heure(segment.debut)}–${heure(segment.fin)}${occurrence} · Voir le détail`;
    return `<button type="button" class="m-creneau ${classe}${segment.niveau ? ` m-niveau-${segment.niveau}` : ''}" data-action="detail" data-jour="${jourIso}" data-segment="${segment.id}"
        style="--debut:${pct(segment.debut)};--duree:${pct(segment.fin - segment.debut)};--couleur-statut:${couleur};--texte-statut:${texte}" aria-label="${lecture}">
        <span class="m-code" aria-hidden="true">${segment.statut}</span><span class="m-horaire" aria-hidden="true">${heure(segment.debut)}–${heure(segment.fin)}</span></button>`;
}
function piste(jourIso, classe = '') {
    const {segments, zone} = journee(jourIso, etat.agent);
    const marques = [jourIso === aujourdhui && 'm-aujourdhui', jourIso === etat.ancre && 'm-selection', jourIso < aujourdhui && 'm-passe'].filter(Boolean).join(' ');
    const zoneHTML = zone ? `<span class="m-zone m-zone-${zone.type}" style="--debut:${pct(zone.debut)};--duree:${pct(zone.fin - zone.debut)}" role="img"
        aria-label="${zone.titre} · 02:00–03:00${zone.type === 'repetition' ? ' · 1ʳᵉ occurrence à gauche, 2ᵉ à droite' : ''}"></span>` : '';
    const vide = segments.length ? '' : `<span class="m-vide">${classe === 'm-piste-jour' ? 'Non déclaré' : ''}</span>`;
    return `<div class="m-piste ${classe} ${marques}" data-jour="${jourIso}">${zoneHTML}${vide}${segments.map((segment) => creneau(segment, jourIso, 'm-creneau-vertical')).join('')}
        ${jourIso === aujourdhui ? `<span class="m-maintenant" style="--debut:${pct(maintenant)}" role="img" aria-label="Heure actuelle fictive · ${heure(maintenant)}"></span>` : ''}</div>`;
}
function miniFrise(jourIso) {
    return `<span class="m-mini" aria-hidden="true">${journee(jourIso, etat.agent).segments.map((segment) =>
        `<span style="--debut:${pct(segment.debut)};--duree:${pct(segment.fin - segment.debut)};--couleur-statut:${statuts[segment.statut].couleur}"></span>`).join('')}</span>`;
}
function bandeau() {
    const debut = lundi(etat.ancre);
    return `<nav class="m-bandeau" aria-label="Ouvrir une journée">${Array.from({length: 7}, (_, index) => {
        const jour = decaler(debut, index);
        const lecture = `${dateLongue.format(utc(jour))}${jour === aujourdhui ? ' · Aujourd’hui' : ''}${jour === etat.ancre ? ' · Date sélectionnée' : ''}`;
        return `<button type="button" class="m-jour${jour === aujourdhui ? ' m-aujourdhui' : ''}${jour === etat.ancre ? ' m-selection' : ''}" data-action="jour" data-jour="${jour}"
            aria-label="${lecture}${suiteLecture(etat.vue)}"${jour === etat.ancre ? ' aria-current="date"' : ''}><span aria-hidden="true">${nomCourt.format(utc(jour)).replace('.', '')}</span>
            <strong aria-hidden="true">${utc(jour).getUTCDate()}</strong>${etat.vue === 'jour' ? miniFrise(jour) : ''}</button>`;
    }).join('')}</nav>`;
}
function axeHeures(jourIso) {
    const civiles = heuresCiviles(jourIso);
    return `<div class="m-heures" aria-hidden="true">${Array.from({length: 24}, (_, h) => {
        const entree = civiles.filter((item) => item.h === h);
        // Marque sur une seconde ligne : l'axe garde sa largeur à 320 px.
        const marque = entree.length === 2 ? '<br>×2' : entree[0]?.inexistante ? '<br>—' : '';
        return `<span style="--debut:${pct(h * 60)}"${h % 2 ? ' class="m-heure-impaire"' : ''}>${String(h).padStart(2, '0')}h${marque}</span>`;
    }).join('')}</div>`;
}
function calendrier() {
    if (etat.vue === 'mois') return mois();
    const jours = etat.vue === 'jour' ? [etat.ancre] : Array.from({length: 7}, (_, index) => decaler(lundi(etat.ancre), index));
    const zone = journee(etat.ancre, etat.agent).zone;
    const note = etat.vue === 'jour' && zone ? `<p class="m-transition">${zone.type === 'repetition' ? '25 h · Heure répétée 02:00–03:00 · 1ʳᵉ occurrence à gauche, 2ᵉ à droite' : '23 h · Heure inexistante 02:00–03:00'}</p>` : '';
    return `<section class="m-calendrier m-calendrier-${etat.vue}" aria-label="Calendrier · ${lecturePeriode()}">${bandeau()}${note}
        <div class="m-defilement" tabindex="0" role="region" aria-label="Axe vertical des heures" data-mesure="calendrier" data-densite="${etat.densite[etat.vue]}" data-geste-periode>
        <div class="m-grille">${axeHeures(etat.ancre)}${jours.map((jour) => piste(jour, etat.vue === 'jour' ? 'm-piste-jour' : '')).join('')}</div></div></section>`;
}
function mois() {
    const premier = `${etat.ancre.slice(0, 8)}01`;
    const lignes = [];
    for (let debut = lundi(premier); debut.slice(0, 7) <= etat.ancre.slice(0, 7); debut = decaler(debut, 7)) {
        lignes.push(`<div class="m-mois-ligne" role="row"><span class="m-mois-semaine" role="rowheader" aria-label="Semaine ${semaineISO(debut).numero}">${semaineISO(debut).numero}</span>
            ${Array.from({length: 7}, (_, index) => {
                const jour = decaler(debut, index);
                const segments = journee(jour, etat.agent).segments;
                const detail = segments.length ? segments.map((segment) => `${segment.statut} ${heure(segment.debut)}–${heure(segment.fin)}`).join(', ') : 'Non déclaré';
                const classes = ['m-mois-jour', jour.slice(0, 7) !== etat.ancre.slice(0, 7) && 'm-hors-mois', jour === aujourdhui && 'm-aujourdhui',
                    jour === etat.ancre && 'm-selection', jour < aujourdhui && 'm-passe'].filter(Boolean).join(' ');
                return `<div role="cell" class="${classes}"><button type="button" data-action="jour-mois" data-jour="${jour}"
                    aria-label="${dateLongue.format(utc(jour))}${jour === aujourdhui ? ' · Aujourd’hui' : ''}${jour === etat.ancre ? ' · Date sélectionnée' : ''} · ${detail}${suiteLecture('mois')}">
                    <strong aria-hidden="true">${utc(jour).getUTCDate()}</strong>${miniFrise(jour)}</button></div>`;
            }).join('')}</div>`);
    }
    return `<section class="m-calendrier m-calendrier-mois" aria-label="Calendrier · ${lecturePeriode()}"><div class="m-mois" role="table" aria-label="${lecturePeriode()}" data-geste-periode data-mesure="calendrier">
        <div class="m-mois-ligne m-mois-entete" role="row"><span role="columnheader" aria-label="Semaine ISO">S</span>
        ${['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim'].map((texte) => `<span role="columnheader">${texte}</span>`).join('')}</div>${lignes.join('')}</div></section>`;
}

// Menu « … » (C6-O04) : liste compacte, vue active indiquée, sans légende ni détail général.
function menuHTML() {
    if (!etat.menu || etat.formulaire) return '';
    const ligne = (action, texte, attributs = '', nomIcone = '') => `<li>${bouton(action, `${nomIcone ? icone(nomIcone) : '<span class="m-sans-icone"></span>'}<span>${texte}</span>`, attributs, 'm-entree')}</li>`;
    const masquage = valeurs.barre === 'compacte' ? '' : ligne('selecteur-vues', selecteurMasque ? 'Afficher le sélecteur de vues' : 'Masquer le sélecteur de vues');
    const vues = !selecteurVisible() ? `<li class="m-groupe" role="presentation"><span id="m-menu-vues">Vue</span></li>${['jour', 'semaine', 'mois'].map((cle) =>
        ligne(`vue-${cle}`, majuscule(cle), `aria-describedby="m-menu-vues"${cle === etat.vue ? ' aria-current="true"' : ''}`, cle === etat.vue ? 'check' : '')).join('')}<li class="m-separateur" role="separator"></li>` : '';
    const densite = etat.vue === 'mois' ? '' : ligne('densite', 'Affichage détaillé', `aria-pressed="${etat.densite[etat.vue] === 'detaillee'}"`, etat.densite[etat.vue] === 'detaillee' ? 'check' : '');
    const destination = `<li class="m-groupe"><span id="m-menu-destination">Toucher une journée ouvre</span></li>${Object.entries(destinationsVues[etat.vue]).map(([cle, texte]) =>
        ligne(`destination-${cle}`, texte, `aria-pressed="${destinations[etat.vue] === cle}" aria-describedby="m-menu-destination"`, destinations[etat.vue] === cle ? 'check' : '')).join('')}`;
    const copie = peutModifier() ? `<li class="m-separateur" role="separator"></li>${ligne('copie', 'Copie dates', '', 'copy')}` : '';
    return `${valeurs.forme === 'feuille' ? '<div class="m-voile" data-action="fermer-menu" aria-hidden="true"></div>' : ''}
        <div class="m-menu m-menu-${valeurs.forme} m-menu-${valeurs.options === 'entete' && valeurs.barre !== 'compacte' ? 'haut' : 'bas'}" id="m-menu" role="group" aria-label="Options du calendrier">
        <p class="m-menu-titre">${majuscule(etat.vue)} · ${libellePeriode()}</p><ul>
        ${ligne('aujourdhui', 'Aujourd’hui', '', 'calendar-check')}${ligne('date', 'Aller à une date', '', 'calendar-days')}
        <li class="m-separateur" role="separator"></li>${vues}${densite}${masquage}${destination}${copie}</ul></div>`;
}

function navigation() {
    return `<nav class="m-navigation" aria-label="Navigation mobile">${[['Planning', 'calendar-days'], ['Mes dispos', 'clock-3'], ['Menu', 'menu']].map(([titre, nom]) =>
        `<a class="m-onglet" href="#"${titre === 'Mes dispos' ? ' aria-current="page"' : ''}>${icone(nom)}<span>${titre}</span></a>`).join('')}</nav>`;
}

// Formulaire de déclaration ou de modification : bornes sans clavier, sélecteur intégré.
function libelleBorne(borne) {
    return borne.minutes === null ? '--:--' : `${formatHeure(borne.minutes)}${borne.occurrence ? ` (${borne.occurrence})` : ''}`;
}
function decalageHeure(jourIso, h, occurrence) {
    const entrees = heuresCiviles(jourIso).filter((entree) => entree.h === h && !entree.inexistante);
    const entree = entrees.find((item) => (item.occurrence ?? null) === (occurrence ?? null)) ?? entrees.at(-1) ?? heuresCiviles(jourIso).find((item) => !item.inexistante && item.h > h);
    return Number(entree.decalage.replace('UTC', '') || 0);
}
function instant({date, minutes, occurrence}) {
    if (minutes === null) return null;
    if (minutes === 1440) return instant({date: decaler(date, 1), minutes: 0, occurrence: null});
    return utc(date).getTime() + minutes * 60_000 - decalageHeure(date, Math.floor(minutes / 60), occurrence) * 3_600_000;
}
function dureeFormulaire() {
    const {debut, fin} = etat.formulaire;
    const a = instant(debut);
    const b = instant(fin);
    if (a === null || b === null) return {texte: 'Choisissez l’heure de début et l’heure de fin.', erreur: false};
    if (b <= a) return {texte: 'La fin doit suivre le début.', erreur: true};
    const minutes = (b - a) / 60_000;
    const jours = ecartJours(debut.date, fin.date);
    return {texte: `Durée · ${Math.floor(minutes / 60)} h ${String(minutes % 60).padStart(2, '0')}${jours > 0 ? ` · sur ${jours + 1} journées` : ''}`, erreur: false};
}
function formulaire() {
    const {type, debut, fin, statut, message} = etat.formulaire;
    const borne = (cle, titre, valeur) => `<fieldset class="m-borne"><legend>${titre}</legend>
        <button type="button" class="m-champ" data-action="selecteur" data-borne="${cle}" data-partie="date" aria-label="Date de ${titre.toLowerCase()} · ${dateLongue.format(utc(valeur.date))} · Ouvrir le sélecteur">
        <span class="m-champ-titre" aria-hidden="true">Date</span><span class="m-champ-valeur" aria-hidden="true">${(dansAnnee(valeur.date) ? jourMois : jourMoisAnnee).format(utc(valeur.date))}</span>${icone('calendar-days')}</button>
        <button type="button" class="m-champ m-champ-heure" data-action="selecteur" data-borne="${cle}" data-partie="heure"
        aria-label="Heure de ${titre.toLowerCase()} · ${valeur.minutes === null ? 'non renseignée' : libelleBorne(valeur)} · Ouvrir le sélecteur">
        <span class="m-champ-titre" aria-hidden="true">Heure</span><span class="m-champ-valeur" aria-hidden="true">${libelleBorne(valeur)}</span>${icone('clock-3')}</button></fieldset>`;
    const duree = dureeFormulaire();
    return `<div class="m-formulaire" data-mesure="calendrier">
        ${autrui() ? `<p class="dispo-message dispo-ton-alerte">Agent concerné · ${agentCourant().nom} · ${agentCourant().matricule}</p>` : ''}
        ${message ? `<p class="dispo-message dispo-ton-info">${message}</p>` : ''}
        <form class="m-saisie" novalidate>${borne('debut', 'Début', debut)}${borne('fin', 'Fin', fin)}
        <output class="m-duree${duree.erreur ? ' m-erreur' : ''}" aria-live="polite">${duree.texte}</output>
        <fieldset><legend>Statut</legend><div class="dispo-tuiles-statuts declaration-statuts">${Object.entries(statuts).map(([code, {titre, couleur, texte}]) =>
            `<label class="declaration-statut"><input type="radio" name="statut" value="${code}" aria-label="${code} · ${titre}"${statut === code ? ' checked' : ''}>
            <span class="dispo-tuile-statut" style="--couleur-statut:${couleur};--texte-statut:${texte}">${code}</span></label>`).join('')}</div>
        <p class="declaration-aide">${statut ? statuts[statut].titre : 'Choisissez un statut.'}</p></fieldset></form></div>
        <div class="m-actions">${type === 'modification' ? bouton('supprimer', 'Supprimer', '', 'dispo-bouton dispo-bouton-neutre m-supprimer') : ''}
        ${bouton('annuler', 'Annuler', '', 'dispo-bouton dispo-bouton-neutre')}${bouton('enregistrer', 'Enregistrer', '', 'dispo-bouton dispo-bouton-principal')}</div>`;
}

function rendreProposition() {
    const html = document.documentElement;
    html.style.setProperty('--zone-haute', valeurs.zones === 'pwa' ? '47px' : '0px');
    html.style.setProperty('--zone-basse', valeurs.zones === 'pwa' ? '34px' : '0px');
    Object.assign(html.dataset, {retrait: valeurs.retrait, arrondi: valeurs.arrondi, carte: valeurs.carte, mini: valeurs.mini, zones: valeurs.zones});
    const principal = etat.formulaire ? formulaire() : `${calendrier()}${valeurs.declarer === 'flottant' && peutModifier() ? declarer('m-flottant') : ''}`;
    racine.innerHTML = `${valeurs.zones === 'pwa' ? '<div class="m-zone-systeme m-zone-haute" aria-hidden="true"><span>10:37</span></div>' : ''}
        <div class="m-app${etat.formulaire ? ' m-app-formulaire' : ''}">${entete()}${ligneAgent()}<main class="m-principal" id="m-principal">${principal}</main>
        ${barre()}${navigation()}${menuHTML()}</div>
        ${valeurs.zones === 'pwa' ? '<div class="m-zone-systeme m-zone-basse" aria-hidden="true"><span></span></div>' : ''}
        <p class="m-annonce" role="status">${etat.annonce}</p>`;
    placerMenu();
    demonterDates();
    if (!etat.formulaire) demonterDates = window.monterMiniCalendriers?.(document.querySelector('#m-dates')) ?? (() => {});
    ajusterLibelles();
    const defilement = racine.querySelector('.m-defilement');
    if (defilement && etat.vue === 'jour' && !etat.formulaire) {
        const premier = journee(etat.ancre, etat.agent).segments[0];
        defilement.scrollTop = Math.max(0, defilement.scrollHeight * (premier ? premier.debut : 420) / 1440 - 24);
    }
    if (focusApres) {
        racine.querySelector(focusApres)?.focus({preventScroll: true});
        focusApres = null;
    }
    requestAnimationFrame(mesurer);
}

// Libellés des créneaux selon la place disponible : code et horaires, code seul, ou rien.
function ajusterLibelles() {
    for (const element of racine.querySelectorAll('.m-creneau')) {
        const {height, width} = element.getBoundingClientRect();
        element.dataset.place = height >= 36 && width >= 64 ? 'complet' : height >= 16 && width >= 26 ? 'code' : 'aucun';
    }
}

// Liste ancrée au bouton « … » : au-dessus de la barre ou sous l'en-tête, sans masquer le bouton.
// Rappelée après l'affichage de la page : tant que le corps est masqué, le bouton ne mesure rien.
function placerMenu() {
    const menu = racine.querySelector('.m-menu-ancre');
    const declencheur = racine.querySelector('.m-options');
    if (!menu || !declencheur) return;
    const cadre = declencheur.getBoundingClientRect();
    if (menu.classList.contains('m-menu-bas')) {
        menu.style.insetBlockEnd = `${innerHeight - cadre.top + 4}px`;
        menu.style.setProperty('--m-menu-hauteur', `${cadre.top - 12}px`);
    } else {
        menu.style.insetBlockStart = `${cadre.bottom + 4}px`;
        menu.style.setProperty('--m-menu-hauteur', `${innerHeight - cadre.bottom - 12}px`);
    }
}

function rendre(focus) {
    focusApres = focus ?? null;
    rendreProposition();
}
function annoncer(texte) {
    etat.annonce = texte;
    setTimeout(() => { if (etat.annonce === texte) { etat.annonce = ''; const zone = racine.querySelector('.m-annonce'); if (zone) zone.textContent = ''; } }, 4000);
}
function changerPeriode(pas) {
    const jours = {jour: 1, semaine: 7}[etat.vue];
    if (jours) etat.ancre = decaler(etat.ancre, pas * jours);
    else {
        const date = utc(etat.ancre);
        date.setUTCDate(1);
        date.setUTCMonth(date.getUTCMonth() + pas);
        etat.ancre = date.toISOString().slice(0, 10);
    }
}
function ouvrirFormulaire(type, segment) {
    if (type === 'modification') {
        etat.formulaire = {type, debut: {date: segment.jour, minutes: segment.debut, occurrence: segment.niveau ?? null},
            fin: {date: segment.jour, minutes: segment.fin, occurrence: null}, statut: segment.statut};
    } else {
        // Règles actuelles : début sur la date consultée sans heure, fin sur la même date ;
        // date passée : début aujourd'hui à l'heure actuelle, avec un message.
        const passe = etat.ancre < aujourdhui;
        const debut = passe ? {date: aujourdhui, minutes: maintenant, occurrence: null} : {date: etat.ancre, minutes: null, occurrence: null};
        etat.formulaire = {type, debut, fin: {date: debut.date, minutes: null, occurrence: null}, statut: null,
            message: passe ? 'La date consultée est passée. Le début proposé est aujourd’hui, à l’heure actuelle.' : ''};
    }
    etat.menu = false;
    rendre('.m-champ');
}
function fermerFormulaire(texte) {
    etat.formulaire = null;
    if (texte) annoncer(texte);
    rendre(valeurs.declarer === 'flottant' ? '.m-flottant' : '.m-declarer-barre');
}

// Feuille basse générique (détail d'un créneau, choix de l'agent).
function feuille(titre, corps, {declencheur, actions = () => {}} = {}) {
    const dialogue = document.createElement('dialog');
    dialogue.className = 'm-feuille';
    dialogue.setAttribute('aria-label', titre);
    dialogue.innerHTML = `<div class="m-feuille-entete"><h2>${titre}</h2><button type="button" class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" data-fermer aria-label="Fermer" title="Fermer">${icone('x')}</button></div>
        <div class="m-feuille-corps">${corps}</div>`;
    document.body.append(dialogue);
    document.documentElement.classList.add('m-verrou');
    const fermer = () => dialogue.close();
    dialogue.addEventListener('close', () => {
        dialogue.remove();
        document.documentElement.classList.remove('m-verrou');
        if (declencheur?.isConnected) declencheur.focus({preventScroll: true});
    });
    dialogue.addEventListener('click', (evenement) => {
        if (evenement.target === dialogue || evenement.target.closest('[data-fermer]')) fermer();
        else actions(evenement, fermer);
    });
    dialogue.showModal();
    return dialogue;
}

async function ouvrirSelecteurBorne(declencheur) {
    const cle = declencheur.dataset.borne;
    const borne = etat.formulaire[cle];
    const resultat = await ouvrirSelecteur({titre: cle === 'debut' ? 'Début' : 'Fin', date: borne.date, minutes: borne.minutes ?? 0, occurrence: borne.occurrence,
        fin: cle === 'fin', aujourdhui, heuresDuJour: heuresCiviles, icone, declencheur, roueInitiale: declencheur.dataset.partie === 'heure' ? 'heure' : 'date'});
    if (!resultat) return;
    etat.formulaire[cle] = {date: resultat.date, minutes: resultat.minutes, occurrence: resultat.occurrence};
    // Règle actuelle : une date de début postérieure à la date de fin entraîne la date de fin.
    if (cle === 'debut' && resultat.date > etat.formulaire.fin.date) etat.formulaire.fin.date = resultat.date;
    rendre(`[data-borne="${cle}"][data-partie="${declencheur.dataset.partie}"]`);
}

const actions = {
    precedent: () => { changerPeriode(-1); rendre('[data-action="precedent"]'); },
    suivant: () => { changerPeriode(1); rendre('[data-action="suivant"]'); },
    'vue-jour': () => changerVue('jour'),
    'vue-semaine': () => changerVue('semaine'),
    'vue-mois': () => changerVue('mois'),
    jour: (element) => ouvrirJournee(element.dataset.jour),
    'jour-mois': (element) => ouvrirJournee(element.dataset.jour),
    menu: () => { etat.menu = !etat.menu; rendre(etat.menu ? '#m-menu .m-entree' : '.m-options'); },
    'fermer-menu': () => { etat.menu = false; rendre('.m-options'); },
    aujourdhui: () => { etat.ancre = aujourdhui; etat.menu = false; rendre('.m-options'); },
    date: () => { etat.menu = false; rendre(); document.querySelector('#m-dates-calendrier-bouton')?.click(); },
    densite: () => { etat.densite[etat.vue] = etat.densite[etat.vue] === 'detaillee' ? 'compacte' : 'detaillee'; etat.menu = false; rendre('.m-options'); },
    'selecteur-vues': () => {
        selecteurMasque = !selecteurMasque;
        etat.menu = false;
        envoyer({type: 'preference-mobiles', destinations, selecteurMasque});
        annoncer(selecteurMasque ? 'Sélecteur de vues masqué. Les vues restent accessibles dans le menu « … ».' : 'Sélecteur de vues affiché.');
        rendre('.m-options');
    },
    'destination-actuelle': () => choisirDestination('actuelle'),
    'destination-jour': () => choisirDestination('jour'),
    'destination-semaine': () => choisirDestination('semaine'),
    'destination-mois': () => choisirDestination('mois'),
    copie: () => { etat.menu = false; annoncer('Copie dates · parcours simulé, hors du périmètre de la maquette.'); rendre('.m-options'); },
    declarer: () => ouvrirFormulaire('declaration'),
    retour: () => fermerFormulaire(),
    annuler: () => fermerFormulaire('Saisie abandonnée. Aucune modification.'),
    supprimer: () => fermerFormulaire('Simulation · suppression non enregistrée.'),
    enregistrer: () => {
        const duree = dureeFormulaire();
        const statut = racine.querySelector('input[name="statut"]:checked')?.value;
        if (statut) etat.formulaire.statut = statut;
        if (duree.erreur || instant(etat.formulaire.debut) === null || instant(etat.formulaire.fin) === null || !etat.formulaire.statut) {
            etat.formulaire.message = duree.erreur ? 'La fin doit suivre le début.' : 'Renseignez le début, la fin et le statut.';
            rendre('.m-champ');
            return;
        }
        fermerFormulaire('Simulation · déclaration non enregistrée, les données fictives restent inchangées.');
    },
    selecteur: (element) => ouvrirSelecteurBorne(element),
    detail: (element) => {
        const segment = journee(element.dataset.jour, etat.agent).segments.find((item) => item.id === element.dataset.segment);
        const modifiable = peutModifier() && element.dataset.jour >= aujourdhui;
        feuille(`${segment.statut} · ${statuts[segment.statut].titre}`, `<p>${majuscule(dateLongue.format(utc(element.dataset.jour)))}</p>
            <p><strong>${heure(segment.debut)}–${heure(segment.fin)}</strong>${segment.niveau ? ` · ${segment.niveau === 1 ? '1ʳᵉ' : '2ᵉ'} occurrence de l’heure répétée` : ''}</p>
            ${autrui() ? `<p>${agentCourant().nom} · ${agentCourant().matricule}</p>` : ''}
            ${modifiable ? `<div class="m-feuille-actions">${bouton('modifier', 'Modifier', '', 'dispo-bouton dispo-bouton-principal')}</div>` : '<p class="declaration-aide">Lecture seule.</p>'}`,
        {declencheur: element, actions: (evenement, fermer) => {
            if (!evenement.target.closest('[data-action="modifier"]')) return;
            fermer();
            ouvrirFormulaire('modification', {...segment, jour: element.dataset.jour});
        }});
    },
    agent: (element) => {
        feuille('Calendrier de', `<ul class="m-liste-agents">${agents.map((agent) => `<li><button type="button" class="m-entree" data-agent="${agent.id}" aria-pressed="${agent.id === etat.agent}">
            ${agent.id === etat.agent ? icone('check') : '<span class="m-sans-icone"></span>'}<span>${agent.id === 'moi' ? 'Moi · ' : ''}${agent.nom} · ${agent.matricule}</span></button></li>`).join('')}</ul>`,
        {declencheur: element, actions: (evenement, fermer) => {
            const choix = evenement.target.closest('[data-agent]');
            if (!choix) return;
            etat.agent = choix.dataset.agent;
            fermer();
            rendre('[data-action="agent"]');
        }});
    },
};
function changerVue(vue) {
    etat.vue = vue;
    etat.menu = false;
    rendre(`[data-action="vue-${vue}"]`);
}
// Toucher une journée : la date devient la date sélectionnée, puis la vue change selon la préférence de la vue courante.
function ouvrirJournee(jourIso) {
    etat.ancre = jourIso;
    if (destinations[etat.vue] !== 'actuelle') etat.vue = destinations[etat.vue];
    rendre(`[data-jour="${jourIso}"]:is([data-action="jour"], [data-action="jour-mois"])`);
}
function choisirDestination(cle) {
    destinations = {...destinations, [etat.vue]: cle};
    etat.menu = false;
    envoyer({type: 'preference-mobiles', destinations, selecteurMasque});
    annoncer(`Depuis la vue ${nomsVues[etat.vue]}, toucher une journée ${cle === 'actuelle' ? 'la sélectionne sans changer de vue' : `ouvre désormais la vue ${nomsVues[cle]}`}.`);
    rendre('.m-options');
}

function activerProposition() {
    // Mini-calendrier « Aller à une date » : composant de l'application, dans une feuille.
    const dates = document.createElement('dialog');
    dates.className = 'm-feuille m-feuille-dates';
    dates.id = 'm-dates';
    dates.setAttribute('aria-label', 'Aller à une date');
    dates.innerHTML = `<div class="m-feuille-entete"><h2>Aller à une date</h2></div><div class="m-feuille-corps">${miniCalendrier('m-dates-calendrier', etat.ancre, aujourdhui, icone)}</div>`;
    document.body.append(dates);
    const mini = dates.querySelector('[data-mini-calendrier]');
    mini.addEventListener('calendrier:visibilite', (evenement) => {
        if (evenement.detail && !dates.open) { document.documentElement.classList.add('m-verrou'); dates.showModal(); mini.querySelector('[tabindex="0"]')?.focus(); }
        if (!evenement.detail && dates.open) { dates.close(); document.documentElement.classList.remove('m-verrou'); }
    });
    mini.addEventListener('calendrier:choisir-date', (evenement) => {
        evenement.preventDefault();
        etat.ancre = evenement.detail;
        rendre('#m-dates-calendrier-bouton');
    });
    dates.addEventListener('cancel', (evenement) => { evenement.preventDefault(); mini.dispatchEvent(new CustomEvent('calendrier:fermer')); racine.querySelector('#m-dates-calendrier-bouton')?.focus(); });
    dates.addEventListener('click', (evenement) => { if (evenement.target === dates) { mini.dispatchEvent(new CustomEvent('calendrier:fermer')); racine.querySelector('#m-dates-calendrier-bouton')?.focus(); } });
    racine.addEventListener('click', (evenement) => {
        if (evenement.target.closest('#m-dates-calendrier-bouton')) {
            mini.dispatchEvent(new CustomEvent('calendrier:ancre', {detail: etat.ancre}));
            return;
        }
        const element = evenement.target.closest('[data-action]');
        if (element && actions[element.dataset.action]) actions[element.dataset.action](element);
    }, {capture: true});
    racine.addEventListener('change', (evenement) => {
        if (evenement.target.name === 'statut' && etat.formulaire) {
            etat.formulaire.statut = evenement.target.value;
            racine.querySelector('.m-saisie .declaration-aide').textContent = statuts[etat.formulaire.statut].titre;
        }
    });
    // Fermeture du menu : toucher extérieur et Échap, focus rendu au bouton « … ».
    document.addEventListener('pointerdown', (evenement) => {
        if (etat.menu && !evenement.target.closest('#m-menu, .m-options')) { etat.menu = false; rendre(); }
    });
    document.addEventListener('keydown', (evenement) => {
        if (evenement.key === 'Escape' && etat.menu && !document.querySelector('dialog[open]')) {
            evenement.preventDefault();
            etat.menu = false;
            rendre('.m-options');
        }
    });
    // Gestes conservés (C4-R02) : balayage du calendrier pour la période, de la barre pour la vue.
    let depart = null;
    racine.addEventListener('pointerdown', (evenement) => {
        const zone = evenement.target.closest('[data-geste-periode], [data-geste-vue]');
        depart = zone && evenement.pointerType !== 'mouse' ? {x: evenement.clientX, y: evenement.clientY, vue: zone.hasAttribute('data-geste-vue')} : null;
    });
    racine.addEventListener('pointerup', (evenement) => {
        if (!depart) return;
        const dx = evenement.clientX - depart.x;
        const dy = evenement.clientY - depart.y;
        const geste = depart;
        depart = null;
        if (Math.abs(dx) < 60 || Math.abs(dx) < 1.5 * Math.abs(dy)) return;
        const pas = dx < 0 ? 1 : -1;
        if (geste.vue) {
            const ordre = ['jour', 'semaine', 'mois'];
            etat.vue = ordre[Math.min(2, Math.max(0, ordre.indexOf(etat.vue) + pas))];
        } else changerPeriode(pas);
        rendre();
    });
    window.addEventListener('message', (evenement) => {
        if (evenement.origin !== location.origin || evenement.data?.type !== 'reglages-mobiles') return;
        valeurs = lireValeurs(evenement.data.valeurs);
        destinations = lireDestinations(evenement.data.destinations);
        selecteurMasque = evenement.data.selecteurMasque === true;
        rendre();
        signalerPret();
    });
    new ResizeObserver(() => { ajusterLibelles(); mesurer(); }).observe(document.documentElement);
    if (contexte.formulaire === 'declaration') ouvrirFormulaire('declaration');
    else if (contexte.formulaire === 'modification') {
        const segment = journee(dateSelectionnee).segments.find((item) => item.debut === 510);
        etat.ancre = dateSelectionnee;
        ouvrirFormulaire('modification', {...segment, jour: dateSelectionnee});
    } else rendre();
}

let signalerPret = () => {};
const pret = new Promise((ok) => {
    signalerPret = ok;
    setTimeout(ok, 1200);
});

if (variante !== 'b08') {
    const chargement = variante === 'proposition'
        ? Promise.all([charger([...feuillesApp, 'mobiles.css', 'selecteur-roues.css']), script(`${app}js/mini_calendrier.js`)])
        : charger([...feuillesApp, 'mobiles.css']);
    chargement.then(async () => {
        if (variante === 'proposition') {
            document.body.className = 'dispo-authentifie m-corps';
            activerProposition();
            await pret;
        } else {
            rendreActuel();
            new ResizeObserver(mesurer).observe(document.documentElement);
        }
        document.body.hidden = false;
        requestAnimationFrame(() => {
            if (variante === 'proposition') { ajusterLibelles(); placerMenu(); }
            mesurer();
        });
    }).catch((erreur) => {
        document.body.hidden = false;
        racine.textContent = erreur.message;
    });
}
