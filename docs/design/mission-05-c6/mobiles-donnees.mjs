// Données fictives de l'espace 03. La semaine du 14 au 20 décembre 2026 reprend celle
// des espaces 01 et 02 ; les autres journées sont dérivées de ses sept profils.
import {heure, semaine, statuts} from './frises-donnees.mjs';

export {heure, statuts};
export const fuseau = 'Europe/Paris';
export const aujourdhui = '2026-12-16';
export const maintenant = 637;
export const dateSelectionnee = '2026-12-17';
export const agents = [
    {id: 'moi', nom: 'BERNARD Hugo', matricule: '00017', court: 'Moi'},
    {id: 'martin', nom: 'MARTIN Léa', matricule: '00042', court: 'MARTIN L.'},
    {id: 'petit', nom: 'PETIT Inès', matricule: '00108', court: 'PETIT I.'},
    {id: 'roux', nom: 'ROUX Karim', matricule: '00231', court: 'ROUX K.'},
];

const JOUR = 86_400_000;
const reference = semaine('lecture');
const automne = semaine('hiver').jours[6];
const printemps = semaine('ete').jours[6];
const profils = reference.jours.map((jour) => jour.segments);
const lundiReference = Date.parse('2026-12-14T00:00:00Z');

export const utc = (iso) => new Date(`${iso}T00:00:00Z`);
export const iso = (date) => date.toISOString().slice(0, 10);
export const decaler = (jourIso, pas) => iso(new Date(utc(jourIso).getTime() + pas * JOUR));
export const lundi = (jourIso) => decaler(jourIso, -((utc(jourIso).getUTCDay() + 6) % 7));
export const ecartJours = (a, b) => Math.round((utc(b) - utc(a)) / JOUR);

// Créneaux d'une journée, en minutes de l'axe civil. Les journées de changement
// d'heure portent leur zone et le niveau de chaque fragment de l'heure répétée.
export function journee(jourIso, agent = 'moi') {
    if (agent === 'moi' || agent === 'martin') {
        if (jourIso === '2026-10-25') return {segments: automne.segments, zone: automne.zone, heures: automne.heures};
        if (jourIso === '2026-03-29') return {segments: printemps.segments, zone: printemps.zone, heures: printemps.heures};
    }
    const rang = ecartJours('2026-12-14', jourIso);
    const decalageAgent = agents.findIndex((item) => item.id === agent);
    const semaineReference = rang >= 0 && rang < 7 && agent === 'moi';
    const profil = semaineReference ? rang : (((rang % 7 + 7) * 3 + Math.floor(rang / 7) * 2 + decalageAgent * 5) % 7 + 7) % 7;
    return {segments: profils[profil].map((segment, index) => ({...segment, id: `${jourIso}-${index}`})), heures: 24};
}

export function semaineISO(jourIso) {
    const jeudi = utc(decaler(lundi(jourIso), 3));
    const premier = Date.UTC(jeudi.getUTCFullYear(), 0, 4);
    const lundiPremier = premier - ((new Date(premier).getUTCDay() + 6) % 7) * JOUR;
    return {numero: 1 + Math.round((jeudi - lundiPremier) / JOUR / 7), annee: jeudi.getUTCFullYear()};
}

// Heures civiles d'une date dans le fuseau de l'installation. Une heure répétée
// apparaît deux fois (occurrences 1 et 2) ; une heure sautée est marquée inexistante.
const lecteur = new Intl.DateTimeFormat('en-CA', {timeZone: fuseau, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', hourCycle: 'h23', timeZoneName: 'shortOffset'});
const decalages = new Map();
export function heuresCiviles(jourIso) {
    if (decalages.has(jourIso)) return decalages.get(jourIso);
    const passages = [];
    for (let instant = utc(jourIso).getTime() - 4 * 3_600_000; instant < utc(jourIso).getTime() + 30 * 3_600_000; instant += 900_000) {
        const parties = Object.fromEntries(lecteur.formatToParts(instant).map(({type, value}) => [type, value]));
        if (`${parties.year}-${parties.month}-${parties.day}` !== jourIso) continue;
        const h = Number(parties.hour);
        const decalage = parties.timeZoneName.replace('GMT', 'UTC');
        const dernier = passages.at(-1);
        if (dernier?.h === h && dernier.decalage === decalage) continue;
        passages.push({h, decalage});
    }
    const heures = [];
    for (let h = 0; h < 24; h++) {
        const occurrences = passages.filter((passage) => passage.h === h);
        if (!occurrences.length) heures.push({h, inexistante: true});
        else if (occurrences.length === 1) heures.push({h, decalage: occurrences[0].decalage});
        else occurrences.forEach(({decalage}, index) => heures.push({h, occurrence: index + 1, decalage}));
    }
    decalages.set(jourIso, heures);
    return heures;
}

export const formatHeure = (minutes) => minutes === 1440 ? '24:00' : heure(minutes);
export const lundiSemaineReference = iso(new Date(lundiReference));
