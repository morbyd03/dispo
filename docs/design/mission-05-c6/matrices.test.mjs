import assert from 'node:assert/strict';
import test from 'node:test';
import {celluleInitiale, lireCatalogue, lotExemple, scenarios, validite} from './matrices-donnees.mjs';
import {appliquerOrdre, compterColonnesVisibles, formats, largeurAppliquee, lirePreferences, lireValeurs,
    memoriserOrdre, mesuresColonne, retablirPreferencesAffichage} from './matrices-reglages.mjs';
import {detailEntete, dialogueColonnes, dialogueDates, dialogueRestauration} from './matrices-dialogues.mjs';
import {archivesLigne, detailArchives, ecran, grilleHTML, renduCellule} from './matrices-rendus.mjs';

const modes = Object.keys(scenarios);

test('les cinq catalogues s’étendent à 30, 60 et 100 colonnes avec des clés uniques', () => {
    for (const mode of modes) for (const taille of [30, 60, 100]) {
        const {definition, groupes, lignes, colonnes} = lireCatalogue(mode, taille);
        assert.equal(colonnes.length, taille);
        assert.equal(new Set(colonnes.map(({id}) => id)).size, taille);
        assert.equal(new Set(groupes.map(({id}) => id)).size, groupes.length);
        if (mode === 'fonctions' || mode === 'profils') assert.equal(groupes.length, 1);
        else assert.ok(groupes.length > 3);
        assert.equal(definition.gestion === true, mode === 'gestion');
        assert.equal('prenom' in lignes[0], mode !== 'gestion');
    }
});

test('la disparition, le renommage, l’archivage et l’ajout ne décalent pas les préférences', () => {
    for (const mode of modes) {
        const avant = lireCatalogue(mode, '60');
        const apres = lireCatalogue(mode, '60', 'evolue');
        const groupe = avant.groupes.find((g) => g.colonnes.some((c) => c.id === 'essai-1'));
        const etat = lirePreferences(mode, {masquees: ['essai-1', 'essai-2', 'essai-3'],
            largeurs: {'essai-1': 125, 'essai-2': 200}, ordre: [[groupe.id, ['essai-3', 'essai-2', 'essai-1']]]});
        assert.match(apres.colonnes.find((c) => c.id === 'essai-1').nom, /nouveau libellé/);
        assert.equal(apres.colonnes.some((c) => c.id === 'essai-2'), false);
        assert.equal(apres.colonnes.some((c) => c.id === 'nouvelle-2027'), true);
        if (mode === 'qualifications') assert.equal(apres.archivesSupplementaires.length, 1);
        else if (['profils', 'fonctions'].includes(mode)) assert.equal(apres.colonnes.find((c) => c.id === 'essai-3').archive, true);
        const reordonne = appliquerOrdre(apres.groupes, etat.ordre);
        const rememore = memoriserOrdre(reordonne, etat.ordre);
        const restaure = appliquerOrdre(avant.groupes, rememore).find((g) => g.id === groupe.id);
        assert.equal(restaure.colonnes[1].id, 'essai-2');
        assert.equal(restaure.colonnes[0].id, 'essai-3');
        assert.equal(etat.largeurs['essai-2'], 200);
        assert.ok(etat.masquees.includes('essai-2'));
    }
});

test('les identifiants nécessaires sont protégés et les bornes tactiles temporaires', () => {
    const prefs = lirePreferences('qualifications', {masquees: ['selection', 'identite', 'grade', 'catalogue-futur', '<invalide>'],
        largeurs: {identite: 300, secours: 80, terrain: 800, 'catalogue-futur': 200, '<invalide>': 200}});
    assert.deepEqual(prefs.masquees, ['grade', 'catalogue-futur']);
    assert.deepEqual(prefs.largeurs, {identite: 300, secours: 80, 'catalogue-futur': 200});
    assert.equal(largeurAppliquee('identite', 'qualifications', prefs.largeurs, true), 134);
    assert.equal(largeurAppliquee('identite', 'qualifications', prefs.largeurs, false), 300);
    assert.equal(largeurAppliquee('secours', 'qualifications', prefs.largeurs, true), 96);
    assert.equal(largeurAppliquee('secours', 'qualifications', prefs.largeurs, false), 80);
    assert.equal(mesuresColonne('selection', 'qualifications', true).min, 44);
    assert.equal(mesuresColonne('identite', 'qualifications', true).defaut + mesuresColonne('selection', 'qualifications', true).defaut, 152);
    assert.equal(formats.length, 10);
    assert.equal(lireValeurs({largeurAuto: 1024, hauteurAuto: '10', cellules: 'illisible'}).largeurAuto, '1024');
    assert.equal(lireValeurs({hauteurAuto: '10'}).hauteurAuto, '740');
});

test('les lots de démonstration sont reproductibles et isolés des catalogues', () => {
    for (const mode of modes) {
        assert.equal(lotExemple(mode, 'courant').length, 0);
        const lot = lotExemple(mode, 'lot');
        assert.equal(lot.length, 3);
        assert.equal(lotExemple(mode, 'conflit').filter((op) => op.obsolete).length, 1);
        assert.deepEqual(lot, lotExemple(mode, 'lot', lireCatalogue(mode, '100')));
    }
});

test('les dates, le basculement et les droits hérités gardent des commandes distinctes', () => {
    const qualification = lireCatalogue('qualifications');
    const ligne = qualification.lignes[0], col = qualification.colonnes[0];
    const depart = celluleInitiale('qualifications', ligne, col, 'courant', qualification);
    const html = renduCellule(ligne, col, depart, null, {definition: qualification.definition, proposition: true});
    assert.match(html, /data-action="cellule"/);
    assert.match(html, /data-action="dates"/);
    assert.match(dialogueDates(ligne, col, depart, null, true), /Début de validité/);
    const droits = lireCatalogue('individuelles');
    const lien = celluleInitiale('individuelles', droits.lignes[0], droits.colonnes[0], 'courant', droits);
    assert.ok(lien.presente && lien.sources.length);
    assert.match(renduCellule(droits.lignes[0], droits.colonnes[0], lien, null, {definition: droits.definition, proposition: true}), /data-action="sources"/);
    assert.equal(validite('', '2026-12-13'), 'proche');
    assert.equal(validite('', '2026-12-12'), 'expiree');
    assert.equal(validite('2027-01-01', ''), 'future');
});

test('les protections et délégations figurent dans les données simulées', () => {
    const qualifications = lireCatalogue('qualifications');
    const technique = qualifications.lignes.find((a) => a.technique);
    const lecture = celluleInitiale('qualifications', technique, qualifications.colonnes[0], 'courant');
    assert.equal(lecture.modifiable, false);
    assert.equal(lecture.datesModifiables, false);
    const delegue = celluleInitiale('qualifications', qualifications.lignes[0], qualifications.colonnes[0], 'delegation');
    assert.equal(delegue.modifiable, false);
    assert.equal(delegue.datesModifiables, false);
    const gestion = lireCatalogue('gestion');
    for (const ligne of gestion.lignes.filter((p) => p.protege || p.reserve || p.archive)) {
        assert.equal(celluleInitiale('gestion', ligne, gestion.colonnes[0], 'courant').modifiable, false);
    }
});

test('la grille actuelle et la proposition conservent leurs identités et leurs gabarits', () => {
    for (const mode of modes) {
        const catalogue = lireCatalogue(mode);
        for (const proposition of [false, true]) {
            const {definition, lignes, groupes} = catalogue;
            const travail = ecran(mode, catalogue, {}, proposition, 'courant');
            assert.match(travail, /id="m-grille"/);
            assert.equal(travail.includes('data-action="etendre"'), proposition);
            assert.equal(travail.includes('data-action="ajouter-profil"'), mode === 'gestion');
            const html = grilleHTML(lignes.slice(0, 2), groupes, [], {mode, definition, proposition, ordreActif: false,
                selection: new Set(), operation: () => undefined, cellule: (l, c) => celluleInitiale(mode, l, c, 'courant'),
                selectionnable: () => true, creations: []});
            assert.match(html, /scope="row"/);
            assert.equal(html.includes('data-poignee='), !proposition);
            assert.equal(html.includes('data-largeur='), proposition);
            assert.equal(html.includes('data-col="prenom"'), !proposition && mode !== 'gestion');
            assert.equal(html.includes('data-col="identite"'), proposition);
        }
    }
});

test('le panneau de visibilité regroupe les colonnes facultatives dans des catégories repliables', () => {
    const groupes = [{id: 'essai', nom: 'Essai < A', colonnes: [
        {id: 'essai-1', nom: 'Premier & principal'}, {id: 'essai-2', nom: 'Second'},
        {id: 'identite', nom: 'Agent'}, {id: 'selection', nom: 'Sélection'}]}];
    const contenu = dialogueColonnes(groupes, lirePreferences('qualifications', {masquees: ['essai-2']}));
    assert.match(contenu, /data-visibilite-groupe="essai"/);
    assert.match(contenu, /<details><summary>/);
    assert.match(contenu, /1\/2 visibles/);
    assert.doesNotMatch(contenu, /type="number"|data-visibilite="(?:identite|selection)"|data-action="compacter"/);
    assert.match(contenu, /Premier &amp; principal/);
    assert.match(contenu, /Essai &lt; A/);
    assert.match(contenu, /type="search"/);
    assert.match(contenu, /data-action="visibilite-defaut"/);
});

test('le compteur et l’état intermédiaire portent sur toutes les colonnes d’un groupe', () => {
    const ids = ['a', 'b', 'c'];
    assert.deepEqual(compterColonnesVisibles(ids, new Set()), {visibles: 3, total: 3, toutes: true, partiel: false});
    assert.deepEqual(compterColonnesVisibles(ids, new Set(['b', 'inconnue'])), {visibles: 2, total: 3, toutes: false, partiel: true});
    assert.deepEqual(compterColonnesVisibles(ids, new Set(ids)), {visibles: 0, total: 3, toutes: false, partiel: false});
});

test('les archives restent hors des rangées C6 et gardent leurs informations en lecture seule', () => {
    const mode = 'qualifications';
    const {definition, groupes, lignes} = lireCatalogue(mode);
    const ligne = lignes[0];
    const archives = archivesLigne(ligne, []);
    assert.equal(archives.length, 5);
    const contexte = {mode, definition, proposition: true, ordreActif: false, selection: new Set(), operation: () => undefined,
        cellule: (l, c) => celluleInitiale(mode, l, c, 'courant'), selectionnable: () => true,
        creations: [], archivesSupplementaires: []};
    const propose = grilleHTML([ligne], groupes, ['archives'], contexte);
    assert.match(propose, /<button[^>]+data-action="archives"[^>]+aria-label="5 qualifications archivées[^"]*"/);
    assert.doesNotMatch(propose, /qualification-archivee|Ancienne conduite en terrain difficile/);
    const detail = detailArchives(archives);
    assert.match(detail, /Ancienne conduite en terrain difficile/);
    assert.match(detail, /Conduite/);
    assert.match(detail, /Début 04\/04\/2021 · Fin 04\/04\/2024/);
    assert.doesNotMatch(detail, /<button|<input/);
    const actuel = grilleHTML([ligne], groupes, ['archives'], {...contexte, proposition: false});
    assert.equal(actuel.match(/class="qualification-archivee"/g).length, 5);
    assert.equal(archivesLigne(ligne, [], 'conduite').length, 2);
});

test('les commandes de visibilité, de restauration et de largeur sont distinctes', () => {
    const mode = 'qualifications';
    const html = ecran(mode, lireCatalogue(mode), {}, true, 'courant');
    assert.match(html, /data-action="colonnes"[^>]*>Colonnes visibles/);
    assert.match(html, /data-action="retablir-affichage"[^>]*>.*Rétablir l’affichage/);
    assert.doesNotMatch(html, /Colonnes visibles et largeurs|data-action="largeurs-defaut"|data-action="visibilite-defaut"/);
    const restauration = dialogueRestauration();
    assert.deepEqual([...restauration.matchAll(/data-action="([^"]+)"/g)].map((match) => match[1]),
        ['largeurs-defaut', 'visibilite-defaut', 'affichage-defaut']);
    const prefs = lirePreferences(mode, {masquees: ['secours'], largeurs: {secours: 240}, ordre: [['intervention', ['secours']]]});
    assert.deepEqual(retablirPreferencesAffichage(mode, prefs, 'largeurs'), {...prefs, largeurs: {}});
    assert.deepEqual(retablirPreferencesAffichage(mode, prefs, 'visibilite'), {...prefs, masquees: lirePreferences(mode).masquees});
    assert.deepEqual(retablirPreferencesAffichage(mode, prefs, 'deux'), {...prefs, masquees: lirePreferences(mode).masquees, largeurs: {}});
    const entete = detailEntete({id: 'identite'}, 108, {nom: 'Nom', prenom: 'Prénom'});
    assert.match(entete, /108 px/);
    assert.match(entete, /data-action="palier-largeur"/);
    assert.match(entete, /Trier par prénom/);
});

test('l’action collective lit les dates du dialogue qu’elle affiche', async () => {
    const {readFile} = await import('node:fs/promises');
    const controleur = await readFile(new URL('matrices.mjs', import.meta.url), 'utf8');
    const travail = ecran('qualifications', lireCatalogue('qualifications'), {}, false, 'courant');
    for (const id of ['debut-collectif', 'fin-collectif']) {
        assert.match(controleur, new RegExp(`lire\\('${id}'\\)`));
        assert.match(travail, new RegExp(`id="${id}"`));
    }
});
