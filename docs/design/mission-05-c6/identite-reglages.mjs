// Espace 06 · identité visuelle (C6.2-G). Données exclusivement fictives.
// L'emblème de diSPo reprend docs/design/mission-04-sexies-b/ressources/embleme.svg.
// G13 et G14 sont validés (C6.2-G) : les valeurs de référence de la proposition sont les
// valeurs retenues ; les autres options restent consultables pour mémoire.
export const scenarios = {
    pc: 'En-tête PC et menu latéral développé',
    reduit: 'Menu latéral réduit (PC)',
    mobile: 'En-tête mobile · choisir un format smartphone',
    connexion: 'Écran de connexion',
    icones: 'Favicon, icônes PWA et badge de notification',
    accueil: 'Icône sur l’écran d’accueil d’un smartphone',
};

// Formats : ordinateur pour la navigation, smartphone pour l'en-tête mobile et l'écran d'accueil.
export const formats = ['1440x900', '1280x800', '1024x768', '390x844', '360x780', '320x568'];

export const nomsCentre = {
    court: 'Centre de démonstration',
    long: 'Centre d’incendie et de secours intercommunal de démonstration de la Vallée-des-Exemples',
};

export const valeursDispoName = {defaut: null, Dispo: 'Dispo', personnalise: 'Dispo CIS Démo'};

export const arbitrages = [
    {id: 'centre', titre: 'Configuration de l’instance (fictive)', contexte: true, champs: [
        {cle: 'logoCentre', titre: 'Logo du centre (DISPO_LOGO)', options: {aucun: 'Aucun logo personnalisé', carre: 'Logo carré', horizontal: 'Logo horizontal'}},
        {cle: 'nomCentre', titre: 'Nom du centre (DISPO_CENTRE)', options: {court: 'Nom court', long: 'Nom particulièrement long'}},
        {cle: 'dispoName', titre: 'DISPO_NAME de l’instance', options: {
            defaut: 'Non défini (valeur par défaut)', Dispo: '« Dispo » défini explicitement', personnalise: '« Dispo CIS Démo » personnalisé'}},
    ]},
    {id: 'G13', titre: 'Emblème et placement', champs: [
        {cle: 'placement', titre: 'Place du logo du centre', options: {
            a: 'a) Emblème diSPo en tête, logo du centre en complément',
            b: 'b) Logo du centre à la place de l’emblème, mention diSPo',
            c: 'c) Logo du centre seulement sur la connexion'}},
        {cle: 'petiteTaille', titre: 'Emblème à 32 px et moins (favicon, en-tête mobile)', options: {
            adaptee: 'Gamme adaptée · bouclier plein à 16 px, traits épaissis à 24-32 px',
            identique: 'Emblème B08 réduit tel quel'}},
    ]},
    {id: 'G14', titre: 'Graphie et DISPO_NAME', champs: [
        {cle: 'graphie', titre: 'Nom affiché de l’application', options: {
            b: 'b) « diSPo » fixe ; DISPO_NAME n’entre plus dans l’identité',
            a: 'a) DISPO_NAME conservé, valeur par défaut « diSPo »'}},
    ]},
];

export const valeursReference = {logoCentre: 'aucun', nomCentre: 'court', dispoName: 'defaut', placement: 'b', petiteTaille: 'adaptee', graphie: 'b'};

export function lireValeurs(source) {
    const valeurs = {...valeursReference};
    for (const {champs} of arbitrages) {
        for (const {cle, options} of champs) {
            const valeur = source?.[cle];
            if (Object.hasOwn(options, valeur)) valeurs[cle] = String(valeur);
        }
    }
    return valeurs;
}

// Nom de l'application affiché, selon le rendu et G14.
export function nomApplication(variante, valeurs) {
    const defini = valeursDispoName[valeurs.dispoName];
    if (variante === 'actuel') return defini ?? 'Dispo';
    return valeurs.graphie === 'b' ? 'diSPo' : defini ?? 'diSPo';
}

// Page B08 originale la plus proche de chaque scénario.
export const pagesB08 = {pc: 'accueil', reduit: 'accueil', mobile: 'accueil'};
