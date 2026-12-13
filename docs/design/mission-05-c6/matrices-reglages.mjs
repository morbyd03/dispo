export {scenarios} from './matrices-donnees.mjs';

export const formats = ['1440x900', '1366x768', '1280x800', '1280x720', '1280x600', '1024x768',
    '320x568', '360x780', '390x844', '430x932'];
export const arbitrages = [
    {id: 'C6-O01', titre: 'Hauteur et commandes', champs: [
        {cle: 'defilement', titre: 'Défilement vertical', options: {grille: 'Dans la grille', page: 'Dans la page · essai'}},
        {cle: 'largeurAuto', titre: 'Largeur minimale pour développer', min: 800, max: 1600},
        {cle: 'hauteurAuto', titre: 'Hauteur minimale pour développer', min: 540, max: 1000},
    ]},
    {id: 'C6-O02', titre: 'Identification et contenu', champs: [
        {cle: 'identiteMobile', titre: 'Identité à petite largeur', options: {compacte: 'Nom et prénom sur deux lignes', courte: 'Nom court et matricule'}},
        {cle: 'cellules', titre: 'À largeur minimale', options: {libelles: 'Libellés courts', icones: 'Icônes et libellés nécessaires'}},
        {cle: 'expiration', titre: 'Qualifications expirées', options: {triangle: 'Triangle et texte distinct', cercle: 'Cercle distinct du triangle'}},
    ]},
    {id: 'En-têtes', titre: 'Présentation des intitulés', champs: [
        {cle: 'entetes', titre: 'Orientation', options: {adaptatifs: 'Horizontaux, libellés adaptatifs', deuxLignes: 'Horizontaux, deux lignes',
            inclines: 'Inclinés · essai', verticaux: 'Verticaux · essai'}},
    ]},
    {id: 'Mobile', titre: 'Présentation mobile', champs: [
        {cle: 'mobile', titre: 'Vue initiale sur smartphone', options: {grille: 'Matrice tactile', fiche: 'Par agent ou profil'}},
    ]},
    {id: 'jeu', titre: 'Données fictives des deux rendus', contexte: true, champs: [
        {cle: 'jeu', titre: 'Situation de travail', options: {courant: 'Sans modification', lot: 'Avec un lot et une sélection',
            conflit: 'Avec un conflit', delegation: 'Fonctions et qualifications en délégation d’attribution'}},
        {cle: 'taille', titre: 'Catalogue', options: {reference: 'Catalogue de référence', 30: '30 colonnes', 60: '60 colonnes', 100: '100 colonnes'}},
        {cle: 'evolution', titre: 'État du catalogue', options: {initial: 'Initial', evolue: 'Après évolution du catalogue'}},
    ]},
];

export const valeursReference = {
    defilement: 'grille', largeurAuto: '1100', hauteurAuto: '740', identiteMobile: 'compacte',
    cellules: 'icones', expiration: 'triangle', entetes: 'adaptatifs', mobile: 'grille',
    jeu: 'courant', taille: 'reference', evolution: 'initial',
};
export const champsDonnees = ['jeu', 'taille', 'evolution'];
export const modesCommandes = {auto: 'Automatique', developpe: 'Développé', compact: 'Compact'};
export const presentations = {auto: 'Automatique', grille: 'Matrice', fiche: 'Par agent ou profil'};
export const secondaires = {matricule: 'Matricule', grade: 'Grade', statut: 'Statut', titulaires: 'Titulaires', archives: 'Qualifications archivées'};
export const verrouillees = ['selection', 'identite'];

export function compterColonnesVisibles(identifiants, masquees) {
    const total = identifiants.length;
    const visibles = identifiants.filter((id) => !masquees.has(id)).length;
    return {visibles, total, toutes: total > 0 && visibles === total, partiel: visibles > 0 && visibles < total};
}

export function retablirPreferencesAffichage(mode, preferences, partie) {
    return {...preferences,
        masquees: partie === 'largeurs' ? preferences.masquees : lirePreferences(mode).masquees,
        largeurs: partie === 'visibilite' ? preferences.largeurs : {},
    };
}

export function lireValeurs(source) {
    const resultat = {...valeursReference};
    for (const {champs} of arbitrages) for (const {cle, options, min, max} of champs) {
        const valeur = source?.[cle];
        if (options && Object.hasOwn(options, valeur)) resultat[cle] = String(valeur);
        if (!options && valeur !== undefined && Number(valeur) >= min && Number(valeur) <= max) resultat[cle] = String(Math.round(Number(valeur)));
    }
    return resultat;
}

export function mesuresColonne(id, mode, tactile = false) {
    if (id === 'selection') return {min: tactile ? 44 : 40, defaut: 44, compact: tactile ? 44 : 40, max: 52};
    if (id === 'identite') return {min: tactile ? 92 : 142, defaut: tactile ? 108 : mode === 'gestion' ? 224 : 215,
        compact: tactile ? 96 : 162, max: tactile ? 134 : 380};
    const dimensions = {matricule: [76, 96, 80], grade: [82, 124, 92], statut: [74, 96, 82],
        titulaires: [82, 100, 84], archives: [108, 182, 122]};
    if (Object.hasOwn(dimensions, id)) {
        const [min, defaut, compact] = dimensions[id];
        return {min, defaut, compact, max: 300};
    }
    if (mode === 'qualifications' || mode === 'individuelles') {
        return {min: tactile ? 96 : 80, defaut: tactile ? 132 : 164, compact: tactile ? 96 : 94, max: 340};
    }
    return {min: tactile ? 56 : 52, defaut: tactile ? 120 : 144, compact: 72, max: 340};
}

export function largeurAppliquee(id, mode, valeurs, tactile) {
    const {min, defaut, compact, max} = mesuresColonne(id, mode, tactile);
    const memorisee = Object.hasOwn(valeurs, id) ? valeurs[id] : undefined;
    const largeur = memorisee === 'compacte' ? compact : memorisee ?? defaut;
    return Math.max(min, Math.min(max, largeur));
}

function identifiantValide(id) {
    return typeof id === 'string' && /^[a-z0-9][a-z0-9-]{0,80}$/i.test(id);
}

export function lirePreferences(mode, source) {
    // Les identifiants absents restent mémorisés. Le catalogue actif détermine
    // ceux qui s'appliquent, sans dépendre de la taille des jeux d'essai.
    const visibiliteParDefaut = mode === 'gestion' ? ['titulaires'] : ['matricule', 'grade', 'statut'];
    const masquees = [...new Set((Array.isArray(source?.masquees) ? source.masquees : visibiliteParDefaut)
        .filter((id) => identifiantValide(id) && !verrouillees.includes(id)))].slice(0, 5000);
    const largeurs = Object.fromEntries(Object.entries(source?.largeurs ?? {}).filter(([id, valeur]) =>
        identifiantValide(id) && (valeur === 'compacte' || (Number.isInteger(valeur) && valeur >= 40 && valeur <= 380))).slice(0, 5000));
    const ordre = (Array.isArray(source?.ordre) ? source.ordre : []).filter((g) =>
        Array.isArray(g) && identifiantValide(g[0]) && Array.isArray(g[1])).slice(0, 5000)
        .map(([id, ids]) => [id, [...new Set(ids.filter(identifiantValide))].slice(0, 5000)]);

    return {masquees, largeurs, ordre,
        commandes: Object.hasOwn(modesCommandes, source?.commandes) ? source.commandes : 'auto',
        presentation: Object.hasOwn(presentations, source?.presentation) ? source.presentation : 'auto'};
}

export function appliquerOrdre(groupes, memorise) {
    const officiels = new Map(groupes.map((g) => [g.id, g]));
    const ordre = new Map(memorise);
    return [...new Set([...ordre.keys(), ...officiels.keys()])].filter((id) => officiels.has(id)).map((id) => {
        const groupe = officiels.get(id);
        const colonnes = new Map(groupe.colonnes.map((c) => [c.id, c]));
        return {...groupe, colonnes: [...new Set([...(ordre.get(id) ?? []), ...colonnes.keys()])]
            .filter((cle) => colonnes.has(cle)).map((cle) => colonnes.get(cle))};
    });
}

// Les entrées absentes restent à côté de leur ancien voisin, même lorsque
// l'utilisateur réorganise le catalogue actif pendant leur absence.
function conserverAbsents(courant, precedent) {
    const presents = new Set(courant);
    const avant = new Map();
    let absents = [];
    for (const id of precedent) {
        if (!presents.has(id)) absents.push(id);
        else if (absents.length) {
            avant.set(id, absents);
            absents = [];
        }
    }
    return [...courant.flatMap((id) => [...(avant.get(id) ?? []), id]), ...absents];
}

export function memoriserOrdre(groupes, ancien) {
    const actuels = new Map(groupes.map((g) => [g.id, g.colonnes.map((c) => c.id)]));
    const precedents = new Map(ancien);
    return conserverAbsents([...actuels.keys()], [...precedents.keys()]).map((id) => {
        const colonnes = actuels.get(id);
        const avant = precedents.get(id) ?? [];
        return [id, colonnes ? conserverAbsents(colonnes, avant) : avant];
    });
}
