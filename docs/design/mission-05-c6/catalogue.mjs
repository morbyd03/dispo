export const espaces = [
    {id: 'frises-pc', titre: 'Frises et calendriers PC', description: 'Semaine en lecture et en édition, proportions et repères temporels.', references: ['G1', 'G2', 'G3', 'G4', 'G5', 'G11']},
    {id: 'commandes', titre: 'Commandes et navigation', description: 'Barre temporelle, légende et accès aux actions sur ordinateur.', references: ['G6', 'G8', 'G10', 'G15']},
    {id: 'calendriers-mobiles', titre: 'Calendriers mobiles', description: 'Vues mobiles, mini-frises et aperçus du formulaire de déclaration.', references: ['G7', 'G8', 'G16', 'G17']},
    {id: 'administration', titre: 'Composants administratifs', description: 'Densité, typographie et composants communs aux écrans de gestion.', references: ['G9', 'G10', 'G11', 'G12']},
    {id: 'matrices', titre: 'Matrices', description: 'Hauteur utile, identification des lignes et accès à la validation dans les cinq matrices.', references: ['C6-O01', 'C6-O02']},
    {id: 'identite', titre: 'Identité visuelle', description: 'Graphie, emplacements et usages des identités de diSPo et du centre.', references: ['G13', 'G14']},
];

export const dimensions = [[1440, 900], [1366, 768], [1280, 800], [1280, 720], [1280, 600], [1024, 800], [1024, 768], [390, 844], [320, 740]];

export const echantillon = {
    id: 'echantillon',
    titre: 'Échantillon de styles',
    description: 'Échantillon commun aux six espaces. Les comparaisons détaillées restent à préparer.',
    variantes: [
        {id: 'b08', titre: 'B08', statut: 'Référence graphique', page: 'echantillon.html?style=b08'},
        {id: 'actuel', titre: 'Application actuelle', statut: 'Styles du dépôt', page: 'echantillon.html?style=actuel'},
        {id: 'proposition', titre: 'Variante proposée', statut: 'Démonstration provisoire', page: 'echantillon.html?style=proposition'},
    ],
};

const registre = '../../audits/mission-05-c6/ARBITRAGES.md';

export function reference(id) {
    const observations = {
        'C6-O01': 'c6-o01--hauteur-des-matrices',
        'C6-O02': 'c6-o02--encombrement-des-colonnes-didentification',
    };
    if (observations[id]) return {statut: 'Observation', lien: `${registre}#${observations[id]}`};
    return {statut: 'Ouvert', lien: `${registre}#arbitrages-graphiques-g1-à-g17`};
}
