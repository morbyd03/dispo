import {celluleInitiale, lotExemple, nomLigne, ligneSelectionnable, lireCatalogue, scenarios, validite} from './matrices-donnees.mjs';
import {appliquerOrdre, champsDonnees, compterColonnesVisibles, largeurAppliquee, lirePreferences, lireValeurs, mesuresColonne,
    memoriserOrdre, modesCommandes, retablirPreferencesAffichage, secondaires} from './matrices-reglages.mjs';
import {archivesLigne, bouton, champsFiltres, collectif, detailArchives, ecran, echapper, grilleHTML, icone, legende, option, panneauPreferences,
    renduCellule, statiques, trisAgents, trisProfils, vueFiche} from './matrices-rendus.mjs';
import {actionsDialogue, detailEntete, dialogueColonnes, dialogueDates, dialogueLot, dialogueOrdre,
    dialogueRestauration} from './matrices-dialogues.mjs';

const parametres = new URLSearchParams(location.search);
const mode = Object.hasOwn(scenarios, parametres.get('scenario')) ? parametres.get('scenario') : 'qualifications';
const proposition = parametres.get('style') !== 'actuel';
const variante = proposition ? 'proposition' : 'actuel';
let valeurs = lireValeurs(Object.fromEntries(parametres));
const {jeu, taille, evolution} = valeurs;
const catalogue = lireCatalogue(mode, taille, evolution);
const {definition, lignes, colonnes, groupes, archivesSupplementaires} = catalogue;
const gestion = definition.gestion === true;
const racine = document.querySelector('#matrices');
const html = document.documentElement;
const mobile = matchMedia('(max-width: 800px)');
const tactile = matchMedia('(pointer: coarse)');
const integre = parent !== window;
const cleTravail = `dispo-c6-matrices-travail-v1.${variante}.${mode}.${jeu}`;
const clePreferences = 'dispo-galerie-c6-v1';
const cleAutonome = `dispo-c6-matrices-autonome-v1.${mode}`;

function lireStockage(stockage, cle, defaut) {
    try { return JSON.parse(window[stockage].getItem(cle)) ?? defaut; }
    catch { return defaut; }
}

let preferences = lirePreferences(mode, integre ? lireStockage('localStorage', clePreferences, {}).matrices?.parMatrice?.[mode]
    : lireStockage('localStorage', cleAutonome, null));
const sauvegarde = lireStockage('sessionStorage', cleTravail, {});
const operations = new Map((sauvegarde.lot ?? lotExemple(mode, jeu, catalogue)).map((op) => [cleCellule(op.ligne, op.colonne), op]));
const confirmees = new Map((sauvegarde.confirmees ?? []).map((op) => [cleCellule(op.ligne, op.colonne), op]));
const selection = new Set(sauvegarde.selection ?? (jeu === 'lot' ? lignes.filter(selectionnable).slice(0, 2).map((l) => l.id) : []));
const profilsCrees = sauvegarde.profilsCrees ?? [];
let creations = sauvegarde.creations ?? [];
let ordreActuel = sauvegarde.ordre ?? [];
const filtresDefaut = {recherche: '', grade: '', fonction: '', categorie: '', qualification: '', desactives: false, archives: false};
let filtres = {...filtresDefaut, ...sauvegarde.filtres};
if (filtres.categorie && !groupes.some((g) => g.id === filtres.categorie)) filtres.categorie = '';
if (filtres.qualification && !colonnes.some((c) => c.id === filtres.qualification)) filtres.qualification = '';
let {tri, sens, ficheId} = {tri: 'nom', sens: 'asc', ficheId: '', ...sauvegarde};
let etendu = false;
let ordreActif = false;
let enFiche = false;
let cadreTravail = sauvegarde.position ?? null;
let positionFiche = 0;
let dialogue = '';
let pointRetour = null;
let commandeMenu = null;
let cibleDialogue = null;
let ordreChoisi = {};
let depliageColonnes;
let lignesVisibles = [];
let groupesFiltres = [];
let groupesVisibles = [];
let colonnesVisibles = [];
let cacheColonnes = new Map();
let glissement;
let glissementOrdre;
let minuterieRecherche;
let minuterieNavigation;
let minuterieStockage;
let imageMesures;
let dernierMessageMesures = '';
let navigationManuelle;
let navigationAvant;
let versionOperation = 0;

const lire = (id) => document.getElementById(id);
const query = (selecteur, element = racine) => element.querySelector(selecteur);
const tous = (selecteur, element = racine) => [...element.querySelectorAll(selecteur)];
const ligneDe = (id) => lignes.find((ligne) => ligne.id === id) ?? profilsCrees.find((ligne) => ligne.id === id);
const colDe = new Map(colonnes.map((col) => [col.id, col]));
const colonneDe = (id) => colDe.get(id);
const operation = (ligne, colonne) => operations.get(cleCellule(ligne, colonne));
const normaliser = (valeur) => String(valeur ?? '').normalize('NFD').replace(/\p{Diacritic}/gu, '')
    .toLocaleLowerCase('fr').trim().replace(/\s+/g, ' ');
const compare = new Intl.Collator('fr', {sensitivity: 'base'});
const extras = gestion ? ['titulaires'] : definition.dates ? ['matricule', 'grade', 'statut', 'archives'] : ['matricule', 'grade', 'statut'];
const tactileActif = () => mobile.matches || tactile.matches;
const portee = () => ({jeu, taille, evolution});
const publier = (type, donnees) => { if (integre) parent.postMessage({type, mode, variante, ...portee(), ...donnees}, location.origin); };

function cleCellule(ligne, colonne) { return ligne + '/' + colonne; }
function selectionnable(ligne) { return ligneSelectionnable(mode, ligne); }
function cellule(ligne, col) {
    const depart = celluleInitiale(mode, ligne, col, jeu, catalogue);
    const changement = confirmees.get(cleCellule(ligne.id, col.id));
    if (!changement) return depart;
    const presente = changement.action !== 'retrait';
    const {debut, fin} = changement;
    const etat = definition.dates ? presente ? validite(debut, fin) : 'absente'
        : mode === 'fonctions' ? presente ? (col.archive ? 'fonctionArchive' : 'fonction') : 'absente'
        : definition.sources ? presente ? 'direct' : depart.sources.length ? 'sansDirect' : 'absent'
        : presente ? 'attribue' : 'absent';
    return {...depart, presente, etat, debut, fin,
        modifiable: depart.modifiable && (!col.archive || presente)};
}

function contexte() {
    return {mode, definition, proposition, ordreActif, selection, operation, cellule, selectionnable, archivesSupplementaires,
        cercle: proposition && valeurs.expiration === 'cercle', categorie: filtres.categorie, tri, sens, creations, ligneDe, colonneDe,
        propositionAutorisee: mode === 'fonctions' && jeu !== 'delegation' &&
            [...operations.values()].some((op) => op.colonne === 'formation')};
}

function appliquerTheme(theme) { html.dataset.theme = theme === 'dark' ? 'dark' : 'light'; }
appliquerTheme(parametres.get('theme'));
html.classList.add(proposition ? 'm-matrice-c6' : 'm-matrice-actuelle');
if (definition.famille === 'droits') {
    const style = document.createElement('link');
    style.rel = 'stylesheet';
    style.href = statiques + 'css/habilitations.css';
    document.head.append(style);
}
const style = document.createElement('link');
style.rel = 'stylesheet';
style.href = 'matrices.css';
document.head.append(style);
racine.innerHTML = ecran(mode, catalogue, filtres, proposition, jeu);
document.title = `${scenarios[mode]} · diSPo · ${proposition ? 'Proposition C6' : 'Application actuelle'}`;
const travail = query('.m-travail');
const zone = query('.m-zone');
const grille = lire('m-grille');
const tableau = query('table', grille);
const fiche = lire('m-fiche');
const recherche = lire('recherche-matrice');
const fenetre = lire('m-dialogue');
const contenuDialogue = lire('contenu-dialogue');
const barreLot = query('.m-lot');
const outils = query('.m-outils');
const titre = query('.m-titre');
const menu = lire('m-options');
const optionMenu = query('[data-action="options"]');
const cadreNavigation = query('.dispo-layout');
const navigation = query('.dispo-sidebar');

function memoriserTravail() {
    clearTimeout(minuterieStockage);
    try {
        sessionStorage.setItem(cleTravail, JSON.stringify({
            filtres, tri, sens, ficheId, selection: [...selection], lot: [...operations.values()], confirmees: [...confirmees.values()],
            creations, profilsCrees, ordre: ordreActuel, position: grille.hidden ? cadreTravail : ancreGrille(),
        }));
    } catch { /* La simulation continue en mémoire. */ }
}

function memoriserPreferences() {
    if (!proposition) { memoriserTravail(); return; }
    if (integre) publier('preferences-matrices', {preferences});
    else {
        try { localStorage.setItem(cleAutonome, JSON.stringify(preferences)); }
        catch { annoncer('Les préférences restent utilisables pendant cette session.'); }
    }
}

function annoncer(message = '') {
    lire('etat-recherche').textContent = message;
    programmerMesures();
}

function colonnesTriees() {
    const ordre = proposition ? preferences.ordre : ordreActuel;
    return appliquerOrdre(groupes, ordre);
}

function calculerResultats() {
    const cherche = normaliser(filtres.recherche);
    lignesVisibles = [...lignes, ...profilsCrees].filter((ligne) => {
        if (cherche) {
            const cle = gestion ? ligne.nom : [nomLigne(ligne), ligne.prenom + ' ' + ligne.nom, ligne.id].join(' ');
            if (!normaliser(cle).includes(cherche)) return false;
        }
        if (gestion) return filtres.archives || !ligne.archive;
        return (filtres.desactives || ligne.statut !== 'Désactivé') &&
            (!filtres.grade || ligne.grade === filtres.grade) &&
            (!filtres.fonction || ligne.fonctions.includes(filtres.fonction));
    });
    const grade = ['Sapeur', 'Caporal', 'Sergent', 'Adjudant-chef', 'Lieutenant'];
    const statut = ['En attente', 'Actif', 'Désactivé'];
    const cleTri = (l) => ({nom: l.nom, prenom: l.prenom, matricule: l.id,
        grade: grade.indexOf(l.grade), statut: statut.indexOf(l.statut), titulaires: l.nombre})[tri];
    lignesVisibles.sort((a, b) => {
        const [u, v] = [cleTri(a), cleTri(b)];
        const comparaison = typeof u === 'number' ? (tri === 'grade' && (u < 0 || v < 0) ?
            (u < 0) - (v < 0) : u - v) : compare.compare(u ?? '', v ?? '');
        const direction = tri === 'grade' && (u < 0 || v < 0) ? 1 : sens === 'asc' ? 1 : -1;
        return comparaison * direction || compare.compare(a.nom, b.nom) || compare.compare(a.prenom ?? '', b.prenom ?? '') ||
            compare.compare(a.id, b.id);
    });
    groupesFiltres = colonnesTriees().filter((g) => !filtres.categorie || g.id === filtres.categorie).map((g) => ({
        ...g, colonnes: g.colonnes.filter((c) => !filtres.qualification || c.id === filtres.qualification),
    })).filter((g) => g.colonnes.length);
    const masquees = new Set(proposition ? preferences.masquees : []);
    groupesVisibles = groupesFiltres.map((g) => ({...g, colonnes: g.colonnes.filter((c) => !masquees.has(c.id))}))
        .filter((g) => g.colonnes.length);
    colonnesVisibles = groupesVisibles.flatMap((g) => g.colonnes);
    if (!lignesVisibles.some((l) => l.id === ficheId)) ficheId = lignesVisibles[0]?.id ?? '';
}

function ancreGrille() {
    if (grille.hidden) return cadreTravail;
    const boite = grille.getBoundingClientRect();
    const haut = Math.max(boite.top, query('thead', tableau)?.getBoundingClientRect().bottom ?? boite.top);
    const fixes = largeurFixe();
    const premiere = tous('tbody tr[data-ligne]', tableau).find((tr) => tr.getBoundingClientRect().bottom > haut);
    const premiereColonne = tous('th.m-entete-metier', tableau).find((th) => th.getBoundingClientRect().right > boite.left + fixes);
    return {x: grille.scrollLeft, y: grille.scrollTop, page: window.scrollY, ligne: premiere?.dataset.ligne,
        colonne: premiereColonne?.dataset.col, largeur: fixes, modePage: html.dataset.defilement === 'page' && !etendu};
}

function restaurerGrille(position, ancrer = false) {
    if (!position || grille.hidden) return;
    grille.scrollLeft = position.x;
    grille.scrollTop = position.y;
    if (position.modePage && !etendu) window.scrollTo(0, position.page);
    if (!ancrer) return;
    const col = cacheColonnes.get(position.colonne)?.entete;
    const ligne = position.ligne && lire('agent-' + position.ligne);
    const actuel = largeurFixe();
    if (col && (actuel !== position.largeur || Math.abs(grille.scrollLeft - position.x) > 3)) {
        const gauche = col.getBoundingClientRect().left - grille.getBoundingClientRect().left;
        grille.scrollLeft += gauche - actuel;
    }
    const haut = query('thead', tableau)?.getBoundingClientRect().bottom;
    if (ligne && haut !== undefined) {
        const rect = ligne.getBoundingClientRect();
        if (rect.bottom <= haut || rect.top >= grille.getBoundingClientRect().bottom) {
            if (html.dataset.defilement === 'page' && !etendu) window.scrollBy(0, rect.top - haut);
            else grille.scrollTop += rect.top - haut;
        }
    }
}

function calculerLargeurs() {
    if (!proposition) return;
    let largeur = 0;
    for (const [id, {col, entete, separateur}] of cacheColonnes) {
        const dimensions = mesuresColonne(id, mode, tactileActif());
        const valeur = largeurAppliquee(id, mode, preferences.largeurs, tactileActif());
        col.style.setProperty('--m-colonne', valeur + 'px');
        if (id === 'selection' || id === 'identite') grille.style.setProperty('--m-' + id, valeur + 'px');
        if (entete) entete.toggleAttribute('data-etroit', valeur < 140);
        if (separateur) {
            separateur.setAttribute('aria-valuemin', dimensions.min);
            separateur.setAttribute('aria-valuemax', dimensions.max);
            separateur.setAttribute('aria-valuenow', valeur);
            separateur.setAttribute('aria-valuetext', valeur + ' pixels');
        }
        largeur += valeur;
    }
    grille.style.setProperty('--m-table', `${largeur}px`);
    programmerMesures();
}

function focusEquivalent(cible) {
    if (!cible) return;
    if (cible.isConnected && !cible.closest('[hidden]')) { cible.focus({preventScroll: true}); return; }
    const {action, ligne, col, groupe, tri: critere, poignee, largeur} = cible.dataset;
    const commande = tous('[data-action], [data-poignee], [data-largeur]').find((e) => !e.closest('[hidden]') &&
        (largeur ? e.dataset.largeur === largeur : poignee ? e.dataset.poignee === poignee && e.dataset.typeOrdre === cible.dataset.typeOrdre
            : action && e.dataset.action === action && e.dataset.ligne === ligne && e.dataset.col === col && e.dataset.groupe === groupe && e.dataset.tri === critere));
    (commande ?? (enFiche ? fiche.querySelector('select') : grille))?.focus({preventScroll: true});
}

function rendreGrille(ancrer = false) {
    const position = grille.hidden ? cadreTravail : ancreGrille();
    const focus = tableau.contains(document.activeElement) ? document.activeElement : null;
    calculerResultats();
    const affichees = extras.filter((id) => !proposition || !preferences.masquees.includes(id));
    tableau.innerHTML = grilleHTML(lignesVisibles, groupesVisibles, affichees, contexte());
    cacheColonnes = new Map(tous('col[data-col]', tableau).map((col) => [col.dataset.col, {col}]));
    for (const entete of tous('thead th[data-col]', tableau)) {
        const entree = cacheColonnes.get(entete.dataset.col);
        if (entree) Object.assign(entree, {entete, separateur: query('[data-largeur]', entete)});
    }
    calculerLargeurs();
    synchroniserCollectif();
    actualiserFiche();
    actualiserBilan();
    actualiserSelection();
    restaurerGrille(position, ancrer);
    focusEquivalent(focus);
    programmerMesures();
}

function rendreCellule(ligneId, colId) {
    const ligne = ligneDe(ligneId);
    const col = colonneDe(colId);
    const id = lire('agent-' + ligneId);
    const td = id && query(`td.m-cellule[data-col="${colId}"]`, id);
    if (!ligne || !col || !td) return;
    const focus = td.contains(document.activeElement) ? document.activeElement : null;
    const op = operation(ligneId, colId);
    td.toggleAttribute('data-modifiee', Boolean(op));
    td.innerHTML = renduCellule(ligne, col, cellule(ligne, col), op, contexte());
    focusEquivalent(focus);
}

function synchroniserCollectif() {
    const cible = lire('cible-collective');
    if (!cible) return;
    const avant = cible.value;
    cible.innerHTML = groupesVisibles.map((g) => `<optgroup label="${echapper(g.nom || definition.element)}">
        ${g.colonnes.map((c) => option(c.id, c.nom, avant)).join('')}</optgroup>`).join('');
    cible.disabled = !colonnesVisibles.length;
    for (const commande of tous('[data-action="collectif-appliquer"]', cible.closest('.m-collectif-contenu'))) commande.disabled = cible.disabled;
}

function actualiserFiche() {
    if (!fiche || !enFiche) return;
    const avant = fiche.scrollTop;
    const focus = fiche.contains(document.activeElement) ? document.activeElement : null;
    const ligne = ligneDe(ficheId);
    const cible = lignesVisibles.findIndex((l) => l.id === ficheId);
    const affichees = lignesVisibles.filter(selectionnable);
    fiche.innerHTML = `<div class="m-entete-fiche"><label class="m-champ">
        ${gestion ? 'Profil affiché' : 'Agent affiché'}<select id="fiche-active">${lignesVisibles.map((l) =>
        option(l.id, nomLigne(l) + (gestion ? '' : ' · ' + l.id), ficheId)).join('')}</select></label>
        <div class="m-dialogue-actions">
        ${bouton('fiche-prev', icone('chevron-left'), 'dispo-bouton-icone', 'aria-label="Ligne précédente"' + (cible <= 0 ? ' disabled' : ''))}
        ${bouton('fiche-next', icone('chevron-right'), 'dispo-bouton-icone', 'aria-label="Ligne suivante"' + (cible >= lignesVisibles.length - 1 ? ' disabled' : ''))}
        <label class="m-case"><input id="fiche-toutes" data-action="selection-toutes" type="checkbox" ${affichees.length ? '' : 'disabled'}>
        Sélectionner les résultats</label></div></div>
        ${ligne ? vueFiche(ligne, contexte(), groupesFiltres) : '<p>Aucun résultat.</p>'}
        ${gestion && ligne ? `<div class="m-fiche-archivage">${bouton('identite', 'Ouvrir le panneau du profil', '', `data-ligne="${ligne.id}"`)}</div>` : ''}
        ${gestion && creations.length ? `<section class="m-groupe-fiche"><h3>Profils en préparation</h3>${creations.map((p) => `<p>${bouton('editer-creation',
            echapper(p.nom || 'Nom du nouveau profil'), '', `data-ligne="${p.id}"`)}</p>`).join('')}</section>` : ''}`;
    fiche.scrollTop = avant;
    if (focus?.id === 'fiche-active') lire('fiche-active')?.focus({preventScroll: true});
    else focusEquivalent(focus);
}

function actualiserSelection() {
    const selectionnables = lignesVisibles.filter(selectionnable);
    const n = selectionnables.filter((l) => selection.has(l.id)).length;
    const cachees = selection.size - n;
    for (const caseTous of tous('[data-action="selection-toutes"]')) {
        caseTous.checked = n > 0 && n === selectionnables.length;
        caseTous.indeterminate = n > 0 && n < selectionnables.length;
        caseTous.disabled = !selectionnables.length;
    }
    for (const input of tous('[data-action="selection"]')) input.checked = selection.has(input.dataset.ligne);
    for (const ligne of tous('tr[id^="agent-"]', tableau)) ligne.toggleAttribute('data-selectionnee', selection.has(ligne.dataset.ligne));
    const total = lire('total-selection');
    if (total) total.textContent = n || cachees ? n + (cachees ? ' +' + cachees : '') : '';
    const compteur = lire('compteur');
    const resultats = `${lignesVisibles.length} ${lignesVisibles.length === 1 ? definition.pluriel.slice(0, -1) : definition.pluriel}${!proposition && n ? ' · ' + n + ' sélection' : ''}`;
    if (compteur.textContent !== resultats) compteur.textContent = resultats;
    const nombreFiltres = Object.entries(filtres).filter(([id, valeur]) => id !== 'recherche' && valeur).length;
    tous('[data-filtres-menu]').forEach((el) => { el.textContent = nombreFiltres ? '(' + nombreFiltres + ')' : ''; });
    const marqueur = lire('filtres-actifs');
    if (marqueur) marqueur.textContent = nombreFiltres ? `${nombreFiltres} filtre${nombreFiltres > 1 ? 's' : ''}` : '';
    const actifs = lire('criteres-actifs');
    if (actifs) {
        const libelles = {grade: filtres.grade, fonction: query('select[name="fonction"] option:checked')?.textContent,
            categorie: groupes.find((g) => g.id === filtres.categorie)?.nom, qualification: colonneDe(filtres.qualification)?.nom,
            desactives: 'Désactivés inclus', archives: 'Profils archivés inclus'};
        actifs.innerHTML = Object.entries(libelles).filter(([id, valeur]) => valeur && filtres[id]).map(([id, valeur]) =>
            bouton('retirer-filtre', echapper(valeur) + ' ×', 'dispo-etiquette', `data-filtre="${id}" aria-label="Retirer le filtre ${echapper(valeur)}"`)).join('');
        actifs.hidden = !nombreFiltres;
    }
    tous('[data-tri-menu]').forEach((el) => { el.textContent = (gestion ? trisProfils : trisAgents)[tri] + (sens === 'asc' ? ' ↑' : ' ↓'); });
}

function categoriesLot() {
    const scope = new Set(lignesVisibles.map((l) => l.id));
    const admises = new Set(groupesFiltres.flatMap((g) => g.colonnes.map((col) => col.id)));
    const filtrees = new Set(), masquees = new Set(), obsoletes = new Set(), disparues = new Set();
    for (const op of operations.values()) {
        const col = colonneDe(op.colonne);
        if (!col) disparues.add(op);
        else if (!scope.has(op.ligne) || !admises.has(op.colonne)) filtrees.add(op);
        if (col && proposition && preferences.masquees.includes(op.colonne)) masquees.add(op);
        if (op.obsolete || col?.archive && op.action === 'attribution') obsoletes.add(op);
    }
    return {filtrees, masquees, obsoletes, disparues};
}

function actualiserBilan() {
    const {filtrees, masquees, obsoletes, disparues} = categoriesLot();
    const total = operations.size + creations.length;
    barreLot.hidden = !total;
    const compteurs = {attribution: 0, retrait: 0, modification: 0};
    for (const op of operations.values()) compteurs[op.action]++;
    lire('bilan-lot').textContent = proposition ? `${total} en attente`
        : definition.famille === 'droits' ? `${total} modification(s) préparée(s)`
        : `Attributions ${compteurs.attribution}${definition.dates ? ' · Modifications de dates ' + compteurs.modification : ''} · Retraits ${compteurs.retrait} · Total ${total}`;
    const avertissements = [];
    if (filtrees.size) avertissements.push(filtrees.size + ' hors des résultats');
    if (masquees.size) avertissements.push(masquees.size + ' sur des colonnes masquées dans la grille');
    if (obsoletes.size) avertissements.push(obsoletes.size + ' obsolète(s)');
    if (disparues.size) avertissements.push(disparues.size + ' hors du catalogue');
    const noms = [...lignes, ...profilsCrees].map((p) => normaliser(p.nom));
    let nomInvalide = false;
    for (const profil of creations) {
        const nom = normaliser(profil.nom);
        if (!nom || noms.includes(nom)) nomInvalide = true;
        noms.push(nom);
    }
    const admin = mode === 'profils' ? colonneDe('admin') : null;
    const dernierAdmin = admin && operations.size > 0 && [...operations.values()].some((op) => op.colonne === 'admin') &&
        !lignes.some((l) => l.statut === 'Actif' &&
            (operation(l.id, 'admin')?.action === 'attribution' || cellule(l, admin).presente && operation(l.id, 'admin')?.action !== 'retrait'));
    if (nomInvalide) avertissements.push('Nom de profil manquant ou déjà utilisé');
    if (dernierAdmin) avertissements.push('Au moins un administrateur actif doit rester');
    const info = lire('information-lot');
    info.textContent = avertissements.join(' · ');
    lire('alerte-lot').hidden = !avertissements.length;
    query('[data-action="afficher-colonnes-lot"]').hidden = !masquees.size;
    query('[data-action="afficher-filtres-lot"]').hidden = !filtrees.size;
    query('[data-action="aperçu"]').disabled = !total || Boolean(filtrees.size || obsoletes.size || disparues.size || nomInvalide || dernierAdmin);
    programmerMesures();
}

function ouvrirDialogue(id, titreDialogue, contenu, declencheur = document.activeElement) {
    if (!fenetre.open) pointRetour = declencheur;
    dialogue = id;
    lire('titre-dialogue').textContent = titreDialogue;
    contenuDialogue.innerHTML = contenu;
    if (!fenetre.open) fenetre.showModal();
    lire('titre-dialogue').focus({preventScroll: true});
    if (id === 'colonnes') actualiserCasesColonnes();
    if (id === 'intitule') actualiserLargeurEntete();
    if (id === 'collectif') synchroniserCollectif();
}

function fermerDialogue() {
    if (fenetre.open) fenetre.close();
}

function fermerMenu(rendreFocus = true) {
    if (!menu || menu.hidden) return;
    menu.hidden = true;
    optionMenu.setAttribute('aria-expanded', 'false');
    if (rendreFocus) optionMenu.focus({preventScroll: true});
}

function menusColonnes() {
    return [{id: 'informations', nom: 'Informations complémentaires', colonnes: [
        ...extras.map((id) => ({id, nom: secondaires[id]})),
    ]}, ...colonnesTriees().map((g) => ({...g, nom: g.nom || 'Fonctions'}))];
}

function filtrerDialogueColonnes() {
    const cherche = normaliser(lire('recherche-colonnes').value);
    const groupesColonnes = tous('[data-recherche-groupe]', contenuDialogue);
    if (cherche && !depliageColonnes) {
        depliageColonnes = new Map(groupesColonnes.map((groupe) => [groupe.dataset.groupeReglage, query('details', groupe).open]));
    }
    let trouve = false;
    for (const groupe of groupesColonnes) {
        const correspond = normaliser(groupe.dataset.rechercheGroupe).includes(cherche);
        let trouveGroupe = false;
        for (const entree of tous('[data-recherche-colonne]', groupe)) {
            entree.hidden = !correspond && !normaliser(entree.dataset.rechercheColonne).includes(cherche);
            trouveGroupe ||= !entree.hidden;
        }
        groupe.hidden = !trouveGroupe;
        const detail = query('details', groupe);
        if (cherche) detail.open = trouveGroupe;
        else if (depliageColonnes) detail.open = depliageColonnes.get(groupe.dataset.groupeReglage);
        trouve ||= trouveGroupe;
    }
    if (!cherche) depliageColonnes = null;
    lire('colonnes-aucun').hidden = trouve;
}

function identifiantsDuGroupe(groupe) {
    return tous('[data-visibilite]', groupe).map((entree) => entree.dataset.visibilite);
}

function actualiserCasesColonnes() {
    if (dialogue !== 'colonnes') return;
    const masquees = new Set(preferences.masquees);
    for (const item of tous('[data-visibilite]', contenuDialogue)) item.checked = !masquees.has(item.dataset.visibilite);
    for (const groupe of tous('[data-groupe-reglage]', contenuDialogue)) {
        const {visibles, total, toutes, partiel} = compterColonnesVisibles(identifiantsDuGroupe(groupe), masquees);
        const caseGroupe = query('[data-visibilite-groupe]', groupe);
        caseGroupe.checked = toutes;
        caseGroupe.indeterminate = partiel;
        query('[data-compte-colonnes]', groupe).textContent = `${visibles}/${total} visibles`;
    }
}

function changerVisibilite(ids, visible) {
    const masquees = new Set(preferences.masquees);
    for (const id of ids) {
        if (visible) masquees.delete(id);
        else masquees.add(id);
    }
    preferences.masquees = [...masquees];
    preferences = lirePreferences(mode, preferences);
    rendreGrille(true);
    actualiserCasesColonnes();
    memoriserPreferences();
}

function reglerLargeur(id, largeur, conserver = true) {
    const {min, max} = mesuresColonne(id, mode, tactileActif());
    if (!Number.isFinite(largeur)) return;
    preferences.largeurs[id] = Math.round(Math.max(min, Math.min(max, largeur)));
    calculerLargeurs();
    if (conserver) {
        actualiserLargeurEntete();
        memoriserPreferences();
    }
}

function actualiserLargeurEntete() {
    if (dialogue !== 'intitule') return;
    const valeur = lire('m-largeur-colonne');
    const id = valeur.dataset.col;
    const tactileActuel = tactileActif();
    const {min, max} = mesuresColonne(id, mode, tactileActuel);
    const largeur = largeurAppliquee(id, mode, preferences.largeurs, tactileActuel);
    valeur.value = largeur + ' px';
    for (const commande of tous('[data-action="palier-largeur"]', contenuDialogue)) {
        commande.setAttribute('aria-disabled', String(commande.dataset.pas < 0 ? largeur === min : largeur === max));
    }
}

function retablirAffichage(partie) {
    preferences = retablirPreferencesAffichage(mode, preferences, partie);
    if (partie === 'largeurs') calculerLargeurs();
    else rendreGrille(true);
    actualiserCasesColonnes();
    memoriserPreferences();
    if (dialogue === 'retablir-affichage') fermerDialogue();
}

function ajusterAuContenu(id) {
    const canvas = document.createElement('canvas').getContext('2d');
    canvas.font = `650 14px ${getComputedStyle(tableau).fontFamily}`;
    const col = colonneDe(id);
    const textes = id === 'identite' ? lignesVisibles.map(nomLigne) : id === 'matricule' ? lignesVisibles.map((l) => l.id)
        : extras.includes(id) ? [secondaires[id], ...lignesVisibles.map((l) => id === 'titulaires' ? l.nombre : l[id] ?? '')]
            : [col?.nom ?? ''];
    let largeur = Math.max(...textes.map((texte) => canvas.measureText(texte).width), 0) + 26;
    if (col) {
        const internes = tous(`td.m-cellule[data-col="${id}"] .m-cellule-interne`, tableau);
        for (const interne of internes) {
            const contenu = tous('.m-complet, .validite-cellule small, .dates-cellule > span, .m-sources > span', interne)
                .reduce((n, e) => n + canvas.measureText(e.textContent.trim()).width + 8, 24);
            largeur = Math.max(largeur, contenu);
        }
    }
    reglerLargeur(id, largeur);
}

function choisirAffichage() {
    if (!proposition) return;
    const normal = innerWidth >= Number(valeurs.largeurAuto) && innerHeight >= Number(valeurs.hauteurAuto);
    outils.dataset.commandes = etendu ? 'compact' : preferences.commandes === 'auto' ? (normal ? 'developpe' : 'compact') : preferences.commandes;
    html.dataset.defilement = valeurs.defilement;
    html.dataset.identite = valeurs.identiteMobile;
    html.dataset.cellules = valeurs.cellules;
    html.dataset.entetes = valeurs.entetes;
    const ficheAvant = enFiche;
    enFiche = preferences.presentation === 'fiche' ||
        (preferences.presentation === 'auto' && mobile.matches && valeurs.mobile === 'fiche');
    if (enFiche && !ficheAvant) cadreTravail = ancreGrille();
    if (!enFiche && ficheAvant) positionFiche = fiche.scrollTop;
    fiche.hidden = !enFiche;
    grille.hidden = enFiche;
    const presentation = query('[data-action="presentation"]');
    presentation.textContent = enFiche ? 'Matrice' : 'Par ' + (gestion ? 'profil' : 'agent');
    presentation.setAttribute('aria-pressed', String(enFiche));
    actualiserFiche();
    actualiserSelection();
    if (enFiche && !ficheAvant) fiche.scrollTop = positionFiche;
    if (!enFiche && ficheAvant) restaurerGrille(cadreTravail, true);
    calculerLargeurs();
    actualiserLargeurEntete();
    ancrerEntetePage();
    programmerMesures();
}

function basculerEtendu(declencheur) {
    if (!proposition) return;
    const position = ancreGrille();
    const focus = document.activeElement;
    const page = window.scrollY;
    if (!etendu) {
        navigationAvant = {scroll: query('nav', navigation).scrollTop, page, focus, point: position};
        fermerMenu(false);
        fermerNavigation();
    }
    etendu = !etendu;
    html.toggleAttribute('data-etendu', etendu);
    for (const element of tous('.dispo-sidebar, .dispo-entete, .dispo-barre-mobile, .dispo-acces-contenu')) element.inert = etendu;
    const boutonEtendu = query('[data-action="etendre"]');
    const texte = etendu ? 'Quitter le mode étendu' : 'Agrandir la matrice';
    boutonEtendu.innerHTML = (etendu ? icone('x') : icone('external-link')) + ` <span>${texte}</span>`;
    boutonEtendu.setAttribute('aria-pressed', String(etendu));
    boutonEtendu.setAttribute('aria-label', texte);
    boutonEtendu.title = texte;
    choisirAffichage();
    requestAnimationFrame(() => {
        if (!etendu && navigationAvant) {
            query('nav', navigation).scrollTop = navigationAvant.scroll;
            const y = valeurs.defilement === 'page' ? navigationAvant.page : Math.min(navigationAvant.page, document.documentElement.scrollHeight - innerHeight);
            window.scrollTo(0, Math.max(0, y));
            if (valeurs.defilement === 'page' && position?.ligne && position.ligne !== navigationAvant.point?.ligne) {
                const tr = lire('agent-' + position.ligne);
                if (tr) window.scrollBy(0, tr.getBoundingClientRect().top - titre.getBoundingClientRect().bottom - 40);
            }
        }
        restaurerGrille(etendu && position?.modePage ? {...position, modePage: false, page: 0} : position, true);
        if (!etendu) focusEquivalent(declencheur === boutonEtendu ? boutonEtendu : focus === document.body ? navigationAvant?.focus : focus);
        else focusEquivalent(boutonEtendu);
        programmerMesures();
    });
}

function replierNavigation() {
    cadreNavigation.dataset.navigationCompacte = String(navigationManuelle ?? (proposition && innerWidth < 1100));
}

function fermerNavigation() {
    clearTimeout(minuterieNavigation);
    delete cadreNavigation.dataset.navigationOuverte;
}

function afficherNavigation(auClavier = false) {
    if (!proposition || etendu || (!auClavier && !matchMedia('(hover: hover) and (pointer: fine)').matches) ||
        cadreNavigation.dataset.navigationCompacte !== 'true') return;
    clearTimeout(minuterieNavigation);
    cadreNavigation.dataset.navigationOuverte = '';
}

function ancrerEntetePage() {
    if (!proposition || valeurs.defilement !== 'page' || etendu || enFiche) {
        grille.style.removeProperty('--m-ancrage-page');
        return;
    }
    const rect = grille.getBoundingClientRect();
    const entete = query('thead', tableau);
    const general = query('.dispo-entete').getBoundingClientRect().bottom;
    const ancre = Math.max(0, Math.min(rect.height - (entete?.offsetHeight ?? 0), Math.max(0, general) - rect.top));
    grille.style.setProperty('--m-ancrage-page', ancre + 'px');
}

function traiterFiltres(champs, choisirCategorie = false) {
    const contient = (id) => query(`[name="${id}"]`, champs);
    for (const [id, valeur] of Object.entries(filtresDefaut)) {
        const champ = contient(id);
        if (champ) filtres[id] = typeof valeur === 'boolean' ? champ.checked : champ.value;
    }
    if (choisirCategorie) {
        filtres.qualification = '';
        const select = contient('qualification');
        if (select) {
            select.innerHTML = option('', 'Toutes les qualifications', '') + groupes.filter((g) => !filtres.categorie || g.id === filtres.categorie)
                .flatMap((g) => g.colonnes).map((c) => option(c.id, c.nom)).join('');
        }
    }
}

function filtreDialogueModifie() {
    const nouveaux = {...filtres};
    traiterFiltres(contenuDialogue, true);
    filtres = nouveaux;
}

function actualiserFiltres() {
    recherche.value = filtres.recherche;
    const inline = lire('m-filtres-inline');
    if (inline) inline.innerHTML = champsFiltres(definition, groupes, filtres);
    rendreGrille();
    const hors = selection.size - lignesVisibles.filter((l) => selection.has(l.id)).length;
    annoncer(hors ? `${hors} sélection(s) hors des filtres, conservée(s) pour le retour.` : '');
    memoriserTravail();
}

function changerOperation(ligne, col, action, debut = '', fin = '') {
    const cle = cleCellule(ligne.id, col.id);
    const depart = cellule(ligne, col);
    if (action === 'attribution' && !depart.modifiable || action === 'attribution' && depart.presente ||
        action === 'retrait' && (!depart.modifiable || !depart.presente) ||
        action === 'modification' && (!depart.datesModifiables || !depart.presente) ||
        action === 'modification' && debut === depart.debut && fin === depart.fin) {
        if (action === 'modification' && operations.get(cle)?.action === 'modification' &&
            debut === depart.debut && fin === depart.fin) {
            operations.delete(cle);
            return true;
        }
        return false;
    }
    operations.set(cle, {ligne: ligne.id, colonne: col.id, action, debut, fin});
    return true;
}

function lotModifie(cibles = []) {
    versionOperation++;
    for (const [ligne, col] of cibles) rendreCellule(ligne, col);
    actualiserBilan();
    actualiserFiche();
    actualiserSelection();
    memoriserTravail();
}

function collectifAppliquer(commandee) {
    const col = colonneDe(lire('cible-collective')?.value);
    const action = commandee || lire('action-collective')?.value;
    if (!col || !action) return;
    const debut = lire('debut-collectif')?.value ?? '';
    const fin = lire('fin-collectif')?.value ?? '';
    const effacer = lire('effacer-dates')?.checked;
    const cibles = lignesVisibles.filter((l) => selection.has(l.id));
    const releve = cibles.map((ligne) => {
        const depart = cellule(ligne, col);
        const op = operation(ligne.id, col.id);
        const conserve = action === 'modification' && !effacer;
        const d = debut || (conserve ? (op?.action === 'modification' ? op.debut : depart.debut) : '');
        const f = fin || (conserve ? (op?.action === 'modification' ? op.fin : depart.fin) : '');
        return {ligne, debut: d, fin: f, verifier: action === 'attribution' && depart.modifiable && !depart.presente ||
            action === 'modification' && depart.presente && depart.datesModifiables};
    });
    const erreur = releve.find((r) => r.verifier && r.debut && r.fin && r.debut > r.fin);
    if (erreur) {
        const retour = query('[data-erreur-collectif]') ?? document.createElement('p');
        retour.dataset.erreurCollectif = '';
        retour.className = 'm-erreur';
        retour.setAttribute('role', 'alert');
        retour.textContent = 'La fin de validité précède le début pour ' + nomLigne(erreur.ligne) + '.';
        lire('cible-collective').closest('.m-collectif-contenu').append(retour);
        return;
    }
    query('[data-erreur-collectif]')?.remove();
    const changements = [];
    for (const r of releve) {
        const enCours = operation(r.ligne.id, col.id);
        if (enCours?.obsolete || action === 'attribution' && enCours?.action === action && definition.dates) continue;
        if (definition.famille === 'droits' && enCours && cellule(r.ligne, col).presente === (action === 'attribution')) {
            operations.delete(cleCellule(r.ligne.id, col.id));
            changements.push([r.ligne.id, col.id]);
            continue;
        }
        if (changerOperation(r.ligne, col, action, r.debut, r.fin)) changements.push([r.ligne.id, col.id]);
    }
    fermerDialogue();
    annoncer(changements.length ? `${changements.length} cellule(s) préparée(s) sur la sélection visible.`
        : cibles.length ? 'Aucun changement pour cette sélection.' : 'Sélectionnez au moins une ligne dans les résultats.');
    lotModifie(changements);
}

function deplacerOrdre(id, type, pas, cible = '') {
    const liste = colonnesTriees();
    const ensemble = type === 'groupe' ? liste : liste.find((g) => g.colonnes.some((c) => c.id === id))?.colonnes;
    if (!ensemble) return;
    const origine = ensemble.findIndex((e) => e.id === id);
    const destination = cible ? ensemble.findIndex((e) => e.id === cible) : origine + pas;
    if (origine < 0 || destination < 0 || destination >= ensemble.length || destination === origine) return;
    const [entree] = ensemble.splice(origine, 1);
    ensemble.splice(destination, 0, entree);
    if (proposition) preferences.ordre = memoriserOrdre(liste, preferences.ordre);
    else ordreActuel = memoriserOrdre(liste, ordreActuel);
    rendreGrille(true);
    memoriserPreferences();
    if (dialogue === 'ordre') rendreDialogueOrdre(document.activeElement);
}

function rendreDialogueOrdre(focus) {
    const groupesOrdonnes = colonnesTriees();
    const groupe = groupesOrdonnes.find((g) => g.id === ordreChoisi.groupe) ?? groupesOrdonnes[0];
    ordreChoisi.groupe = groupe.id;
    const colonnesDuGroupe = groupe.colonnes;
    if (!colonnesDuGroupe.some((c) => c.id === ordreChoisi.colonne)) ordreChoisi.colonne = colonnesDuGroupe[0]?.id;
    const contenu = dialogueOrdre(groupesOrdonnes, ordreChoisi, colonnesDuGroupe, proposition, ordreActif);
    if (dialogue !== 'ordre') ouvrirDialogue('ordre', 'Réorganiser', contenu, focus);
    else {
        const id = focus?.id;
        const direction = focus?.dataset.pas;
        const type = focus?.dataset.typeOrdre;
        contenuDialogue.innerHTML = contenu;
        const retour = id ? lire(id) : direction ? query(`[data-pas="${direction}"][data-type-ordre="${type}"]`, contenuDialogue) : null;
        (retour ?? lire('titre-dialogue')).focus({preventScroll: true});
    }
}

function afficherLot(apercu, declencheur) {
    const categories = categoriesLot();
    if (apercu && query('[data-action="aperçu"]').disabled) return;
    ouvrirDialogue(apercu ? 'apercu' : 'lot', apercu ? 'Vérifier les modifications' : 'Modifications en attente',
        dialogueLot([...operations.values()], creations, contexte(), categories, apercu), declencheur);
}

function montrerOperation(ligne, col) {
    const id = col.id;
    changerVisibilite([id], true);
    if (enFiche) {
        ficheId = ligne.id;
        actualiserFiche();
        const item = query(`li[data-col="${id}"]`, fiche);
        item?.scrollIntoView({block: 'center', inline: 'nearest'});
        query('button', item ?? fiche)?.focus({preventScroll: true});
    } else {
        const tr = lire('agent-' + ligne.id);
        const td = tr && query(`td[data-col="${id}"]`, tr);
        td?.scrollIntoView({block: 'center', inline: 'center'});
        (td && query('button', td) || grille).focus({preventScroll: true});
    }
    pointRetour = document.activeElement;
}

function panneauProfil(ligne, declencheur) {
    const modifiable = !ligne.protege && !ligne.reserve;
    const actions = ligne.archive ? bouton('etat-profil', 'Prévisualiser la réactivation', '', 'data-etat="reactivation"')
        + (!ligne.nombre ? bouton('etat-profil', 'Prévisualiser la suppression', '', 'data-etat="suppression"') : '')
        : bouton('etat-profil', 'Prévisualiser l’archivage', '', 'data-etat="archivage"');
    const contenu = `<p>${echapper(ligne.nom)} · ${ligne.nombre} titulaire(s)${ligne.reserve || ligne.protege ? ' · Profil protégé' : ligne.archive ? ' · Archivé' : ''}</p>
        ${modifiable ? `<div class="m-dialogue-champs"><label class="m-champ">Nom du profil<input id="nom-profil" value="${echapper(ligne.nom)}" maxlength="150"></label>
        <label class="m-champ">Description<textarea id="description-profil" rows="2"></textarea></label>
        ${bouton('etat-profil', 'Prévisualiser les métadonnées', '', 'data-etat="metadonnees"')}</div>
        <div class="m-dialogue-actions">${actions}</div>` : ''}
        ${proposition ? '<p>La composition des droits se consulte dans la matrice et la vue par profil.</p>' : ''}`;
    cibleDialogue = {ligne};
    ouvrirDialogue('profil', 'Panneau du profil', contenu, declencheur);
}

function editerCreation(profil, declencheur) {
    const cases = groupesFiltres.map((g) => `<fieldset><legend>${echapper(g.nom)}</legend>${g.colonnes.map((c) =>
        `<label class="m-case"><input type="checkbox" data-creation-case="${c.id}" ${profil.droits.includes(c.id) ? 'checked' : ''}>${echapper(c.nom)}</label>`)
        .join('')}</fieldset>`).join('');
    cibleDialogue = {profil};
    ouvrirDialogue('creation', 'Profil en préparation', `<div class="m-dialogue-champs">
        <label class="m-champ">Nom du profil<input id="nom-creation" maxlength="150" value="${echapper(profil.nom)}"></label>${cases}</div>
        ${actionsDialogue('Conserver la préparation', 'preparer-creation')}`, declencheur);
}

const actions = {
    options() {
        if (!menu.hidden) { fermerMenu(); return; }
        commandeMenu = optionMenu;
        const rect = optionMenu.getBoundingClientRect();
        outils.style.setProperty('--m-menu-y', Math.round(rect.bottom + 4) + 'px');
        outils.style.setProperty('--m-menu-max', Math.max(100, innerHeight - rect.bottom - 12) + 'px');
        menu.hidden = false;
        optionMenu.setAttribute('aria-expanded', 'true');
        query('button', menu).focus();
    },
    filtres(_, origine) {
        ouvrirDialogue('filtres', 'Filtres', `<div class="m-dialogue-champs">${champsFiltres(definition, groupes, filtres)}</div>
            ${actionsDialogue('Appliquer les filtres', 'appliquer-filtres')}
            <div class="m-dialogue-actions">${bouton('effacer-filtres', 'Réinitialiser les filtres')}</div>`, origine);
    },
    'appliquer-filtres'() {
        traiterFiltres(contenuDialogue);
        fermerDialogue();
        actualiserFiltres();
    },
    'effacer-filtres'() {
        filtres = {...filtresDefaut};
        fermerDialogue();
        actualiserFiltres();
    },
    'retirer-filtre'(declencheur) {
        const id = declencheur.dataset.filtre;
        filtres[id] = filtresDefaut[id];
        if (id === 'categorie') filtres.qualification = '';
        actualiserFiltres();
        recherche.focus({preventScroll: true});
    },
    tri(_, origine) {
        const criteres = gestion ? trisProfils : trisAgents;
        ouvrirDialogue('tri', 'Tri des résultats', `<div class="m-dialogue-champs"><label class="m-champ">Critère
            <select id="tri-critere">${Object.entries(criteres).map(([id, libelle]) => option(id, libelle, tri)).join('')}</select></label>
            <label class="m-champ">Ordre<select id="tri-sens">${option('asc', 'Croissant', sens)}${option('desc', 'Décroissant', sens)}</select></label>
            </div>${actionsDialogue('Appliquer le tri', 'appliquer-tri')}`, origine);
    },
    'appliquer-tri'() {
        tri = lire('tri-critere').value;
        sens = lire('tri-sens').value;
        fermerDialogue();
        rendreGrille();
        memoriserTravail();
    },
    'tri-direct'(declencheur) {
        const id = declencheur.dataset.tri;
        sens = tri === id && sens === 'asc' ? 'desc' : 'asc';
        tri = id;
        if (dialogue === 'intitule') fermerDialogue();
        rendreGrille();
        memoriserTravail();
    },
    colonnes(_, origine) {
        depliageColonnes = null;
        ouvrirDialogue('colonnes', 'Colonnes visibles', dialogueColonnes(menusColonnes(), preferences), origine);
    },
    compacter() {
        for (const id of cacheColonnes.keys()) preferences.largeurs[id] = 'compacte';
        for (const c of [...colonnes, ...extras.map((id) => ({id}))]) preferences.largeurs[c.id] = 'compacte';
        calculerLargeurs();
        memoriserPreferences();
    },
    'retablir-affichage'(_, origine) {
        ouvrirDialogue('retablir-affichage', 'Rétablir l’affichage', dialogueRestauration(), origine);
    },
    'largeurs-defaut'() { retablirAffichage('largeurs'); },
    'visibilite-defaut'() { retablirAffichage('visibilite'); },
    'affichage-defaut'() { retablirAffichage('deux'); },
    'afficher-colonnes-lot'() {
        changerVisibilite([...categoriesLot().masquees].map((op) => op.colonne), true);
    },
    'afficher-filtres-lot'() {
        filtres = {...filtresDefaut, desactives: !gestion, archives: gestion};
        actualiserFiltres();
    },
    'voir-lot'(declencheur) { afficherLot(false, declencheur); },
    'retrouver-operation'(declencheur) {
        const ligne = ligneDe(declencheur.dataset.ligne);
        const col = colonneDe(declencheur.dataset.col);
        if (!ligne || !col) return;
        pointRetour = null;
        fermerDialogue();
        requestAnimationFrame(() => montrerOperation(ligne, col));
    },
    'retirer-operation'(declencheur) {
        const {ligne, col} = declencheur.dataset;
        operations.delete(cleCellule(ligne, col));
        lotModifie([[ligne, col]]);
        if (barreLot.hidden) fermerDialogue();
        else afficherLot(false, pointRetour);
    },
    ordre(_, origine) { rendreDialogueOrdre(origine); },
    'activer-ordre'() {
        ordreActif = true;
        query('.m-reorganiser').hidden = false;
        fermerDialogue();
        rendreGrille(true);
        requestAnimationFrame(() => query('[data-poignee]', tableau)?.focus({preventScroll: true}));
    },
    'terminer-ordre'() {
        ordreActif = false;
        query('.m-reorganiser').hidden = true;
        fermerDialogue();
        rendreGrille(true);
        optionMenu.focus({preventScroll: true});
    },
    'ordre-defaut'() {
        if (proposition) preferences.ordre = [];
        else ordreActuel = [];
        rendreGrille(true);
        memoriserPreferences();
        if (dialogue === 'ordre') rendreDialogueOrdre(document.activeElement);
    },
    'ordre-deplacer'(declencheur) {
        const type = declencheur.dataset.typeOrdre;
        const id = type === 'groupe' ? lire('ordre-groupe').value : lire('ordre-colonne').value;
        deplacerOrdre(id, type, Number(declencheur.dataset.pas));
    },
    legende(_, origine) {
        ouvrirDialogue('legende', 'Légende', `<ul class="legende-qualifications">${legende(mode, proposition, valeurs.expiration === 'cercle')}</ul>`, origine);
    },
    commandes(_, origine) {
        ouvrirDialogue('commandes', 'Présentation et commandes', `<div class="m-dialogue-champs">${panneauPreferences(preferences)}</div>`, origine);
    },
    presentation() {
        preferences.presentation = enFiche ? 'grille' : 'fiche';
        choisirAffichage();
        memoriserPreferences();
    },
    'fiche-prev'() { changerFiche(-1); },
    'fiche-next'() { changerFiche(1); },
    etendre(declencheur) { basculerEtendu(declencheur); },
    navigation() {
        fermerNavigation();
        navigationManuelle = cadreNavigation.dataset.navigationCompacte !== 'true';
        replierNavigation();
        programmerMesures();
    },
    compte(declencheur) {
        ouvrirDialogue('compte', 'Menu personnel', '<p>Compte fictif du centre de démonstration.</p>', declencheur);
    },
    collectif(_, origine) {
        ouvrirDialogue('collectif', 'Action sur la sélection',
            `<p>${lignesVisibles.filter((l) => selection.has(l.id)).length} ligne(s) sélectionnée(s) dans les résultats.</p>` + collectif(definition, jeu), origine);
    },
    'collectif-appliquer'(declencheur) { collectifAppliquer(declencheur.dataset.operation); },
    intitule(declencheur) {
        const id = declencheur.dataset.col;
        const col = colonneDe(id) ?? {id, nom: id === 'identite' ? (gestion ? 'Profil' : 'Agent') : secondaires[id]};
        const criteres = gestion ? trisProfils : trisAgents;
        const tris = id === 'identite' ? (gestion ? {nom: 'Nom'} : {nom: 'Nom', prenom: 'Prénom'})
            : criteres[id] ? {[id]: criteres[id]} : {};
        ouvrirDialogue('intitule', col.nom, detailEntete(col, largeurAppliquee(id, mode, preferences.largeurs, tactileActif()), tris), declencheur);
    },
    'intitule-groupe'(declencheur) {
        const groupe = groupes.find((g) => g.id === declencheur.dataset.groupe);
        if (groupe) ouvrirDialogue('groupe', 'Intitulé du groupe',
            `<p>${echapper(groupe.nom)}</p><p>${groupe.colonnes.length} colonne(s) métier dans le catalogue actif.</p>`, declencheur);
    },
    'ajuster-colonne'(declencheur) { ajusterAuContenu(declencheur.dataset.col); },
    'palier-largeur'(declencheur) {
        if (declencheur.getAttribute('aria-disabled') === 'true') return;
        const {col, pas} = declencheur.dataset;
        reglerLargeur(col, largeurAppliquee(col, mode, preferences.largeurs, tactileActif()) + Number(pas));
    },
    archives(declencheur) {
        const ligne = ligneDe(declencheur.dataset.ligne);
        if (!ligne) return;
        ouvrirDialogue('archives', 'Qualifications archivées',
            `<p>${echapper(nomLigne(ligne))} · ${ligne.id} · Lecture seule</p>
            <div class="m-detail-archives">${detailArchives(archivesLigne(ligne, archivesSupplementaires, filtres.categorie))}</div>`, declencheur);
    },
    identite(declencheur) {
        const ligne = ligneDe(declencheur.dataset.ligne);
        if (!ligne) return;
        if (gestion) { panneauProfil(ligne, declencheur); return; }
        ouvrirDialogue('identite', nomLigne(ligne), vueFiche(ligne, contexte(), groupesFiltres, true), declencheur);
    },
    sources(declencheur) {
        const ligne = ligneDe(declencheur.dataset.ligne);
        const col = colonneDe(declencheur.dataset.col);
        const sources = cellule(ligne, col).sources;
        const retour = dialogue === 'identite' ? bouton('retour-fiche', 'Revenir à la ligne', '', `data-ligne="${ligne.id}"`) : '';
        ouvrirDialogue('sources', 'Sources du droit hérité', `<p>${echapper(nomLigne(ligne))} · ${echapper(col.nom)}</p>
            <ul>${sources.map((s) => '<li>' + echapper(s) + '</li>').join('')}</ul>${retour}`, declencheur);
    },
    'retour-fiche'(declencheur) { actions.identite(declencheur); },
    cellule(declencheur) {
        const {ligne: id, col: idCol} = declencheur.dataset;
        const ligne = ligneDe(id);
        const col = colonneDe(idCol);
        const depart = cellule(ligne, col);
        if (operations.has(cleCellule(id, idCol))) operations.delete(cleCellule(id, idCol));
        else changerOperation(ligne, col, depart.presente ? 'retrait' : 'attribution');
        lotModifie([[id, idCol]]);
        if (dialogue === 'identite') {
            actions.identite(declencheur);
            query(`button[data-action="cellule"][data-col="${idCol}"]`, contenuDialogue)?.focus({preventScroll: true});
        }
    },
    dates(declencheur) {
        const ligne = ligneDe(declencheur.dataset.ligne);
        const col = colonneDe(declencheur.dataset.col);
        const depart = cellule(ligne, col);
        const op = operation(ligne.id, col.id);
        const modifier = !op?.obsolete && (op?.action === 'attribution' || depart.datesModifiables && op?.action !== 'retrait');
        cibleDialogue = {ligne, col, modifier, depuisFiche: dialogue === 'identite'};
        ouvrirDialogue('dates', 'Dates de validité', dialogueDates(ligne, col, depart, op, modifier), declencheur);
    },
    'preparer-dates'() {
        const {ligne, col, modifier, depuisFiche} = cibleDialogue;
        if (!modifier) return;
        const champDebut = lire('date-debut');
        const champFin = lire('date-fin');
        if (!champDebut.reportValidity() || !champFin.reportValidity()) return;
        const debut = champDebut.value;
        const fin = champFin.value;
        if (debut && fin && fin < debut) {
            lire('erreur-date').textContent = 'La fin de validité ne peut pas précéder le début.';
            lire('erreur-date').hidden = false;
            lire('date-fin').focus();
            return;
        }
        changerOperation(ligne, col, cellule(ligne, col).presente ? 'modification' : 'attribution', debut, fin);
        lotModifie([[ligne.id, col.id]]);
        if (depuisFiche) ouvrirDialogue('identite', nomLigne(ligne), vueFiche(ligne, contexte(), groupesFiltres, true));
        else fermerDialogue();
    },
    'annuler-dates'() {
        const {ligne, col, depuisFiche} = cibleDialogue;
        const op = operation(ligne.id, col.id);
        if (op?.action === 'attribution') { op.debut = ''; op.fin = ''; }
        else operations.delete(cleCellule(ligne.id, col.id));
        lotModifie([[ligne.id, col.id]]);
        if (depuisFiche) ouvrirDialogue('identite', nomLigne(ligne), vueFiche(ligne, contexte(), groupesFiltres, true));
        else fermerDialogue();
    },
    aperçu(declencheur) { afficherLot(true, declencheur); },
    'annuler-lot'(declencheur) {
        if (!operations.size && !creations.length) return;
        if (definition.famille === 'droits' || dialogue === 'apercu') {
            ouvrirDialogue('abandon', 'Abandonner ce lot ?', '<p>Les opérations préparées dans cette matrice seront effacées.</p>' +
                actionsDialogue('Abandonner le lot', 'abandonner'), declencheur);
        } else actions.abandonner();
    },
    abandonner() {
        const cibles = [...operations.values()].map((op) => [op.ligne, op.colonne]);
        const avecCreations = creations.length;
        operations.clear();
        creations = [];
        fermerDialogue();
        if (avecCreations) rendreGrille();
        lotModifie(cibles);
        annoncer('Modifications annulées.');
    },
    'confirmer-lot'() {
        if (dialogue !== 'apercu' || !tous('[data-confirmation]', contenuDialogue).every((e) => e.checked) ||
            query('[data-action="aperçu"]').disabled) return;
        for (const op of operations.values()) confirmees.set(cleCellule(op.ligne, op.colonne), op);
        for (const profil of creations) {
            const ligne = {id: profil.id, nom: profil.nom.trim(), nombre: 0, court: profil.nom.trim(), repere: 'P' + (lignes.length + profilsCrees.length + 1)};
            profilsCrees.push(ligne);
            for (const col of colonnes) confirmees.set(cleCellule(ligne.id, col.id), {ligne: ligne.id, colonne: col.id,
                action: profil.droits.includes(col.id) ? 'attribution' : 'retrait', debut: '', fin: ''});
        }
        operations.clear();
        creations = [];
        fermerDialogue();
        rendreGrille();
        annoncer('Confirmation simulée. La galerie a appliqué le lot à ses données fictives.');
        memoriserTravail();
    },
    'ajouter-profil'(declencheur) {
        const profil = {id: 'nouveau-' + Date.now(), nom: '', droits: []};
        creations.push(profil);
        rendreGrille();
        memoriserTravail();
        if (enFiche) editerCreation(profil, declencheur);
        else {
            const nom = lire('nom-' + profil.id);
            nom?.scrollIntoView({block: 'center', inline: 'nearest'});
            nom?.focus({preventScroll: true});
        }
    },
    'retirer-creation'(declencheur) {
        creations = creations.filter((p) => p.id !== declencheur.dataset.ligne);
        rendreGrille();
        memoriserTravail();
        if (dialogue === 'lot') {
            if (barreLot.hidden) fermerDialogue();
            else afficherLot(false, pointRetour);
        }
    },
    'creation-droit'(declencheur) {
        const profil = creations.find((p) => p.id === declencheur.dataset.ligne);
        if (!profil) return;
        const droits = new Set(profil.droits);
        const id = declencheur.dataset.col;
        if (droits.has(id)) droits.delete(id);
        else droits.add(id);
        profil.droits = [...droits];
        declencheur.setAttribute('aria-pressed', String(droits.has(id)));
        declencheur.textContent = droits.has(id) ? '✓' : '–';
        memoriserTravail();
    },
    'editer-creation'(declencheur) {
        const profil = creations.find((p) => p.id === declencheur.dataset.ligne);
        if (profil) editerCreation(profil, declencheur);
    },
    'preparer-creation'() {
        const {profil} = cibleDialogue;
        profil.nom = lire('nom-creation').value;
        profil.droits = tous('[data-creation-case]:checked', contenuDialogue).map((e) => e.dataset.creationCase);
        fermerDialogue();
        rendreGrille();
        memoriserTravail();
    },
    'etat-profil'(declencheur) {
        const {ligne} = cibleDialogue;
        const noms = {reactivation: 'Réactivation', archivage: 'Archivage', suppression: 'Suppression', metadonnees: 'Métadonnées'};
        const etat = declencheur.dataset.etat;
        const contenu = `<p>${echapper(ligne.nom)} · ${ligne.nombre} titulaire(s)</p>
            ${etat === 'metadonnees' ? `<p>Nom proposé · ${echapper(lire('nom-profil').value)}</p>` : ''}
            <p>Cette simulation présente l’aperçu propre au panneau du profil.</p>
            ${actionsDialogue('Valider l’aperçu simulé', 'confirmer-etat-profil')}`;
        ouvrirDialogue('etat-profil', noms[etat] + ' du profil', contenu);
    },
    'confirmer-etat-profil'() { fermerDialogue(); annoncer('Aperçu du panneau de profil confirmé dans la galerie.'); },
    fermer() { fermerDialogue(); },
};

function changerFiche(pas) {
    const index = lignesVisibles.findIndex((l) => l.id === ficheId) + pas;
    if (!lignesVisibles[index]) return;
    ficheId = lignesVisibles[index].id;
    actualiserFiche();
    fiche.scrollTop = 0;
    memoriserTravail();
}

racine.addEventListener('click', (e) => {
    const onglet = e.target.closest('[data-scenario]');
    if (onglet) {
        e.preventDefault();
        memoriserTravail();
        if (integre) publier('scenario-matrices', {scenario: onglet.dataset.scenario});
        else {
            const url = new URL(location.href);
            url.searchParams.set('scenario', onglet.dataset.scenario);
            location.assign(url);
        }
        return;
    }
    const declencheur = e.target.closest('[data-action]');
    if (!declencheur || declencheur.disabled || !Object.hasOwn(actions, declencheur.dataset.action)) return;
    e.preventDefault();
    const depuisMenu = menu?.contains(declencheur);
    if (depuisMenu) fermerMenu();
    actions[declencheur.dataset.action](declencheur, depuisMenu ? commandeMenu : declencheur);
});

racine.addEventListener('change', (e) => {
    const cible = e.target;
    const {action, ligne, visibilite, visibiliteGroupe} = cible.dataset;
    if (action === 'selection' || action === 'selection-toutes') {
        const ids = action === 'selection' ? [ligne] : lignesVisibles.filter(selectionnable).map((l) => l.id);
        for (const id of ids) {
            if (cible.checked) selection.add(id);
            else selection.delete(id);
        }
        actualiserSelection();
        memoriserTravail();
    } else if (visibilite) changerVisibilite([visibilite], cible.checked);
    else if (visibiliteGroupe) changerVisibilite(identifiantsDuGroupe(cible.closest('[data-groupe-reglage]')), cible.checked);
    else if (cible.id === 'choix-commandes' || cible.id === 'choix-presentation') {
        preferences[cible.id === 'choix-commandes' ? 'commandes' : 'presentation'] = cible.value;
        choisirAffichage();
        memoriserPreferences();
    } else if (cible.id === 'fiche-active') {
        ficheId = cible.value;
        actualiserFiche();
        fiche.scrollTop = 0;
        memoriserTravail();
    } else if (cible.closest('#m-filtres-inline')) {
        traiterFiltres(lire('m-filtres-inline'), cible.name === 'categorie');
        rendreGrille();
        memoriserTravail();
    } else if (cible.name === 'categorie' && dialogue === 'filtres') filtreDialogueModifie();
    else if (cible.id === 'ordre-groupe' || cible.id === 'ordre-colonne') {
        ordreChoisi[cible.id.slice(6)] = cible.value;
        rendreDialogueOrdre(cible);
    } else if (cible.matches('[data-confirmation]')) {
        query('[data-action="confirmer-lot"]').disabled = !tous('[data-confirmation]', contenuDialogue).every((e) => e.checked);
    }
});

racine.addEventListener('input', (e) => {
    const cible = e.target;
    if (cible === recherche) {
        clearTimeout(minuterieRecherche);
        minuterieRecherche = setTimeout(() => {
            filtres.recherche = recherche.value;
            rendreGrille();
            memoriserTravail();
        }, 120);
    } else if (cible.id === 'recherche-colonnes') filtrerDialogueColonnes();
    else if (cible.dataset.creationNom) {
        const profil = creations.find((p) => p.id === cible.dataset.creationNom);
        if (!profil) return;
        profil.nom = cible.value;
        actualiserBilan();
        memoriserTravail();
    }
});

fenetre.addEventListener('close', () => {
    dialogue = '';
    if (pointRetour?.dataset.action === 'aperçu' && barreLot.hidden) (optionMenu ?? recherche).focus({preventScroll: true});
    else if (pointRetour) focusEquivalent(pointRetour);
    pointRetour = null;
});

function terminerGlissement(annuler) {
    if (!glissement) return;
    const {id, cible, avant} = glissement;
    glissement = null;
    cible.removeAttribute('data-glissement');
    if (annuler) {
        if (avant === undefined) delete preferences.largeurs[id];
        else preferences.largeurs[id] = avant;
        calculerLargeurs();
    } else memoriserPreferences();
}

grille.addEventListener('pointerdown', (e) => {
    if (e.button !== 0 || !e.isPrimary) return;
    const separation = e.target.closest('[data-largeur]');
    const poignee = e.target.closest('[data-poignee]');
    if (separation) {
        const id = separation.dataset.largeur;
        glissement = {id, cible: separation, pointeur: e.pointerId, x: e.clientX,
            largeur: largeurAppliquee(id, mode, preferences.largeurs, tactileActif()), avant: preferences.largeurs[id]};
        separation.setPointerCapture(e.pointerId);
        separation.dataset.glissement = '';
        e.preventDefault();
        separation.focus({preventScroll: true});
    } else if (poignee) {
        const id = poignee.dataset.poignee;
        const type = poignee.dataset.typeOrdre;
        const g = poignee.closest('[data-groupe-colonne]')?.dataset.groupeColonne;
        const candidats = type === 'groupe' ? tous('th[data-ordre-groupe]', tableau)
            : tous('th[data-ordre-colonne]', tableau).filter((th) => th.dataset.groupeColonne === g);
        glissementOrdre = {id, type, candidats, pointeur: e.pointerId, x: e.clientX, depart: e.clientX, cible: poignee};
        poignee.setPointerCapture(e.pointerId);
        e.preventDefault();
        poignee.focus({preventScroll: true});
    }
});

function cibleOrdre() {
    if (!glissementOrdre) return;
    const {candidats, x, depart, id} = glissementOrdre;
    const limites = grille.getBoundingClientRect();
    const candidat = Math.abs(x - depart) > 5 && x > limites.left + largeurFixe() &&
        candidats.find((th) => {
            const rect = th.getBoundingClientRect();
            const valeur = th.dataset.col ?? th.dataset.ordreGroupe;
            return valeur !== id && rect.left <= x && rect.right >= x;
        });
    for (const th of candidats) th.toggleAttribute('data-cible-ordre', th === candidat);
    glissementOrdre.destination = candidat?.dataset?.col ?? candidat?.dataset?.ordreGroupe;
}

function suivreOrdre() {
    if (!glissementOrdre) return;
    const limites = grille.getBoundingClientRect();
    const {x} = glissementOrdre;
    if (x > limites.right - 28) grille.scrollLeft += 10;
    else if (x < limites.left + largeurFixe() + 28) grille.scrollLeft -= 10;
    cibleOrdre();
    glissementOrdre.animation = requestAnimationFrame(suivreOrdre);
}

function terminerOrdre(annuler) {
    if (!glissementOrdre) return;
    const {destination, id, type, animation, candidats} = glissementOrdre;
    glissementOrdre = null;
    cancelAnimationFrame(animation);
    candidats.forEach((th) => th.removeAttribute('data-cible-ordre'));
    if (!annuler && destination) deplacerOrdre(id, type, 0, destination);
}

grille.addEventListener('pointermove', (e) => {
    if (glissement?.pointeur === e.pointerId) reglerLargeur(glissement.id, glissement.largeur + e.clientX - glissement.x, false);
    if (glissementOrdre?.pointeur === e.pointerId) {
        glissementOrdre.x = e.clientX;
        if (!glissementOrdre.animation && Math.abs(e.clientX - glissementOrdre.depart) > 5) suivreOrdre();
    }
});
for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    grille.addEventListener(type, (e) => {
        if (glissement?.pointeur === e.pointerId) terminerGlissement(type !== 'pointerup');
        if (glissementOrdre?.pointeur === e.pointerId) terminerOrdre(type !== 'pointerup');
    });
}
grille.addEventListener('dblclick', (e) => {
    const id = e.target.closest('[data-largeur]')?.dataset.largeur;
    if (id) { e.preventDefault(); ajusterAuContenu(id); }
});
grille.addEventListener('keydown', (e) => {
    const tailleColonne = e.target.dataset.largeur;
    const ordreColonne = e.target.dataset.poignee;
    const pas = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0;
    if (tailleColonne && (pas || e.key === 'Enter' || e.key === 'Home' || e.key === 'End')) {
        e.preventDefault();
        if (e.key === 'Enter') ajusterAuContenu(tailleColonne);
        else {
            const {min, max} = mesuresColonne(tailleColonne, mode, tactileActif());
            const actuelle = largeurAppliquee(tailleColonne, mode, preferences.largeurs, tactileActif());
            reglerLargeur(tailleColonne, e.key === 'Home' ? min : e.key === 'End' ? max : actuelle + pas * (e.shiftKey ? 24 : 8));
        }
    } else if (ordreColonne && pas) {
        e.preventDefault();
        deplacerOrdre(ordreColonne, e.target.dataset.typeOrdre, pas);
    }
});
document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape' || e.defaultPrevented || fenetre.open) return;
    if (glissement) { e.preventDefault(); terminerGlissement(true); }
    else if (glissementOrdre) { e.preventDefault(); terminerOrdre(true); }
    else if (menu && !menu.hidden) { e.preventDefault(); fermerMenu(); }
    else if (etendu && !e.target.matches?.('input[type="search"], select')) { e.preventDefault(); basculerEtendu(); }
});
document.addEventListener('pointerdown', (e) => {
    if (menu && !menu.hidden && !e.target.closest('.m-menu')) fermerMenu(false);
});
navigation.addEventListener('mouseenter', () => afficherNavigation());
navigation.addEventListener('mouseleave', () => { if (!etendu) minuterieNavigation = setTimeout(fermerNavigation, 350); });
navigation.addEventListener('focusin', (e) => { if (e.target.closest('.dispo-nav-lien')) afficherNavigation(true); });
navigation.addEventListener('focusout', (e) => { if (!navigation.contains(e.relatedTarget)) fermerNavigation(); });

function largeurFixe() {
    const identites = tous(proposition ? 'thead th[data-identification]' : 'thead :is(.selection-matrice, .m-id-source)', tableau);
    return identites.reduce((n, th) => n + th.getBoundingClientRect().width, 0);
}

function mesurer() {
    const arrondi = (n) => Math.round(n * 10) / 10;
    const taille = `${innerWidth}x${innerHeight}`;
    const contexteCommun = {tailleCadre: taille, theme: html.dataset.theme, lot: operations.size + creations.length,
        filtres: {...filtres}, tri, sens, cadre: etendu ? 'etendu' : 'normal', presentation: enFiche ? 'fiche' : 'grille',
        commandes: proposition ? outils.dataset.commandes : 'actuel',
        defilement: proposition ? (etendu ? 'grille' : valeurs.defilement) : 'actuel',
        entetes: proposition ? valeurs.entetes : 'actuel'};
    const navigationBas = query('.dispo-barre-mobile').getBoundingClientRect();
    const haut = etendu ? 0 : Math.max(0, query('.dispo-entete').getBoundingClientRect().bottom);
    const bas = !etendu && navigationBas.height ? Math.min(innerHeight, navigationBas.top) : innerHeight;
    const lot = barreLot.getBoundingClientRect();
    if (enFiche) {
        const rect = fiche.getBoundingClientRect();
        const debut = Math.max(haut, rect.top, query('.m-entete-fiche', fiche).getBoundingClientRect().bottom);
        const fin = Math.min(bas, rect.bottom, lot.height && lot.top > rect.top ? lot.top : Infinity);
        const visibles = tous('.m-groupe-fiche li', fiche).filter((li) => {
            const r = li.getBoundingClientRect();
            return r.top >= debut - .5 && r.bottom <= fin + .5;
        }).length;
        return {...contexteCommun, hauteur: arrondi(Math.max(0, rect.height)), utile: arrondi(Math.max(0, fin - debut)),
            lignes: visibles, validation: !barreLot.hidden && lot.top >= 0 && lot.bottom <= bas + .5};
    }
    const rect = grille.getBoundingClientRect();
    const entete = query('thead', tableau).getBoundingClientRect();
    const debut = Math.max(haut, rect.top + grille.clientTop, entete.bottom);
    const fin = Math.min(bas, rect.top + grille.clientTop + grille.clientHeight,
        lot.height && lot.top < rect.bottom && lot.bottom > rect.top ? lot.top : Infinity);
    const largeur = largeurFixe();
    const bordDroit = Math.min(innerWidth, rect.left + grille.clientLeft + grille.clientWidth);
    const bordGauche = rect.left + grille.clientLeft + largeur;
    const lignesEntieres = tous('tbody tr[data-ligne]:not([data-creation])', tableau).filter((tr) => {
        const r = tr.getBoundingClientRect();
        return r.top >= debut - .5 && r.bottom <= fin + .5;
    }).length;
    const colonnesEntieres = tous('thead th.m-entete-metier', tableau).filter((col) => {
        const r = col.getBoundingClientRect();
        return r.left >= bordGauche - .5 && r.right <= bordDroit + .5;
    }).length;
    const identifications = tous(proposition ? 'thead th[data-identification]' : 'thead :is(.selection-matrice, .m-id-source)', tableau);
    const identificationTotale = identifications.map((th) => th.getBoundingClientRect().width).reduce((a, b) => a + b, 0)
        + tous('thead th[data-col]', tableau).filter((th) => !identifications.includes(th) && extras.includes(th.dataset.col) &&
            th.dataset.col !== 'archives').reduce((n, th) => n + th.getBoundingClientRect().width, 0);
    return {...contexteCommun, hauteur: arrondi(rect.height), utile: arrondi(Math.max(0, fin - debut)),
        lignes: lignesEntieres, identite: arrondi(largeur), identificationTotale: arrondi(identificationTotale), colonnes: colonnesEntieres,
        colonnesTotal: colonnesVisibles.length, entete: arrondi(entete.height), x: Math.round(grille.scrollLeft),
        y: Math.round(grille.scrollTop), page: Math.round(window.scrollY),
        validation: !barreLot.hidden && lot.top >= 0 && lot.bottom <= bas + .5};
}

function programmerMesures() {
    if (imageMesures) return;
    imageMesures = requestAnimationFrame(() => {
        imageMesures = null;
        if (!document.body.hidden && innerWidth && innerHeight) {
            ancrerEntetePage();
            const mesures = mesurer();
            const message = JSON.stringify(mesures);
            if (message !== dernierMessageMesures) {
                dernierMessageMesures = message;
                publier('mesures-matrices', {mesures});
            }
        }
    });
}

const observation = new ResizeObserver(() => {
    if (proposition) {
        const chrome = titre.offsetHeight + outils.offsetHeight + barreLot.offsetHeight;
        travail.style.setProperty('--m-travail-min', Math.max(260, chrome + 128) + 'px');
        travail.style.setProperty('--m-barre', barreLot.offsetHeight + 'px');
        if (!grille.hidden) grille.style.setProperty('--m-entete', `${query('thead', tableau)?.offsetHeight ?? 0}px`);
    }
    programmerMesures();
});
for (const e of [grille, barreLot, titre, outils, fiche].filter(Boolean)) observation.observe(e);
window.addEventListener('resize', () => { replierNavigation(); choisirAffichage(); programmerMesures(); });
window.addEventListener('scroll', programmerMesures, {passive: true});
grille.addEventListener('scroll', () => {
    programmerMesures();
    clearTimeout(minuterieStockage);
    minuterieStockage = setTimeout(memoriserTravail, 150);
}, {passive: true});
fiche?.addEventListener('scroll', programmerMesures, {passive: true});
window.addEventListener('pagehide', memoriserTravail);
window.addEventListener('beforeunload', (e) => {
    if (!integre && (operations.size || creations.length) && versionOperation) {
        e.preventDefault();
        e.returnValue = true;
    }
});

window.addEventListener('message', (e) => {
    if (e.origin !== location.origin || e.source !== parent || e.data?.type !== 'reglages-matrices' ||
        e.data.mode !== mode || e.data.variante !== variante ||
        champsDonnees.some((cle) => String(e.data[cle]) !== valeurs[cle])) return;
    appliquerTheme(e.data.theme);
    if (proposition) {
        const lues = lireValeurs(e.data.valeurs);
        const preferencesLues = lirePreferences(mode, e.data.preferences);
        const render = lues.expiration !== valeurs.expiration || JSON.stringify(preferencesLues) !== JSON.stringify(preferences);
        valeurs = lues;
        preferences = preferencesLues;
        if (render) rendreGrille(true);
        choisirAffichage();
        actualiserCasesColonnes();
    }
    dernierMessageMesures = '';
    programmerMesures();
});

const panneauActuel = lire('m-filtres-actuels');
if (panneauActuel) {
    const filtresDeveloppes = matchMedia('(min-width: 1001px)');
    const adapter = () => { panneauActuel.open = filtresDeveloppes.matches; };
    filtresDeveloppes.addEventListener('change', adapter);
    adapter();
    lire('m-recherche-actuelle').addEventListener('submit', (e) => {
        e.preventDefault();
        clearTimeout(minuterieRecherche);
        filtres.recherche = recherche.value;
        actualiserFiltres();
    });
}
recherche.value = filtres.recherche;
rendreGrille();
replierNavigation();
choisirAffichage();
document.body.hidden = false;
if (sauvegarde.position) requestAnimationFrame(() => restaurerGrille(sauvegarde.position));
document.fonts.ready.then(programmerMesures);
programmerMesures();
