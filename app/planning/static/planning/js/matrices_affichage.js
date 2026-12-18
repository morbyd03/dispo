"use strict";

// Présentation commune aux cinq matrices. Les lots restent gérés par leurs propres scripts.
function activerAffichageMatrice(page) {
    const resultats = document.getElementById("resultats-matrice");
    const archives = document.getElementById("archives-agent");
    const panneaux = "details.actions-qualifications, .recherche-annuaire-filtres, .legende-matrice";
    const ouverts = () => [...page.querySelectorAll(panneaux)].filter(panneau => panneau.open);
    let suiviEntete;

    // Les repères figés dépendent de la hauteur réelle des en-têtes.
    function suivreEntete() {
        const grille = resultats.querySelector(".conteneur-matrice");
        const entete = grille?.querySelector("thead");
        suiviEntete?.disconnect();
        if (!entete) return;
        const mesurer = () => grille.style.setProperty("--hauteur-entete", `${entete.offsetHeight}px`);
        suiviEntete = new ResizeObserver(mesurer);
        suiviEntete.observe(entete);
        mesurer();
    }

    page.addEventListener("toggle", evenement => {
        if (!evenement.target.matches(panneaux) || !evenement.target.open) return;
        for (const autre of ouverts()) if (autre !== evenement.target) autre.open = false;
    }, true);
    document.addEventListener("click", evenement => {
        // Une réponse de recherche peut avoir retiré l'élément cliqué de la page.
        if (!evenement.target.isConnected) return;
        for (const panneau of ouverts()) if (!panneau.contains(evenement.target)) panneau.open = false;
    });
    document.addEventListener("keydown", evenement => {
        if (evenement.key !== "Escape" || evenement.defaultPrevented || document.querySelector("dialog[open]")) return;
        const [panneau] = ouverts();
        if (!panneau) return;
        evenement.preventDefault();
        panneau.open = false;
        panneau.querySelector("summary").focus();
    });

    // Sans ce script, le compteur d'archives déplie le même détail dans la cellule.
    if (archives?.showModal) {
        resultats.addEventListener("click", evenement => {
            const bouton = evenement.target.closest("[data-archives] > summary");
            if (!bouton) return;
            evenement.preventDefault();
            const detail = bouton.parentElement.querySelector(".detail-archives");
            archives.querySelector("[data-archives-agent]").textContent = detail.dataset.agent;
            archives.querySelector("[data-archives-detail]").replaceChildren(detail.cloneNode(true));
            archives.showModal();
            archives.querySelector("h2").focus();
        });
    }

    function monter() {
        suivreEntete();
        // Retour depuis une fiche : la ligne est replacée sous les en-têtes figés.
        if (location.hash.startsWith("#agent-")) {
            document.getElementById(location.hash.slice(1))?.scrollIntoView({block: "start", inline: "nearest"});
        }
        for (const bouton of resultats.querySelectorAll("[data-archives] > summary")) {
            bouton.setAttribute("role", "button");
            bouton.setAttribute("aria-haspopup", "dialog");
        }
    }
    resultats.addEventListener("dispo:matrice-chargee", monter);
    monter();
}

if (typeof document !== "undefined") {
    const page = document.querySelector(".matrice-travail");
    if (page) activerAffichageMatrice(page);
}
