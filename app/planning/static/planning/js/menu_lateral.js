"use strict";

const commandeMenu = document.querySelector(".dispo-menu-toggle");
const menuLateral = document.getElementById("dispo-sidebar");
const fondMenu = document.querySelector(".dispo-menu-fond");
const contenuMenu = document.querySelector(".dispo-content");
const petitEcran = matchMedia("(max-width: 800px)");

function afficherMenu(ouvert, rendreFocus = false) {
    menuLateral.classList.toggle("ouverte", ouvert);
    fondMenu.hidden = !ouvert;
    contenuMenu.inert = ouvert;
    commandeMenu.setAttribute("aria-expanded", String(ouvert));
    commandeMenu.setAttribute("aria-label", ouvert ? "Fermer le menu" : "Ouvrir le menu");
    commandeMenu.querySelector("span").textContent = ouvert ? "×" : "☰";
    if (rendreFocus) commandeMenu.focus();
}

const menuOuvert = () => menuLateral.classList.contains("ouverte");
commandeMenu.addEventListener("click", () => {
    const ouvrir = !menuOuvert();
    afficherMenu(ouvrir);
    if (ouvrir) menuLateral.querySelector("nav a")?.focus({preventScroll: true});
});
fondMenu.addEventListener("click", () => afficherMenu(false, true));
document.addEventListener("keydown", evenement => {
    if (!menuOuvert() || evenement.defaultPrevented) return;
    if (evenement.key === "Escape") {
        evenement.preventDefault();
        afficherMenu(false, true);
    }
    if (evenement.key !== "Tab") return;
    const commandes = [...menuLateral.querySelectorAll("a[href], button, summary")]
        .filter(element => element.getClientRects().length);
    const derniere = commandes.at(-1);
    if (evenement.shiftKey && document.activeElement === commandeMenu) {
        evenement.preventDefault();
        derniere?.focus();
    } else if (!evenement.shiftKey && document.activeElement === derniere) {
        evenement.preventDefault();
        commandeMenu.focus();
    }
});
menuLateral.addEventListener("click", evenement => {
    if (menuOuvert() && evenement.target.closest("a[href]")) afficherMenu(false, true);
});
petitEcran.addEventListener("change", () => {
    afficherMenu(false, petitEcran.matches && menuLateral.contains(document.activeElement));
});
window.addEventListener("pagehide", () => afficherMenu(false));

for (const groupe of document.querySelectorAll("[data-groupe-navigation]")) {
    const cle = "dispo-navigation-" + groupe.dataset.groupeNavigation;
    try {
        const preference = localStorage.getItem(cle);
        if (preference !== null) groupe.open = preference === "true";
    } catch { /* L’état HTML reste utilisable. */ }
    let ouvert = groupe.open;
    groupe.addEventListener("toggle", () => {
        if (ouvert === groupe.open) return;
        ouvert = groupe.open;
        try { localStorage.setItem(cle, String(ouvert)); } catch {}
    });
}
