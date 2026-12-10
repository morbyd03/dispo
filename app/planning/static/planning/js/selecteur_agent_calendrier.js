"use strict";

for (const selecteur of document.querySelectorAll("[data-selecteur-calendrier]")) {
    const combobox = selecteur.querySelector(".calendrier-combobox");
    const boutonListe = combobox.querySelector(".calendrier-combobox-liste");
    const champ = combobox.querySelector("input");
    const liste = combobox.querySelector("[role=listbox]");
    const menu = liste.parentElement;
    const annonce = menu.querySelector("[role=status]");
    const secours = selecteur.querySelector("form");
    const choix = [...liste.querySelectorAll("[role=option]")];
    const libelleInitial = champ.value;
    let visibles = choix;
    let actif = null;

    // Recherche sans distinction de casse ou d’accents. Les matricules restent des chaînes.
    const normaliser = valeur => valeur.toUpperCase().normalize("NFD").replace(/\p{M}/gu, "").trim().replace(/\s+/g, " ");

    function activer(option) {
        actif?.removeAttribute("data-actif");
        actif = option;
        if (option) {
            option.setAttribute("data-actif", "");
            champ.setAttribute("aria-activedescendant", option.id);
            option.scrollIntoView({block: "nearest"});
        } else {
            champ.removeAttribute("aria-activedescendant");
        }
    }

    function filtrer(saisie) {
        const terme = normaliser(saisie);
        visibles = choix.filter(option => {
            const {nom, prenom, matricule} = option.dataset;
            const recherches = nom === undefined
                ? [option.textContent]
                : [`${nom} ${prenom}`, `${prenom} ${nom}`, matricule];
            option.hidden = Boolean(terme) && !recherches.some(valeur => normaliser(valeur).includes(terme));
            return !option.hidden;
        });
        annonce.hidden = visibles.length !== 0;
        activer(null);
    }

    function ouvrir() {
        menu.hidden = false;
        boutonListe.setAttribute("aria-expanded", "true");
        champ.setAttribute("aria-expanded", "true");
        champ.value = "";
        filtrer("");
    }

    function fermer() {
        if (menu.hidden) return;
        menu.hidden = true;
        boutonListe.setAttribute("aria-expanded", "false");
        champ.setAttribute("aria-expanded", "false");
        champ.value = libelleInitial;
        activer(null);
    }

    function choisir(option) {
        const url = new URL(secours.action);
        url.searchParams.set("date", secours.elements.date.value);
        url.searchParams.set("vue", secours.elements.vue.value);
        if (option.dataset.agent) url.searchParams.set("agent", option.dataset.agent);
        fermer();
        window.location.assign(url);
    }

    boutonListe.addEventListener("click", () => { if (menu.hidden) ouvrir(); else fermer(); });
    champ.addEventListener("focus", () => champ.select());
    champ.addEventListener("click", () => { if (menu.hidden) ouvrir(); });
    champ.addEventListener("input", () => {
        if (menu.hidden) {
            const saisie = champ.value;
            ouvrir();
            champ.value = saisie;
        }
        filtrer(champ.value);
    });
    combobox.addEventListener("keydown", evenement => {
        if (evenement.key !== "Escape" || menu.hidden || evenement.isComposing) return;
        evenement.preventDefault();
        evenement.stopPropagation();
        const boutonVisible = boutonListe.getClientRects().length > 0;
        fermer();
        if (boutonVisible) boutonListe.focus();
    });
    champ.addEventListener("keydown", evenement => {
        if (evenement.isComposing) return;
        if (evenement.key === "ArrowDown" || evenement.key === "ArrowUp") {
            evenement.preventDefault();
            if (menu.hidden) ouvrir();
            const pas = evenement.key === "ArrowDown" ? 1 : -1;
            const position = actif ? visibles.indexOf(actif) : (pas > 0 ? -1 : visibles.length);
            activer(visibles[Math.max(0, Math.min(visibles.length - 1, position + pas))] || null);
        } else if (evenement.key === "Enter") {
            evenement.preventDefault();
            if (menu.hidden) ouvrir();
            else if (actif || visibles.length === 1) choisir(actif || visibles[0]);
        }
    });
    liste.addEventListener("mousedown", evenement => evenement.preventDefault());
    liste.addEventListener("click", evenement => {
        const option = evenement.target.closest("[role=option]");
        if (option) choisir(option);
    });
    combobox.addEventListener("focusout", evenement => {
        if (evenement.relatedTarget && !combobox.contains(evenement.relatedTarget)) fermer();
    });
    document.addEventListener("pointerdown", evenement => {
        if (!selecteur.contains(evenement.target)) fermer();
    });

    secours.hidden = true;
    combobox.hidden = false;
}
