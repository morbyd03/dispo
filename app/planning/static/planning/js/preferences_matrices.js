"use strict";

// Préférences d'une matrice : un état, une révision et une file d'écritures,
// communs à l'ordre et à l'affichage. Ce module ne touche pas à la page.

function deplacerMatrice(ordre, groupe, colonne, cible) {
    const source = colonne === null ? ordre : ordre.find(([cle]) => cle === groupe)?.[1];
    if (!source) return null;
    const identifiant = element => colonne === null ? element[0] : element;
    const depart = source.findIndex(element => identifiant(element) === (colonne ?? groupe));
    const arrivee = source.findIndex(element => identifiant(element) === cible);
    if (depart < 0 || arrivee < 0 || arrivee === depart) return null;
    source.splice(arrivee, 0, ...source.splice(depart, 1));
    // Le voisin suffit à rejouer ce déplacement sur un ordre plus récent.
    return {type: "deplacement", groupe, colonne, voisin: cible, apres: depart < arrivee};
}

function rejouerDeplacement(ordre, {groupe, colonne, voisin, apres}) {
    const source = colonne === null ? ordre : ordre.find(([cle]) => cle === groupe)?.[1];
    if (!source) return false;
    const identifiant = element => colonne === null ? element[0] : element;
    const depart = source.findIndex(element => identifiant(element) === (colonne ?? groupe));
    if (depart < 0 || !source.some(element => identifiant(element) === voisin)) return false;
    const [element] = source.splice(depart, 1);
    source.splice(source.findIndex(autre => identifiant(autre) === voisin) + (apres ? 1 : 0), 0, element);
    return true;
}

const CHOIX_AFFICHAGE = ["commandes", "presentation"];
const RUBRIQUES_AFFICHAGE = ["visibilite", "largeurs"];

function appliquerReglage(affichage, changement) {
    for (const cle of CHOIX_AFFICHAGE) {
        if (cle in changement) affichage[cle] = changement[cle] ?? "auto";
    }
    for (const rubrique of RUBRIQUES_AFFICHAGE) {
        if (!(rubrique in changement)) continue;
        const valeurs = changement[rubrique] === null ? {} : {...affichage[rubrique], ...changement[rubrique]};
        affichage[rubrique] = Object.fromEntries(Object.entries(valeurs).filter(([, valeur]) => valeur !== null));
    }
}

// Réunit deux réglages en une écriture, sauf si le second suit un rétablissement complet.
function reunirReglages(premier, second) {
    const resultat = {...premier, ...second};
    for (const rubrique of RUBRIQUES_AFFICHAGE) {
        if (!premier[rubrique] || !second[rubrique]) {
            if (premier[rubrique] === null && second[rubrique]) return null;
            continue;
        }
        resultat[rubrique] = {...premier[rubrique], ...second[rubrique]};
    }
    return resultat;
}

function creerPreferencesMatrice({url, jeton, signaler, initial, requete = (...options) => fetch(...options)}) {
    let enregistre = initial;
    let file = [];
    let occupe = false;
    let generation = 0;

    const concerneOrdre = changement => changement.type !== "affichage";

    function etat() {
        if (!enregistre) return {ordre: [], affichage: {visibilite: {}, largeurs: {}}, identification: {}};
        const courant = structuredClone(enregistre);
        for (const changement of file) {
            if (changement.type === "deplacement") rejouerDeplacement(courant.ordre, changement);
            if (changement.type === "affichage") appliquerReglage(courant.affichage, changement.reglage);
        }
        return courant;
    }

    async function lire() {
        const reponse = await requete(url, {cache: "no-store"});
        if (!reponse.ok) throw new Error();
        const recu = await reponse.json();
        if (typeof recu.revision !== "string") throw new Error();
        return recu;
    }

    async function charger(explicite = false) {
        if (occupe || (file.length && !explicite)) return;
        const numero = ++generation;
        try {
            const recu = await lire();
            if (numero !== generation || occupe) return;
            enregistre = recu;
            file = [];
            signaler({code: "lu", explicite});
        } catch {
            if (numero === generation) signaler({code: "lecture-impossible", explicite});
        }
    }

    // Les changements consécutifs de même nature partent ensemble.
    function prochaineEcriture() {
        const premier = file[0];
        if (premier.type === "officiel") return {nombre: 1, ordre: true, restauration: true, corps: {ordre: []}};
        if (premier.type === "deplacement") {
            const ordre = structuredClone(enregistre.ordre);
            let nombre = 0;
            while (file[nombre]?.type === "deplacement") rejouerDeplacement(ordre, file[nombre++]);
            return {nombre, ordre: true, corps: {ordre}};
        }
        let affichage = premier.reglage;
        let nombre = 1;
        while (file[nombre]?.type === "affichage") {
            const reuni = reunirReglages(affichage, file[nombre].reglage);
            if (!reuni) break;
            affichage = reuni;
            nombre++;
        }
        return {nombre, ordre: false, corps: {affichage}};
    }

    // Un changement dont la colonne a disparu ou n'est plus autorisée est abandonné.
    function retirerDisparus() {
        const colonnes = new Set([...enregistre.ordre.flatMap(([, ids]) => ids),
            ...Object.keys(enregistre.identification), "identite"]);
        let abandons = 0;
        file = file.flatMap(changement => {
            if (changement.type === "deplacement") {
                if (rejouerDeplacement(structuredClone(enregistre.ordre), changement)) return [changement];
                abandons++;
                return [];
            }
            if (changement.type !== "affichage") return [changement];
            const reglage = {...changement.reglage};
            for (const rubrique of RUBRIQUES_AFFICHAGE) {
                if (!reglage[rubrique]) continue;
                const valeurs = Object.entries(reglage[rubrique]);
                const gardees = valeurs.filter(([id]) => colonnes.has(id));
                abandons += valeurs.length - gardees.length;
                if (gardees.length) reglage[rubrique] = Object.fromEntries(gardees);
                else delete reglage[rubrique];
            }
            return Object.keys(reglage).length ? [{...changement, reglage}] : [];
        });
        return abandons;
    }

    // Un rétablissement complet ne doit pas effacer sans accord des réglages plus récents.
    function effaceraitPlusRecent({restauration, corps}, avant) {
        const differe = (a, b) => JSON.stringify(a) !== JSON.stringify(b);
        if (restauration) return differe(avant.ordre, enregistre.ordre);
        return RUBRIQUES_AFFICHAGE.some(rubrique => corps.affichage?.[rubrique] === null
            && differe(avant.affichage[rubrique], enregistre.affichage[rubrique]));
    }

    async function ecrire() {
        if (occupe || !enregistre || !file.length) return;
        occupe = true;
        generation++;
        let repris = false;
        let abandons = 0;
        let ecriture;
        try {
            while (file.length) {
                ecriture = prochaineEcriture();
                const {ordre, restauration = false} = ecriture;
                signaler({code: "enregistrement", ordre});
                const reponse = await requete(url, {
                    method: "POST", cache: "no-store",
                    headers: {"Content-Type": "application/json", "X-CSRFToken": jeton()},
                    body: JSON.stringify({...ecriture.corps, revision: enregistre.revision}),
                });
                const recu = await reponse.json().catch(() => ({}));
                if (reponse.ok) {
                    if (typeof recu.revision !== "string") throw new Error();
                    enregistre = recu;
                    file.splice(0, ecriture.nombre);
                    repris = false;
                    if (!file.length) signaler({code: "enregistre", ordre, restauration, abandons});
                    continue;
                }
                const conflit = reponse.status === 409;
                if (!conflit && reponse.status !== 400) {
                    signaler({code: "refus", ordre, erreur: recu.erreur, reprise: reponse.status >= 500});
                    return;
                }
                if (repris && conflit) {
                    signaler({code: "refus", ordre, erreur: recu.erreur, reprise: true});
                    return;
                }
                if (repris) {
                    // Toujours invalide sur l'état relu : insister bloquerait les changements suivants.
                    file.splice(0, ecriture.nombre);
                    repris = false;
                    abandons++;
                    if (!file.length) signaler({code: "refus", ordre, erreur: recu.erreur, reprise: false});
                    continue;
                }
                const avant = enregistre;
                enregistre = await lire();
                abandons += retirerDisparus();
                repris = true;
                signaler({code: "relu", ordre});
                if (conflit && effaceraitPlusRecent(ecriture, avant)) {
                    signaler({code: "refus", ordre, erreur: recu.erreur, reprise: true});
                    return;
                }
                if (!file.length) signaler({code: "abandon", ordre});
            }
        } catch {
            signaler({code: "incertain", ordre: ecriture.ordre});
        } finally {
            occupe = false;
        }
    }

    function ajouter(changement) {
        generation++;
        file.push(changement);
        ecrire();
        return true;
    }

    const restaurationEnAttente = () => file.some(changement => changement.type === "officiel");

    return {
        etat, charger,
        pret: () => enregistre !== undefined,
        restaurationEnCours: () => occupe && restaurationEnAttente(),
        deplacer(groupe, colonne, cible) {
            if (!enregistre || (occupe && restaurationEnAttente())) return false;
            const changement = deplacerMatrice(etat().ordre, groupe, colonne, cible);
            if (!changement) return false;
            // Un déplacement remplace une restauration qui n'a pas abouti.
            file = file.filter(element => element.type !== "officiel");
            return ajouter(changement);
        },
        regler: reglage => Boolean(enregistre) && ajouter({type: "affichage", reglage}),
        restaurerOrdre() {
            if (!enregistre || occupe) return false;
            file = file.filter(changement => !concerneOrdre(changement));
            return ajouter({type: "officiel"});
        },
        reessayer: ecrire,
    };
}

if (typeof module !== "undefined") {
    module.exports = {deplacerMatrice, rejouerDeplacement, appliquerReglage, reunirReglages, creerPreferencesMatrice};
}
