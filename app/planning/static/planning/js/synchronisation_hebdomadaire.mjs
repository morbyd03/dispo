import {cleFragment, estInstant, lireProjection} from "./composition_hebdomadaire.mjs";

export function synchronisationPeriodique({disponible, lire, appliquer, echec}) {
    let enCours, relance = false;
    return {
        interrompre() { enCours?.abort(); },
        async consulter() {
            if (!disponible()) return;
            if (enCours) {
                if (enCours.signal.aborted) relance = true;
                return;
            }
            const requete = new AbortController();
            enCours = requete;
            try {
                const resultat = await lire(requete.signal);
                if (!requete.signal.aborted && disponible()) appliquer(resultat);
            } catch {
                if (!requete.signal.aborted && disponible()) echec();
            } finally {
                enCours = null;
                if (relance) {
                    relance = false;
                    this.consulter();
                }
            }
        },
    };
}

export function horlogeHebdomadaire(chronometre = () => performance.now()) {
    let reference, reception;
    return {
        regler(instant, recu = chronometre()) {
            reference = instant;
            reception = recu;
        },
        lire() {
            if (!reference) return null;
            const millisecondes = Math.max(0, Math.floor(chronometre() - reception));
            if (!millisecondes) return reference;
            const precision = /\.(\d{6})\+00:00$/.exec(reference)?.[1].slice(3) ?? "000";
            return new Date(Date.parse(reference) + millisecondes).toISOString().replace("Z", precision + "+00:00");
        },
    };
}

export function joursDesIntentions(intentions) {
    return new Set(intentions.flatMap(action => [action.jour, action.cible?.jour].filter(Boolean)));
}

export function concilierJours(projection, distant, proteges) {
    if (!distant) return projection;
    const jours = new Map(), fragments = new Map();
    for (const [jour, avant] of projection.jours) {
        const actuel = distant.jours.get(jour);
        const vue = actuel.visible && proteges.has(jour) ? avant : actuel;
        jours.set(jour, vue);
        for (const fragment of vue.fragments) fragments.set(cleFragment(fragment), fragment);
    }
    return {...projection, jours, fragments};
}

export async function synchroniserBrouillon(configuration, dates, brouillon, mode, signal, interaction = false) {
    const headers = {Accept: "application/json", "Content-Type": "application/json", "X-CSRFToken": configuration.csrf};
    if (interaction) headers["X-Dispo-Activite"] = "utilisateur";
    const delai = AbortSignal.timeout(30_000);
    const reponse = await fetch(new URL(configuration.synchronisation, configuration.origine), {
        method: "POST", headers, mode: "same-origin", redirect: "error", cache: "no-store",
        signal: signal ? AbortSignal.any([signal, delai]) : delai,
        body: JSON.stringify({
            profil_id: configuration.profil, lundi: configuration.lundi, contexte: brouillon.contexte,
            intentions: brouillon.intentions, index: brouillon.index, mode,
        }),
    });
    if (reponse.headers.get("Content-Type")?.split(";")[0] !== "application/json") throw new Error();
    const donnees = await reponse.json();
    if (!reponse.ok) {
        if (typeof donnees.erreur?.code !== "string") throw new Error();
        return {...donnees.erreur, statut: reponse.status};
    }
    if (!estInstant(donnees.reference) || donnees.lundi !== configuration.lundi ||
        donnees.fuseau !== configuration.fuseau || typeof donnees.contexte !== "string" ||
        !Array.isArray(donnees.jours_distants) || donnees.jours_distants.some(j => !dates.includes(j))) throw new Error();
    const {reference, contexte, probleme, jours_distants, reprise, statuts} = donnees;
    const resultat = {reference, contexte, probleme, jours_distants, statuts, ...lireProjection(donnees, dates)};
    if (mode === "reprendre") {
        if (!reprise || !Array.isArray(reprise.intentions) || !Array.isArray(reprise.ajustements) ||
            !Number.isInteger(reprise.index) || reprise.index < 0 || reprise.index > reprise.intentions.length) throw new Error();
        resultat.reprise = {...reprise, projection: lireProjection({...reprise, reference}, dates, true)};
    }
    return resultat;
}
