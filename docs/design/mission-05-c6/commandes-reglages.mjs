// Espace 02 · commandes et navigation. Les valeurs de départ de la proposition
// sont des points de comparaison : G6, G10 et G15 restent à arbitrer.
// G6 · « Déclarer » et « Copie dates » figurent dans toutes les vues de la proposition
// lorsque le scénario donne le droit de modifier (champ declarer). La référence
// Application actuelle garde ses commandes d'origine (champ copier).
export const scenarios = {
    lecture: 'Semaine · lecture',
    edition: 'Semaine · édition C5',
    mois: 'Mois · barre réelle, grille figurée',
    gestion: 'Gestion d’autrui · édition',
    consultation: 'Consultation d’autrui · lecture seule',
};

// Scénario de données de la frise et droits représentés par chaque scénario.
export const contextes = {
    lecture: {donnees: 'lecture', vue: 'semaine', declarer: true, copier: true},
    edition: {donnees: 'edition', vue: 'semaine', declarer: true, copier: false},
    mois: {donnees: 'lecture', vue: 'mois', declarer: true, copier: true},
    gestion: {donnees: 'edition', vue: 'semaine', declarer: true, copier: false, autrui: 'gestion'},
    consultation: {donnees: 'lecture', vue: 'semaine', declarer: false, copier: false, autrui: 'consultation'},
};

export const arbitrages = [
    {id: 'G6', titre: 'Commandes et Déclarer', champs: [
        {cle: 'disposition', titre: 'Disposition', structure: true, options: {
            barre: 'Barre dans la carte, « + Déclarer » à droite',
            carre: '« + » carré après Semaine | Mois',
            titre: '« Déclarer » dans le titre de page (B08)',
        }},
        {cle: 'date', titre: 'Accès à une date', structure: true, options: {periode: 'Bouton de période avec icône (B08)', separe: 'Bouton calendrier séparé (actuel)'}},
        {cle: 'aujourdhui', titre: 'Commande « Aujourd’hui »', structure: true, options: {avant: 'Avant les flèches (actuel)', apres: 'Après la période (B08)'}},
        {cle: 'periode', titre: 'Libellé de la semaine', structure: true, options: {semaine: 'Plage et numéro de semaine', plage: 'Plage seule'}},
    ]},
    {id: 'G10', titre: 'Navigation et en-têtes', champs: [
        {cle: 'liens', titre: 'Liens du menu', options: {b08: '13 px, gris secondaire (B08)', taille: '14 px, couleur du texte', actuel: '15 px, couleur du texte (actuel)'}},
        {cle: 'groupes', titre: 'Titres de groupe', options: {capitales: 'Capitales espacées 10 px (B08)', discret: 'Casse normale 12 px, secondaire', actuel: 'Casse normale 13 px (actuel)'}},
        {cle: 'actif', titre: 'Repère de la rubrique active', options: {barre: 'Barre arrondie de 3 px (B08)', ombre: 'Filet sur toute la hauteur (actuel)'}},
        {cle: 'entete', titre: 'Hauteur de l’en-tête', options: {haute: '64 px (B08)', actuelle: '56 px (actuel)'}},
    ]},
    {id: 'G15', titre: 'Menu latéral aux dimensions réduites', champs: [
        {cle: 'repli', titre: 'Comportement', options: {
            manuel: 'Repli manuel seul, mémorisé (existant)',
            automatique: 'Repli automatique sous le seuil',
            mixte: 'Automatique par défaut, choix manuel prioritaire',
            survol: 'Automatique, déploiement superposé au survol',
        }},
        {cle: 'seuil', titre: 'Seuil du repli automatique', min: 1000, max: 1600},
        {cle: 'delai', titre: 'Délai de repli après le survol', min: 100, max: 1000, unite: 'ms'},
    ]},
];

export const valeursReference = {
    disposition: 'barre', date: 'periode', aujourdhui: 'apres', periode: 'semaine',
    liens: 'b08', groupes: 'capitales', actif: 'barre', entete: 'haute',
    repli: 'survol', seuil: 1100, delai: 350,
};

// Réglages qui changent la structure du rendu : ils passent par l'URL du cadre.
export const clesStructure = arbitrages.flatMap(({champs}) => champs.filter((champ) => champ.structure).map((champ) => champ.cle));

export function lireValeurs(source) {
    const valeurs = {...valeursReference};
    for (const {champs} of arbitrages) {
        for (const {cle, options, min, max} of champs) {
            const valeur = source?.[cle];
            if (options && Object.hasOwn(options, valeur)) valeurs[cle] = String(valeur);
            if (!options && valeur !== undefined && valeur !== null && valeur !== '') {
                const nombre = Number(valeur);
                if (Number.isInteger(nombre) && nombre >= min && nombre <= max) valeurs[cle] = nombre;
            }
        }
    }
    return valeurs;
}
