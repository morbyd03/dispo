import {monterDeclaration} from "./declaration_disponibilite.mjs";
import {monterCopieDates} from "./copie_dates.mjs";
import {monterSupprimerDates} from "./supprimer_dates.mjs";

const calendrier = document.querySelector("#calendrier-page");
const modale = document.querySelector("[data-modale-declaration]");
const statut = document.querySelector("[data-retour-enregistrement-declaration]");
const mobile = window.matchMedia("(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)");

if (calendrier && modale?.showModal) {
    calendrier.dataset.modaleDeclarationActive = "";
    let requete, controle, arreterCalendriers, declencheur;
    let rafraichissement, retourVisible;

    function liberer() {
        requete?.abort();
        controle?.terminer();
        arreterCalendriers?.();
        requete = controle = arreterCalendriers = undefined;
        modale.replaceChildren();
        modale.classList.remove("copie-dates-modale", "supprimer-dates-modale");
    }

    function replacerFocus() {
        const remplacement = calendrier.querySelector("[data-editeur-choix-jour][aria-pressed=true], .calendrier-mois .calendrier-plus");
        const cible = declencheur?.getClientRects().length ? declencheur : remplacement;
        cible?.focus({preventScroll: true});
    }

    function fermer(force = false) {
        if (!modale.open || !force && controle && !controle.peutFermer()) return;
        liberer();
        modale.close();
        replacerFocus();
    }

    async function actualiser(resultat) {
        fermer(true);
        clearTimeout(retourVisible);
        statut.classList.replace("dispo-ton-info", "dispo-ton-succes");
        statut.hidden = false;
        statut.textContent = resultat.message ?? "Disponibilités enregistrées.";
        retourVisible = setTimeout(() => { statut.hidden = true; }, 5000);
        rafraichissement?.abort();
        const editeurActualise = !calendrier.dispatchEvent(new Event("declaration:actualiser", {cancelable: true}));
        const cadres = editeurActualise ? [".frise-mobile-grille"]
            : [".calendrier-mois", ".calendrier-semaine", ".frise-mobile-grille"];
        if (!cadres.some(selecteur => calendrier.querySelector(selecteur))) return;
        rafraichissement = new AbortController();
        const {signal} = rafraichissement;
        const url = location.href;
        try {
            const reponse = await fetch(url, {
                signal, cache: "no-store", headers: {"X-Requested-With": "XMLHttpRequest"},
            });
            if (signal.aborted || url !== location.href) return;
            if (reponse.redirected || [401, 403].includes(reponse.status)) {
                calendrier.querySelector(".calendrier-contenu").hidden = true;
                throw new Error();
            }
            if (!reponse.ok) throw new Error();
            const documentFrais = new DOMParser().parseFromString(await reponse.text(), "text/html");
            if (signal.aborted || url !== location.href) return;
            for (const selecteur of cadres) {
                const cadre = calendrier.querySelector(selecteur);
                const nouveau = documentFrais.querySelector(`#calendrier-page ${selecteur}`);
                if (!cadre) continue;
                if (!nouveau) throw new Error();
                const position = cadre.scrollTop;
                const focusInterne = cadre.contains(document.activeElement);
                cadre.replaceChildren(...nouveau.childNodes);
                cadre.scrollTop = position;
                cadre.dispatchEvent(new Event("calendrier:projection", {bubbles: true}));
                if (focusInterne && !modale.open) replacerFocus();
            }
        } catch {
            if (signal.aborted) return;
            clearTimeout(retourVisible);
            statut.hidden = false;
            statut.classList.replace("dispo-ton-succes", "dispo-ton-info");
            statut.textContent += " Actualisez le calendrier pour afficher le résultat.";
        }
    }

    async function ouvrir(lien) {
        if (modale.open) return;
        declencheur = lien;
        const url = new URL(lien.href);
        const chargement = document.createElement("p");
        chargement.textContent = "Chargement du formulaire…";
        chargement.setAttribute("role", "status");
        modale.replaceChildren(chargement);
        modale.setAttribute("aria-label", "Disponibilité");
        modale.showModal();
        requete = new AbortController();
        const {signal} = requete;
        try {
            const reponse = await fetch(url, {
                signal, cache: "no-store", redirect: "error", headers: {"X-Requested-With": "XMLHttpRequest"},
            });
            if (!reponse.ok) throw new Error();
            // Même modale pour la déclaration, « Copie dates » (lot E, EB, version large) et
            // « Supprimer dates » (ED, un seul calendrier).
            const source = new DOMParser().parseFromString(await reponse.text(), "text/html")
                .querySelector("[data-declaration], [data-copie-dates], [data-supprimer-dates]");
            if (signal.aborted) return;
            if (!source) throw new Error();
            const contenu = document.createElement("div");
            for (const {name, value} of source.attributes) contenu.setAttribute(name, value);
            contenu.replaceChildren(...source.childNodes);
            modale.replaceChildren(contenu);
            if (contenu.hasAttribute("data-copie-dates")) {
                modale.classList.add("copie-dates-modale");
                controle = monterCopieDates(contenu, {fermer, succes: actualiser});
            } else if (contenu.hasAttribute("data-supprimer-dates")) {
                modale.classList.add("copie-dates-modale", "supprimer-dates-modale");
                controle = monterSupprimerDates(contenu, {fermer, succes: actualiser});
            } else {
                arreterCalendriers = window.monterMiniCalendriers(contenu);
                controle = monterDeclaration(contenu, {fermer, succes: actualiser});
            }
            contenu.querySelector("h1")?.focus({preventScroll: true});
        } catch {
            if (signal.aborted) return;
            const erreur = document.createElement("p");
            erreur.setAttribute("role", "alert");
            erreur.textContent = "Le formulaire n’a pas pu être ouvert.";
            const annuler = document.createElement("button");
            annuler.className = "dispo-bouton dispo-bouton-neutre";
            annuler.textContent = "Fermer";
            annuler.addEventListener("click", () => fermer());
            const repli = document.createElement("a");
            repli.className = "dispo-bouton";
            repli.href = url.href;
            repli.textContent = "Ouvrir le formulaire";
            modale.replaceChildren(erreur, annuler, repli);
            annuler.focus();
        }
    }

    modale.addEventListener("cancel", evenement => {
        evenement.preventDefault();
        fermer();
    });
    calendrier.addEventListener("click", evenement => {
        if (mobile.matches || evenement.defaultPrevented || evenement.button || evenement.metaKey ||
            evenement.ctrlKey || evenement.shiftKey || evenement.altKey) return;
        const lien = evenement.target.closest("[data-formulaire-calendrier]");
        if (!lien || lien.target && lien.target !== "_self" || new URL(lien.href).origin !== location.origin) return;
        evenement.preventDefault();
        const ouverture = new CustomEvent("declaration:ouvrir", {
            cancelable: true, detail: {ouvrir: () => ouvrir(lien), interaction: evenement.isTrusted},
        });
        if (calendrier.dispatchEvent(ouverture)) ouvrir(lien);
    });
}
