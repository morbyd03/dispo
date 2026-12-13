import * as reglagesFrises from './frises-reglages.mjs';
import * as reglagesCommandes from './commandes-reglages.mjs';

const referencesFrises = ['G1', 'G2', 'G3', 'G4', 'G5', 'G11'];

export const frisesPC = {
    id: 'frises-hebdomadaires',
    titre: 'Semaine personnelle',
    description: 'Même scénario fictif dans les deux rendus. La proposition C6 réunit les réglages validés pour les frises PC.',
    variantes: [
        {id: 'actuel', titre: 'Application actuelle', statut: 'Reproduction statique', page: 'frises.html?style=actuel'},
        {id: 'proposition', titre: 'Proposition C6', statut: 'Référence validée, réglages modifiables', page: 'frises.html?style=proposition'},
        {id: 'b08', titre: 'B08', statut: 'Référence graphique', page: 'frises.html?style=b08'},
    ],
    reglages: {
        cle: 'frises', phase: 'Mission 05 · C6.2-B', scenarioDefaut: 'edition', message: 'reglages-frises',
        scenarios: reglagesFrises.scenarios, arbitrages: reglagesFrises.arbitrages, reperes: reglagesFrises.proportions,
        valeursReference: reglagesFrises.valeursReference, lireValeurs: reglagesFrises.lireValeurs, structure: [],
        restaurer: 'Restaurer les réglages C6 validés', restaure: 'Réglages C6 validés restaurés.',
        decisions: ['Préférence validée par le responsable · Proposition C6 avec les réglages du registre.',
            'G8 appliqué à la proposition C6 · aucune légende ni bouton Légende.'],
    },
};

// Les réglages de structure de G6 passent par l'URL du cadre ; G10 et G15 sont transmis
// en direct. Le repli du menu est confié à chaque rendu, sans stockage partagé.
export const commandesPC = {
    id: 'commandes-navigation',
    titre: 'Commandes et navigation PC',
    description: 'Même calendrier fictif dans les trois rendus, avec le menu latéral, l’en-tête et les commandes. La frise suit les réglages C6 validés.',
    variantes: [
        {id: 'actuel', titre: 'Application actuelle', statut: 'Reproduction statique', page: 'frises.html?espace=commandes&style=actuel'},
        {id: 'proposition', titre: 'Proposition C6', statut: 'G6, G8, G10 et G15 validés', page: 'frises.html?espace=commandes&style=proposition'},
        {id: 'b08', titre: 'B08', statut: 'Référence graphique', page: 'frises.html?espace=commandes&style=b08'},
    ],
    reglages: {
        cle: 'commandes', phase: 'Mission 05 · C6.2-C', scenarioDefaut: 'lecture', message: 'reglages-commandes', tousLesRendus: true,
        scenarios: reglagesCommandes.scenarios, arbitrages: reglagesCommandes.arbitrages, valeursReference: reglagesCommandes.valeursReference,
        lireValeurs: reglagesCommandes.lireValeurs, structure: reglagesCommandes.clesStructure, menus: true, largeurLibre: true,
        restaurer: 'Rétablir la proposition de départ', restaure: 'Proposition de départ rétablie et menus déployés.',
        decisions: ['G8 appliqué à la proposition C6 · aucune légende ni bouton Légende, libellés des créneaux conservés.'],
    },
};

export const espaces = [
    {id: 'frises-pc', titre: 'Frises et calendriers PC', description: 'Semaine en lecture et en édition, proportions et repères temporels.', references: referencesFrises, comparaison: frisesPC},
    {id: 'commandes', titre: 'Commandes et navigation', description: 'Commandes du calendrier, accès à « Déclarer », menu latéral et en-tête sur ordinateur.', references: ['G6', 'G8', 'G10', 'G15'], comparaison: commandesPC},
    {id: 'calendriers-mobiles', titre: 'Calendriers mobiles', description: 'Vues mobiles, mini-frises et aperçus du formulaire de déclaration.', references: ['G7', 'G8', 'G16', 'G17']},
    {id: 'administration', titre: 'Composants administratifs', description: 'Densité, typographie et composants communs aux écrans de gestion.', references: ['G9', 'G10', 'G11', 'G12']},
    {id: 'matrices', titre: 'Matrices', description: 'Hauteur utile, identification des lignes et accès à la validation dans les cinq matrices.', references: ['C6-O01', 'C6-O02']},
    {id: 'identite', titre: 'Identité visuelle', description: 'Graphie, emplacements et usages des identités de diSPo et du centre.', references: ['G13', 'G14']},
];

export const dimensions = [[1440, 900], [1366, 768], [1280, 800], [1280, 720], [1280, 600], [1024, 800], [1024, 768], [390, 844], [320, 740]];

export const echantillon = {
    id: 'echantillon',
    titre: 'Échantillon de styles',
    description: 'Échantillon commun aux espaces dont les comparaisons détaillées restent à préparer.',
    variantes: [
        {id: 'b08', titre: 'B08', statut: 'Référence graphique', page: 'echantillon.html?style=b08'},
        {id: 'actuel', titre: 'Application actuelle', statut: 'Styles du dépôt', page: 'echantillon.html?style=actuel'},
        {id: 'proposition', titre: 'Variante proposée', statut: 'Démonstration provisoire', page: 'echantillon.html?style=proposition'},
    ],
};

const registre = '../../audits/mission-05-c6/ARBITRAGES.md';

export function reference(id, espace) {
    const observations = {
        'C6-O01': 'c6-o01--hauteur-des-matrices',
        'C6-O02': 'c6-o02--encombrement-des-colonnes-didentification',
    };
    if (observations[id]) return {statut: 'Observation', lien: `${registre}#${observations[id]}`};
    if (id === 'G8') return {statut: 'Validé · légende supprimée', lien: `${registre}#décision-g8-pour-c62-c`};
    if (['G6', 'G10', 'G15'].includes(id)) return {statut: 'Validé pour les commandes et la navigation PC', lien: `${registre}#décisions-sur-les-commandes-et-la-navigation-pc`};
    if (espace === 'frises-pc' && referencesFrises.includes(id)) {
        return {statut: 'Validé pour les frises PC', lien: `${registre}#décisions-sur-les-frises-pc`};
    }
    return {statut: 'Ouvert', lien: `${registre}#arbitrages-graphiques-g1-à-g17`};
}
