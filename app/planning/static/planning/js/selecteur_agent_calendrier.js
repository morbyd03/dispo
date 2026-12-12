"use strict";

for (const selecteur of document.querySelectorAll("[data-selecteur-calendrier]")) {
    const combobox = selecteur.querySelector(".calendrier-combobox");
    const boutonListe = combobox.querySelector(".calendrier-combobox-liste");
    const champ = combobox.querySelector("input");
    const liste = combobox.querySelector("[role=listbox]");
    const menu = combobox.querySelector(".calendrier-menu");
    const annonce = menu.querySelector("[role=status]");
    const secours = selecteur.querySelector("form");
    const choix = [...liste.querySelectorAll("[role=option]")];
    const libelleInitial = champ.value;
    const mobile = window.matchMedia("(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)");
    const viewport = window.visualViewport;
    const entete = document.querySelector(".dispo-entete");
    const navigationPrincipale = document.querySelector(".dispo-barre-mobile");
    const versLeBas = !selecteur.closest(".calendrier-avec-surface");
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

    function positionner() {
        if (!mobile.matches || menu.hidden) return;
        const marge = parseFloat(getComputedStyle(menu).paddingInlineStart) / 2;
        const support = combobox.getBoundingClientRect();
        const hautVisible = viewport?.offsetTop ?? 0;
        const basVisible = hautVisible + (viewport?.height ?? window.innerHeight);
        const haut = Math.max(hautVisible, entete?.getBoundingClientRect().bottom ?? hautVisible) + marge;
        const basNavigation = navigationPrincipale?.getBoundingClientRect().top || basVisible;
        const bas = Math.min(basVisible, basNavigation) - marge;
        const hautAncre = versLeBas ? Math.max(haut, support.bottom + marge) : haut;
        const basAncre = versLeBas ? bas : Math.min(bas, support.top - marge);
        // Garder le champ et des résultats ensemble lorsque la place près du bouton se réduit.
        const espaceAncre = basAncre - hautAncre >= Math.min(3 * champ.offsetHeight, bas - haut);
        const hauteur = espaceAncre ? basAncre - hautAncre : bas - haut;
        const sousBouton = espaceAncre && versLeBas;
        menu.style.setProperty("--selecteur-agent-haut", sousBouton ? `${hautAncre - support.top}px` : "auto");
        menu.style.setProperty("--selecteur-agent-bas", sousBouton ? "auto" : `${support.bottom - (espaceAncre ? basAncre : bas)}px`);
        menu.style.setProperty("--selecteur-agent-hauteur", `${Math.max(0, hauteur)}px`);
    }

    function ajusterPosition() {
        if (mobile.matches && !menu.hidden) window.requestAnimationFrame(positionner);
    }

    function ouvrir() {
        menu.hidden = false;
        boutonListe.setAttribute("aria-expanded", "true");
        champ.setAttribute("aria-expanded", "true");
        champ.value = "";
        filtrer("");
        positionner();
    }

    function fermer() {
        if (menu.hidden) return;
        menu.hidden = true;
        boutonListe.setAttribute("aria-expanded", "false");
        champ.setAttribute("aria-expanded", "false");
        champ.value = libelleInitial;
        activer(null);
    }

    function adapter() {
        fermer();
        if (mobile.matches) menu.prepend(champ);
        else combobox.insertBefore(champ, menu.previousElementSibling);
    }

    function choisir(option, interaction) {
        const url = new URL(secours.action);
        url.searchParams.set("date", secours.elements.date.value);
        url.searchParams.set("vue", secours.elements.vue.value);
        if (option.dataset.agent) url.searchParams.set("agent", option.dataset.agent);
        fermer();
        selecteur.dispatchEvent(new Event("calendrier:memoriser-position", {bubbles: true}));
        if (selecteur.dispatchEvent(new CustomEvent("calendrier:naviguer", {
            bubbles: true, cancelable: true, detail: {url, interaction},
        }))) window.location.assign(url);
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
            else if (actif || visibles.length === 1) choisir(actif || visibles[0], evenement.isTrusted);
        }
    });
    liste.addEventListener("mousedown", evenement => evenement.preventDefault());
    liste.addEventListener("click", evenement => {
        const option = evenement.target.closest("[role=option]");
        if (option) choisir(option, evenement.isTrusted);
    });
    combobox.addEventListener("focusout", evenement => {
        if (evenement.relatedTarget && !combobox.contains(evenement.relatedTarget)) fermer();
    });
    document.addEventListener("pointerdown", evenement => {
        if (!selecteur.contains(evenement.target)) fermer();
    });

    adapter();
    mobile.addEventListener("change", adapter);
    window.addEventListener("resize", ajusterPosition);
    window.addEventListener("scroll", ajusterPosition, {passive: true});
    viewport?.addEventListener("resize", ajusterPosition);
    viewport?.addEventListener("scroll", ajusterPosition);
    secours.hidden = true;
    combobox.hidden = false;
}
