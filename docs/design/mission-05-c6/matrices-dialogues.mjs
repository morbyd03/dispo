import {etats, nomLigne} from './matrices-donnees.mjs';
import {compterColonnesVisibles, verrouillees} from './matrices-reglages.mjs';
import {bouton, dateLisible, echapper, icone, option} from './matrices-rendus.mjs';

export const actionsDialogue = (libelle, action) => `<div class="m-dialogue-actions">
    ${bouton(action, libelle, 'dispo-bouton-principal')} ${bouton('fermer', 'Annuler')}</div>`;

export function dialogueColonnes(groupes, preferences) {
    const masquees = new Set(preferences.masquees);
    const liste = groupes.map((groupe) => ({...groupe, colonnes: groupe.colonnes.filter(({id}) => !verrouillees.includes(id))}))
        .filter((groupe) => groupe.colonnes.length);
    return `<label class="m-champ">Rechercher une colonne ou un groupe<input id="recherche-colonnes" type="search" autocomplete="off"></label>
        <p class="m-aide-colonnes">Les changements s’appliquent immédiatement. Le lot conserve les opérations sur les colonnes masquées.</p>
        <div class="m-dialogue-actions">${bouton('visibilite-defaut', 'Rétablir la visibilité')}</div>
        <p id="colonnes-aucun" hidden>Aucune colonne ni aucun groupe trouvé.</p>
        <div class="m-liste-colonnes">${liste.map(({id, nom, colonnes}) => {
            const {visibles, total, toutes} = compterColonnesVisibles(colonnes.map((col) => col.id), masquees);
            return `<div class="m-groupe-colonnes" data-groupe-reglage="${id}" data-recherche-groupe="${echapper(nom)}">
                <label class="m-case-groupe"><input type="checkbox" data-visibilite-groupe="${id}" ${toutes ? 'checked' : ''}
                    aria-label="${echapper('Afficher toutes les colonnes · ' + nom)}" aria-describedby="m-compte-${id}"></label>
                <details><summary>${icone('chevron-right')} <span>${echapper(nom)}</span>
                    <span class="m-compte-colonnes" id="m-compte-${id}" data-compte-colonnes>${visibles}/${total} visibles</span></summary>
                    <ul>${colonnes.map((col) => `<li data-recherche-colonne="${echapper(col.nom)}">
                        <label class="m-case"><input type="checkbox" data-visibilite="${col.id}" ${masquees.has(col.id) ? '' : 'checked'}>
                            ${echapper(col.nom)}</label></li>`).join('')}</ul></details></div>`;
        }).join('')}</div>`;
}

export function dialogueRestauration() {
    return `<div class="m-dialogue-actions">
        ${bouton('largeurs-defaut', 'Largeurs')}
        ${bouton('visibilite-defaut', 'Visibilité')}
        ${bouton('affichage-defaut', 'Largeurs et visibilité')}</div>`;
}

export function dialogueOrdre(groupes, choix, colonnes, proposition, actif) {
    return `<div class="m-dialogue-champs">
        ${proposition ? bouton(actif ? 'terminer-ordre' : 'activer-ordre', actif ? 'Terminer la réorganisation dans la grille' : 'Afficher les poignées dans la grille') : ''}
        <label class="m-champ">Groupe<select id="ordre-groupe">${groupes.map((g) => option(g.id, g.nom || 'Fonctions', choix.groupe)).join('')}</select></label>
        <div class="m-dialogue-actions">${bouton('ordre-deplacer', icone('arrow-left') + ' Groupe à gauche', '', 'data-pas="-1" data-type-ordre="groupe"')}
        ${bouton('ordre-deplacer', 'Groupe à droite ' + icone('arrow-right'), '', 'data-pas="1" data-type-ordre="groupe"')}</div>
        <label class="m-champ">Colonne du groupe<select id="ordre-colonne">
        ${colonnes.map((c) => option(c.id, c.nom, choix.colonne)).join('')}</select></label>
        <div class="m-dialogue-actions">${bouton('ordre-deplacer', icone('arrow-left') + ' Colonne à gauche', '', 'data-pas="-1" data-type-ordre="colonne"')}
        ${bouton('ordre-deplacer', 'Colonne à droite ' + icone('arrow-right'), '', 'data-pas="1" data-type-ordre="colonne"')}</div>
        ${bouton('ordre-defaut', 'Rétablir l’ordre officiel')}
        <p>L’ordre est mémorisé par matrice. L’identité et la sélection restent fixes.</p></div>`;
}

export function dialogueDates(ligne, col, cellule, operation, modifier) {
    const changees = ['attribution', 'modification'].includes(operation?.action);
    const debut = changees ? operation.debut : cellule.debut;
    const fin = changees ? operation.fin : cellule.fin;
    return `<p>${echapper(nomLigne(ligne))} · ${echapper(col.nom)}</p>
        <div class="m-dialogue-champs">
        <label class="m-champ">Début de validité<input type="date" id="date-debut" min="0001-01-01" max="9999-12-31" value="${debut}" ${modifier ? '' : 'disabled'}></label>
        <label class="m-champ">Fin de validité<input type="date" id="date-fin" min="0001-01-01" max="9999-12-31" value="${fin}" ${modifier ? '' : 'disabled'}></label>
        ${modifier ? '<p>Videz un champ pour effacer sa date.</p>' : '<p>Dates en lecture seule.</p>'}
        <p id="erreur-date" class="m-erreur" role="alert" hidden></p></div>
        ${modifier ? actionsDialogue('Préparer les dates', 'preparer-dates') : ''}
        ${changees && modifier ? bouton('annuler-dates', 'Annuler les dates prévues') : ''}`;
}

export function nomOperation(operation) {
    return operation.obsolete ? 'Modification obsolète' : etats[operation.action].libelle;
}

function expliciterDates(cellule) {
    return `Début ${dateLisible(cellule.debut)} · Fin ${dateLisible(cellule.fin)}`;
}

export function dialogueLot(lot, creations, contexte, categories, apercu = false) {
    const {definition, mode, cellule, ligneDe, colonneDe, propositionAutorisee} = contexte;
    const retraits = lot.some((op) => op.action === 'retrait');
    const personnel = definition.dates && lot.some((op) => ligneDe(op.ligne)?.moi);
    const admin = mode === 'profils' && lot.some((op) => op.colonne === 'admin');
    const sensible = definition.famille === 'droits' && (admin || lot.some((op) => ['modifier', 'desactiver', 'dates-q'].includes(op.colonne)));
    const details = lot.map((op) => {
        const ligne = ligneDe(op.ligne);
        const col = colonneDe(op.colonne);
        const depart = ligne && col ? cellule(ligne, col) : null;
        const cle = `data-ligne="${op.ligne}" data-col="${op.colonne}"`;
        const situation = categories.filtrees.has(op) ? ' · Hors des résultats' : categories.masquees.has(op) ? ' · Colonne masquée' : '';
        const contenu = `<strong>${echapper(ligne ? nomLigne(ligne) : op.ligne)}</strong> · ${echapper(col?.nom ?? op.colonne)} · ${nomOperation(op)}${situation}`;
        if (!apercu) return `<li>${contenu}<div class="m-dialogue-actions">${!categories.filtrees.has(op)
            ? bouton('retrouver-operation', 'Retrouver', '', cle) : ''}${bouton('retirer-operation', 'Annuler l’opération', '', cle)}</div></li>`;
        const dates = definition.dates && op.action !== 'retrait';
        return `<li>${contenu}${definition.famille === 'terrain' ? `<dl class="m-avant-apres">
            <dt>Avant</dt><dd>${etats[depart.etat].libelle}${definition.dates && depart.presente ? ' · ' + expliciterDates(depart) : ''}</dd>
            <dt>Après</dt><dd>${op.action === 'retrait' ? 'Sans attribution' : 'Attribuée'}${dates ? ' · ' + expliciterDates(op) : ''}</dd></dl>` : ''}</li>`;
    }).join('');
    const nouveaux = creations.map((profil) => `<li>Création · ${echapper(profil.nom || 'Profil sans nom')} · ${profil.droits.length} droit(s)${!apercu
        ? ` <span>${bouton('retirer-creation', 'Annuler la création', '', `data-ligne="${profil.id}"`)}</span>` : ''}</li>`).join('');
    return `<p>${lot.length + creations.length} modification(s) préparée(s)${apercu ? ' · Simulation de la galerie' : ''}</p>
        <ol class="m-lot-detail">${details}${nouveaux}</ol>
        ${apercu && mode === 'fonctions' && propositionAutorisee ? '<fieldset><legend>Profils proposés</legend><label class="m-case"><input type="checkbox" id="accepter-profil"> Inclure le profil associé à la fonction de formation dans cet exemple</label></fieldset>' : ''}
        ${apercu && definition.famille === 'droits' && lot.length ? `<details class="carte-interface-agents"><summary>Conséquences pour les titulaires</summary>
            <p>Dans cet exemple, une attribution peut ajouter un droit et un retrait peut laisser ce droit acquis par héritage. Les conséquences réelles sont établies par l’application.</p>
            ${sensible ? '<p>Exemple sensible · une révocation de session ou un changement de mot de passe peut être exigé par l’application.</p>' : ''}</details>` : ''}
        ${apercu ? `<fieldset class="m-dialogue-champs"><legend>Confirmations</legend>
        <label class="m-case"><input type="checkbox" data-confirmation> Je confirme ce bilan.</label>
        ${retraits && definition.famille === 'terrain' ? `<label class="m-case"><input type="checkbox" data-confirmation> Je confirme les retraits de ${mode === 'fonctions' ? 'fonctions' : 'qualifications'}.</label>` : ''}
        ${personnel ? '<label class="m-case"><input type="checkbox" data-confirmation> Je confirme les modifications de mes propres qualifications.</label>' : ''}
        ${sensible ? '<label class="m-case"><input type="checkbox" data-confirmation> Je confirme les conséquences de la modification sensible simulée.</label>' : ''}
        </fieldset><div class="m-dialogue-actions">
        ${bouton('confirmer-lot', 'Confirmer les modifications', 'dispo-bouton-principal', 'disabled')}
        ${bouton('fermer', 'Revenir pour corriger')}${bouton('annuler-lot', 'Annuler le lot')}</div>` : ''}`;
}

export function detailEntete(colonne, largeur, tris = {}) {
    const attributs = `data-col="${colonne.id}"`;
    return `${colonne.archive ? '<p>Colonne archivée</p>' : ''}
        <p>Largeur <output id="m-largeur-colonne" data-col="${colonne.id}">${largeur} px</output></p>
        <div class="m-dialogue-actions">
        ${bouton('palier-largeur', 'Réduire', '', attributs + ' data-pas="-24"')}
        ${bouton('palier-largeur', 'Élargir', '', attributs + ' data-pas="24"')}
        ${bouton('ajuster-colonne', 'Ajuster au contenu', '', attributs)}</div>
        ${Object.keys(tris).length ? `<div class="m-dialogue-actions">${Object.entries(tris).map(([id, libelle]) =>
            bouton('tri-direct', `Trier par ${echapper(libelle.toLocaleLowerCase('fr'))}`, '', `data-tri="${id}"`)).join('')}</div>` : ''}`;
}
