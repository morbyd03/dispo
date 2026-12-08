"use strict";

const racine = document.documentElement;
const cleNavigation = "dispo-navigation-compacte";
const commande = document.querySelector(".dispo-replier");
const compte = document.getElementById("dispo-compte");
const ouvertureCompte = compte?.querySelector("summary");
const barreMobile = document.querySelector(".dispo-barre-mobile");

if (commande) {
    function actualiserCommande() {
        const compacte = racine.dataset.navigationCompacte === "true";
        const libelle = compacte ? "Déployer le menu" : "Réduire le menu";
        commande.setAttribute("aria-expanded", String(!compacte));
        commande.title = libelle;
        commande.querySelector(".dispo-nav-texte").textContent = libelle;
    }

    actualiserCommande();
    commande.hidden = false;
    commande.addEventListener("click", () => {
        const compacte = racine.dataset.navigationCompacte !== "true";
        racine.dataset.navigationCompacte = String(compacte);
        actualiserCommande();
        try {
            localStorage.setItem(cleNavigation, String(compacte));
        } catch {
            // Le réglage reste utilisable sur la page courante.
        }
    });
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
