import * as reglagesMatrices from './matrices-reglages.mjs';
import * as reglagesFrises from './frises-reglages.mjs';
import * as reglagesCommandes from './commandes-reglages.mjs';
import * as reglagesMobiles from './mobiles-reglages.mjs';
import * as reglagesAdmin from './admin-reglages.mjs';
import * as reglagesIdentite from './identite-reglages.mjs';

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

// Espace 03 : la proposition est interactive ; B08 est la galerie originale ; l'application
// actuelle est une reproduction statique de ses gabarits mobiles.
export const calendriersMobiles = {
    id: 'calendriers-mobiles',
    titre: 'Calendriers mobiles',
    description: 'Mêmes données fictives dans l’application actuelle et la proposition. B08 ouvre sa propre galerie, avec ses données.',
    variantes: [
        {id: 'actuel', titre: 'Application actuelle', statut: 'Reproduction statique', page: 'mobiles.html?style=actuel'},
        {id: 'proposition', titre: 'Proposition C6', statut: 'Maquette interactive · G7, G16 et G17 validés', page: 'mobiles.html?style=proposition'},
        {id: 'b08', titre: 'B08', statut: 'Galerie B08 originale', page: 'mobiles.html?style=b08'},
    ],
    reglages: {
        cle: 'mobiles', phase: 'Mission 05 · C6.2-D', scenarioDefaut: 'semaine', message: 'reglages-mobiles', formats: 'mobile', dimensionDefaut: '390x844',
        scenarios: reglagesMobiles.scenarios, arbitrages: reglagesMobiles.arbitrages, valeursReference: reglagesMobiles.valeursReference,
        lireValeurs: reglagesMobiles.lireValeurs, structure: [], preferences: {vues: reglagesMobiles.destinationsVues, lire: reglagesMobiles.lireDestinations},
        restaurer: 'Rétablir la proposition de départ', restaure: 'Proposition de départ rétablie, destinations par défaut depuis chaque vue.',
        decisions: ['G8 appliqué à la proposition C6 · aucune légende, aucun bouton ni accès de substitution, détail individuel des créneaux conservé.',
            'G17 · sélecteur intégré à trois roues Date / Heure / Minute décidé par le responsable ; seule sa présentation est soumise à avis.',
            '« Déclarer » et « Copie dates » dans toutes les vues, selon les habilitations.'],
    },
};

// Espace 04 : la proposition reprend le balisage de l'application actuelle avec une couche
// de réglages (G9, G11 adapté, G12) ; B08 ouvre sa galerie originale sur la page la plus proche.
export const composantsAdministratifs = {
    id: 'administration',
    titre: 'Composants administratifs',
    description: 'Mêmes données fictives et même balisage dans l’application actuelle et la proposition. B08 ouvre sa propre galerie, avec ses données.',
    variantes: [
        {id: 'actuel', titre: 'Application actuelle', statut: 'Reproduction statique', page: 'admin.html?style=actuel'},
        {id: 'proposition', titre: 'Proposition C6', statut: 'G9, G11 adapté et G12 validés · G10 appliqué', page: 'admin.html?style=proposition'},
        {id: 'b08', titre: 'B08', statut: 'Galerie B08 originale', page: 'admin.html?style=b08'},
    ],
    reglages: {
        cle: 'administration', phase: 'Mission 05 · C6.2-E', scenarioDefaut: 'gestion', message: 'reglages-admin', formats: 'mixte', dimensionDefaut: '1280x800',
        scenarios: reglagesAdmin.scenarios, arbitrages: reglagesAdmin.arbitrages, valeursReference: reglagesAdmin.valeursReference,
        lireValeurs: reglagesAdmin.lireValeurs, structure: [],
        restaurer: 'Rétablir la proposition de départ', restaure: 'Proposition de départ rétablie.',
        decisions: ['G10 appliqué à la proposition C6 · liens de 13 px, groupes en capitales de 10 px, barre active de 3 px, en-tête de 64 px.',
            'C6-O05 représenté · le crayon de l’Identité donne accès au formulaire existant d’adresse e-mail, toujours accessible dans Compte et sécurité.',
            'Champs à 16 px sur mobile et focus bleu dans tous les cas ; couleurs d’état réservées aux états métier.'],
    },
};

export const matrices = {
    id: 'matrices',
    titre: 'Matrices de gestion',
    description: 'Comparer les mêmes données fictives et les mêmes parcours dans les cinq matrices. Les mesures se font dans les cadres à taille réelle.',
    variantes: [
        {id: 'actuel', titre: 'Application actuelle', statut: 'Reproduction statique · 74c72d0', page: 'matrices.html?style=actuel'},
        {id: 'proposition', titre: 'Proposition C6', statut: 'Maquette interactive · retenue (C6.2-F)', page: 'matrices.html?style=proposition'},
    ],
    reglages: {
        cle: 'matrices', phase: 'Mission 05 · C6.2-F', scenarioDefaut: 'qualifications', dimensionDefaut: '1280x600',
        message: 'reglages-matrices', formats: reglagesMatrices.formats, tousLesRendus: true, matrices: true,
        scenarios: reglagesMatrices.scenarios, arbitrages: reglagesMatrices.arbitrages, valeursReference: reglagesMatrices.valeursReference,
        lireValeurs: reglagesMatrices.lireValeurs, structure: reglagesMatrices.champsDonnees,
        restaurer: 'Rétablir les réglages de comparaison', restaure: 'Réglages de comparaison rétablis. Les réglages de colonnes restent propres à chaque matrice.',
        decisions: ['C6.2-F · identification fixe, redimensionnement, mode étendu et conservation du contexte acquis.',
            'G9, G10, G11 administratif et G12 appliqués à la proposition.',
            'C6.2-F clôturé · proposition C6 retenue avec les corrections O01 à O03 ; intitulés horizontaux de référence.'],
    },
};

export const identiteVisuelle = {
    id: 'identite-visuelle',
    titre: 'Identités de diSPo et du centre',
    description: 'Même instance fictive dans les rendus : nom et logo du centre réglables. Navigation PC et mobile, connexion, favicon, icônes PWA et écran d’accueil.',
    variantes: [
        {id: 'actuel', titre: 'Application actuelle', statut: 'Reproduction statique · ff849b7', page: 'identite.html?style=actuel'},
        {id: 'proposition', titre: 'Proposition C6', statut: 'Retenue (C6.2-G) · G13 b et G14 b validés', page: 'identite.html?style=proposition'},
        {id: 'b08', titre: 'B08', statut: 'Galerie B08 originale · emblème brut', page: 'identite.html?style=b08'},
    ],
    reglages: {
        cle: 'identite', phase: 'Mission 05 · C6.2-G', scenarioDefaut: 'pc', dimensionDefaut: '1280x800', message: 'reglages-identite',
        formats: reglagesIdentite.formats, tousLesRendus: true,
        scenarios: reglagesIdentite.scenarios, arbitrages: reglagesIdentite.arbitrages, valeursReference: reglagesIdentite.valeursReference,
        lireValeurs: reglagesIdentite.lireValeurs, structure: [],
        restaurer: 'Rétablir les réglages validés', restaure: 'Réglages validés G13 et G14 rétablis, configuration fictive par défaut.',
        decisions: ['C6.2-G clôturé · G13 b : logo du centre à la place de l’emblème avec la mention diSPo et son repère ; emblème B08 sans logo ; bouclier plein à 16 px, traits épaissis à 24-32 px, emblème B08 à partir de 40 px.',
            'G14 b : graphie « diSPo » fixe ; DISPO_NAME n’intervient plus dans l’identité affichée. Favicon et icônes PWA toujours diSPo.',
            'En-tête PC de 64 px, en-tête mobile de 56 px ; G10 et G15 appliqués.'],
    },
};

export const espaces = [
    {id: 'frises-pc', titre: 'Frises et calendriers PC', description: 'Semaine en lecture et en édition, proportions et repères temporels.', references: referencesFrises, comparaison: frisesPC},
    {id: 'commandes', titre: 'Commandes et navigation', description: 'Commandes du calendrier, accès à « Déclarer », menu latéral et en-tête sur ordinateur.', references: ['G6', 'G8', 'G10', 'G15'], comparaison: commandesPC},
    {id: 'calendriers-mobiles', titre: 'Calendriers mobiles', description: 'Vues Jour, Semaine et Mois, menu « … », déclaration et sélecteur intégré Date / Heure / Minute.', references: ['G7', 'G8', 'G16', 'G17', 'C6-O03', 'C6-O04'], comparaison: calendriersMobiles},
    {id: 'administration', titre: 'Composants administratifs', description: 'Densité, typographie et composants communs aux écrans de gestion.', references: ['G9', 'G10', 'G11', 'G12', 'C6-O05', 'C6-O06'], comparaison: composantsAdministratifs},
    {id: 'matrices', titre: 'Matrices', description: 'Hauteur utile, identification des lignes et accès à la validation dans les cinq matrices.', references: ['C6-O01', 'C6-O02', 'G9', 'G10', 'G11', 'G12'], comparaison: matrices},
    {id: 'identite', titre: 'Identité visuelle', description: 'Graphie, emplacements et usages des identités de diSPo et du centre.', references: ['G13', 'G14'], comparaison: identiteVisuelle},
];

export const dimensions = [[1440, 900], [1366, 768], [1280, 800], [1280, 720], [1280, 600], [1024, 800], [1024, 768],
    [430, 932], [390, 844], [360, 780], [320, 740], [320, 568]];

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
        'C6-O03': 'c6-o03--navigation-depuis-le-mois-sur-mobile',
        'C6-O04': 'c6-o04--menu-secondaire-mobile---',
        'C6-O05': 'c6-o05--modification-de-ladresse-e-mail',
        'C6-O06': 'c6-o06--demandes-administratives-individuelles',
    };
    if (observations[id]) return {statut: 'Observation', lien: `${registre}#${observations[id]}`};
    if (['G7', 'G16', 'G17'].includes(id)) return {statut: 'Validé pour les calendriers mobiles', lien: `${registre}#décisions-sur-les-calendriers-mobiles`};
    if (id === 'G8') return {statut: 'Validé · légende supprimée', lien: `${registre}#décision-g8-pour-c62-c`};
    if (['G13', 'G14'].includes(id)) return {statut: 'Validé pour l’identité visuelle', lien: `${registre}#décisions-sur-lidentité-visuelle`};
    if (['G6', 'G10', 'G15'].includes(id)) return {statut: 'Validé pour les commandes et la navigation PC', lien: `${registre}#décisions-sur-les-commandes-et-la-navigation-pc`};
    if (['administration', 'matrices'].includes(espace) && ['G9', 'G11', 'G12'].includes(id)) return {statut: 'Validé pour les composants administratifs', lien: `${registre}#décisions-sur-les-composants-administratifs`};
    if (espace === 'frises-pc' && referencesFrises.includes(id)) {
        return {statut: 'Validé pour les frises PC', lien: `${registre}#décisions-sur-les-frises-pc`};
    }
    return {statut: 'Ouvert', lien: `${registre}#arbitrages-graphiques-g1-à-g17`};
}
