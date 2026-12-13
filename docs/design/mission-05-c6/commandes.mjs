// Habillage de l'espace 02 · menu latéral, en-tête et commandes du calendrier.
// La frise, le panneau C5 et leurs interactions restent fournis par frises.mjs.
import {heure, statuts} from './frises-donnees.mjs';
import {contextes, lireValeurs} from './commandes-reglages.mjs';

const app = '../../../app/planning/static/planning/';
const centre = 'Centre de secours de Valmont';
const agentFictif = 'MARTIN Léa · 00042';
const format = (options) => new Intl.DateTimeFormat('fr-FR', {timeZone: 'UTC', ...options});
const dateLongue = format({weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'});
const moisAnnee = format({month: 'long', year: 'numeric'});
const majuscule = (texte) => texte.charAt(0).toUpperCase() + texte.slice(1);
const utc = (iso) => new Date(`${iso}T12:00:00Z`);
const iso = (date) => date.toISOString().slice(0, 10);

function semaineISO(date) {
    const jeudi = new Date(date);
    jeudi.setUTCDate(jeudi.getUTCDate() + 3 - (jeudi.getUTCDay() + 6) % 7);
    const premier = new Date(Date.UTC(jeudi.getUTCFullYear(), 0, 4));
    return {numero: 1 + Math.round(((jeudi - premier) / 86_400_000 - 3 + (premier.getUTCDay() + 6) % 7) / 7), an: jeudi.getUTCFullYear()};
}

// Icônes Lucide locales : sprite de l'application ou de B08.
const iconeApp = (nom) => `<svg class="dispo-icone" aria-hidden="true" focusable="false"><use href="${app}vendor/lucide/lucide.svg#${nom}"></use></svg>`;
const iconeB08 = (nom) => `<svg class="icone" aria-hidden="true" focusable="false"><use href="../mission-04-sexies-b/ressources/lucide.svg#${nom}"></use></svg>`;

// Destinations fictives, reprises des intitulés et familles de navigation.py.
const famillesApp = [
    ['Quotidien', [['Mes disponibilités', 'clock-3', {actif: true}], ['Planning de l’équipe', 'calendar-days']]],
    ['Centre', [['Annuaire', 'users'], ['Mon profil', 'user-round']]],
    ['Gestion', [['Demandes à traiter', 'clipboard-list', {attention: true}], ['Référentiels', 'notebook-tabs'],
        ['Fonctions et qualifications', 'layout-grid'], ['Habilitations', 'shield-check'], ['Importer les agents', 'file-up'],
        ['Exporter les agents', 'archive'], ['Journal des actions', 'history']]],
];
// Familles de la galerie B08, sans son raccourci Galerie.
const famillesB08 = [
    ['Quotidien', [['Accueil', 'house'], ['Planning', 'calendar-days'], ['Mes disponibilités', 'clock-3', {actif: true}],
        ['Couverture', 'shield-check'], ['Mes demandes', 'clipboard-list']]],
    ['Centre', [['Annuaire', 'users'], ['Demandes à traiter', 'clipboard-list', {attention: true}]]],
    ['Gestion', [['Gestion des agents', 'users'], ['Référentiels', 'notebook-tabs'], ['Matrices', 'layout-grid'],
        ['Habilitations', 'shield-check'], ['Journal', 'history']]],
];

function navigationApp() {
    return famillesApp.map(([groupe, liens]) => `<section class="dispo-nav-groupe"><h2>${groupe}</h2><ul>${liens.map(([titre, icone, {actif, attention} = {}]) =>
        `<li><a class="dispo-nav-lien" href="#" title="${titre}${attention ? ' · Demandes en attente' : ''}"${actif ? ' aria-current="page"' : ''}>
        ${iconeApp(icone)}<span class="dispo-nav-texte">${titre}</span>${attention ? '<span class="dispo-indicateur dispo-indicateur-attente" role="img" aria-label="Des demandes sont en attente de traitement"></span>' : ''}</a></li>`).join('')}</ul></section>`).join('');
}

function navigationB08() {
    return famillesB08.map(([groupe, liens]) => `<section class="nav-group"><h2>${groupe}</h2>${liens.map(([titre, icone, {actif, attention} = {}]) => {
        const accessible = titre + (attention ? ' · Demandes actionnables non vues' : '');
        return `<a href="#" class="nav-link"${actif ? ' aria-current="page"' : ''} title="${accessible}" aria-label="${accessible}">${iconeB08(icone)}
            <span>${titre}</span>${attention ? '<i class="dot" aria-hidden="true"></i>' : ''}</a>`;
    }).join('')}</section>`).join('');
}

// Coquille de base.html, _marque.html et _entete_navigation.html.
function coquilleApp(contenu) {
    return `<div class="dispo-layout"><aside class="dispo-sidebar">
        <a class="dispo-marque" href="#" aria-label="diSPo · ${centre} · Mes disponibilités" title="${centre}">
        <img src="${app}logo_dispo.svg" width="40" height="40" alt=""><span class="dispo-marque-texte"><strong>diSPo</strong><small>${centre}</small></span></a>
        <nav id="dispo-rubriques" aria-label="Navigation principale">${navigationApp()}</nav>
        <button type="button" class="dispo-bouton dispo-bouton-neutre dispo-replier" aria-controls="dispo-rubriques" data-replier-menu>
        <span class="dispo-replier-ouvert">${iconeApp('panel-left-close')}</span><span class="dispo-replier-compact">${iconeApp('panel-left-open')}</span>
        <span class="dispo-nav-texte">Réduire le menu</span></button></aside>
        <div class="dispo-colonne"><header class="dispo-entete"><nav class="dispo-fil" aria-label="Fil d’Ariane"><span aria-current="page">Mes disponibilités</span></nav>
        <a class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone dispo-attention" href="#" aria-label="Demandes en attente de traitement" title="Demandes en attente de traitement">
        ${iconeApp('clipboard-list')}<span class="dispo-indicateur dispo-indicateur-attente" role="img" aria-label="Des demandes sont en attente de traitement"></span></a>
        <button type="button" class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" aria-label="Menu personnel" title="Menu personnel">${iconeApp('user-round')}</button></header>
        <div class="dispo-content" id="dispo-contenu" tabindex="-1">${contenu}</div></div></div>`;
}

const plus = (classe = '') => `<a class="dispo-bouton dispo-bouton-principal calendrier-plus${classe}" href="#" data-formulaire-calendrier
    aria-label="Déclarer une disponibilité" title="Déclarer une disponibilité">${iconeApp('plus')}</a>`;
const copier = `<a class="dispo-bouton" href="#">${iconeApp('copy')} Copier une journée</a>`;
const copieDates = `<a class="dispo-bouton" href="#" data-copie-dates>${iconeApp('copy')} Copie dates</a>`;

function agentActif(contexte) {
    if (!contexte.autrui) return '';
    return `<div class="calendrier-agent-actif calendrier-cible"><span class="calendrier-contexte-autrui">${contexte.autrui === 'gestion' ? 'Gestion d’autrui' : 'Consultation d’autrui'}</span>
        <div class="calendrier-selecteur"><div class="calendrier-combobox"><input type="text" role="combobox" aria-expanded="false"
        aria-label="Calendrier de · rechercher par nom, prénom ou matricule" value="${agentFictif}" autocomplete="off">
        <span class="calendrier-selecteur-icone">${iconeApp('chevron-down')}</span></div></div></div>`;
}

function vues(mois) {
    return `<nav class="calendrier-commandes calendrier-vues" aria-label="Représentation">
        <a class="dispo-bouton" href="#"${mois ? '' : ' aria-current="page"'}>Semaine</a><a class="dispo-bouton" href="#"${mois ? ' aria-current="page"' : ''}>Mois</a></nav>`;
}

// Légende d'origine (_legende_semaine_personnelle.html), conservée dans la référence.
function legendeApp() {
    const entrees = Object.entries(statuts);
    return `<div class="calendrier-legende" role="group" aria-label="Légende">${entrees.slice(0, 4).map(([code, {titre, couleur}]) =>
        `<span class="calendrier-legende-statut"><span class="frise-echantillon" style="--couleur-statut: ${couleur}"></span><strong>${code}</strong> · ${titre}</span>`).join('')}
        <span><span class="frise-echantillon frise-vide"></span> Non renseigné</span>
        <details class="calendrier-legende-menu"><summary class="dispo-bouton">Légende</summary><div class="dispo-surface calendrier-menu">
        ${entrees.map(([code, {titre, couleur}]) => `<p><span class="frise-echantillon" style="--couleur-statut: ${couleur}"></span>
            <strong>${code}</strong> · ${titre} · ${code === 'IND' ? 'Indisponibilité déclarée' : 'Disponibilité déclarée'}</p>`).join('')}
        <p><span class="frise-echantillon frise-vide"></span> Non renseigné</p><p><span class="frise-echantillon frise-interdite"></span> Consultation non autorisée</p></div></details></div>`;
}

// Grille du mois figurée : chaque jour reprend la frise du même jour de la semaine fictive.
function grilleMois(donnees, declarer) {
    const ancre = utc(donnees.jours[donnees.courant].date);
    const premier = new Date(Date.UTC(ancre.getUTCFullYear(), ancre.getUTCMonth(), 1));
    const debut = new Date(premier);
    debut.setUTCDate(1 - (premier.getUTCDay() + 6) % 7);
    const lignes = [];
    for (let curseur = new Date(debut); curseur.getUTCMonth() === ancre.getUTCMonth() || curseur < premier; curseur.setUTCDate(curseur.getUTCDate() + 7)) {
        const {numero} = semaineISO(curseur);
        const jours = Array.from({length: 7}, (_, index) => {
            const jour = new Date(curseur);
            jour.setUTCDate(jour.getUTCDate() + index);
            const date = iso(jour);
            const classes = ['calendrier-mois-jour', jour.getUTCMonth() !== ancre.getUTCMonth() && 'calendrier-mois-hors',
                index >= 5 && 'calendrier-mois-weekend', jour < ancre && 'calendrier-mois-passe',
                date === iso(ancre) && 'calendrier-mois-aujourdhui calendrier-mois-selection'].filter(Boolean).join(' ');
            const segments = donnees.jours[index].segments.map(({debut: d, fin, statut}) =>
                `<span class="mini-frise-segment" style="--gauche: ${d * 100 / 1440}%; --largeur: ${(fin - d) * 100 / 1440}%; --couleur-statut: ${statuts[statut].couleur}"></span>`).join('');
            const detail = donnees.jours[index].segments.map(({debut: d, fin, statut}) => `${statut} ${heure(d)}–${heure(fin)}`).join(', ') || 'Non renseigné';
            return `<div role="cell" class="${classes}" data-jour-mois="${date}"><span class="calendrier-lecteur">${dateLongue.format(jour)} · ${detail}</span>
                <time datetime="${date}" aria-hidden="true">${jour.getUTCDate()}</time>
                <span class="mini-frise-personnelle" aria-hidden="true"><span class="mini-frise-disponibilites">${segments}</span></span>
                <div class="calendrier-mois-heures" aria-hidden="true"><span>00h</span><span>12h</span><span>24h</span></div></div>`;
        }).join('');
        lignes.push(`<div class="calendrier-mois-ligne" role="row"><div class="calendrier-mois-semaine" role="rowheader"><a href="#">${numero}</a></div>${jours}</div>`);
    }
    const entete = ['Sem.', 'Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim'].map((texte) => `<span role="columnheader">${texte}</span>`).join('');
    return `<section class="dispo-surface calendrier-mois" aria-label="Calendrier figuré de ${moisAnnee.format(ancre)}" tabindex="0">
        <div class="calendrier-mois-grille" role="table" aria-label="${moisAnnee.format(ancre)}"><div class="calendrier-mois-ligne calendrier-mois-entete" role="row">${entete}</div>
        ${lignes.join('')}</div>${declarer ? `<div class="calendrier-declaration-mois">${declarer}</div>` : ''}</section>`;
}

function contenuCalendrier({contexte, edition, semaine, panneau, actions, donnees}, flottant) {
    if (contexte.vue === 'mois') {
        return `<div class="calendrier-disposition"><div class="calendrier-contenu">${grilleMois(donnees, flottant && contexte.declarer ? plus() : '')}</div></div>`;
    }
    const disposition = `<div class="calendrier-disposition${edition ? ' calendrier-disposition-editeur' : ''}"><div class="calendrier-contenu">${semaine}
        ${flottant && contexte.declarer && !edition ? `<div class="calendrier-declaration">${plus()}</div>` : ''}</div></div>`;
    return edition ? `<div class="calendrier-espace-editeur">${disposition}${panneau}</div>${actions}` : disposition;
}

function classesPage(contexte) {
    return `dispo-page dispo-operationnel calendrier-personnel ${contexte.vue === 'mois' ? 'calendrier-avec-mois' : 'calendrier-avec-semaine'} calendrier-avec-surface${contexte.autrui ? ' calendrier-avec-selecteur' : ''}`;
}

// Application actuelle · _commandes_calendrier_personnel.html et mes_disponibilites.html.
function pageActuelle(contexte, edition, morceaux) {
    const mois = contexte.vue === 'mois';
    const {numero, an} = semaineISO(utc(morceaux.donnees.jours[0].date));
    const periode = mois ? `<strong class="calendrier-mois-periode">${majuscule(moisAnnee.format(utc(morceaux.donnees.jours[morceaux.donnees.courant].date)))}</strong>` :
        `<p class="calendrier-periode-semaine"><strong>${morceaux.periode}</strong><span>Semaine ${numero} · ${an}</span></p>`;
    const vuesEtPlus = edition ? `<div class="editeur-vues-declaration">${vues(mois)}${contexte.declarer ? `<div class="editeur-declaration">${plus()}</div>` : ''}</div>` : vues(mois);
    const outils = `<div class="calendrier-outils"><div class="calendrier-commandes calendrier-commandes-principales">
        <nav class="calendrier-commandes calendrier-periode" aria-label="Période"><a class="dispo-bouton calendrier-aujourd-hui" href="#" aria-label="Aujourd’hui" title="Aujourd’hui">Aujourd’hui</a>
        <div class="calendrier-pas"><a class="dispo-bouton" href="#" aria-label="Période précédente" title="Période précédente">${iconeApp('chevron-left')}</a>${periode}
        <a class="dispo-bouton" href="#" aria-label="Période suivante" title="Période suivante">${iconeApp('chevron-right')}</a></div></nav>
        <div class="calendrier-acces-date"><details class="calendrier-date"><summary class="dispo-bouton" aria-label="Aller à une date" title="Aller à une date">${iconeApp('calendar-days')}</summary></details></div>
        ${agentActif(contexte)}${vuesEtPlus}</div>
        <div class="calendrier-commandes calendrier-commandes-secondaires">${legendeApp()}
        <div class="calendrier-actions-secondaires">${contexte.copier ? copier : ''}</div></div></div>`;
    return `<main class="${classesPage(contexte)}"><h1 class="calendrier-lecteur">Mes disponibilités</h1><div class="calendrier-cadre">${outils}
        ${contenuCalendrier({contexte, edition, ...morceaux}, true)}</div></main>`;
}

// Proposition C6 · G6 selon les réglages, G8 appliqué : aucune légende.
function pageProposition(contexte, edition, morceaux, valeurs) {
    const mois = contexte.vue === 'mois';
    const {numero, an} = semaineISO(utc(morceaux.donnees.jours[0].date));
    const libelle = mois ? majuscule(moisAnnee.format(utc(morceaux.donnees.jours[morceaux.donnees.courant].date))) : morceaux.periode;
    const precision = !mois && valeurs.periode === 'semaine' ? `Semaine ${numero} · ${an}` : '';
    const periode = valeurs.date === 'periode' ?
        `<button type="button" class="dispo-bouton c6-periode" aria-label="Aller à une date · ${libelle}" title="Aller à une date">${iconeApp('calendar-days')}
            <span><strong>${libelle}</strong>${precision ? `<small>${precision}</small>` : ''}</span></button>` :
        `<p class="calendrier-periode-semaine c6-periode-texte"><strong>${libelle}</strong>${precision ? `<span>${precision}</span>` : ''}</p>`;
    const aujourdhui = '<a class="dispo-bouton calendrier-aujourd-hui" href="#">Aujourd’hui</a>';
    const date = valeurs.date === 'separe' ? `<button type="button" class="dispo-bouton c6-icone" aria-label="Aller à une date" title="Aller à une date">${iconeApp('calendar-days')}</button>` : '';
    const temps = `<nav class="c6-temps" aria-label="Période">${valeurs.aujourdhui === 'avant' ? aujourdhui : ''}
        <a class="dispo-bouton c6-icone" href="#" aria-label="Période précédente" title="Période précédente">${iconeApp('chevron-left')}</a>${periode}
        <a class="dispo-bouton c6-icone" href="#" aria-label="Période suivante" title="Période suivante">${iconeApp('chevron-right')}</a>
        ${valeurs.aujourdhui === 'apres' ? aujourdhui : ''}${date}</nav>`;
    const declarer = contexte.declarer ? `<a class="dispo-bouton dispo-bouton-principal c6-declarer" href="#" data-formulaire-calendrier
        aria-label="Déclarer une disponibilité" title="Déclarer une disponibilité">${iconeApp('plus')}<span>Déclarer</span></a>` : '';
    const actions = [contexte.declarer ? copieDates : '', valeurs.disposition === 'carre' ? '' : declarer].join('');
    const carre = valeurs.disposition === 'carre' && contexte.declarer ? plus(' c6-plus-carre') : '';
    const titre = valeurs.disposition === 'titre' ?
        `<div class="c6-titre-page"><h1>Mes disponibilités</h1>${actions ? `<div class="c6-actions">${actions}</div>` : ''}</div>` :
        '<h1 class="calendrier-lecteur">Mes disponibilités</h1>';
    const barre = `<div class="calendrier-outils c6-barre" data-disposition="${valeurs.disposition}">${temps}${agentActif(contexte)}
        <div class="c6-vues">${vues(mois)}${carre}</div>${valeurs.disposition !== 'titre' && actions ? `<div class="c6-actions">${actions}</div>` : ''}</div>`;
    return `<main class="${classesPage(contexte)}">${titre}<div class="calendrier-cadre">${barre}${contenuCalendrier({contexte, edition, ...morceaux}, false)}</div></main>`;
}

// B08 · titre de page, carte du calendrier et légende repliée de calendriers.mjs.
function pageB08(contexte, morceaux) {
    const mois = contexte.vue === 'mois';
    const {numero, an} = semaineISO(utc(morceaux.donnees.jours[0].date));
    const bouton = (libelle, style, icone) => `<button type="button" class="btn ${style}">${icone ? iconeB08(icone) : ''}<span>${libelle}</span></button>`;
    const fleche = (libelle, icone) => `<button type="button" class="icon-btn" aria-label="${libelle}" title="${libelle}">${iconeB08(icone)}</button>`;
    const actions = contexte.declarer ? bouton('Déclarer', 'primaire', 'plus') + bouton('Copier', 'secondaire', 'copy') + bouton('Suppression collective', 'secondaire', 'trash-2') : '';
    const aide = contexte.autrui ? `${contexte.autrui === 'gestion' ? 'Gestion' : 'Consultation'} d’autrui figurée avec le sélecteur de B08` :
        mois ? 'Vue Mois personnelle absente de B08' : 'Simulation mission 05';
    const autrui = contexte.autrui ? `<div class="autrui-select"><div class="field"><label for="agent-dispos">Calendrier de</label>
        <select id="agent-dispos"><option>Léa Martin</option></select></div></div>
        <div class="message attention" role="status">${iconeB08('triangle-alert')}<div><strong>Calendrier de Léa Martin</strong></div></div>` : '';
    const controles = `<div class="cal-controls"><div class="period-nav">${fleche('Semaine précédente', 'chevron-left')}${fleche('Semaine suivante', 'chevron-right')}
        <button class="period-date" type="button" title="Aller à une date" aria-label="Aller à une date">${iconeB08('calendar')}
        <span><strong>${morceaux.periode}</strong><small>Semaine ${numero} · ${an}</small></span></button>${bouton('Aujourd’hui', 'secondaire compact')}</div></div>`;
    const corps = mois ? `<div class="message info" role="status">${iconeB08('info')}<div><strong>B08 ne comporte pas de vue Mois personnelle sur ordinateur.</strong></div></div>` :
        `${morceaux.semaine}<details class="legend"><summary>Légende</summary><div class="calendrier-legende">${morceaux.legende}</div></details>`;
    return `<div class="page-title"><div><h1>Mes disponibilités</h1><p>${aide}</p></div>${actions ? `<div class="actions">${actions}</div>` : ''}</div>
        <div class="stack op-cal">${autrui}<section class="card cal-card" aria-label="Calendrier personnel"><div class="cal-entete">${controles}</div>${corps}</section></div>`;
}

function coquilleB08(contenu) {
    return `<aside class="sidebar"><a class="brand" href="#" title="Accueil diSPo"><img src="../mission-04-sexies-b/ressources/embleme.svg" alt="" width="42" height="42">
        <span><strong>diSPo</strong><small>${centre}</small></span></a><nav aria-label="Rubriques">${navigationB08()}</nav>
        <div class="sidebar-foot"><button class="btn neutre collapse" type="button" data-replier-menu></button></div></aside>
        <div class="shell"><header class="topbar"><nav class="breadcrumb" aria-label="Fil d’Ariane"><a href="#">Accueil</a>${iconeB08('chevron-right')}
        <strong aria-current="page">Mes disponibilités</strong></nav><div class="header-actions">
        <button type="button" class="icon-btn" aria-label="Notifications" title="Notifications simulées">${iconeB08('bell')}</button>
        <button class="avatar-btn" type="button" aria-label="Menu personnel" title="Menu personnel"><span class="avatar" aria-hidden="true">CM</span></button></div></header>
        <main class="frises-b08">${contenu}</main></div>`;
}

export function habiller({variante, scenario, ...morceaux}) {
    const contexte = contextes[scenario];
    const edition = variante !== 'b08' && contexte.donnees === 'edition';
    if (variante === 'b08') return coquilleB08(pageB08(contexte, morceaux));
    const valeurs = lireValeurs(Object.fromEntries(new URLSearchParams(location.search)));
    return coquilleApp(variante === 'proposition' ? pageProposition(contexte, edition, morceaux, valeurs) : pageActuelle(contexte, edition, morceaux));
}

// Repli du menu isolé par rendu : l'état mémorisé est confié à la galerie,
// jamais au stockage commun de l'origine.
export function activer({variante, racine}) {
    const racineCSS = document.documentElement;
    const commande = racine.querySelector('[data-replier-menu]');
    const domaine = location.origin;
    const integre = parent !== window;
    let valeurs = lireValeurs(Object.fromEntries(new URLSearchParams(location.search)));
    let memorise;
    let choixSession;
    let dernierAuto;
    let compacte = false;
    // Mode survol : le menu réduit se déploie en superposition, sans déplacer le calendrier.
    const barreLaterale = racine.querySelector('.dispo-sidebar');
    const survolPossible = matchMedia('(any-hover: hover) and (any-pointer: fine)');
    let superpose = false;
    let delaiFermeture;
    const mode = () => variante === 'proposition' ? valeurs.repli : 'manuel';
    const envoyer = (message) => { if (integre) parent.postMessage(message, domaine); };

    function attendu() {
        const automatique = innerWidth < valeurs.seuil;
        if (mode() === 'manuel') return memorise === 'reduit';
        if (mode() === 'mixte' || mode() === 'survol') return memorise ? memorise === 'reduit' : automatique;
        if (dernierAuto !== automatique) choixSession = undefined;
        dernierAuto = automatique;
        return choixSession ?? automatique;
    }

    function appliquerMenu() {
        compacte = attendu();
        if (!compacte || mode() !== 'survol') superpose = false;
        const libelle = compacte && mode() === 'survol' ? 'Maintenir le menu ouvert' : compacte ? 'Déployer le menu' : 'Réduire le menu';
        commande.setAttribute('aria-expanded', String(!compacte || superpose));
        commande.title = libelle;
        if (variante === 'b08') {
            racineCSS.classList.toggle('replie', compacte);
            commande.setAttribute('aria-label', libelle);
            commande.innerHTML = `${iconeB08(compacte ? 'panel-left-open' : 'panel-left-close')}<span>${compacte ? 'Déployer' : 'Réduire le menu'}</span>`;
        } else {
            racineCSS.dataset.navigationCompacte = String(compacte && !superpose);
            if (superpose) racineCSS.dataset.menuSurvol = 'ouvert';
            else delete racineCSS.dataset.menuSurvol;
            commande.querySelector('.dispo-nav-texte').textContent = libelle;
        }
        requestAnimationFrame(mesurer);
    }

    function mesurer() {
        const rect = (selecteur) => racine.querySelector(selecteur)?.getBoundingClientRect();
        const laterale = racine.querySelector('.dispo-sidebar, .sidebar');
        const menu = laterale?.getBoundingClientRect();
        const reserve = menu ? menu.width + Number.parseFloat(getComputedStyle(laterale).marginInlineEnd || 0) : 0;
        const piste = rect('.frise-piste, .personal-row .frise, .calendrier-mois-jour');
        const ligne = rect('.frise-jour, .personal-row:not(.cal-hour-row), .calendrier-mois-ligne:not(.calendrier-mois-entete)');
        const declarer = [...racine.querySelectorAll('[data-formulaire-calendrier], .page-title .btn.primaire')]
            .map((element) => element.getBoundingClientRect()).find((zone) => zone.width > 0);
        envoyer({type: 'mesures-commandes', mesures: {
            cadre: innerWidth,
            menu: menu ? Math.round(reserve) : null,
            superpose: superpose ? Math.round(menu.width) : null,
            piste: piste ? Math.round(piste.width) : null,
            cellule: Boolean(racine.querySelector('.calendrier-mois-jour')),
            haut: ligne ? Math.round(ligne.top + scrollY) : null,
            declarer: declarer ? (declarer.top >= 0 && declarer.bottom <= innerHeight ? 'visible' : 'hors champ') : 'absent',
        }});
    }

    let pretResolu;
    const pret = new Promise((ok) => { pretResolu = ok; });
    setTimeout(() => pretResolu(), 1500);

    commande.addEventListener('click', () => {
        const nouveau = !compacte;
        superpose = false;
        clearTimeout(delaiFermeture);
        if (mode() === 'automatique') choixSession = nouveau;
        else {
            memorise = nouveau ? 'reduit' : 'deploye';
            envoyer({type: 'menu-commandes', etat: memorise});
        }
        appliquerMenu();
    });
    addEventListener('message', (evenement) => {
        if (evenement.source !== parent || evenement.origin !== domaine || evenement.data?.type !== 'reglages-commandes') return;
        memorise = evenement.data.menu;
        if (variante === 'proposition') {
            valeurs = lireValeurs(evenement.data.valeurs);
            for (const cle of ['liens', 'groupes', 'actif', 'entete']) racineCSS.dataset[cle] = valeurs[cle];
        }
        appliquerMenu();
        pretResolu();
    });
    // Les liens et commandes de l'habillage sont figurés.
    racine.addEventListener('click', (evenement) => {
        if (evenement.target.closest('a[href="#"], .calendrier-date > summary')) evenement.preventDefault();
    });
    addEventListener('resize', () => { appliquerMenu(); });

    function ouvrirSuperpose() {
        clearTimeout(delaiFermeture);
        if (mode() !== 'survol' || !compacte || superpose) return;
        superpose = true;
        appliquerMenu();
    }
    function fermerSuperpose() {
        clearTimeout(delaiFermeture);
        if (!superpose) return;
        superpose = false;
        appliquerMenu();
    }
    if (barreLaterale) {
        // Souris ou stylet seulement : un appareil exclusivement tactile ne déclenche pas le survol.
        barreLaterale.addEventListener('pointerenter', (evenement) => {
            if (evenement.pointerType !== 'touch' && survolPossible.matches) ouvrirSuperpose();
        });
        barreLaterale.addEventListener('pointerleave', (evenement) => {
            if (evenement.pointerType === 'touch' || !superpose || barreLaterale.querySelector(':focus-visible')) return;
            delaiFermeture = setTimeout(fermerSuperpose, valeurs.delai);
        });
        // Accès clavier : le focus ouvre le menu, sa sortie ou Échap le referme.
        barreLaterale.addEventListener('focusin', ouvrirSuperpose);
        barreLaterale.addEventListener('focusout', (evenement) => {
            if (!barreLaterale.contains(evenement.relatedTarget) && !barreLaterale.matches(':hover')) fermerSuperpose();
        });
        barreLaterale.addEventListener('keydown', (evenement) => {
            if (evenement.key === 'Escape' && superpose) {
                evenement.preventDefault();
                fermerSuperpose();
            }
        });
    }
    new ResizeObserver(() => requestAnimationFrame(mesurer)).observe(racine);
    if (variante === 'proposition') for (const cle of ['liens', 'groupes', 'actif', 'entete']) racineCSS.dataset[cle] = valeurs[cle];
    appliquerMenu();
    return pret;
}
