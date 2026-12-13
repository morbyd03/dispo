// Espace 04 · composants administratifs. Les valeurs de départ de la proposition sont
// des points de comparaison : G9, G12 et l'adaptation de G11 restent à arbitrer.
// G10 est validé et appliqué tel quel ; il n'est pas réglable ici.
export const scenarios = {
    gestion: 'Gestion des agents · tableau et filtres',
    fiche: 'Mon profil · Identité et compte (C6-O05)',
    formulaire: 'Ajout d’un agent · erreurs de saisie',
    demande: 'Traitement d’une demande',
    confirmation: 'Confirmation de suppression',
    etats: 'Planche d’états (PC)',
};

// Page B08 la plus proche de chaque scénario (galerie originale, ses propres données).
export const pagesB08 = {
    gestion: 'agents', fiche: 'profil', formulaire: 'agents', demande: 'traitement', confirmation: 'traitement', etats: 'bibliotheque',
};

// Les mentions « contraste insuffisant » sont calculées sur les couleurs du thème (clair / sombre).
export const arbitrages = [
    {id: 'G9', titre: 'Taille et hiérarchie du texte', champs: [
        {cle: 'texte', titre: 'Texte courant administratif', options: {14: '14 px (B08, option a)', 15: '15 px (actuel, options b et c)'}},
        {cle: 'titres', titre: 'Échelle des titres', options: {compacte: 'Page 20 px, section 16 px (B08)', actuelle: 'Page 24 px, section 18 px (actuel)'}},
    ]},
    {id: 'G11', titre: 'Sélection dans les composants administratifs', champs: [
        {cle: 'selection', titre: 'Ligne ou élément sélectionné', options: {
            neutre: 'Fond neutre et barre latérale foncée',
            orange: 'Cadre orange des frises PC · proche de l’avertissement'}},
    ]},
    {id: 'G12', titre: 'Bordures et délimitation', champs: [
        {cle: 'bordures', titre: 'Bordures', options: {
            a: 'a) Claires pour cartes et boutons secondaires, contrastées pour les champs',
            b: 'b) Toutes claires · champs sous 3:1, contraste insuffisant',
            c: 'c) Statu quo · boutons secondaires et champs contrastés'}},
        {cle: 'sections', titre: 'Délimitation des sections', options: {
            separateurs: 'Séparateurs fins, une carte par bloc', cartes: 'Cartes encadrées (actuel)'}},
        {cle: 'lignes', titre: 'Hauteur des lignes de tableau', options: {40: '40 px', 48: '48 px'}},
    ]},
];

export const valeursReference = {texte: '14', titres: 'compacte', selection: 'neutre', bordures: 'a', sections: 'separateurs', lignes: '40'};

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
