export const statuts = {
    DISP: {titre: 'Disponible', couleur: '#146343', texte: '#fff'},
    RENF: {titre: 'Renfort', couleur: '#215992', texte: '#fff'},
    AST: {titre: 'Astreinte fictive', couleur: '#d3a449', texte: '#000'},
    IND: {titre: 'Indisponible', couleur: '#808080', texte: '#000'},
};

const minute = 60_000;
const jour = 1440 * minute;
const usuelle = [
    [],
    [[0, 1440, 'DISP']],
    [[360, 540, 'AST'], [660, 840, 'DISP'], [840, 960, 'DISP'], [1140, 1200, 'RENF']],
    [[0, 360, 'IND'], [510, 990, 'DISP'], [1050, 1070, 'RENF'], [1140, 1350, 'AST']],
    [[420, 540, 'RENF'], [690, 870, 'DISP'], [990, 1170, 'IND']],
    [[360, 1080, 'DISP']],
    [[540, 1020, 'AST']],
];

// Instants Europe/Paris de la transition, exprimés en UTC. Les bandes
// sont les portions utiles de l'axe civil de 00:00 à 24:00.
const transitions = {
    ete: {
        lundi: '2026-03-23',
        bornes: ['2026-03-28T23:00:00Z', '2026-03-29T22:00:00Z'],
        bandes: [[0, 120, 60], [180, 1440, 120]],
        segments: [['2026-03-29T00:30:00Z', '2026-03-29T01:30:00Z', 'DISP'],
            ['2026-03-29T01:30:00Z', '2026-03-29T04:00:00Z', 'IND'],
            ['2026-03-29T06:00:00Z', '2026-03-29T13:00:00Z', 'RENF']],
        zone: {type: 'saut', debut: 120, fin: 180, titre: 'Heure inexistante'},
    },
    hiver: {
        lundi: '2026-10-19',
        bornes: ['2026-10-24T22:00:00Z', '2026-10-25T23:00:00Z'],
        bandes: [[0, 120, 120], [120, 180, 120, 1], [120, 180, 60, 2], [180, 1440, 60]],
        segments: [['2026-10-25T00:05:00Z', '2026-10-25T00:55:00Z', 'DISP'],
            ['2026-10-25T01:05:00Z', '2026-10-25T01:55:00Z', 'IND'],
            ['2026-10-25T02:00:00Z', '2026-10-25T05:30:00Z', 'RENF']],
        zone: {type: 'repetition', debut: 120, fin: 180, titre: 'Heure répétée'},
    },
};

function projeterTransition(transition, date) {
    const minuitCivil = Date.parse(`${date}T00:00:00Z`);
    return transition.segments.flatMap(([isoDebut, isoFin, statut], index) => {
        const debut = Date.parse(isoDebut);
        const fin = Date.parse(isoFin);
        return transition.bandes.flatMap(([gauche, droite, decalage, niveau], bande) => {
            const premier = Math.max(debut, minuitCivil + (gauche - decalage) * minute);
            const dernier = Math.min(fin, minuitCivil + (droite - decalage) * minute);
            if (dernier <= premier) return [];
            return [{id: `6-${index}-${bande}`, statut, niveau, decalage,
                debut: (premier - minuitCivil) / minute + decalage,
                fin: (dernier - minuitCivil) / minute + decalage,
                debutUTC: new Date(premier).toISOString(), finUTC: new Date(dernier).toISOString(),
                duree: (dernier - premier) / minute}];
        });
    });
}

export function semaine(scenario) {
    const transition = transitions[scenario];
    const lundi = Date.parse(`${transition?.lundi ?? '2026-12-14'}T00:00:00Z`);
    const jours = usuelle.map((plages, index) => {
        const date = new Date(lundi + index * jour).toISOString().slice(0, 10);
        const segments = plages.map(([debut, fin, statut], position) => {
            const provisoire = scenario === 'provisoire' && index === 3 && position === 1;
            return {id: `${index}-${position}`, debut, fin: fin + (provisoire ? 45 : 0), statut, provisoire};
        });
        if (transition && index === 6) {
            const [debut, fin] = transition.bornes.map(Date.parse);
            return {date, heures: (fin - debut) / 3_600_000, zone: transition.zone, segments: projeterTransition(transition, date)};
        }
        return {date, heures: 24, segments, conflit: scenario === 'conflit' && index === 4};
    });
    return {jours, courant: transition ? 5 : 2, maintenant: transition ? 615 : 637,
        jourSelectionne: transition ? 6 : 3, segmentSelectionne: transition ? jours[6].segments[0].id : '3-1'};
}

export const heure = (minutes) => `${String(Math.floor(minutes / 60)).padStart(2, '0')}:${String(minutes % 60).padStart(2, '0')}`;

export function heureComplete(segment) {
    const plage = `${heure(segment.debut)}–${heure(segment.fin)}`;
    if (segment.decalage === undefined) return plage;
    return `${plage} · ${segment.niveau ? `${segment.niveau}${segment.niveau === 1 ? 'ʳᵉ' : 'ᵉ'} occurrence · ` : ''}UTC+0${segment.decalage / 60}:00`;
}
