import {JOUR, creneau} from './donnees.mjs';

export const debutAbsolu = plage => plage.jour * JOUR + plage.debut;
export const finAbsolue = plage => plage.jour * JOUR + plage.fin;
export const dansPeriode = (plages, ids, premier, dernier) =>
  plages.filter(item => ids.includes(item.agent) && item.jour >= premier && item.jour <= dernier);
export const plageIdentique = (a, b) => a && b && a.agent === b.agent && a.jour === b.jour &&
  a.debut === b.debut && a.fin === b.fin && a.code === b.code;

function deplacerBornes(plage, debut, fin) {
  return {...plage, debut: debut - plage.jour * JOUR, fin: fin - plage.jour * JOUR};
}
function soustraire(plage, debut, fin) {
  const a = debutAbsolu(plage);
  const b = finAbsolue(plage);
  if (a >= fin || b <= debut) return [plage];
  const reste = [];
  if (a < debut) reste.push(deplacerBornes(plage, a, debut));
  if (b > fin) reste.push(deplacerBornes(plage, fin, b));
  return reste;
}
export function decouper(agent, debut, fin, code) {
  const morceaux = [];
  for (let curseur = debut; curseur < fin;) {
    const jour = Math.floor(curseur / JOUR);
    const borne = Math.min(fin, (jour + 1) * JOUR);
    morceaux.push(creneau(agent, jour, curseur - jour * JOUR, borne - jour * JOUR, code));
    curseur = borne;
  }
  return morceaux;
}
export function fusionner(plages) {
  const resultat = [];
  const triees = [...plages].sort((a, b) => a.agent.localeCompare(b.agent) || debutAbsolu(a) - debutAbsolu(b));
  for (const item of triees) {
    const derniere = resultat.at(-1);
    if (derniere?.agent === item.agent && derniere.jour === item.jour && derniere.code === item.code && derniere.fin === item.debut) {
      derniere.fin = item.fin;
    } else {
      resultat.push({...item});
    }
  }
  return resultat;
}
export function projeter(plages, agent, debut, fin, code, initiale, borne) {
  const impactees = plages.filter(item => item.agent === agent &&
    debutAbsolu(item) < fin && finAbsolue(item) > debut && !plageIdentique(item, initiale));
  const prochaine = plages.flatMap(item => {
    if (item.agent !== agent) return [item];
    if (code === initiale?.code && plageIdentique(item, initiale)) {
      return soustraire(item, Math.max(borne, debutAbsolu(item)), finAbsolue(item));
    }
    return soustraire(item, debut, fin);
  });
  return {impactees, apres: fusionner([...prochaine, ...decouper(agent, debut, fin, code)])};
}
export function retirer(plages, agent, intervalles, borne) {
  return plages.flatMap(item => {
    if (item.agent !== agent) return [item];
    return intervalles.reduce((reste, [debut, fin]) => reste.flatMap(plage =>
      fin > Math.max(borne, debut) ? soustraire(plage, Math.max(borne, debut), fin) : [plage]), [item]);
  });
}
export function projectionCopie(plages, agent, sources, ancres) {
  const base = Math.min(...sources);
  const remplacement = new Map();
  for (const ancre of ancres) {
    for (const source of sources) {
      const destination = ancre + source - base;
      if (remplacement.has(destination)) return null;
      remplacement.set(destination, plages.filter(item => item.agent === agent && item.jour === source)
        .map(item => ({...item, jour: destination})));
    }
  }
  return remplacement;
}
