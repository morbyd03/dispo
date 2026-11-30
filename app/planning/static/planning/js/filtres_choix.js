"use strict";

function filtrerChoix(liste, recherche) {
    const normaliser = valeur => valeur.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
    const texte = normaliser(recherche.trim());
    for (const choix of liste.querySelectorAll(liste.dataset.choix || "label")) {
        const cocher = choix.querySelector("input[type=checkbox]");
        choix.hidden = !cocher?.checked && !normaliser(choix.textContent).includes(texte);
    }
}

if (typeof document !== "undefined") {
    for (const filtre of document.querySelectorAll("[data-filtrer-choix]")) {
        const liste = document.getElementById(filtre.dataset.filtrerChoix);
        if (!liste) continue;
        filtre.closest("label").hidden = false;
        filtre.addEventListener("input", () => filtrerChoix(liste, filtre.value));
        liste.addEventListener("change", () => filtrerChoix(liste, filtre.value));
    }
}
if (typeof module !== "undefined") module.exports = {filtrerChoix};
