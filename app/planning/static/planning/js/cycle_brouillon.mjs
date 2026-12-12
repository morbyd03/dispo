const prefixe = "dispo.brouillon.1/";
const tailleMax = 1536 * 1024;
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

export const cleBrouillon = ({compte, profil, lundi}) => prefixe + [compte, profil, lundi].join("/");

export function lireBrouillon(configuration, stockage) {
    let brut;
    try {
        brut = (stockage ?? sessionStorage).getItem(cleBrouillon(configuration));
        if (brut === null) return {etat: null};
        if (brut.length > tailleMax) throw new Error();
        const etat = JSON.parse(brut);
        if (!Array.isArray(etat.intentions) || etat.intentions.length > 128 ||
            !Number.isInteger(etat.index) || etat.index < 0 || etat.index > etat.intentions.length ||
            typeof etat.contexte !== "string" || etat.contexte.length > 512 * 1024 ||
            typeof etat.reference !== "string" || !Number.isFinite(Date.parse(etat.reference))) throw new Error();
        if (etat.confirmation) {
            const commande = JSON.parse(etat.confirmation);
            if (!uuid.test(commande.operation_id) || commande.lundi !== configuration.lundi ||
                commande.profil_id !== configuration.profil || commande.contexte !== etat.contexte ||
                typeof commande.preuve !== "string" || !commande.preuve ||
                JSON.stringify(commande.intentions) !== JSON.stringify(etat.intentions.slice(0, etat.index))) throw new Error();
        }
        return {etat};
    } catch {
        return {erreur: true, illisible: typeof brut === "string"};
    }
}

export function ecrireBrouillon(configuration, etat, stockage) {
    try {
        stockage ??= sessionStorage;
        const cle = cleBrouillon(configuration);
        if (!etat) stockage.removeItem(cle);
        else {
            const brut = JSON.stringify(etat);
            if (brut.length > tailleMax) throw new Error();
            stockage.setItem(cle, brut);
        }
        return true;
    } catch {
        return false;
    }
}

function purgerBrouillons(concerne) {
    try {
        for (let index = sessionStorage.length - 1; index >= 0; index--) {
            const cle = sessionStorage.key(index);
            if (!cle?.startsWith(prefixe) || !concerne(cle)) continue;
            // Une confirmation possiblement envoyée reste résoluble par
            // son seul compte. Les brouillons ordinaires sont supprimés.
            let etat;
            try { etat = JSON.parse(sessionStorage.getItem(cle)); } catch {}
            if (!etat?.confirmation) sessionStorage.removeItem(cle);
        }
    } catch {
        // Le stockage peut être bloqué par le navigateur.
    }
}

export function purgerBrouillonsCible(compte, profil) {
    purgerBrouillons(cle => cle.startsWith(prefixe + compte + "/" + profil + "/"));
}

const refusCertains = new Map([
    [400, new Set([
        "requete_invalide", "profil_invalide", "semaine_invalide", "identifiant_operation_invalide",
        "intentions_invalides", "intention_invalide", "identifiant_intention_invalide", "contexte_invalide",
        "preuve_invalide", "preuve_incompatible", "jour_hors_semaine", "date_civile_inexistante",
        "heure_invalide", "heure_inexistante", "occurrence_requise", "horaire_non_ambigu",
        "duree_invalide", "duree_saisie_inferieure_minute", "plage_hors_jour_cible", "debut_ecoule",
        "fragment_passe", "reference_fragment_invalide", "statut_inconnu", "statut_archive",
        "debut_verrouille", "action_immediate_invalide", "action_immediate_requise",
    ])],
    [401, new Set(["authentification_requise"])],
    [403, new Set(["acces_refuse", "csrf_invalide", "changement_mot_de_passe_requis"])],
    [409, new Set([
        "contexte_expire", "preuve_expire", "epoque_modifiee", "contexte_securite_modifie", "statut_modifie",
        "jour_modifie", "reference_modifiee", "rejeu_impossible", "effets_modifies", "brouillon_devenu_passe",
        "operation_reutilisee",
    ])],
    [413, new Set([
        "corps_trop_volumineux", "contexte_trop_volumineux", "preuve_trop_volumineux",
        "intentions_trop_volumineuses", "trop_d_intentions", "instantane_trop_volumineux", "catalogue_trop_volumineux",
    ])],
    [503, new Set(["ecriture_annulee"])],
]);

export async function interrogerConfirmation(configuration, corps, {recu = false, interaction = false} = {}, fetcher = fetch) {
    const {operation_id, profil_id, lundi} = JSON.parse(corps);
    const headers = {Accept: "application/json"};
    const url = new URL(recu ? configuration.recu : configuration.confirmation, configuration.origine);
    if (recu) url.search = new URLSearchParams({operation_id, profil_id, lundi});
    else {
        headers["Content-Type"] = "application/json";
        headers["X-CSRFToken"] = configuration.csrf;
        if (interaction) headers["X-Dispo-Activite"] = "utilisateur";
    }
    try {
        const reponse = await fetcher(url, {
            method: recu ? "GET" : "POST", headers, mode: "same-origin", redirect: "error", cache: "no-store",
            body: recu ? undefined : corps, signal: AbortSignal.timeout(30_000),
        });
        if (reponse.headers.get("Content-Type")?.split(";")[0].trim().toLowerCase() !== "application/json") {
            return {incertain: true};
        }
        const donnees = await reponse.json();
        if (reponse.status === 200 && donnees?.operation === "brouillon_hebdomadaire" &&
            donnees.operation_id === operation_id && donnees.profil_id === profil_id && donnees.lundi === lundi &&
            typeof donnees.sans_effet === "boolean" &&
            ["creations", "modifications", "suppressions"].every(nom => Number.isSafeInteger(donnees[nom]) && donnees[nom] >= 0) &&
            Array.isArray(donnees.avertissements) && donnees.avertissements.every(code => typeof code === "string")) {
            return {recu: donnees};
        }
        const code = donnees?.erreur?.code, statut = reponse.status;
        if (!recu && refusCertains.get(statut)?.has(code)) return {code, statut};
        return {incertain: true, code, statut};
    } catch {
        return {incertain: true};
    }
}

if (typeof document !== "undefined" && document.body.dataset.compteBrouillon) {
    const {compteBrouillon, sortieBrouillon} = document.body.dataset;
    purgerBrouillons(cle => !cle.startsWith(prefixe + compteBrouillon + "/"));
    const cibleRevoquee = document.querySelector("[data-brouillon-revoque]")?.dataset.brouillonRevoque;
    if (cibleRevoquee) purgerBrouillonsCible(compteBrouillon, cibleRevoquee);
    document.addEventListener("submit", evenement => {
        if (sortieBrouillon && !evenement.defaultPrevented &&
            evenement.target.action === new URL(sortieBrouillon, location.href).href) {
            purgerBrouillons(() => true);
        }
    });
}
