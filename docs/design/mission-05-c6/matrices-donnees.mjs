// Catalogue et personnes fictifs, communs aux deux rendus. La date de référence
// fixe garde les états et les mesures comparables d'une recette à l'autre.
export const dateReference = '2026-12-13';
export const scenarios = {
    fonctions: 'Fonctions', qualifications: 'Qualifications', profils: 'Profils attribués',
    individuelles: 'Habilitations individuelles', gestion: 'Gestion des profils',
};

const colonne = (id, nom, court, options = {}) => ({id, nom, court, ...options});
const groupe = (id, nom, colonnes) => ({id, nom, colonnes});
const fonctions = [
    colonne('appui', 'Appui logistique', 'Appui'), colonne('centre', 'Chef de centre adjoint', 'Chef adjoint'),
    colonne('conducteur', 'Conducteur de véhicules de secours', 'Conducteur'), colonne('formation', 'Coordination de la formation continue', 'Formation'),
    colonne('communication', 'Correspondant communication et prévention', 'Communication'), colonne('materiel', 'Gestionnaire des matériels et des équipements de protection', 'Matériels'),
    colonne('planification', 'Référent planification', 'Planning'), colonne('soutien', 'Soutien administratif de proximité', 'Soutien'),
    colonne('ancien', 'Ancienne permanence', 'Permanence', {archive: true}),
];
export const fonctionsFiltrables = fonctions;
const qualifications = [
    groupe('intervention', 'Intervention et secours à la personne', [
        colonne('secours', 'Secours à personne en équipe', 'Secours'),
        colonne('routier', 'Secours routier et sécurisation des interventions', 'Sec. routier'),
        colonne('incendie', 'Équipier incendie', 'Incendie'), colonne('reconnaissance', 'Reconnaissance et sauvetage', 'Sauvetage'),
    ]),
    groupe('conduite', 'Conduite et spécialités techniques', [
        colonne('engin', 'Conduite des véhicules d’intervention', 'Conduite'),
        colonne('terrain', 'Conduite tout-terrain et franchissement', 'Tout-terrain'),
        colonne('pompe', 'Mise en œuvre des équipements hydrauliques', 'Hydraulique'),
    ]),
    groupe('encadrement', 'Encadrement et formation', [
        colonne('chef', 'Responsable d’équipe en intervention', 'Resp. équipe'),
        colonne('tuteur', 'Tutorat des nouveaux équipiers', 'Tutorat'),
    ]),
    groupe('sans-categorie', 'Sans catégorie', [colonne('radio', 'Utilisation des moyens radio', 'Radio')]),
];
const domaines = [
    groupe('personnel', 'Personnel', [
        colonne('consulter', 'Consulter la gestion des agents', 'Consulter'),
        colonne('modifier', 'Modifier les informations administratives des agents', 'Modifier'),
        colonne('desactiver', 'Désactiver un compte agent', 'Désactiver'),
    ]),
    groupe('qualifications', 'Qualifications', [
        colonne('lire-q', 'Consulter les qualifications', 'Consulter'),
        colonne('attribuer-q', 'Attribuer les qualifications', 'Attribuer'),
        colonne('dates-q', 'Modifier les dates de validité des qualifications', 'Dates'),
        colonne('retirer-q', 'Retirer les qualifications', 'Retirer'),
    ]),
    groupe('fonctions', 'Fonctions', [
        colonne('attribuer-f', 'Attribuer les fonctions', 'Attribuer'), colonne('retirer-f', 'Retirer les fonctions', 'Retirer'),
    ]),
    groupe('journal', 'Journal', [colonne('journal', 'Consulter le journal des actions', 'Journal')]),
    groupe('csv', 'CSV', [colonne('import-agents', 'Importer les agents', 'Import agents'), colonne('export-agents', 'Exporter les agents', 'Export agents')]),
];
const profils = [
    ['admin', 'Administrateurs diSPo', 'Admin. diSPo', 2, {reserve: true}],
    ['accueil', 'Accueil et accompagnement des nouveaux agents', 'Accueil', 4],
    ['coordination', 'Coordination administrative de proximité', 'Coordination', 3],
    ['formation', 'Coordination de la formation et suivi des recyclages', 'Formation', 6],
    ['personnel', 'Gestionnaire du personnel', 'Personnel', 8],
    ['qualification', 'Gestionnaire des qualifications du centre', 'Qualifications', 5],
    ['lecture', 'Lecture des référentiels du centre', 'Référentiels', 12],
    ['logistique', 'Logistique et équipements de protection', 'Logistique', 8],
    ['ancienne', 'Ancienne coordination des volontaires', 'Anc. coordination', 1, {archive: true}],
    ['archives', 'Ancien profil de suivi documentaire', 'Ancien suivi', 0, {archive: true}],
    ['support', 'Support technique protégé', 'Support', 1, {protege: true}],
    ['planning', 'Suivi du planning et des disponibilités', 'Planning', 7],
    ['journal', 'Suivi des actions administratives et du journal', 'Journal', 2],
    ['tutorat', 'Tutorat des équipiers', 'Tutorat', 4],
].map(([id, nom, court, nombre, options]) => ({...colonne(id, nom, court, options), nombre}));

export const definitions = {
    fonctions: {famille: 'terrain', groupes: [groupe('fonctions', '', fonctions)], pluriel: 'agents', element: 'Fonction'},
    qualifications: {famille: 'terrain', groupes: qualifications, pluriel: 'agents', element: 'Qualification', dates: true},
    profils: {famille: 'droits', groupes: [groupe('profils', 'Profils', profils)], pluriel: 'agents', element: 'Profil'},
    individuelles: {famille: 'droits', groupes: domaines, pluriel: 'agents', element: 'Habilitation', sources: true},
    gestion: {famille: 'droits', groupes: domaines, pluriel: 'profils', element: 'Habilitation', gestion: true},
};

export const grades = ['Sapeur', 'Caporal', 'Sergent', 'Adjudant-chef', 'Lieutenant'];
const personnes = [
    ['00042', 'Aubry de Saint-Clair-Les-Roches', 'Alexandre Jean-Baptiste'], ['00043', 'Aubry de Saint-Clair-Les-Roches', 'Alexandre Jean-Baptiste'],
    ['00105', 'Bérard', 'Maëlle'], ['00108', 'Berthelot', 'Noémie'], ['00109', 'Cazeneuve-Martinez', 'Anne-Sophie'],
    ['00110', 'Delaunay', 'Théo'], ['00111', 'Delcourt', 'Marianne'], ['00112', 'Descombes', 'Morgan'],
    ['00113', 'Dubreuil', 'Louis'], ['00114', 'Faure', 'Sarah'], ['00115', 'Fontaine', 'Jules'],
    ['00116', 'Giraud', 'Amel'], ['00117', 'Haddad', 'Inès'], ['00118', 'Lambert', 'Romain'],
    ['00119', 'Lefèvre', 'Yanis'], ['00120', 'Leroux', 'Lina'], ['00121', 'Lopes', 'Célia'],
    ['00122', 'Marchand', 'Robin'], ['00123', 'Meunier', 'Pascal'], ['00124', 'Moreau', 'Malo'],
    ['00125', 'Nguyen', 'Léa'], ['00126', 'Perrin', 'Alice'], ['00127', 'Ribeiro', 'Samira'],
    ['00128', 'Roy', 'Léo'], ['00129', 'Simon', 'Amina'], ['00130', 'Vidal', 'Nicolas'], ['00131', '', 'Camille'],
];
export const agents = personnes.map(([id, nom, prenom], index) => ({
    id, nom, prenom, grade: index % 8 === 6 ? '' : grades[index % grades.length],
    statut: index % 11 === 7 ? 'Désactivé' : index % 8 === 6 ? 'En attente' : 'Actif',
    fonctions: fonctions.filter((_, n) => (index + n * 2) % 5 < 2).map((f) => f.id),
    technique: index === 4, prive: index === 5, moi: index === 3,
    homonyme: index < 2, court: nom ? prenom.split(/[- ]/)[0] + ' ' + nom.split(/[- ]/)[0] : prenom,
}));
profils.forEach((profil, index) => { profil.repere = 'P' + String(index + 1).padStart(2, '0'); });

export const etats = {
    absente: {libelle: 'Non attribuée', court: 'Abs.', icone: 'circle-minus', code: 'non_attribuee'},
    fonction: {libelle: 'Attribuée', court: 'Attr.', icone: 'check', code: 'valide'},
    fonctionArchive: {libelle: 'Attribuée (archivée)', court: 'Arch.', icone: 'archive', code: 'archivee'},
    valide: {libelle: 'Valide', court: 'Valide', icone: 'check', code: 'valide'},
    proche: {libelle: 'Expire bientôt', court: 'Bientôt', icone: 'triangle-alert', code: 'expiration_proche'},
    expiree: {libelle: 'Expirée', court: 'Expirée', icone: 'triangle-alert', code: 'expiree'},
    future: {libelle: 'Validité future', court: 'Future', icone: 'clock-3', code: 'future'},
    archivee: {libelle: 'Archivée', court: 'Arch.', icone: 'archive', code: 'archivee'},
    attribue: {libelle: 'Attribué', court: 'Attr.', symbole: '✓', code: 'present'},
    direct: {libelle: 'Droit direct', court: 'Direct', symbole: '✓', code: 'present'},
    absent: {libelle: 'Absent', court: 'Abs.', symbole: '–', code: 'absent'},
    sansDirect: {libelle: 'Sans droit direct', court: 'Sans dir.', symbole: '–', code: 'absent'},
    attribution: {libelle: 'Attribution prévue', court: 'Ajout', symbole: '✓', code: 'attribution'},
    retrait: {libelle: 'Retrait prévu', court: 'Retrait', symbole: '×', code: 'retrait'},
    modification: {libelle: 'Dates à modifier', court: 'Dates', symbole: '◷', code: 'modification'},
    obsolete: {libelle: 'Modification obsolète', court: 'Conflit', symbole: '!', code: 'obsolete'},
};

export function nomLigne(ligne) {
    return [ligne.nom, ligne.prenom].filter(Boolean).join(' ');
}

const groupesEssai = ['Appui aux équipes', 'Coordination de proximité', 'Suivi et formation',
    'Documentation et qualité', 'Matériels et moyens', 'Organisation du centre', 'Continuité d’activité'];
const sujetsEssai = ['Accompagnement', 'Préparation', 'Vérification', 'Suivi', 'Coordination', 'Appui', 'Mise à jour'];
const detailsEssai = ['des équipes de proximité', 'des matériels partagés', 'des documents de référence',
    'des parcours de formation continue et des recyclages', 'des ressources du centre', 'des activités de soutien'];

export function lireCatalogue(mode, taille = 'reference', evolution = 'initial') {
    const definition = definitions[mode];
    const groupes = definition.groupes.map((g) => ({...g, colonnes: [...g.colonnes]}));
    const ajout = (id, nom, court) => colonne(id, nom, court);
    const total = groupes.reduce((n, g) => n + g.colonnes.length, 0);
    for (let n = 0; n < Number(taille) - total; n++) {
        const domaine = Math.floor(n / 10);
        const sujet = sujetsEssai[n % sujetsEssai.length];
        const court = definition.famille === 'droits' ? (mode === 'profils' ? 'Profil' : 'Droit') : sujet;
        const libelle = `${definition.element} d’essai ${n + 1} · ${sujet} ${detailsEssai[n % detailsEssai.length]}`;
        if (mode === 'fonctions' || mode === 'profils') groupes[0].colonnes.push(ajout(`essai-${n + 1}`, libelle, `${court} ${n + 1}`));
        else {
            if (n % 10 === 0) groupes.push(groupe(`domaine-essai-${domaine + 1}`,
                `${groupesEssai[domaine % groupesEssai.length]} · ${domaine + 1}`, []));
            groupes.at(-1).colonnes.push(ajout(`essai-${n + 1}`, libelle, `${court} ${n + 1}`));
        }
    }
    const archivesSupplementaires = [];
    if (evolution === 'evolue') {
        const cible = groupes.find((g) => g.colonnes.some((c) => c.id === 'essai-1')) ?? groupes[0];
        const [premiere, deuxieme, troisieme] = cible.colonnes;
        // Dans les familles à groupe unique, préserver la colonne Administrateurs.
        const renommer = cible.colonnes.find((c) => c.id === 'essai-1') ?? (premiere.reserve ? deuxieme : premiere);
        const enlever = cible.colonnes.find((c) => c.id === 'essai-2') ?? (premiere.reserve ? troisieme : deuxieme);
        const archiver = cible.colonnes.find((c) => c.id === 'essai-3') ?? (premiere.reserve ? cible.colonnes[3] : troisieme);
        cible.colonnes = cible.colonnes.filter((c) => c !== enlever && (!definition.dates || c !== archiver)).map((c) => {
            if (c === renommer) return {...c, nom: `${c.nom} · nouveau libellé`};
            if (c === archiver && ['fonctions', 'profils'].includes(mode)) return {...c, archive: true};
            return c;
        });
        if (definition.dates) archivesSupplementaires.push({nom: archiver.nom, categorie: cible.nom, groupe: cible.id, debut: '2021-01-01', fin: '2025-01-01'});
        if (mode === 'fonctions' || mode === 'profils') cible.colonnes.push(ajout('nouvelle-2027', `Nouveau catalogue · ${definition.element} de liaison`, 'Liaison'));
        else groupes.push(groupe('liaison-2027', 'Liaison et nouveaux référentiels', [
            ajout('nouvelle-2027', `Nouveau catalogue · ${definition.element} de liaison`, 'Liaison'),
        ]));
    }
    const lignes = definition.gestion ? profils : definition.famille === 'droits' ? agents.filter((a) => !a.technique) : agents;
    return {definition, groupes, lignes, colonnes: groupes.flatMap((g) => g.colonnes), archivesSupplementaires};
}

export function ligneSelectionnable(mode, ligne) {
    if (definitions[mode].gestion) return !ligne.reserve;
    if (mode === 'qualifications') return !ligne.technique && !ligne.prive;
    return !ligne.technique;
}

export function validite(debut, fin) {
    if (debut && debut > dateReference) return 'future';
    if (fin && fin < dateReference) return 'expiree';
    if (fin && fin <= '2027-01-12') return 'proche';
    return 'valide';
}

export function celluleInitiale(mode, ligne, col, jeu, catalogue = catalogues[mode]) {
    const {definition, lignes} = catalogue;
    const ligneId = lignes.indexOf(ligne);
    // Les modifications de catalogue n'affectent pas l'état des autres colonnes.
    const base = catalogues[mode].colonnes.findIndex((c) => c.id === col.id);
    const colId = base >= 0 ? base : Array.from(col.id).reduce((n, lettre) => n * 31 + lettre.charCodeAt(0), 0) >>> 0;
    const indice = ligneId + colId * 3;
    let presente = indice % 7 < 3;
    let etat;
    let debut = '';
    let fin = '';
    let sources = [];
    let modifiable = ligneSelectionnable(mode, ligne);
    if (mode === 'fonctions') {
        presente = ligne.fonctions.includes(col.id) || (col.id.startsWith('essai-') && indice % 7 < 2);
        modifiable &&= (presente || !col.archive) && (jeu !== 'delegation' || !presente);
        etat = presente ? (col.archive ? 'fonctionArchive' : 'fonction') : 'absente';
    } else if (definition.dates) {
        presente = indice % 8 < 6;
        debut = presente ? ['2025-01-01', '2026-02-01', '2025-12-22', '2025-01-01', '2027-01-10', ''][indice % 8] : '';
        fin = presente ? ['2027-05-01', '2026-12-24', '2026-11-21', '2027-12-31', '', ''][indice % 8] : '';
        etat = presente ? validite(debut, fin) : 'absente';
        modifiable &&= jeu !== 'delegation' || !presente;
    } else if (mode === 'profils') {
        if (col.reserve) presente = ligne.id === '00108' || ligne.id === '00109';
        if (col.archive) presente = ligne.id === '00042' && col.id === 'ancienne';
        modifiable &&= !col.protege && (!col.archive || presente);
        etat = presente ? 'attribue' : 'absent';
    } else if (definition.sources) {
        presente = indice % 6 < 2;
        if (indice % 6 === 0 || indice % 6 === 2) sources = ['Gestionnaire du personnel', 'Coordination administrative de proximité'];
        else if (indice % 6 === 3) sources = ['Gestionnaire des qualifications du centre'];
        etat = presente ? 'direct' : sources.length ? 'sansDirect' : 'absent';
    } else {
        presente = ligne.reserve || (ligneId >= 0 && presente);
        modifiable &&= !ligne.archive && !ligne.protege;
        etat = presente ? 'attribue' : 'absent';
    }
    const datesModifiables = definition.dates && ligneSelectionnable(mode, ligne) && jeu !== 'delegation';
    return {presente, etat, debut, fin, sources, modifiable, datesModifiables};
}

export const catalogues = Object.fromEntries(Object.keys(scenarios).map((mode) => [mode, lireCatalogue(mode)]));
export const archives = [
    {nom: 'Ancienne conduite en terrain difficile', categorie: 'Conduite', groupe: 'conduite', debut: '2021-04-04', fin: '2024-04-04'},
    {nom: 'Formation premiers secours (ancien catalogue)', categorie: 'Intervention', groupe: 'intervention', debut: '2020-03-07'},
    {nom: 'Mise en œuvre des matériels de reconnaissance et de sauvetage (ancien référentiel)',
        categorie: 'Intervention', groupe: 'intervention', debut: '2019-10-12', fin: '2023-10-11'},
    {nom: 'Ancienne coordination de la formation et du tutorat des nouveaux équipiers',
        categorie: 'Encadrement', groupe: 'encadrement', debut: '2017-01-15', fin: '2021-12-31'},
    {nom: 'Conduite et contrôle des équipements hydrauliques de première génération',
        categorie: 'Conduite', groupe: 'conduite', fin: '2022-05-04'},
];

export function lotExemple(mode, jeu, catalogue = catalogues[mode]) {
    if (!['lot', 'conflit'].includes(jeu)) return [];
    const {lignes, colonnes, definition} = catalogue;
    const lot = [];
    for (const [index, ligne] of lignes.slice(0, 7).entries()) {
        const col = colonnes.find((entree, n) => n >= index % 3 && celluleInitiale(mode, ligne, entree, jeu, catalogue).modifiable);
        if (!col) continue;
        const cellule = celluleInitiale(mode, ligne, col, jeu, catalogue);
        const dates = definition.dates && cellule.presente && index % 2 === 0;
        lot.push({ligne: ligne.id, colonne: col.id,
            action: dates ? 'modification' : cellule.presente ? 'retrait' : 'attribution',
            debut: dates ? '2026-01-01' : '', fin: dates ? '2027-06-30' : '',
            obsolete: jeu === 'conflit' && lot.length === 0});
        if (lot.length === 3) break;
    }
    return lot;
}
