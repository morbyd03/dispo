"use strict";

const protectionsSaisie = new WeakMap();

function valeurFormulaire(formulaire) {
    return JSON.stringify([...new FormData(formulaire)]
        .filter(([nom]) => !formulaire.elements?.namedItem?.(nom)?.hasAttribute?.("data-hors-saisie"))
        .map(([nom, valeur]) => {
            if (valeur instanceof File) return [nom, valeur.name ? [valeur.name, valeur.size, valeur.lastModified] : null];
            return [nom, valeur];
        }));
}

function protegerModifications(fiche) {
    const selecteur = "[data-modifications], [data-previsualisation]";
    const lireFormulaires = () => fiche.matches?.(selecteur) ? [fiche] : [...fiche.querySelectorAll(selecteur)];
    let formulaires = lireFormulaires();
    const initiaux = new Map(formulaires.map(formulaire => [formulaire, valeurFormulaire(formulaire)]));
    let soumission = false;
    let ecouteActive = false;
    const message = "Des modifications restent à enregistrer. Abandonner la saisie ?";
    const modifie = formulaire => formulaire.hasAttribute("data-previsualisation")
        || formulaire.dataset.modifications === "en-cours"
        || valeurFormulaire(formulaire) !== initiaux.get(formulaire);

    function avantDepart(evenement) {
        evenement.preventDefault();
        evenement.returnValue = "";
    }

    function surveiller() {
        const risque = !soumission && formulaires.some(modifie);
        if (risque === ecouteActive) return;
        ecouteActive = risque;
        window[risque ? "addEventListener" : "removeEventListener"]("beforeunload", avantDepart);
    }

    for (const annuler of fiche.querySelectorAll("[data-annuler-edition]")) {
        annuler.addEventListener("click", evenement => {
            if (evenement.ctrlKey || evenement.metaKey || evenement.shiftKey || evenement.altKey) return;
            const bloc = annuler.closest("details");
            const formulaire = annuler.closest("form");
            if (formulaire.querySelector(".errorlist")) return;
            evenement.preventDefault();
            formulaire.reset();
            bloc.open = false;
            bloc.querySelector("summary").focus();
            surveiller();
        });
    }
    fiche.addEventListener("input", surveiller);
    fiche.addEventListener("change", surveiller);
    function enregistree() {
        soumission = true;
        surveiller();
    }
    function verifierNavigation(evenement) {
        const lien = evenement.target.closest?.("a[href]");
        if (!lien || evenement.defaultPrevented || evenement.button || lien.target === "_blank" ||
            evenement.ctrlKey || evenement.metaKey || evenement.shiftKey || evenement.altKey ||
            lien.closest("[data-mini-calendrier]") || lien.getAttribute("href").startsWith("#")) return;
        if (!controle.quitter()) evenement.preventDefault();
        else enregistree();
    }
    function avantSoumission(evenement) {
        if (evenement.defaultPrevented) return;
        if (formulaires.some(formulaire => formulaire !== evenement.target && modifie(formulaire))
            && !window.confirm(message)) {
            evenement.preventDefault();
            return;
        }
        soumission = true;
        surveiller();
    }

    function retourPage() {
        soumission = false;
        surveiller();
    }

    document.addEventListener("submit", avantSoumission);
    window.addEventListener("pageshow", retourPage);
    surveiller();
    const controle = {
        modifie: () => formulaires.some(modifie),
        quitter: (formulaire) => !(formulaire ? modifie(formulaire) : formulaires.some(modifie)) || window.confirm(message),
        actualiser(formulaire) {
            formulaires = lireFormulaires();
            for (const ancien of initiaux.keys()) {
                if (!formulaires.includes(ancien)) initiaux.delete(ancien);
            }
            for (const actuel of formulaires) {
                if (!initiaux.has(actuel) || actuel === formulaire) initiaux.set(actuel, valeurFormulaire(actuel));
            }
            surveiller();
        },
        arreter() {
            fiche.removeEventListener("input", surveiller);
            fiche.removeEventListener("change", surveiller);
            fiche.removeEventListener("saisie:enregistree", enregistree);
            fiche.removeEventListener("saisie:actualiser", actualiser);
            document.removeEventListener("click", verifierNavigation);
            document.removeEventListener("submit", avantSoumission);
            window.removeEventListener("pageshow", retourPage);
            window.removeEventListener("beforeunload", avantDepart);
            protectionsSaisie.delete(fiche);
        },
    };
    const actualiser = () => controle.actualiser();
    fiche.addEventListener("saisie:enregistree", enregistree);
    fiche.addEventListener("saisie:actualiser", actualiser);
    if (fiche.matches?.("[data-protection-navigation]")) document.addEventListener("click", verifierNavigation);
    protectionsSaisie.set(fiche, controle);
    return controle;
}

for (const zone of document.querySelectorAll("[data-fiche], [data-protection-saisie]")) protegerModifications(zone);

const soumissionsEnCours = new Set();
document.addEventListener("submit", evenement => {
    const formulaire = evenement.target;
    if (!formulaire.matches?.("[data-soumission-unique]") || evenement.defaultPrevented) return;
    if (soumissionsEnCours.has(formulaire)) {
        evenement.preventDefault();
        return;
    }
    soumissionsEnCours.add(formulaire);
    formulaire.setAttribute("aria-busy", "true");
});
window.addEventListener("pageshow", () => {
    for (const formulaire of soumissionsEnCours) formulaire.removeAttribute("aria-busy");
    soumissionsEnCours.clear();
});
