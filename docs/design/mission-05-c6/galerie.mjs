import {calendriersMobiles, commandesPC, composantsAdministratifs, dimensions, echantillon, espaces, frisesPC, identiteVisuelle, matrices, reference} from './catalogue.mjs';
import {avisPossibles} from './frises-reglages.mjs';
import {estPageB08, retablirB08} from './b08-apercu.mjs';
import {champsDonnees, lirePreferences, modesCommandes, presentations, secondaires} from './matrices-reglages.mjs';
import {lireCatalogue} from './matrices-donnees.mjs';

const cle = 'dispo-galerie-c6-v1';
const saisir = (id) => document.getElementById(id);
const cadres = saisir('cadres');
const champs = {
    theme: saisir('theme'), dimension: saisir('dimensions'), mode: saisir('mode'),
    a: saisir('variante-a'), b: saisir('variante-b'), choix: saisir('choix'),
};
const panneaux = [...cadres.querySelectorAll('[data-panneau]')];
const bascules = [...saisir('bascule').querySelectorAll('button')];
const valeursDimensions = new Map(dimensions.map(([largeur, hauteur]) => [`${largeur}x${hauteur}`, {largeur, hauteur, libelle: `${largeur} × ${hauteur}`} ]));
const dimensionsPC = [...valeursDimensions].filter(([, mesure]) => mesure.largeur >= 1024);
const dimensionsMobiles = [...valeursDimensions].filter(([, mesure]) => mesure.largeur < 1024);
// Formats proposés par un comparatif doté de réglages : ordinateur (défaut) ou smartphone.
// Espace 04 : formats PC de référence et deux formats mobiles représentatifs.
const dimensionsMixtes = [...valeursDimensions].filter(([id]) => ['1440x900', '1280x800', '1280x600', '1024x768', '390x844', '320x740'].includes(id));
const formatsDe = (definition) => Array.isArray(definition.formats)
    ? definition.formats.map((id) => [id, valeursDimensions.get(id)])
    : ({mobile: dimensionsMobiles, mixte: dimensionsMixtes})[definition.formats] ?? dimensionsPC;
// « libre » : cadre à la largeur disponible et 800 px de haut, pour franchir un seuil en redimensionnant la fenêtre.
const libelleDimension = (id) => valeursDimensions.get(id)?.libelle ?? (id === 'libre' ? 'Largeur libre' : 'Largeur disponible');
const formatLibre = {largeur: 1024, hauteur: 800};
const contexteDimension = (id) => valeursDimensions.has(id) ? `${libelleDimension(id)} px CSS` : libelleDimension(id);
// Comparatifs dotés de réglages : leur état est rangé sous leur clé (frises, commandes, mobiles).
const reglables = [frisesPC, commandesPC, calendriersMobiles, composantsAdministratifs, matrices, identiteVisuelle];
const etatsMenu = ['reduit', 'deploye'];
function defautReglages({reglages}) {
    return {scenario: reglages.scenarioDefaut, dimension: reglages.dimensionDefaut ?? '1280x800', valeurs: {...reglages.valeursReference}, avis: {},
        ...(reglages.menus ? {menus: {}} : {}), ...(reglages.matrices ? {parMatrice: {}} : {}), ...(reglages.preferences ? {destinations: reglages.preferences.lire(), selecteurMasque: false} : {})};
}
const defauts = () => ({theme: 'light', dimension: 'souple', mode: 'auto', visible: 'a', comparatifs: {},
    ...Object.fromEntries(reglables.map((comparatif) => [comparatif.reglages.cle, defautReglages(comparatif)]))});

let stockageDisponible = true;
let etat = lireEtat();
let espace;
let comparaison;
let cleComparaison;
let selection;
const dernieresMesuresMatrices = new Map();
const relevesMatrices = [];

function lireEtat() {
    const initial = defauts();
    try {
        const lu = JSON.parse(localStorage.getItem(cle));
        if (lu?.theme === 'dark') initial.theme = 'dark';
        if (valeursDimensions.has(lu?.dimension)) initial.dimension = lu.dimension;
        if (lu?.mode === 'bascule') initial.mode = 'bascule';
        if (lu?.visible === 'b') initial.visible = 'b';
        if (lu?.comparatifs && typeof lu.comparatifs === 'object' && !Array.isArray(lu.comparatifs)) {
            initial.comparatifs = lu.comparatifs;
        }
        for (const {reglages, variantes} of reglables) {
            const lus = lu?.[reglages.cle];
            const cible = initial[reglages.cle];
            if (Object.hasOwn(reglages.scenarios, lus?.scenario)) cible.scenario = lus.scenario;
            if (formatsDe(reglages).some(([id]) => id === lus?.dimension) || (reglages.largeurLibre && lus?.dimension === 'libre')) cible.dimension = lus.dimension;
            if (reglages.preferences) {
                cible.destinations = reglages.preferences.lire(lus?.destinations, lus?.destinationMois);
                cible.selecteurMasque = lus?.selecteurMasque === true;
            }
            cible.valeurs = reglages.lireValeurs(lus?.valeurs);
            if (reglages.matrices) for (const id of Object.keys(reglages.scenarios)) {
                if (lus?.parMatrice?.[id]) cible.parMatrice[id] = lirePreferences(id, lus.parMatrice[id]);
            }
            for (const {id} of reglages.arbitrages) {
                if (Object.hasOwn(avisPossibles, lus?.avis?.[id])) cible.avis[id] = lus.avis[id];
            }
            if (reglages.menus) {
                for (const {id} of variantes) {
                    if (etatsMenu.includes(lus?.menus?.[id])) cible.menus[id] = lus.menus[id];
                }
            }
        }
    } catch (erreur) {
        if (!(erreur instanceof SyntaxError)) stockageDisponible = false;
    }
    return initial;
}

function memoriser() {
    try {
        localStorage.setItem(cle, JSON.stringify(etat));
    } catch {
        stockageDisponible = false;
    }
    actualiserAide();
}

function actualiserAide() {
    saisir('aide-choix').textContent = stockageDisponible
        ? 'Le choix est enregistré dans ce navigateur. Les décisions validées figurent au registre.'
        : 'Le stockage local est indisponible. Téléchargez la synthèse pour conserver vos choix.';
}

function option(select, valeur, libelle) {
    select.add(new Option(libelle, valeur));
}

function variante(comparatif, id) {
    return comparatif.variantes.find((item) => item.id === id);
}

const reglages = () => comparaison.reglages;
const etatReglages = () => etat[reglages().cle];
const dimensionActive = () => reglages() ? etatReglages().dimension : etat.dimension;

function construireReglages() {
    const definition = reglages();
    const selectScenario = saisir('scenario');
    const selectReperes = saisir('proportions');
    const conteneur = saisir('arbitrages-frises');
    selectScenario.replaceChildren();
    selectReperes.replaceChildren();
    conteneur.replaceChildren();
    if (!definition) return;
    for (const [id, libelle] of Object.entries(definition.scenarios)) option(selectScenario, id, libelle);
    saisir('choix-reperes').hidden = !definition.reperes;
    if (definition.reperes) {
        option(selectReperes, '', 'Choisir un repère à appliquer');
        for (const [id, {titre}] of Object.entries(definition.reperes)) option(selectReperes, id, titre);
    }
    saisir('restaurer-frises').textContent = definition.restaurer;
    for (const {id, titre, champs: definitions, contexte} of definition.arbitrages) {
        const groupe = document.createElement('fieldset');
        const legende = document.createElement('legend');
        legende.textContent = contexte ? titre : `${id} · ${titre}`;
        groupe.append(legende);
        for (const {cle: nom, titre: libelle, options, min, max, unite} of definitions) {
            const label = document.createElement('label');
            label.className = 'champ';
            label.textContent = options ? libelle : `${libelle} (${unite ?? 'px'})`;
            const controle = document.createElement(options ? 'select' : 'input');
            controle.dataset.reglage = nom;
            if (options) {
                for (const [valeur, texte] of Object.entries(options)) option(controle, valeur, texte);
            } else {
                controle.type = 'number';
                controle.min = min;
                controle.max = max;
                controle.required = true;
                controle.addEventListener('change', () => { controle.value = etatReglages().valeurs[nom]; });
            }
            label.append(controle);
            groupe.append(label);
        }
        if (contexte) {
            conteneur.append(groupe);
            continue;
        }
        const avis = document.createElement('label');
        avis.className = 'champ avis-frise';
        avis.textContent = 'Préférence provisoire';
        const select = document.createElement('select');
        select.dataset.avis = id;
        option(select, '', 'À arbitrer');
        for (const [valeur, libelle] of Object.entries(avisPossibles)) option(select, valeur, libelle);
        avis.append(select);
        groupe.append(avis);
        conteneur.append(groupe);
    }
}

function actualiserReglages() {
    saisir('choix-scenario').hidden = !reglages();
    saisir('reglages-frises').hidden = !reglages();
    champs.dimension.replaceChildren();
    if (!reglages()) option(champs.dimension, 'souple', 'Largeur disponible');
    for (const [id, mesure] of reglages() ? formatsDe(reglages()) : valeursDimensions) option(champs.dimension, id, mesure.libelle);
    if (reglages()?.largeurLibre) option(champs.dimension, 'libre', 'Largeur libre · 800 px de haut');
    if (!reglages()) return;
    saisir('scenario').value = etatReglages().scenario;
    for (const controle of saisir('arbitrages-frises').querySelectorAll('[data-reglage]')) controle.value = etatReglages().valeurs[controle.dataset.reglage];
    for (const controle of saisir('arbitrages-frises').querySelectorAll('[data-avis]')) controle.value = etatReglages().avis[controle.dataset.avis] || '';
}

function transmettreReglages(cadre) {
    const definition = reglages();
    if (!definition || (!definition.tousLesRendus && cadre.dataset.variante !== 'proposition')) return;
    const message = {type: definition.message, valeurs: etatReglages().valeurs};
    if (definition.matrices) {
        const {scenario: mode, parMatrice, valeurs} = etatReglages();
        Object.assign(message, {mode, variante: cadre.dataset.variante, theme: etat.theme, preferences: parMatrice[mode]});
        for (const cle of champsDonnees) message[cle] = valeurs[cle];
    }
    if (definition.menus) message.menu = etatReglages().menus[cadre.dataset.variante];
    if (definition.preferences) Object.assign(message, {destinations: etatReglages().destinations, selecteurMasque: etatReglages().selecteurMasque === true});
    cadre.contentWindow?.postMessage(message, location.origin);
}

function construireNavigation() {
    const liste = document.createElement('ul');
    espaces.forEach((item, index) => {
        const ligne = document.createElement('li');
        const lien = document.createElement('a');
        const numero = document.createElement('span');
        numero.className = 'numero-espace';
        numero.textContent = String(index + 1).padStart(2, '0');
        numero.setAttribute('aria-hidden', 'true');
        lien.href = `#${item.id}`;
        lien.dataset.espace = item.id;
        lien.append(numero, item.titre);
        ligne.append(lien);
        liste.append(ligne);
    });
    saisir('espaces').append(liste);
}

function ouvrirEspace() {
    // Le lien d’évitement déplace le focus sans changer d’espace.
    const id = location.hash.slice(1);
    if (id === 'contenu' && espace) return;
    espace = espaces.find((item) => item.id === id) ?? espaces[0];
    comparaison = espace.comparaison ?? echantillon;
    cleComparaison = `${espace.id}.${comparaison.id}`;
    const memorisee = etat.comparatifs[cleComparaison];
    const a = variante(comparaison, memorisee?.a)?.id ?? comparaison.variantes[0].id;
    const b = comparaison.variantes.find((item) => item.id === memorisee?.b && item.id !== a)
        ?? comparaison.variantes.find((item) => item.id !== a);
    selection = {a, b: b.id, choix: memorisee?.choix};

    for (const lien of saisir('espaces').querySelectorAll('a')) {
        if (lien.dataset.espace === espace.id) lien.setAttribute('aria-current', 'page');
        else lien.removeAttribute('aria-current');
    }
    saisir('phase-espace').textContent = reglages()?.phase ?? 'Mission 05 · C6.2-A';
    saisir('titre-espace').textContent = espace.titre;
    saisir('description-espace').textContent = espace.description;
    saisir('titre-comparateur').textContent = comparaison.titre;
    saisir('perimetre-comparateur').textContent = comparaison.description;
    const liste = saisir('references');
    liste.replaceChildren();
    for (const ref of espace.references) {
        const {statut, lien} = reference(ref, espace.id);
        const entree = document.createElement('li');
        const ancre = document.createElement('a');
        ancre.href = lien;
        ancre.textContent = `${ref} · ${statut}`;
        entree.append(ancre);
        liste.append(entree);
    }
    for (const champ of [champs.a, champs.b, champs.choix]) {
        champ.replaceChildren();
        if (champ === champs.choix) option(champ, '', 'Aucune préférence');
        for (const item of comparaison.variantes) option(champ, item.id, item.titre);
    }
    cadres.dataset.comparatif = comparaison.id;
    saisir('atelier-matrices').hidden = !reglages()?.matrices;
    dernieresMesuresMatrices.clear();
    construireReglages();
    actualiserReglages();
    actualiser();
}

function actualiser() {
    document.documentElement.dataset.theme = etat.theme;
    champs.theme.value = etat.theme;
    champs.dimension.value = dimensionActive();
    champs.mode.value = etat.mode;
    champs.choix.value = variante(comparaison, selection.choix?.variante)?.id ?? '';

    for (const panneau of panneaux) {
        const cote = panneau.dataset.panneau;
        const autre = cote === 'a' ? 'b' : 'a';
        const item = variante(comparaison, selection[cote]);
        champs[cote].value = item.id;
        for (const choix of champs[cote].options) choix.disabled = choix.value === selection[autre];

        const titre = panneau.querySelector('h3');
        titre.textContent = item.titre;
        panneau.querySelector('[data-statut]').textContent = item.statut;
        const cadre = panneau.querySelector('iframe');
        cadre.title = `Rendu ${cote.toUpperCase()} · ${item.titre}`;
        cadre.dataset.variante = item.id;
        const destination = new URL(item.page, location.href);
        if (!reglages()?.matrices) destination.searchParams.set('theme', etat.theme);
        if (reglages()) {
            destination.searchParams.set('scenario', etatReglages().scenario);
            // Les réglages de structure de la proposition imposent un nouveau rendu.
            if (reglages().matrices || item.id === 'proposition') for (const nom of reglages().structure) destination.searchParams.set(nom, etatReglages().valeurs[nom]);
        }
        if (cadre.src !== destination.href) {
            dernieresMesuresMatrices.delete(panneau);
            panneau.querySelector('[data-mesures]').textContent = '';
            cadre.src = destination.href;
        }
        transmettreReglages(cadre);
    }
    actualiserAide();
    disposerCadres();
}

function disposerCadres() {
    const libre = dimensionActive() === 'libre';
    const dimension = valeursDimensions.get(dimensionActive());
    const intervalle = Number.parseFloat(getComputedStyle(cadres).columnGap);
    // En largeur libre, deux cadres ne sont juxtaposés que s'ils gardent chacun 1 024 px.
    const minimum = dimension ? 2 * dimension.largeur + intervalle + 4 : libre ? 2 * formatLibre.largeur + intervalle + 4 : 720;
    const coteACote = etat.mode === 'auto' && cadres.clientWidth >= minimum;
    cadres.dataset.disposition = coteACote ? 'cote-a-cote' : 'bascule';
    cadres.style.setProperty('--largeur-cadre', dimension ? `${dimension.largeur}px` : '100%');
    cadres.style.setProperty('--hauteur-cadre', dimension ? `${dimension.hauteur}px` : libre ? `${formatLibre.hauteur}px` : '15rem');
    saisir('bascule').hidden = coteACote;

    for (const panneau of panneaux) {
        const cote = panneau.dataset.panneau;
        panneau.hidden = !coteACote && cote !== etat.visible;
        panneau.inert = Boolean(reglages()?.matrices && panneau.hidden);
        const fenetre = panneau.querySelector('.fenetre-rendu');
        const deborde = !panneau.hidden && dimension && fenetre.clientWidth < dimension.largeur;
        if (deborde) {
            fenetre.tabIndex = 0;
            fenetre.setAttribute('role', 'region');
            fenetre.setAttribute('aria-label', `Défilement horizontal du rendu ${cote.toUpperCase()}`);
        } else {
            fenetre.removeAttribute('tabindex');
            fenetre.removeAttribute('role');
            fenetre.removeAttribute('aria-label');
        }
    }
    for (const bouton of bascules) bouton.setAttribute('aria-pressed', String(bouton.dataset.rendu === etat.visible));
    const mode = coteACote ? 'Côte à côte' : 'Bascule';
    const taille = dimension ? `${dimension.libelle} px CSS à taille réelle` : libre ? 'Largeur libre · redimensionner la fenêtre pour franchir le seuil' : 'Largeur disponible';
    saisir('affichage').textContent = `${mode} · ${taille}`;
    if (reglages()?.matrices) actualiserReleve();
}

// Mesures transmises par un rendu de l'espace 02, affichées hors du rendu simulé.
function afficherMesures(panneau, {cadre, menu, superpose, piste, cellule, haut, declarer}) {
    const morceaux = [
        cadre && `Cadre ${cadre} px`,
        menu !== null && `Menu ${menu} px${superpose ? ` (superposé ${superpose} px)` : ''}`,
        piste !== null && `${cellule ? 'Cellule' : 'Piste'} ${piste} px`,
        haut !== null && `${cellule ? '1ʳᵉ semaine' : '1ʳᵉ journée'} à ${haut} px`,
        `Déclarer ${declarer === 'visible' ? 'visible' : declarer === 'absent' ? 'absent' : 'hors champ'}`,
    ].filter(Boolean);
    panneau.querySelector('[data-mesures]').textContent = morceaux.join(' · ');
}

// Mesures transmises par un rendu de l'espace 03.
function afficherMesuresMobiles(panneau, {cadre, calendrier, cible, debordement}) {
    panneau.querySelector('[data-mesures]').textContent = [`Cadre ${cadre}`, calendrier !== null && `Calendrier ${calendrier} px utiles`,
        cible !== null && `Plus petite cible ${cible} px`, debordement && 'Débordement horizontal'].filter(Boolean).join(' · ');
}

function texteMesuresMatrices(mesures) {
    const {hauteur, utile, lignes, identite, identificationTotale, colonnes, colonnesTotal, entete, presentation} = mesures;
    return presentation === 'fiche'
        ? `${utile} px utiles sur ${hauteur} px · ${lignes} éléments entiers`
        : `${utile} px utiles sur ${hauteur} px · ${lignes} lignes entières · identité ${identite}/${identificationTotale} px (fixe/total) · ${colonnes}/${colonnesTotal} colonnes · en-têtes ${entete} px`;
}

function mesuresCourantes() {
    return panneaux.map((panneau) => dernieresMesuresMatrices.get(panneau)).filter((entree) =>
        entree?.mode === etat.matrices.scenario && entree.mesures.tailleCadre === etat.matrices.dimension &&
        entree.mesures.theme === etat.theme);
}

function conditionsMesure(mesure) {
    const filtres = Object.entries(mesure.filtres).filter(([, valeur]) => valeur).map(([id, valeur]) => `${id} ${valeur === true ? 'actif' : valeur}`);
    const lot = mesure.lot ? `${mesure.lot} en attente, validation ${mesure.validation ? 'visible' : 'hors champ'}` : 'sans lot';
    return [mesure.cadre, mesure.commandes, mesure.defilement, mesure.presentation, mesure.entetes,
        lot, `tri ${mesure.tri} ${mesure.sens}`, ...filtres,
        mesure.x || mesure.y || mesure.page ? `défilement x ${mesure.x ?? 0}, y ${mesure.y ?? 0}, page ${mesure.page ?? 0}` : 'au début'].join(' · ');
}

function actualiserReleve() {
    saisir('relever-matrices').disabled = mesuresCourantes().length < 2;
}

function releverMatrices() {
    const encours = mesuresCourantes();
    if (encours.length !== 2) return;
    relevesMatrices.push({mode: etat.matrices.scenario, dimension: etat.matrices.dimension, theme: etat.theme,
        valeurs: {...etat.matrices.valeurs}, rendus: encours});
    if (relevesMatrices.length > 40) relevesMatrices.shift();
    saisir('total-releves-matrices').textContent = `${relevesMatrices.length} relevé(s) dans la synthèse`;
}

function echapperMarkdown(texte) {
    return String(texte).replaceAll('|', '\|').replace(/[\r\n]+/g, ' ');
}

function syntheseMatrices(lignes, local, definition) {
    const noms = new Map();
    for (const [mode, titre] of Object.entries(definition.scenarios)) {
        const preferences = lirePreferences(mode, local.parMatrice[mode]);
        const colonnes = [...lireCatalogue(mode, '100').colonnes, ...lireCatalogue(mode, '100', 'evolue').colonnes];
        const libelles = new Map(colonnes.map(({id, nom}) => [id, nom]));
        const libelle = (id) => libelles.get(id) ?? secondaires[id] ?? ({identite: 'Identité', selection: 'Sélection'})[id] ?? id;
        noms.set(mode, titre);
        const largeurs = Object.entries(preferences.largeurs);
        lignes.push('', `### ${titre}`, '', `- Commandes · ${modesCommandes[preferences.commandes]} · Présentation · ${presentations[preferences.presentation]}`,
            `- Colonnes masquées · ${preferences.masquees.map((id) => echapperMarkdown(libelle(id))).join(', ') || 'Aucune'}`,
            `- Largeurs · ${largeurs.map(([id, valeur]) => `${echapperMarkdown(libelle(id))} ${valeur === 'compacte' ? 'compactée' : valeur + ' px'}`).join(', ') || 'Par défaut'}`,
            `- Ordre · ${preferences.ordre.map(([groupe, ids]) => `${groupe} (${ids.join(', ')})`).join(' · ') || 'Officiel'}`);
    }
    const encours = mesuresCourantes();
    const mesures = [...relevesMatrices];
    if (encours.length === 2) {
        const dernier = mesures.at(-1);
        if (JSON.stringify(dernier?.rendus) !== JSON.stringify(encours)) mesures.push({
            mode: local.scenario, dimension: local.dimension, theme: etat.theme, valeurs: local.valeurs, rendus: encours,
        });
    }
    for (const [index, releve] of mesures.entries()) {
        lignes.push('', `### Relevé ${index + 1} · ${noms.get(releve.mode)} · ${libelleDimension(releve.dimension)} · ${releve.theme === 'dark' ? 'Sombre' : 'Clair'}`, '',
            `- Situation ${releve.valeurs.jeu} · catalogue ${releve.valeurs.taille} · état ${releve.valeurs.evolution}`, '',
            '| Rendu | Conditions | Mesures |', '|---|---|---|');
        for (const {variante: id, mesures: mesure} of releve.rendus) lignes.push(
            `| ${id === 'actuel' ? 'Application actuelle' : 'Proposition C6'} | ${echapperMarkdown(conditionsMesure(mesure))} | ${texteMesuresMatrices(mesure)} |`);
    }
}

function synthese() {
    const lignes = ['# diSPo · Galerie comparative C6', '',
        'Choix provisoires locaux. La validation relève du pilotage.', ''];
    for (const item of espaces) {
        const comparatif = item.comparaison ?? echantillon;
        const choix = etat.comparatifs[`${item.id}.${comparatif.id}`]?.choix;
        const retenue = variante(comparatif, choix?.variante);
        const definition = comparatif.reglages;
        lignes.push(`## ${item.titre}`, '', `- Références · ${item.references.map((ref) => `${ref} (${reference(ref, item.id).statut})`).join(', ')}`);
        for (const decision of definition?.decisions ?? []) lignes.push(`- ${decision}`);
        if (retenue) {
            lignes.push(`- Comparatif · ${comparatif.titre}`, `- Choix provisoire · ${retenue.titre}`,
                `- Contexte · ${libelleDimension(choix.dimension)}, thème ${choix.theme === 'dark' ? 'sombre' : 'clair'}, ${choix.disposition === 'cote-a-cote' ? 'côte à côte' : 'bascule'}`);
        } else {
            lignes.push('- Aucune préférence consignée.');
        }
        if (definition) {
            const local = etat[definition.cle];
            lignes.push(`- Dernier scénario · ${definition.scenarios[local.scenario]} · ${contexteDimension(local.dimension)} · thème ${etat.theme === 'dark' ? 'sombre' : 'clair'}`);
            if (definition.menus) {
                const menus = comparatif.variantes.map(({id, titre}) => `${titre} ${local.menus[id] === 'reduit' ? 'réduit' : local.menus[id] === 'deploye' ? 'déployé' : 'non mémorisé'}`);
                lignes.push(`- Menus mémorisés par rendu · ${menus.join(', ')}`);
            }
            if (definition.preferences) {
                const noms = {jour: 'Jour', semaine: 'Semaine', mois: 'Mois'};
                for (const [vue, choix] of Object.entries(definition.preferences.vues)) {
                    lignes.push(`- Préférence simulée C6-O03 · depuis la vue ${noms[vue]}, une journée touchée ouvre : ${choix[local.destinations[vue]]}`);
                }
                lignes.push(`- Préférence simulée C6-O03 · sélecteur de vues ${local.selecteurMasque ? 'masqué (vues dans le menu « … »)' : 'affiché'}`);
            }
            lignes.push('', '| Arbitrage | Réglages de la proposition C6 | Préférence provisoire |', '|---|---|---|');
            for (const {id, titre, champs: definitions, contexte} of definition.arbitrages) {
                const reglagesTexte = definitions.map(({cle: nom, titre: libelle, options, unite}) => {
                    const valeur = local.valeurs[nom];
                    return `${libelle} ${options ? options[valeur] : `${valeur} ${unite ?? 'px'}`}`;
                });
                const avis = contexte ? '—' : avisPossibles[local.avis[id]] ?? 'À arbitrer';
                lignes.push(`| ${contexte ? titre : `${id} · ${titre}`} | ${reglagesTexte.join(' · ') || 'Principe décidé, présentation à apprécier'} | ${avis} |`);
            }
            if (definition.matrices) syntheseMatrices(lignes, local, definition);
        }
        lignes.push('');
    }
    return lignes.join('\n');
}

function exporter() {
    const url = URL.createObjectURL(new Blob([synthese()], {type: 'text/markdown;charset=utf-8'}));
    const lien = document.createElement('a');
    lien.href = url;
    lien.download = 'dispo-c6-choix-provisoires.md';
    document.body.append(lien);
    lien.click();
    lien.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    saisir('annonce').textContent = 'Synthèse des choix provisoires préparée.';
}

construireNavigation();
// B08 originale : ses préférences locales, imposées le temps de son ouverture dans un cadre,
// sont rétablies dès qu'elle les a lues, puis à chaque changement de cadre et à la fermeture.
function synchroniserB08() {
    const fenetres = [...cadres.querySelectorAll('iframe')].map((cadre) => cadre.contentWindow);
    const redirectionEnCours = fenetres.some((fenetre) => {
        try {
            return !estPageB08(fenetre) && new URLSearchParams(fenetre.location.search).get('style') === 'b08' && fenetre.document.body?.hidden;
        } catch { return false; }
    });
    if (!redirectionEnCours) retablirB08({conserver: fenetres.some(estPageB08)});
}
retablirB08();
window.addEventListener('pagehide', () => retablirB08());
for (const cadre of cadres.querySelectorAll('iframe')) cadre.addEventListener('load', () => {
    transmettreReglages(cadre);
    synchroniserB08();
});
saisir('atelier').hidden = false;
champs.theme.disabled = false;
ouvrirEspace();
new ResizeObserver(disposerCadres).observe(cadres);
window.addEventListener('hashchange', ouvrirEspace);

// Messages des rendus : chaque cadre ne peut modifier que l'état de sa propre variante.
window.addEventListener('message', (evenement) => {
    if (evenement.origin !== location.origin || !reglages()) return;
    const panneau = panneaux.find((item) => item.querySelector('iframe').contentWindow === evenement.source);
    if (!panneau) return;
    const {type} = evenement.data ?? {};
    if (reglages().matrices) {
        const message = evenement.data;
        const cadre = panneau.querySelector('iframe');
        const {scenario, valeurs, parMatrice} = etatReglages();
        if (message.mode !== scenario || message.variante !== cadre.dataset.variante ||
            champsDonnees.some((cle) => message[cle] !== valeurs[cle])) return;
        if (type === 'preferences-matrices' && message.variante === 'proposition') {
            parMatrice[scenario] = lirePreferences(scenario, message.preferences);
            memoriser();
        } else if (type === 'mesures-matrices' && message.mesures?.tailleCadre === dimensionActive()) {
            const mesures = message.mesures;
            dernieresMesuresMatrices.set(panneau, {mode: scenario, variante: message.variante, mesures});
            panneau.querySelector('[data-mesures]').textContent = texteMesuresMatrices(mesures);
            actualiserReleve();
        } else if (type === 'scenario-matrices' && Object.hasOwn(reglages().scenarios, message.scenario)) {
            etatReglages().scenario = message.scenario;
            actualiserReglages();
            actualiser();
            memoriser();
        }
        return;
    }
    if (reglages().preferences) {
        if (type === 'mesures-mobiles' && evenement.data.mesures) afficherMesuresMobiles(panneau, evenement.data.mesures);
        if (type === 'preference-mobiles' && evenement.data.destinations) {
            etatReglages().destinations = reglages().preferences.lire(evenement.data.destinations);
            etatReglages().selecteurMasque = evenement.data.selecteurMasque === true;
            memoriser();
        }
        return;
    }
    if (!reglages().menus) return;
    if (type === 'menu-commandes' && etatsMenu.includes(evenement.data.etat)) {
        etatReglages().menus[panneau.querySelector('iframe').dataset.variante] = evenement.data.etat;
        memoriser();
    } else if (type === 'mesures-commandes' && evenement.data.mesures) {
        afficherMesures(panneau, evenement.data.mesures);
    }
});

for (const nom of ['theme', 'dimension', 'mode']) {
    champs[nom].addEventListener('change', () => {
        const cible = nom === 'dimension' && reglages() ? etatReglages() : etat;
        cible[nom] = champs[nom].value;
        actualiser();
        memoriser();
    });
}

saisir('scenario').addEventListener('change', (evenement) => {
    etatReglages().scenario = evenement.target.value;
    actualiser();
    memoriser();
});

saisir('arbitrages-frises').addEventListener('input', (evenement) => {
    const {reglage, avis} = evenement.target.dataset;
    if (reglage && evenement.target.checkValidity()) {
        etatReglages().valeurs = reglages().lireValeurs({...etatReglages().valeurs, [reglage]: evenement.target.value});
        if (reglages().structure.includes(reglage)) actualiser();
        else for (const cadre of cadres.querySelectorAll('iframe')) transmettreReglages(cadre);
    } else if (avis) {
        etatReglages().avis[avis] = evenement.target.value;
    } else return;
    memoriser();
});

saisir('proportions').addEventListener('change', (evenement) => {
    etatReglages().valeurs = {...etatReglages().valeurs, ...reglages().reperes[evenement.target.value].valeurs};
    evenement.target.value = '';
    actualiserReglages();
    actualiser();
    memoriser();
});

saisir('restaurer-frises').addEventListener('click', () => {
    etatReglages().valeurs = {...reglages().valeursReference};
    if (reglages().menus) etatReglages().menus = {};
    if (reglages().preferences) Object.assign(etatReglages(), {destinations: reglages().preferences.lire(), selecteurMasque: false});
    actualiserReglages();
    actualiser();
    memoriser();
    saisir('annonce').textContent = reglages().restaure;
});

for (const cote of ['a', 'b']) {
    champs[cote].addEventListener('change', () => {
        selection[cote] = champs[cote].value;
        etat.visible = cote;
        etat.comparatifs[cleComparaison] = selection;
        actualiser();
        memoriser();
    });
}

for (const bouton of bascules) {
    bouton.addEventListener('click', () => {
        etat.visible = bouton.dataset.rendu;
        disposerCadres();
        memoriser();
    });
}

champs.choix.addEventListener('change', () => {
    selection.choix = champs.choix.value ? {
        variante: champs.choix.value,
        theme: etat.theme,
        dimension: dimensionActive(),
        disposition: cadres.dataset.disposition,
    } : undefined;
    etat.comparatifs[cleComparaison] = selection;
    memoriser();
    saisir('annonce').textContent = selection.choix ? 'Préférence provisoire mise à jour.' : 'Préférence retirée.';
});

saisir('relever-matrices').addEventListener('click', releverMatrices);
saisir('exporter').addEventListener('click', exporter);
saisir('reinitialiser').addEventListener('click', () => {
    etat = defauts();
    relevesMatrices.length = 0;
    saisir('total-releves-matrices').textContent = '';
    memoriser();
    ouvrirEspace();
    saisir('annonce').textContent = 'Préférences et choix provisoires réinitialisés.';
});
