// Espace 03 · calendriers mobiles. Les valeurs de départ de la proposition sont des
// points de comparaison : G7 et G16 restent à arbitrer. G8 est appliqué, et le
// sélecteur intégré à trois roues (G17, D-O07) est une décision du responsable :
// seul un avis sur sa présentation est recueilli.
export const scenarios = {
    jour: 'Jour · personnel',
    semaine: 'Semaine · personnel',
    mois: 'Mois · personnel',
    gestion: 'Gestion d’autrui · semaine',
    consultation: 'Consultation d’autrui · semaine',
    menu: 'Menu « … » ouvert',
    declaration: 'Déclaration d’une disponibilité',
    modification: 'Modification d’une disponibilité',
    heure: 'Changement d’heure · 25 octobre 2026',
};

// Vue de départ, agent affiché, droits et formulaire ouvert pour chaque scénario.
// « modifier » porte « Déclarer », « Copie dates » et la modification des créneaux.
export const contextes = {
    jour: {vue: 'jour', modifier: true},
    semaine: {vue: 'semaine', modifier: true},
    mois: {vue: 'mois', modifier: true},
    gestion: {vue: 'semaine', modifier: true, autrui: 'gestion'},
    consultation: {vue: 'semaine', modifier: false, autrui: 'consultation'},
    menu: {vue: 'semaine', modifier: true, menu: true},
    declaration: {vue: 'semaine', modifier: true, formulaire: 'declaration'},
    modification: {vue: 'semaine', modifier: true, formulaire: 'modification'},
    heure: {vue: 'jour', modifier: true, transition: true},
};

export const arbitrages = [
    {id: 'G7', titre: 'Commandes et navigation mobiles', champs: [
        {cle: 'barre', titre: 'Barre temporelle', options: {
            une: 'Une ligne, passage à la ligne si la largeur manque',
            deux: 'Deux lignes · période puis vues (actuel)',
            compacte: 'Une ligne compacte · vues dans le menu « … »'}},
        {cle: 'vues', titre: 'Commutation Jour / Semaine / Mois', options: {
            mots: 'Segmenté en toutes lettres', lettres: 'Segmenté J / S / M', points: 'Points indicateurs (actuel)'}},
        {cle: 'periode', titre: 'Libellé de période', options: {court: 'Court', numero: 'Avec le numéro de semaine'}},
        {cle: 'options', titre: 'Emplacement du menu « … »', options: {entete: 'En-tête (actuel)', barre: 'Barre temporelle, au pouce'}},
        {cle: 'forme', titre: 'Présentation du menu « … »', options: {ancre: 'Liste ancrée au bouton', feuille: 'Liste en feuille basse'}},
        {cle: 'declarer', titre: 'Accès à « Déclarer »', options: {flottant: 'Bouton flottant (actuel)', barre: 'Intégré à la barre temporelle'}},
        {cle: 'agent', titre: 'Sélecteur d’agent', options: {entete: 'Puce compacte dans l’en-tête', ligne: 'Ligne au-dessus du calendrier (actuel)'}},
    ]},
    {id: 'G16', titre: 'Présentation des calendriers mobiles', champs: [
        {cle: 'retrait', titre: 'Retrait latéral des créneaux', options: {0: '0 px (actuel)', 2: '2 px', 4: '4 px', 6: '6 px (B08)'}},
        {cle: 'arrondi', titre: 'Arrondi des créneaux', options: {0: '0 px (actuel)', 4: '4 px', 6: '6 px (B08)'}},
        {cle: 'carte', titre: 'Marges du calendrier', options: {bord: 'Bord à bord', carte: 'Carte avec marge et arrondi de 8 px'}},
        {cle: 'mini', titre: 'Mini-frises du mois', options: {piste: 'Piste de 24 h sous le numéro', cellule: 'Piste sur toute la hauteur de la cellule'}},
    ]},
    {id: 'G17', titre: 'Sélecteur intégré Date / Heure / Minute', champs: []},
    {id: 'Contexte', titre: 'Contexte de simulation', contexte: true, champs: [
        {cle: 'zones', titre: 'Zones système (approximation)', options: {
            navigateur: 'Navigateur, sans encart', pwa: 'PWA installée · encarts de 47 et 34 px'}},
    ]},
];

export const valeursReference = {
    barre: 'deux', vues: 'mots', periode: 'court', options: 'barre', forme: 'ancre', declarer: 'flottant', agent: 'entete',
    retrait: '4', arrondi: '4', carte: 'bord', mini: 'piste', zones: 'navigateur',
};

// C6-O03 étendu : destination d'un toucher sur une journée, préférence propre à chaque vue,
// simulée localement. « Vue actuelle » sélectionne la date sans changer d'affichage.
export const destinationsVues = {
    jour: {actuelle: 'Vue actuelle', semaine: 'Vue Semaine', mois: 'Vue Mois'},
    semaine: {actuelle: 'Vue actuelle', jour: 'Vue Jour', mois: 'Vue Mois'},
    mois: {actuelle: 'Vue actuelle', jour: 'Vue Jour', semaine: 'Vue Semaine'},
};
// Comportements actuels par défaut : le Jour reste au Jour, la Semaine et le Mois ouvrent le Jour.
export const destinationsDefaut = {jour: 'actuelle', semaine: 'jour', mois: 'jour'};

// Préférences relues sans perte : l'ancienne clé « destinationMois » (Jour / Semaine) alimente la vue Mois.
export function lireDestinations(source, ancienneMois) {
    const destinations = {...destinationsDefaut};
    if (Object.hasOwn(destinationsVues.mois, ancienneMois)) destinations.mois = ancienneMois;
    for (const vue of Object.keys(destinationsVues)) {
        if (Object.hasOwn(destinationsVues[vue], source?.[vue])) destinations[vue] = source[vue];
    }
    return destinations;
}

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
