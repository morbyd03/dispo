"use strict";

const racine = document.documentElement;
const cleNavigation = "dispo-navigation-compacte";
const commande = document.querySelector(".dispo-replier");
const compte = document.getElementById("dispo-compte");
const ouvertureCompte = compte?.querySelector("summary");
const barreMobile = document.querySelector(".dispo-barre-mobile");

if (commande) {
    const barreLaterale = commande.closest(".dispo-sidebar");
    const largeurSuffisante = matchMedia("(min-width: 1100px)");
    const survolPossible = matchMedia("(any-hover: hover) and (any-pointer: fine)");
    const delaiFermeture = 350;
    let choix = lireChoix();
    let compacte;
    // Le menu réduit se déploie au-dessus du contenu, sans changer le choix mémorisé.
    let temporaire = false;
    let fermeture;

    function lireChoix() {
        try {
            const valeur = localStorage.getItem(cleNavigation);
            if (valeur === "true" || valeur === "false") return valeur === "true";
        } catch {
            // La largeur décide seule lorsque le stockage est indisponible.
        }
        return null;
    }

    function afficher() {
        compacte = choix ?? !largeurSuffisante.matches;
        temporaire &&= compacte;
        const libelle = temporaire ? "Maintenir le menu ouvert" : compacte ? "Déployer le menu" : "Réduire le menu";
        racine.dataset.navigationCompacte = String(compacte && !temporaire);
        racine.toggleAttribute("data-navigation-temporaire", temporaire);
        commande.setAttribute("aria-expanded", String(!compacte || temporaire));
        commande.title = libelle;
        commande.querySelector(".dispo-nav-texte").textContent = libelle;
    }

    function ouvrirTemporairement() {
        clearTimeout(fermeture);
        if (!compacte || temporaire) return;
        temporaire = true;
        afficher();
    }

    function fermerTemporaire() {
        clearTimeout(fermeture);
        if (!temporaire) return;
        temporaire = false;
        afficher();
        // La hauteur des groupes change : garder à l'écran l'élément qui a le focus.
        const actif = document.activeElement;
        if (barreLaterale.contains(actif)) actif.scrollIntoView({block: "nearest"});
    }

    afficher();
    commande.hidden = false;
    commande.addEventListener("click", () => {
        clearTimeout(fermeture);
        choix = !compacte;
        temporaire = false;
        afficher();
        try {
            localStorage.setItem(cleNavigation, String(choix));
        } catch {
            // Le réglage reste utilisable sur la page courante.
        }
    });
    largeurSuffisante.addEventListener("change", afficher);

    barreLaterale.addEventListener("pointerenter", evenement => {
        if (evenement.pointerType !== "touch" && survolPossible.matches) ouvrirTemporairement();
    });
    barreLaterale.addEventListener("pointerleave", evenement => {
        if (evenement.pointerType === "touch" || !temporaire || barreLaterale.querySelector(":focus-visible")) return;
        clearTimeout(fermeture);
        fermeture = setTimeout(fermerTemporaire, delaiFermeture);
    });
    // Un toucher donne le focus sans :focus-visible et ne déploie donc pas le menu.
    barreLaterale.addEventListener("focusin", evenement => {
        if (evenement.target.matches(":focus-visible")) ouvrirTemporairement();
    });
    barreLaterale.addEventListener("focusout", evenement => {
        if (!barreLaterale.contains(evenement.relatedTarget) &&
            !(survolPossible.matches && barreLaterale.matches(":hover"))) fermerTemporaire();
    });
    document.addEventListener("keydown", evenement => {
        if (evenement.key !== "Escape" || evenement.defaultPrevented || !temporaire) return;
        evenement.preventDefault();
        fermerTemporaire();
    });
    window.addEventListener("pagehide", fermerTemporaire);
}

if (compte) {
    document.addEventListener("keydown", evenement => {
        if (evenement.key !== "Escape" || evenement.defaultPrevented || !compte.open) return;
        evenement.preventDefault();
        compte.open = false;
        ouvertureCompte.focus();
    });
    document.addEventListener("click", evenement => {
        if (compte.open && !compte.contains(evenement.target) && !evenement.target.closest("[data-ouvrir-compte]")) {
            compte.open = false;
        }
    });
    for (const lien of document.querySelectorAll("[data-ouvrir-compte]")) {
        lien.addEventListener("click", evenement => {
            if (evenement.ctrlKey || evenement.metaKey || evenement.shiftKey || evenement.altKey) return;
            evenement.preventDefault();
            compte.open = true;
            ouvertureCompte.focus();
        });
    }
}

if (barreMobile && typeof ResizeObserver !== "undefined") {
    new ResizeObserver(() => {
        const hauteur = barreMobile.getBoundingClientRect().height;
        if (hauteur) racine.style.setProperty("--dispo-hauteur-barre", Math.ceil(hauteur) + "px");
    }).observe(barreMobile);
}
