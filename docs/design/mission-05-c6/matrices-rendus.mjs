import {archives, etats, fonctionsFiltrables, grades, nomLigne, scenarios} from './matrices-donnees.mjs';
import {modesCommandes, presentations, secondaires} from './matrices-reglages.mjs';

export const statiques = '../../../app/planning/static/planning/';
export const echapper = (valeur = '') => String(valeur).replace(/[&<>"']/g, (c) =>
    ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'})[c]);
export const icone = (nom) => `<svg class="dispo-icone" aria-hidden="true" focusable="false"><use href="${statiques}vendor/lucide/lucide.svg#${nom}"></use></svg>`;
export const bouton = (action, texte, classe = '', attributs = '') =>
    `<button type="button" class="dispo-bouton ${classe}" data-action="${action}" ${attributs}>${texte}</button>`;
export const boutonIcone = (action, nom, libelle, attributs = '') =>
    bouton(action, icone(nom), 'dispo-bouton-icone', `aria-label="${libelle}" title="${libelle}" ${attributs}`);
export const option = (valeur, texte, selection) =>
    `<option value="${echapper(valeur)}"${valeur === selection ? ' selected' : ''}>${echapper(texte)}</option>`;
export const dateLisible = (date) => date ? date.split('-').reverse().join('/') : '—';

const famillesNavigation = [
    ['Quotidien', [['Mes disponibilités', 'clock-3'], ['Planning de l’équipe', 'calendar-days']]],
    ['Centre', [['Annuaire', 'users'], ['Mon profil', 'user-round']]],
    ['Gestion', [['Demandes à traiter', 'clipboard-list'], ['Référentiels', 'notebook-tabs'],
        ['Fonctions et qualifications', 'layout-grid'], ['Habilitations', 'shield-check'], ['Journal des actions', 'history']]],
];
export const titreFamille = (definition) => definition.famille === 'terrain' ? 'Fonctions et qualifications' : 'Habilitations';

export function coquille(titre, contenu) {
    const marque = `<a class="dispo-marque" href="#dispo-contenu" aria-label="diSPo · Centre de démonstration"><img src="${statiques}logo_dispo.svg" alt="" width="40" height="40">
        <span class="dispo-marque-texte"><strong>diSPo</strong><small>Centre de démonstration</small></span></a>`;
    const lien = ([libelle, glyphe], courant) => `<a class="dispo-nav-lien" href="#dispo-contenu" title="${libelle}"${courant ? ' aria-current="page"' : ''}>
        ${icone(glyphe)}<span class="dispo-nav-texte">${libelle}</span></a>`;
    return `<a class="dispo-acces-contenu" href="#dispo-contenu">Aller au contenu</a>
        <div class="dispo-layout"><aside class="dispo-sidebar">${marque}<nav aria-label="Navigation principale">${famillesNavigation
    .map(([groupe, liens]) => `<section class="dispo-nav-groupe"><h2>${groupe}</h2><ul>${liens
    .map((item) => `<li>${lien(item, item[0] === titre)}</li>`).join('')}</ul></section>`).join('')}</nav>
        ${boutonIcone('navigation', 'panel-left-open', 'Replier ou déployer la navigation', 'data-navigation')}</aside>
        <div class="dispo-colonne"><header class="dispo-entete"><nav class="dispo-fil" aria-label="Fil d’Ariane"><span aria-current="page">${titre}</span></nav>
        <div class="dispo-titre-mobile">${marque}</div>${boutonIcone('compte', 'user-round', 'Menu personnel')}</header>
        <div class="dispo-content" id="dispo-contenu" tabindex="-1">${contenu}</div></div></div>
        <nav class="dispo-barre-mobile" aria-label="Navigation mobile">${[['Planning', 'calendar-days'], ['Mes dispos', 'clock-3'], ['Menu', 'menu']]
    .map((item) => lien(item, item[0] === 'Menu')).join('')}</nav>`;
}

export const trisAgents = {nom: 'Nom', prenom: 'Prénom', matricule: 'Matricule', grade: 'Grade', statut: 'Statut'};
export const trisProfils = {nom: 'Nom', titulaires: 'Titulaires'};

export function champsFiltres(definition, groupes, filtres) {
    if (definition.gestion) return `<label class="m-case"><input name="archives" type="checkbox"${filtres.archives ? ' checked' : ''}> Inclure les profils archivés</label>`;
    return `<label class="m-champ">Grade<select name="grade">${option('', 'Tous les grades', filtres.grade)}
        ${grades.map((grade) => option(grade, grade, filtres.grade)).join('')}</select></label>
        <label class="m-champ">Fonction<select name="fonction">${option('', 'Toutes les fonctions', filtres.fonction)}
        ${fonctionsFiltrables.map((f) => option(f.id, f.nom, filtres.fonction)).join('')}</select></label>
        ${definition.dates ? `<label class="m-champ">Catégorie<select name="categorie">${option('', 'Toutes les catégories', filtres.categorie)}
        ${groupes.map((g) => option(g.id, g.nom, filtres.categorie)).join('')}</select></label>
        <label class="m-champ">Qualification<select name="qualification">${option('', 'Toutes les qualifications', filtres.qualification)}
        ${groupes.filter((g) => !filtres.categorie || g.id === filtres.categorie).flatMap((g) => g.colonnes)
        .map((c) => option(c.id, c.nom, filtres.qualification)).join('')}</select></label>` : ''}
        <label class="m-case"><input name="desactives" type="checkbox"${filtres.desactives ? ' checked' : ''}> Désactivés inclus</label>`;
}

const recherche = (gestion) => `<div class="recherche-annuaire-champ">
    <label class="texte-accessible" for="recherche-matrice">Rechercher ${gestion ? 'un profil' : 'un agent'}</label>
    <input id="recherche-matrice" type="search" autocomplete="off" placeholder="${gestion ? 'Rechercher un profil…' : 'Nom, prénom, matricule…'}"></div>`;

const libelleColonnes = 'Colonnes visibles';
const optionsSecondaires = [
    ['filtres', 'list-filter', 'Filtres'], ['tri', 'arrow-up-down', 'Tri'], ['colonnes', 'columns-3', libelleColonnes],
    ['compacter', 'panel-left-close', 'Compacter toutes les colonnes'], ['retablir-affichage', 'refresh-cw', 'Rétablir l’affichage'],
    ['ordre', 'grip-horizontal', 'Réorganiser'],
    ['legende', 'circle-help', 'Légende'], ['commandes', 'sliders-horizontal', 'Mode de commandes'],
];
const menu = () => `<div class="m-menu">
    ${boutonIcone('options', 'ellipsis', 'Options de la matrice', 'aria-expanded="false" aria-controls="m-options"')}
    <ul class="dispo-surface m-options" id="m-options" hidden aria-label="Options de la matrice">
    ${optionsSecondaires.map(([action, glyphe, libelle]) => `<li>${bouton(action,
        icone(glyphe) + libelle + (action === 'filtres' ? ' <span data-filtres-menu></span>' : '')
        + (action === 'tri' ? ' <small data-tri-menu></small>' : ''), 'm-entree')}</li>`).join('')}</ul>
    </div>`;

const enTete = (mode, definition, proposition) => {
    const titre = proposition ? scenarios[mode] : titreFamille(definition);
    return `<header class="entete-interface-agents dispo-entete-creation m-titre"><h1 id="titre-matrice">${titre}</h1>
        ${definition.gestion ? bouton('ajouter-profil', icone('plus') + ' Ajouter un profil', 'dispo-bouton-principal m-ajouter',
        'aria-label="Ajouter un profil"') : ''}
        ${proposition ? bouton('etendre', icone('external-link') + ' <span>Agrandir</span>', 'm-etendre',
        'aria-label="Agrandir la matrice" title="Agrandir la matrice" aria-pressed="false"') : ''}</header>`;
};

const onglets = (mode, definition) => `<nav class="onglets-matrice dispo-onglets" aria-label="${titreFamille(definition)}">
    ${Object.entries(scenarios).filter(([id]) => (['fonctions', 'qualifications'].includes(id)) === (definition.famille === 'terrain'))
        .map(([id, libelle]) => `<a class="bouton-agents" href="?scenario=${id}" data-scenario="${id}"${id === mode ? ' aria-current="page"' : ''}>${libelle}</a>`).join('')}</nav>`;

function collectif(definition, jeu) {
    const actions = definition.dates ? [['attribution', 'Attribuer'], ['retrait', 'Retirer'], ['modification', 'Modifier les dates']]
        : [['attribution', 'Attribuer'], ['retrait', 'Retirer']];
    return `<div class="m-collectif-contenu">
        ${definition.famille === 'terrain' ? '<p>Sélectionnez un ou plusieurs agents dans la matrice.</p>' : ''}
        <div class="champs-interface-agents">
        <label class="m-champ">${definition.element}<select id="cible-collective"></select></label>
        ${definition.famille === 'terrain' ? `<label class="m-champ">Action<select id="action-collective">
            ${actions.filter(([id]) => jeu !== 'delegation' || id === 'attribution').map(([id, libelle]) => option(id, libelle)).join('')}</select></label>` : ''}
        ${definition.dates ? `<label class="m-champ">Début de validité<input type="date" id="debut-collectif"></label>
            <label class="m-champ">Fin de validité<input type="date" id="fin-collective"></label>` : ''}</div>
        ${definition.dates ? '<label class="m-case"><input type="checkbox" id="effacer-dates"> Effacer les dates laissées vides lors d’une modification</label>' : ''}
        <div class="actions-interface-agents">${definition.famille === 'terrain'
        ? bouton('collectif-appliquer', 'Appliquer à la sélection', 'dispo-bouton-principal')
        : actions.map(([id, libelle]) => bouton('collectif-appliquer', libelle, '', `data-operation="${id}"`)).join('')}</div>
    </div>`;
}

const region = (mode) => `<div class="conteneur-tableau-agents conteneur-matrice m-grille" id="m-grille" tabindex="0" role="region" aria-label="Matrice · ${scenarios[mode]}">
    <table class="tableau-agents matrice-qualifications" aria-labelledby="titre-matrice"></table></div>`;

function barreLot() {
    return `<div class="barre-lot-qualifications carte-interface-agents m-lot" hidden>
        <output class="bilan-lot-qualifications" id="bilan-lot" aria-live="polite"></output>
        <div class="actions-interface-agents m-actions-lot">
        ${bouton('annuler-lot', 'Annuler', '', 'aria-label="Annuler le lot"')}
        ${bouton('aperçu', '<span class="m-long">Vérifier les modifications</span><span class="m-court">Vérifier</span>',
        'dispo-bouton-principal', 'aria-label="Vérifier les modifications"')}</div>
        <div class="m-alerte-lot" id="alerte-lot" hidden><p id="information-lot"></p>
        ${bouton('voir-lot', 'Détail du lot')} ${bouton('afficher-colonnes-lot', 'Afficher les colonnes du lot', '', 'hidden')}
        ${bouton('afficher-filtres-lot', 'Réafficher les résultats du lot', '', 'hidden')}</div>
    </div>`;
}

export function ecran(mode, catalogue, filtres, proposition, jeu) {
    const {definition, groupes} = catalogue;
    const {famille, dates, gestion} = definition;
    const compteur = `<p class="compteur-matrice" id="compteur" role="status"></p>`;
    const dateAide = dates ? ' Le bouton Dates ouvre les dates de validité.' : '';
    const rechercheActuelle = `<form class="recherche-annuaire filtres-agents filtres-matrice" id="m-recherche-actuelle">
        ${recherche(gestion)}<details class="recherche-annuaire-filtres" id="m-filtres-actuels">
        <summary>Filtres <span data-filtres-menu></span></summary><div class="champs-interface-agents" id="m-filtres-inline">
        ${champsFiltres(definition, groupes, filtres)}</div></details><div class="dispo-criteres" id="criteres-actifs" hidden></div>
        ${bouton('effacer-filtres', 'Réinitialiser')}</form>
        <p id="etat-recherche" role="status"></p>`;
    const auDessus = proposition ? `<div class="m-outils">
        ${recherche(gestion)}<div class="m-directes">
        ${bouton('filtres', 'Filtres <span data-filtres-menu></span>')} ${bouton('tri', 'Tri <small data-tri-menu></small>')}
        ${bouton('colonnes', libelleColonnes)}</div>${menu()}
        ${bouton('presentation', 'Par ' + (gestion ? 'profil' : 'agent'), 'm-presentation', 'aria-pressed="false"')}
        <div class="m-resultats">${compteur}<span id="filtres-actifs" class="m-criteres"></span>
        ${bouton('collectif', 'Sélection <span id="total-selection"></span>', 'm-collectif-bouton', 'aria-haspopup="dialog"')}</div>
        <p class="m-annonce" id="etat-recherche" role="status"></p>
        <div class="m-reorganiser" hidden><strong>Réorganiser les colonnes</strong>
        <span>Poignées, flèches du clavier ou panneau.</span>
        ${bouton('ordre', 'Panneau')} ${bouton('terminer-ordre', 'Terminer')}</div>
        </div>` : `${onglets(mode, definition)}${rechercheActuelle}
        <ul class="legende-qualifications carte-interface-agents" aria-label="États des cellules">${legende(mode, false)}</ul>
        ${famille === 'terrain' ? `<p class="aide-qualifications">Cliquez sur une cellule modifiable pour préparer ou annuler une attribution ou un retrait.${dateAide}</p>` : ''}
        <div data-ordre-matrice><details id="ordre-actuel"><summary class="dispo-bouton dispo-bouton-neutre">Réorganiser</summary>
        <p>Déplacez les groupes ou les colonnes d’un même groupe. Vous pouvez aussi utiliser les flèches sur les poignées.</p>
        <div class="dispo-actions">${bouton('ordre', 'Réorganiser')} ${bouton('ordre-defaut', 'Restaurer l’ordre officiel')}</div></details></div>`;
    const grille = `<div class="zone-matrice m-zone" id="resultats-matrice">
        ${!proposition ? `${compteur}<details class="carte-interface-agents actions-qualifications habilitations-collectif"><summary>Action sur la sélection</summary>
        ${collectif(definition, jeu)}</details>` : ''}
        ${region(mode)}${proposition ? '<section id="m-fiche" class="m-fiche" aria-label="Vue par entité" hidden></section>' : ''}
        ${proposition || famille === 'terrain' ? barreLot() : ''}</div>
        ${!proposition && famille === 'droits' ? barreLot() : ''}`;
    return coquille(titreFamille(definition), `<main class="interface-agents qualifications-collectives m-travail"
        ${famille === 'droits' ? `data-matrice-droits="${mode}" data-interactif` : ''}>
        ${enTete(mode, definition, proposition)}${auDessus}${grille}
        <dialog class="dialogue-qualification m-dialogue" id="m-dialogue" aria-labelledby="titre-dialogue">
        <div class="m-dialogue-entete"><h2 id="titre-dialogue" tabindex="-1"></h2>
        ${boutonIcone('fermer', 'x', 'Fermer le dialogue')}</div><div id="contenu-dialogue"></div></dialog>
    </main>`);
}

export function legende(mode, proposition, cercle = false) {
    const qualifications = ['absente', 'valide', 'proche', 'expiree', 'future', 'archivee'];
    const liste = mode === 'qualifications' ? qualifications : mode === 'fonctions' ? ['fonction', 'absente', 'fonctionArchive']
        : mode === 'individuelles' ? ['direct', 'absent'] : ['attribue', 'absent'];
    const marqueurs = ['attribution', ...(mode === 'qualifications' ? ['modification'] : []), 'retrait'];
    return [...liste, ...marqueurs].map((id) => `<li>${etatVisuel(id, {proposition, cercle})}</li>`).join('')
        + (mode === 'individuelles' ? `<li>${icone('shield-check')} Hérité · consulter les sources</li>` : '')
        + `<li>${icone('lock-keyhole')} Lecture seule</li>`;
}

function etatVisuel(id, {proposition, cercle = false, lecture = false} = {}) {
    const etat = etats[id];
    const dessin = id === 'expiree' && cercle ? 'circle-alert' : etat.icone;
    const garder = id === 'proche' && !cercle || id === 'expiree' && !cercle || ['attribution', 'retrait', 'modification', 'obsolete'].includes(id);
    return `<span class="etat-cellule-matrice etat-${etat.code}${garder ? ' m-repere-obligatoire' : ''}"
        ${['attribution', 'retrait', 'modification', 'obsolete'].includes(id) ? `data-ton-cellule="${id}"` : ''}>
        ${dessin ? icone(dessin) : `<span class="glyphe-cellule-matrice" aria-hidden="true">${etat.symbole}</span>`}
        ${proposition ? `<span class="m-complet">${etat.libelle}</span><span class="m-abrege" aria-hidden="true">${etat.court}</span>`
        : `<span>${etat.libelle}</span>`}
        ${lecture ? icone('lock-keyhole') + '<span class="texte-accessible">Lecture seule</span>' : ''}</span>`;
}

export function renduCellule(ligne, col, cellule, operation, contexte) {
    const {proposition, definition, cercle, complet} = contexte;
    const qualif = definition.dates;
    const terrain = definition.famille === 'terrain';
    const id = operation?.obsolete ? 'obsolete' : operation?.action ?? cellule.etat;
    const entier = `${nomLigne(ligne)} · ${col.nom}`;
    const infos = etats[id].libelle + (cellule.modifiable ? '' : ' · Lecture seule');
    const commande = operation ? 'Annuler la modification' : cellule.presente ? 'Préparer le retrait' : 'Préparer l’attribution';
    const attributs = `data-ligne="${ligne.id}" data-col="${col.id}"`;
    const renduEtat = etatVisuel(id, {proposition: proposition && !complet, cercle, lecture: !cellule.modifiable});
    const action = cellule.modifiable ? `<button type="button" class="${terrain ? 'basculer-cellule' : 'commande-cellule-habilitation'} m-cellule-action"
        data-action="cellule" ${attributs} aria-label="${echapper(commande + ' · ' + entier + ' · ' + infos)}"
        aria-pressed="${Boolean(operation && operation.action !== 'modification')}" title="${echapper(infos)}">${renduEtat}</button>`
        : `<span class="m-etat-statique" title="${echapper(infos)}" aria-label="${echapper(infos)}">${renduEtat}</span>`;
    const debut = operation?.action === 'modification' || operation?.action === 'attribution' ? operation.debut : cellule.debut;
    const fin = operation?.action === 'modification' || operation?.action === 'attribution' ? operation.fin : cellule.fin;
    const dates = qualif && (cellule.presente || cellule.modifiable) ? `<div class="validite-cellule">
        ${debut || fin ? `<small title="Début ${dateLisible(debut)} · Fin ${dateLisible(fin)}">${fin ? 'Fin ' + dateLisible(fin) : 'Début ' + dateLisible(debut)}</small>` : ''}
        <button type="button" class="dates-cellule" data-action="dates" ${attributs} aria-haspopup="dialog" aria-label="${echapper('Dates · ' + entier)}"
        title="${echapper('Dates · ' + entier)}">${icone('calendar')} <span>Dates</span></button></div>` : '';
    const sources = cellule.sources.length && (proposition ? `<button type="button" class="m-sources" data-action="sources" ${attributs}
        aria-haspopup="dialog" aria-label="${echapper('Sources héritées · ' + entier)}" title="Consulter les sources héritées">
        ${icone('shield-check')} <span>Hérité</span></button>` : `<details class="sources-habilitation"><summary aria-label="${echapper('Sources héritées · ' + entier)}">
        ${icone('shield-check')} Hérité</summary><span class="provenance-habilitations">${cellule.sources.map(echapper).join(', ')}</span></details>`);
    return `<div class="m-cellule-interne ${terrain ? 'contenu-cellule-qualification' : 'symboles-habilitations'}"${complet ? ' data-complet' : ''}>
        ${action}${dates}${sources || ''}</div>`;
}

function triColonne(id, texte, classe, contexte, rowspan) {
    const {tri, sens, proposition} = contexte;
    const actif = id === tri;
    const titre = `Trier par ${texte}${actif ? (sens === 'asc' ? ' · croissant' : ' · décroissant') : ''}`;
    const fleche = actif ? icone(sens === 'asc' ? 'arrow-up' : 'arrow-down') : '';
    return `<th scope="col" ${rowspan} class="colonne-triable ${classe}" data-col="${id}"
        ${actif ? `aria-sort="${sens === 'asc' ? 'ascending' : 'descending'}"` : ''}>
        <a href="#" class="m-tri-entete" data-action="tri-direct" data-tri="${id}" aria-label="${titre}" title="${titre}">${texte}${fleche}</a>
        ${proposition ? enteteTactile(id, texte, fleche) + separateur(id, texte) : ''}</th>`;
}

const enteteTactile = (id, texte, fleche) => `<button class="m-titre-colonne m-entete-tactile" type="button" data-action="intitule"
    data-col="${id}" aria-label="${echapper(texte)} · Tri et largeur" aria-haspopup="dialog">${echapper(texte)}${fleche}</button>`;

const separateur = (id, titre) => `<div role="separator" aria-orientation="vertical" aria-label="Largeur · ${echapper(titre)}"
    title="Redimensionner · double-clic pour ajuster" aria-keyshortcuts="ArrowLeft ArrowRight Enter Home End" aria-controls="m-grille" tabindex="0" class="m-separateur" data-largeur="${id}"></div>`;
const poignee = (id, titre, groupe = false) => `<button type="button" class="dispo-poignee-matrice" data-poignee="${id}"
    data-type-ordre="${groupe ? 'groupe' : 'colonne'}" aria-label="Déplacer ${echapper(titre)}" title="Déplacer ${echapper(titre)}">
    ${icone(groupe ? 'grip-horizontal' : 'grip-vertical')}</button>`;

function enTetes(groupes, contexte, extras) {
    const {definition, proposition, ordreActif, mode} = contexte;
    const deuxLignes = groupes.length > 0 && (definition.famille === 'droits' || definition.dates);
    const rowspan = deuxLignes ? 'rowspan="2"' : '';
    const retenues = new Set(extras);
    const selection = `<th scope="col" class="selection-matrice" data-identification data-col="selection" ${rowspan}>
        <label class="m-case-selection"><input id="selection-toutes" data-action="selection-toutes" type="checkbox"
        aria-label="Sélectionner toutes les lignes affichées et sélectionnables"></label></th>`;
    const libelleIdentite = definition.gestion ? 'Profil' : 'Agent';
    const triIdentite = ['nom', 'prenom'].includes(contexte.tri);
    const flecheIdentite = triIdentite ? icone(contexte.sens === 'asc' ? 'arrow-up' : 'arrow-down') : '';
    const ids = proposition ? `<th scope="col" class="m-identite" data-identification data-col="identite" ${rowspan}
        ${triIdentite ? `aria-sort="${contexte.sens === 'asc' ? 'ascending' : 'descending'}"` : ''}>
        <button class="m-titre-colonne m-tri-entete" type="button" data-action="tri-direct" data-tri="nom" aria-label="Trier par nom">
        ${libelleIdentite}${flecheIdentite}</button>
        ${enteteTactile('identite', libelleIdentite, flecheIdentite)}${separateur('identite', libelleIdentite)}</th>`
        : triColonne('nom', 'Nom', 'nom-matrice m-id-source', contexte, rowspan)
        + (definition.gestion ? '' : triColonne('prenom', 'Prénom', 'prenom-matrice m-id-source', contexte, rowspan));
    const secondairesVisibles = extras.filter((id) => id !== 'archives').map((id) => triColonne(id, secondaires[id],
        id === 'grade' && mode === 'fonctions' || id === 'grade' && mode === 'qualifications' ? 'grade-matrice'
            : id === 'titulaires' || id === 'matricule' && definition.famille === 'droits' ? id + '-matrice' : '', contexte, rowspan)).join('');
    const archivesEntete = retenues.has('archives') ? `<th scope="col" class="archives-matrice" data-col="archives" ${rowspan}>
        ${proposition ? '<button class="m-titre-colonne" type="button" data-action="intitule" data-col="archives">Archives</button>' : 'Qualifications archivées'}
        ${proposition ? separateur('archives', secondaires.archives) : ''}</th>` : '';
    const colonnes = groupes.flatMap((g) => g.colonnes.map((c) => `<th scope="col" data-ordre-colonne="${c.id}" data-col="${c.id}"
        data-groupe-colonne="${g.id}" class="m-entete-metier">
        ${proposition ? `<button class="m-titre-colonne" type="button" data-action="intitule" data-col="${c.id}"
            aria-label="${echapper(c.nom + (c.archive ? ' · archivé' : ''))}" title="${echapper(c.nom)}">
            <span class="m-intitule-complet">${echapper(c.nom + (c.archive ? ' (archivé)' : ''))}</span>
            <span class="m-intitule-court" aria-hidden="true">${echapper(c.court + (c.archive ? ' · arch.' : ''))}</span></button>`
        : echapper(c.nom + (c.archive && mode === 'profils' ? ' (archivé)' : '')) + (c.archive && mode !== 'profils' ? '<small>Archivée</small>' : '')}
        ${!proposition || ordreActif ? poignee(c.id, c.nom) : ''}
        ${proposition ? separateur(c.id, c.nom) : ''}</th>`)).join('');
    const groupesEntete = groupes.map((g) => `<th colspan="${g.colonnes.length}" scope="colgroup" class="categorie-matrice m-entete-groupe" data-ordre-groupe="${g.id}">
        ${proposition ? `<button type="button" class="m-libelle-groupe" data-action="intitule-groupe" data-groupe="${g.id}"
            title="${echapper(g.nom)}">${echapper(g.nom)}</button>` : echapper(g.nom)}
        ${!proposition || ordreActif ? poignee(g.id, g.nom, true) : ''}</th>`).join('');
    return `<thead><tr>${selection}${ids}${secondairesVisibles}${deuxLignes ? groupesEntete : colonnes}${archivesEntete}</tr>
        ${deuxLignes ? `<tr>${colonnes || '<th class="texte-accessible">Colonnes métier masquées</th>'}</tr>` : ''}</thead>`;
}

function identite(ligne, contexte) {
    const {definition, proposition, selectionnable, selection} = contexte;
    const nom = echapper(nomLigne(ligne));
    const lien = (contenu, classe = '') => `<a href="#agent-${ligne.id}" data-action="identite" data-ligne="${ligne.id}" class="${classe}"
        title="${nom}" aria-label="${nom}${definition.gestion ? '' : ' · ' + ligne.id}">${contenu}</a>`;
    const marque = ligne.archive ? 'Archivé' : ligne.reserve ? 'Réservé' : ligne.protege || !selectionnable ? 'Protégé'
        : ligne.statut === 'Désactivé' ? 'Désactivé' : '';
    const choix = `<td class="selection-matrice" data-identification data-col="selection">${selectionnable ? `<label class="m-case-selection">
        <input type="checkbox" data-action="selection" data-ligne="${ligne.id}" aria-label="Sélectionner ${nom}${definition.gestion ? '' : ' · ' + ligne.id}"
        ${selection ? 'checked' : ''}></label>` : ''}</td>`;
    if (!proposition) {
        const nomAffiche = ligne.nom || (definition.famille === 'droits' ? ligne.id : '—');
        return choix + `<th scope="row" class="nom-matrice m-id-source" data-col="nom">${lien(echapper(nomAffiche))}${ligne.archive ? ' · Archivé' : ''}</th>
        ${definition.gestion ? '' : `<td class="prenom-matrice m-id-source" data-col="prenom">${lien(echapper(ligne.prenom || '—'))}</td>`}`;
    }
    const complet = definition.gestion ? nom : `<span>${echapper(ligne.nom || ligne.prenom)}</span>${ligne.nom && ligne.prenom ? ` <span>${echapper(ligne.prenom)}</span>` : ''}`;
    const repere = !definition.gestion && (ligne.homonyme || !ligne.nom);
    return choix + `<th scope="row" class="m-identite" data-identification data-col="identite">
        ${lien(`<span class="m-nom-complet">${complet}</span><span class="m-nom-court" aria-hidden="true">${echapper(ligne.court)}</span>`)}
        <small class="m-repere-identite${repere ? '' : ' m-repere-optionnel'}">${definition.gestion ? echapper(ligne.repere || '') : ligne.id}</small>
        ${marque ? `<small class="m-marque">${marque}</small>` : ''}</th>`;
}

function informationSecondaire(ligne, id, terrain, selectionnable) {
    let valeur = ligne[id] ?? '';
    if (id === 'titulaires') valeur = ligne.nombre;
    if (id === 'matricule') valeur = ligne.id;
    if (id === 'grade' && terrain) {
        const galon = valeur === 'Sapeur' ? 'sapeur-deuxieme-classe' : valeur.toLowerCase();
        return `<span class="dispo-grade"><span class="dispo-galon" aria-hidden="true">${galon
            ? `<img src="${statiques}galons/${echapper(galon)}.svg" width="24" height="24" alt="">` : ''}</span>
            <span>${echapper(valeur || 'Sans grade')}</span></span>`;
    }
    if (id === 'statut') return `<span${valeur === 'Désactivé' ? ' class="inactif"' : ''}>${echapper(valeur)}</span>${!selectionnable ? '<small>Compte protégé</small>' : ''}`;
    return echapper(valeur);
}

export function archivesLigne(ligne, supplement, categorie) {
    const liste = (ligne.id === '00042' ? [...archives, ...supplement] : ligne.id === '00105' ? archives.slice(0, 1) : []);
    return liste.filter((a) => !categorie || !a.groupe || a.groupe === categorie);
}

export function detailArchives(archivesAgent) {
    return archivesAgent.map((archive) => `<div class="qualification-archivee">${icone('archive')} ${echapper(archive.nom)} · Archivée
        <small>${echapper(archive.categorie)}</small>
        <small>Début ${dateLisible(archive.debut)} · Fin ${dateLisible(archive.fin)}</small></div>`).join('');
}

function celluleArchives(ligne, archivesAgent, proposition) {
    if (!archivesAgent.length) return '—';
    if (!proposition) return detailArchives(archivesAgent);
    const nombre = archivesAgent.length;
    const pluriel = nombre > 1 ? 's' : '';
    const nom = echapper(nomLigne(ligne) + ' · ' + ligne.id);
    const libelle = `${nombre} qualification${pluriel} archivée${pluriel} · ${nom}`;
    return bouton('archives', `${icone('archive')} <span>${nombre}</span>`, 'm-archives',
        `data-ligne="${ligne.id}" aria-haspopup="dialog" aria-label="${libelle}" title="${libelle}"`);
}

export function grilleHTML(lignes, groupes, extras, contexte) {
    const {definition, proposition, selection, cellule, operation, selectionnable, creations, archivesSupplementaires, categorie} = contexte;
    const cols = groupes.flatMap((g) => g.colonnes);
    const secondairesVisibles = extras.filter((id) => id !== 'archives');
    const avant = ['selection', ...(proposition ? ['identite'] : definition.gestion ? ['nom'] : ['nom', 'prenom']), ...secondairesVisibles];
    const col = (id) => `<col data-col="${id}">`;
    const colgroup = `<colgroup>${avant.map(col).join('')}</colgroup>${groupes.map((g) => `<colgroup>${g.colonnes.map((c) => col(c.id)).join('')}</colgroup>`).join('')}
        ${extras.includes('archives') ? `<colgroup>${col('archives')}</colgroup>` : ''}`;
    const largeur = avant.length + cols.length + Number(extras.includes('archives'));
    const lignesNormales = lignes.map((ligne) => {
        const selectionnee = selection.has(ligne.id);
        const possible = selectionnable(ligne);
        const identifiant = identite(ligne, {...contexte, selectionnable: possible, selection: selectionnee});
        const secondairesHTML = secondairesVisibles.map((id) => `<td data-col="${id}">${informationSecondaire(ligne, id, definition.famille === 'terrain', possible)}</td>`).join('');
        const cellules = cols.map((c) => `<td class="cellule-qualification m-cellule" data-ligne="${ligne.id}" data-col="${c.id}"
            data-ordre-colonne="${c.id}"${operation(ligne.id, c.id) ? ' data-modifiee' : ''}>${renduCellule(ligne, c, cellule(ligne, c), operation(ligne.id, c.id), contexte)}</td>`).join('');
        const archivesHTML = extras.includes('archives') ? `<td data-col="archives">${celluleArchives(ligne,
            archivesLigne(ligne, archivesSupplementaires, categorie), proposition)}</td>` : '';
        return `<tr id="agent-${ligne.id}" data-ligne="${ligne.id}"${selectionnee ? ' data-selectionnee' : ''}>
            ${identifiant}${secondairesHTML}${cellules}${archivesHTML}</tr>`;
    }).join('');
    const brouillons = creations.map((profil) => `<tr data-creation data-ligne="${profil.id}">
        <td class="selection-matrice" data-col="selection">${boutonIcone('retirer-creation', 'x', 'Annuler la création', `data-ligne="${profil.id}"`)}</td>
        <th scope="row" class="${proposition ? 'm-identite' : 'nom-matrice'}" data-col="${proposition ? 'identite' : 'nom'}">
        <label class="texte-accessible" for="nom-${profil.id}">Nom du nouveau profil</label><input id="nom-${profil.id}" data-creation-nom="${profil.id}"
        value="${echapper(profil.nom)}" placeholder="Nom du profil" maxlength="150"></th>
        ${secondairesVisibles.map((id) => `<td data-col="${id}">0</td>`).join('')}
        ${cols.map((c) => `<td class="cellule-qualification m-cellule" data-col="${c.id}">${bouton('creation-droit',
        profil.droits.includes(c.id) ? '✓' : '–', 'droit-nouveau-profil',
        `data-ligne="${profil.id}" data-col="${c.id}" aria-label="${echapper(c.nom)}" aria-pressed="${profil.droits.includes(c.id)}"`)}</td>`).join('')}</tr>`).join('');
    return colgroup + enTetes(groupes, contexte, extras) + `<tbody>${lignesNormales || `<tr><td colspan="${largeur}">Aucun résultat.</td></tr>`}${brouillons}</tbody>`;
}

export function vueFiche(ligne, contexte, groupes, sansEmphase = false) {
    const {definition, operation, cellule, selection, selectionnable, archivesSupplementaires, categorie} = contexte;
    const archivesAgent = definition.dates ? archivesLigne(ligne, archivesSupplementaires, categorie) : [];
    const marque = ligne.archive ? 'Archivé' : ligne.reserve ? 'Réservé' : ligne.protege ? 'Protégé' : ligne.statut || '';
    const titre = sansEmphase ? '' : `<h2 class="m-titre-fiche">${echapper(nomLigne(ligne))}</h2>`;
    return `${titre}<p class="m-info-fiche">${definition.gestion ? `${ligne.nombre} titulaire(s)`
        : `${ligne.id} · ${echapper(ligne.grade || 'Sans grade')}`} ${marque ? ' · ' + marque : ''}</p>
        ${selectionnable(ligne) ? `<label class="m-case"><input type="checkbox" data-action="selection"
        data-ligne="${ligne.id}"${selection.has(ligne.id) ? ' checked' : ''}> Sélectionner ${definition.gestion ? 'ce profil' : 'cet agent'}</label>` : ''}
        ${groupes.map((g) => `<section class="m-groupe-fiche">${g.nom ? `<h3>${echapper(g.nom)}</h3>` : ''}
            <ul>${g.colonnes.map((c) => `<li data-col="${c.id}"><strong>${echapper(c.nom)}${c.archive ? ' · Archivé' : ''}</strong>
            <div class="m-fiche-cellule">${renduCellule(ligne, c, cellule(ligne, c), operation(ligne.id, c.id), {...contexte, complet: true})}</div></li>`).join('')}</ul></section>`).join('')}
        ${archivesAgent.length ? `<section class="m-groupe-fiche"><h3>Qualifications archivées</h3>
        <div class="m-detail-archives">${detailArchives(archivesAgent)}</div></section>` : ''}`;
}

export function panneauPreferences(choix) {
    return `<label class="m-champ">Densité des commandes<select id="choix-commandes">${Object.entries(modesCommandes)
        .map(([id, libelle]) => option(id, libelle, choix.commandes)).join('')}</select></label>
        <label class="m-champ">Présentation<select id="choix-presentation">${Object.entries(presentations)
        .map(([id, libelle]) => option(id, libelle, choix.presentation)).join('')}</select></label>`;
}

export {collectif};
