"use strict";

// Règles d'affichage des matrices, d'après la galerie C6.2-F. Ce module ne touche pas à la page.

const LARGEURS_IDENTIFICATION = {
    matricule: [76, 96, 80], grade: [82, 124, 92], statut: [74, 96, 82],
    titulaires: [82, 100, 84], archives: [82, 100, 84],
};

// « tactile » agrandit les cibles des cellules, « etroit » désigne la présentation mobile.
// « developpe » est la largeur développée ; « compact » la largeur par défaut (arbitrage C6.3b-6).
function mesuresColonne(id, mode, {tactile = false, etroit = false} = {}) {
    if (id === "selection") return {min: 44, developpe: 44, compact: 44, max: 52};
    if (id === "identite") {
        // La galerie compactait à 96 px sur mobile en tronquant : 108 px gardent les noms entiers.
        return etroit ? {min: 92, developpe: 108, compact: 108, max: 134}
            : {min: 142, developpe: mode === "gestion" ? 224 : 215, compact: 162, max: 380};
    }
    if (Object.hasOwn(LARGEURS_IDENTIFICATION, id)) {
        const [min, developpe, compact] = LARGEURS_IDENTIFICATION[id];
        return {min, developpe, compact, max: 300};
    }
    if (mode === "qualifications" || mode === "individuelles") {
        return {min: tactile ? 96 : 80, developpe: tactile ? 132 : 164, compact: tactile ? 96 : 94, max: 340};
    }
    return {min: tactile ? 56 : 52, developpe: tactile ? 120 : 144, compact: 72, max: 340};
}

// Sans réglage enregistré, une colonne est compacte. « developpee » suit le support, comme « compacte ».
function largeurAppliquee(valeur, {min, developpe, compact, max}) {
    const largeur = valeur === "developpee" ? developpe : valeur === "compacte" || valeur == null ? compact : valeur;
    return Math.max(min, Math.min(max, largeur));
}

// Une nouvelle colonne métier est visible ; les colonnes d'identification suivent leur valeur par défaut.
function colonneVisible(id, {affichage, identification}) {
    return affichage.visibilite[id] ?? identification[id] ?? true;
}

function compterVisibles(identifiants, estVisible) {
    const total = identifiants.length;
    const visibles = identifiants.filter(estVisible).length;
    return {visibles, total, toutes: total > 0 && visibles === total, partiel: visibles > 0 && visibles < total};
}

function commandesAppliquees(choix, {largeur, hauteur, etendu}) {
    if (etendu) return "compact";
    if (choix !== "auto") return choix;
    return largeur >= 1100 && hauteur >= 740 ? "developpe" : "compact";
}

function retablissement(partie) {
    return {
        ...(partie !== "visibilite" && {largeurs: null}),
        ...(partie !== "largeurs" && {visibilite: null}),
    };
}

// Colonnes masquées par préférence. Les scripts de lot s'en servent pour signaler leurs opérations :
// une cellule masquée existe toujours dans la page, contrairement à une ligne écartée par un filtre.
const colonnesMasquees = new Set();

if (typeof module !== "undefined") {
    module.exports = {
        mesuresColonne, largeurAppliquee, colonneVisible, compterVisibles, commandesAppliquees, retablissement,
    };
}
