// Ouverture de la galerie B08 originale depuis un cadre du comparateur, sans modifier
// durablement ses préférences locales (clés « dispo-sexies-b: »).
// Avant la redirection, les valeurs d'origine des préférences imposées sont sauvegardées
// une seule fois ; la galerie C6 les rétablit dès que B08 les a lues, lorsqu'un cadre change,
// à son ouverture et à sa fermeture.
const prefixe = 'dispo-sexies-b:';
const cleSauvegarde = 'dispo-galerie-c6-b08-sauvegarde';

const lireSauvegarde = () => {
    const lue = JSON.parse(localStorage.getItem(cleSauvegarde));
    return lue && typeof lue === 'object' && !Array.isArray(lue) ? lue : {};
};

export function ouvrirB08(preferences, page) {
    try {
        const sauvegarde = lireSauvegarde();
        for (const [cle, valeur] of Object.entries(preferences)) {
            // null : préférence absente à l'origine, à supprimer lors du rétablissement.
            if (!Object.hasOwn(sauvegarde, cle)) sauvegarde[cle] = localStorage.getItem(prefixe + cle);
            localStorage.setItem(prefixe + cle, JSON.stringify(valeur));
        }
        localStorage.setItem(cleSauvegarde, JSON.stringify(sauvegarde));
    } catch { /* stockage indisponible : B08 garde ses préférences */ }
    location.replace(`../mission-04-sexies-b/index.html#${page}`);
}

// conserver : la sauvegarde reste active tant qu'un cadre affiche B08, dont les
// commandes peuvent encore écrire ses préférences.
export function retablirB08({conserver = false} = {}) {
    try {
        const sauvegarde = lireSauvegarde();
        for (const [cle, valeur] of Object.entries(sauvegarde)) {
            if (typeof valeur === 'string') localStorage.setItem(prefixe + cle, valeur);
            else localStorage.removeItem(prefixe + cle);
        }
        if (!conserver) localStorage.removeItem(cleSauvegarde);
    } catch { /* rien à rétablir */ }
}

export const estPageB08 = (fenetre) => {
    try { return fenetre?.location.pathname.includes('/mission-04-sexies-b/') ?? false; } catch { return false; }
};
