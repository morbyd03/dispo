// Parcours « Supprimer dates » (lot E, ED) : un calendrier de sélection EA, sans motif ni
// cible, puis l'aperçu collectif (EC) et la confirmation communs à la copie. Le serveur reste
// seul juge : journées passées refusées, aujourd'hui limité aux heures à venir.
import {monterSelectionDates} from "./selection_dates.mjs";
import {monterConfirmationCollective} from "./parcours_collectif.mjs";

const MEDIA_MOBILE = "(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)";

export const libelleSuppression = n => n === 0 ? "Aucune date" : n === 1 ? "1 date à vider" : `${n} dates à vider`;

export function monterSupprimerDates(page, {fermer, succes} = {}) {
    const cycle = new AbortController();
    const {signal} = cycle;
    const formulaire = page.querySelector("[data-formulaire-suppression]");
    const zoneApercu = page.querySelector("[data-zone-apercu-copie]");
    const erreurs = page.querySelector("[data-erreurs-collectif]");
    const boutonApercu = page.querySelector("[data-previsualiser]");
    const racine = page.querySelector("#suppression-dates");
    const plafond = Number(page.dataset.plafond) || 1500;
    const mobile = window.matchMedia(MEDIA_MOBILE);
    const protection = fermer ? window.protegerModifications?.(page) : null;
    let jours = [];
    let collectif = null;

    function etape(nom, {focus = true} = {}) {
        page.dataset.etape = nom;
        for (const indicateur of page.querySelectorAll("[data-indicateur-etape]")) {
            if (indicateur.dataset.indicateurEtape === nom) indicateur.setAttribute("aria-current", "step");
            else indicateur.removeAttribute("aria-current");
        }
        if (focus && nom !== "apercu" && mobile.matches) page.querySelector('[data-volet="dates"] h2')?.focus();
    }

    function majEtat() {
        formulaire.elements.jours.value = jours.join(",");
        formulaire.dispatchEvent(new Event("change", {bubbles: true}));
        boutonApercu.disabled = !collectif || collectif.occupe() || !jours.length || jours.length > plafond;
    }

    const calendrier = monterSelectionDates(racine, {
        // Plafond préventif ; le serveur reste juge.
        contrainte: (iso, base) => !base.has(iso) && base.size >= plafond ? "plafond de 1 500 journées atteint" : null,
        libelleNombre: libelleSuppression,
    });
    racine.addEventListener("selection-dates:changement", evenement => {
        jours = evenement.detail.dates;
        erreurs.textContent = "";
        majEtat();
    });

    collectif = monterConfirmationCollective(page, {
        formulaire, zoneApercu, erreurs, boutonApercu, signal, fermer, succes, etape, majEtat,
        etapeSelection: () => "dates", nom: "suppression", selecteurAnnuler: "[data-annuler-suppression]",
    });

    etape("dates", {focus: false});
    majEtat();
    collectif.initialiser();
    return {
        calendrier,
        peutFermer() {
            if (collectif.enConfirmation()) return false;
            if (collectif.attente()) return window.confirm("Quitter et conserver la confirmation à vérifier dans cet onglet ?");
            return protection?.quitter() ?? true;
        },
        terminer() {
            cycle.abort();
            protection?.arreter();
        },
    };
}

const autonome = typeof document !== "undefined" ? document.querySelector("main > [data-supprimer-dates]") : null;
if (autonome) monterSupprimerDates(autonome);
