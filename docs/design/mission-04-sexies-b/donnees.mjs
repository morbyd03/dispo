const JOUR_MS = 86400000;
export const JOUR = 1440;
export const maintenant = new Date();
export const aujourd = Date.UTC(maintenant.getFullYear(), maintenant.getMonth(), maintenant.getDate()) / JOUR_MS;
export const minuteActuelle = maintenant.getHours() * 60 + maintenant.getMinutes();
export const borne = aujourd * JOUR + minuteActuelle;
export const date = jour => new Date(jour * JOUR_MS);
export const lundi = jour => jour - (date(jour).getUTCDay() + 6) % 7;
export const jours = (debut, nombre = 7) => Array.from({length: nombre}, (_, i) => debut + i);
export const finDeSemaine = jour => jour - lundi(jour) >= 5;
export const isoDate = jour => date(jour).toISOString().slice(0, 10);
export const lireDate = valeur => valeur ? Date.parse(valeur + 'T00:00:00Z') / JOUR_MS : NaN;
export const formatDate = (jour, options) => new Intl.DateTimeFormat('fr-FR', {...options, timeZone: 'UTC'}).format(date(jour));
export const dateLongue = jour => formatDate(jour, {weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'});
export const dateCourte = jour => formatDate(jour, {day: 'numeric', month: 'short'});
export const mois = jour => formatDate(jour, {month: 'long', year: 'numeric'});
export const heure = minutes => String(Math.floor(minutes / 60)).padStart(2, '0') + ':' + String(minutes % 60).padStart(2, '0');
export const lireHeure = (texte, fin = false) => {
  const normalisee = texte.trim().replace(/^(\d{1,2})(\d{2})$/, '$1:$2');
  const match = /^(\d{1,2}):([0-5]\d)$/.exec(normalisee);
  if (!match) return NaN;
  const h = Number(match[1]);
  const m = Number(match[2]);
  return h < 24 || (fin && h === 24 && m === 0) ? h * 60 + m : NaN;
};
export function semaineISO(jour) {
  const jeudi = lundi(jour) + 3;
  const an = date(jeudi).getUTCFullYear();
  const premierJeudi = lundi(Date.UTC(an, 0, 4) / JOUR_MS) + 3;
  return {numero: Math.floor((jeudi - premierJeudi) / 7) + 1, an};
}
export function decalageMois(jour, pas) {
  const d = date(jour);
  const an = d.getUTCFullYear();
  const m = d.getUTCMonth() + pas;
  const max = new Date(Date.UTC(an, m + 1, 0)).getUTCDate();
  return Date.UTC(an, m, Math.min(d.getUTCDate(), max)) / JOUR_MS;
}
export function joursMois(jour) {
  const d = date(jour);
  const an = d.getUTCFullYear();
  const m = d.getUTCMonth();
  return jours(Date.UTC(an, m, 1) / JOUR_MS, new Date(Date.UTC(an, m + 1, 0)).getUTCDate());
}

export const statuts = [
  {code: 'A1', nom: 'Au centre', fond: '#16704d', texte: '#fff', mobilisable: true},
  {code: 'A2', nom: 'À proximité', fond: '#a3dfbd', texte: '#163a2c', mobilisable: true},
  {code: 'D1', nom: 'Disponible à distance', fond: '#255ca8', texte: '#fff', mobilisable: true},
  {code: 'D2', nom: 'Disponible sur appel', fond: '#add4f6', texte: '#173a59', mobilisable: true},
  {code: 'CONV', nom: 'Convention', fond: '#f4bd81', texte: '#522b05', mobilisable: true},
  {code: 'INDISPO', nom: 'Indisponible', fond: '#b8c2cd', texte: '#263440', mobilisable: false},
  {code: 'D0', nom: 'Ancien statut', fond: '#d3b9e8', texte: '#39284a', mobilisable: false, archive: true},
];
export const grades = ['Sapeur', 'Caporal', 'Sergent', 'Adjudant', 'Lieutenant'];
export const fonctions = ['Équipier', 'Conducteur', 'Référent', 'Chef de garde'];
export const qualifications = ['Secours à personne', 'Conduite', 'Appareil respiratoire', 'Formateur'];
export const moi = '00127';

export function agentsInitiaux() {
  const lignes = [
    [moi, 'Camille', 'Martin', 2, 1, [0, 1]],
    ['00042', 'Élodie', 'Bernard', 3, 3, [0, 1, 2]],
    ['00218', 'Nassim', 'Delaunay', 0, 0, [0]],
    ['00073', 'Léa', 'Garnier', 1, 0, [0, 2]],
    ['00304', 'Yanis', 'Leroy', 2, 2, [0, 3]],
    ['00165', 'Anaïs', 'Moreau', 1, 1, [1]],
    ['00271', 'Hugo', 'Petit', 3, 3, [0, 1, 2]],
    ['00089', 'Chloé', 'Robert', 0, 0, [0]],
    ['00132', 'Sacha', 'Roux', 4, 3, [0, 3]],
    ['00403', 'Inès', 'Vincent', 1, 0, [0, 2]],
    ['00507', 'Noé', 'Vidal', 0, 0, [], true],
  ];
  return lignes.map(([id, prenom, nom, grade, fonction, qualifs, inactif], index) => ({
    id, prenom, nom, grade, fonction, inactif: Boolean(inactif),
    email: prenom.toLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu, '') + '.' + nom.toLowerCase() + '@exemple.invalid',
    telephone: '+1 202 555 01' + String(index).padStart(2, '0'),
    qualifs: qualifs.map(q => ({
      id: q,
      debut: q === 3 && index === 4 ? aujourd + 7 : q === 1 ? aujourd - 90 : null,
      fin: q === 2 ? aujourd - 1 : q === 1 ? aujourd + (index === 0 ? 14 : 65 + index) : null,
    })),
  }));
}

export const creneau = (agent, jour, debut, fin, code) => ({agent, jour, debut, fin, code});
export function creneauxInitiaux(agents) {
  const resultat = [];
  for (const [i, agent] of agents.entries()) {
    for (const jour of jours(aujourd - 17, 38)) {
      const n = (jour - aujourd + 35 + i * 3) % 7;
      if (agent.id === moi && jour === aujourd + 1) {
        resultat.push(creneau(moi, jour, 480, 1080, 'A1'));
      } else if (n !== 5) {
        const debut = [360, 480, 540, 0, 720, 0, 1080][n];
        const fin = [720, 1080, 780, 360, 1020, 0, 1440][n];
        const code = jour < aujourd && i === 1 && n === 3 ? 'D0' : statuts[(n + i) % 6].code;
        resultat.push(creneau(agent.id, jour, debut, fin, code));
        if (n === 1 && agent.id !== moi) resultat.push(creneau(agent.id, jour, 1207, 1214, 'D2'));
      }
    }
  }
  return resultat;
}

export const demandesInitiales = () => [
  {id: 1, agent: '00042', type: 'Qualification', avant: 'Conduite · validité actuelle', apres: 'Prolongation de la validité', etat: 'En attente', date: aujourd - 3},
  {id: 2, agent: '00165', type: 'Fonction', avant: 'Conducteur', apres: 'Équipier', etat: 'En attente', date: aujourd - 1},
  {id: 3, agent: moi, type: 'Grade', avant: 'Sergent', apres: 'Adjudant', etat: 'En attente', date: aujourd - 2},
  {id: 4, agent: moi, type: 'Fonction', avant: 'Équipier', apres: 'Conducteur', etat: 'Acceptée', date: aujourd - 11},
];

export const journalInitial = () => [
  {jour: aujourd, heure: '09:42', categorie: 'Demandes', action: 'Demande de qualification déposée', agent: 'Élodie Bernard', auteur: 'Élodie Bernard', resultat: 'En attente'},
  {jour: aujourd - 1, heure: '16:18', categorie: 'Fonctions', action: 'Fonction attribuée', agent: 'Camille Martin', auteur: 'Hugo Petit', resultat: 'Acceptée'},
  {jour: aujourd - 2, heure: '14:05', categorie: 'Qualifications', action: 'Date de validité modifiée', agent: 'Anaïs Moreau', auteur: 'Yanis Leroy', resultat: 'Enregistrée'},
  {jour: aujourd - 3, heure: '10:50', categorie: 'Demandes', action: 'Demande de grade refusée', agent: 'Nassim Delaunay', auteur: 'Hugo Petit', resultat: 'Refusée'},
];
