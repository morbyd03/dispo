export const scenarios = {
    lecture: 'Lecture seule',
    edition: 'Édition C5',
    provisoire: 'Modifications provisoires',
    conflit: 'Conflit de synchronisation',
    ete: 'Passage à l’heure d’été · 23 h',
    hiver: 'Passage à l’heure d’hiver · 25 h',
};

export const arbitrages = [
    {id: 'G1', titre: 'Proportions', champs: [
        {cle: 'hauteur', titre: 'Hauteur des lignes', options: {fixe: 'Fixe', adaptative: 'Adaptative à la fenêtre'}},
        {cle: 'ligne', titre: 'Hauteur de référence', min: 44, max: 112},
        {cle: 'creneau', titre: 'Épaisseur du créneau', min: 20, max: 64},
        {cle: 'marge', titre: 'Marge verticale minimale', min: 0, max: 16},
        {cle: 'arrondi', titre: 'Arrondi du créneau', min: 0, max: 12},
    ]},
    {id: 'G2', titre: 'Fond de piste', champs: [
        {cle: 'fond', titre: 'Périodes non déclarées', options: {uni: 'Fond uni', teinte: 'Fond teinté', hachures: 'Fond teinté et hachures discrètes'}},
    ]},
    {id: 'G3', titre: 'Quadrillage', champs: [
        {cle: 'grille', titre: 'Repères de la grille', options: {horaire: 'Horaire B08', deux: 'Deux niveaux C5', actuel: 'Quatre niveaux en lecture actuelle'}},
    ]},
    {id: 'G4', titre: 'Jour courant', champs: [
        {cle: 'courant', titre: 'Mise en évidence', options: {barre: 'Barre rouge et trait de l’heure, fond uni', libelle: 'Libellé seul', trait: 'Libellé et trait de l’heure', ligne: 'Ligne teintée et trait de l’heure'}},
    ]},
    {id: 'G5', titre: 'Colonne des jours', champs: [
        {cle: 'jour', titre: 'Format de date', options: {court: 'Court B08 · 90 px', intermediaire: 'Intermédiaire · 100 px', actuel: 'Actuel · jour sur deux lignes'}},
    ]},
    {id: 'G11', titre: 'Sélection', champs: [
        {cle: 'contour', titre: 'Contour de sélection', options: {orange: 'Orange', rouge: 'Rouge', neutre: 'Neutre adapté au thème'}},
    ]},
];

export const valeursReference = {
    hauteur: 'fixe', ligne: 52, creneau: 42, marge: 5, arrondi: 4,
    fond: 'uni', grille: 'deux', courant: 'barre', jour: 'intermediaire', contour: 'orange',
};

export const proportions = {
    b08: {titre: 'Proportions B08 · 52 / 42 px', valeurs: {hauteur: 'fixe', ligne: 52, creneau: 42, marge: 5, arrondi: 4}},
    lecture: {titre: 'Repère lecture actuelle · adaptatif / 42 px max.', valeurs: {hauteur: 'adaptative', ligne: 54, creneau: 42, marge: 0, arrondi: 0}},
    edition: {titre: 'Repère C5 à 900 px · 51 / 28 px', valeurs: {hauteur: 'fixe', ligne: 51, creneau: 28, marge: 0, arrondi: 3}},
};

export const avisPossibles = {
    actuel: 'Application actuelle', b08: 'B08', proposition: 'Proposition C6 réglée',
};

export function lireValeurs(source) {
    const valeurs = {...valeursReference};
    for (const {champs} of arbitrages) {
        for (const {cle, options, min, max} of champs) {
            const valeur = source?.[cle];
            if (options && Object.hasOwn(options, valeur)) valeurs[cle] = valeur;
            if (!options && valeur !== undefined && valeur !== null && valeur !== '') {
                const nombre = Number(valeur);
                if (Number.isInteger(nombre) && nombre >= min && nombre <= max) valeurs[cle] = nombre;
            }
        }
    }
    return valeurs;
}
