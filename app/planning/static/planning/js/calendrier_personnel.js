"use strict";

(() => {
    const page = document.getElementById("calendrier-page");
    const mobile = window.matchMedia("(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)");
    const urlSemaine = page.dataset.urlSemaine;
    if (urlSemaine) {
        let bascule = false;
        function ouvrirSemaineSurOrdinateur() {
            if (!mobile.matches && !bascule) {
                bascule = true;
                window.location.replace(urlSemaine);
            }
            return bascule;
        }
        mobile.addEventListener("change", ouvrirSemaineSurOrdinateur);
        window.addEventListener("pageshow", ouvrirSemaineSurOrdinateur);
        if (ouvrirSemaineSurOrdinateur()) return;
    }

    const barreTemps = page.querySelector(".calendrier-barre-temporelle");
    if (!barreTemps) return;
    const entete = document.querySelector(".dispo-entete");
    const barrePrincipale = document.querySelector(".dispo-barre-mobile");
    const options = entete.querySelector(".calendrier-options");
    const indicateurs = barreTemps.querySelector("[data-vue-active]");
    const vues = [...indicateurs.querySelectorAll("[data-lien-vue]")];
    const indexVue = vues.findIndex(lien => lien.dataset.lienVue === indicateurs.dataset.vueActive);
    const mini = document.getElementById("mini-calendrier-personnel");
    const defilementCalendrier = page.querySelector(".calendrier-mois, [data-frise-mobile]");
    const defilementEditeur = page.querySelector(".calendrier-espace-editeur");
    const defilementActif = () => !mobile.matches && defilementEditeur?.clientHeight
        ? defilementEditeur : defilementCalendrier;
    const cleRetour = "dispo-calendrier-position-retour";
    const hauteurUtile = defilement => Math.max(0, defilement.scrollHeight - defilement.clientHeight);
    let geste = null;
    let ignorerClicJusqua = 0;

    function mesurerPage() {
        const fenetre = window.visualViewport;
        if (!mobile.matches || !fenetre || fenetre.scale !== 1) {
            page.style.removeProperty("--hauteur-calendrier-mobile");
            return;
        }
        const haut = page.getBoundingClientRect().top + window.scrollY;
        const bas = barrePrincipale?.getBoundingClientRect().height ?? 0;
        page.style.setProperty("--hauteur-calendrier-mobile", `${fenetre.height - haut - bas}px`);
    }

    const cadre = new ResizeObserver(mesurerPage);
    cadre.observe(entete);
    if (barrePrincipale) cadre.observe(barrePrincipale);
    window.visualViewport?.addEventListener("resize", mesurerPage);
    mobile.addEventListener("change", mesurerPage);
    mesurerPage();

    function memoriserPosition() {
        const defilement = defilementActif();
        const hauteur = hauteurUtile(defilement);
        if (!hauteur || !defilement.clientHeight) return;
        try {
            sessionStorage.setItem(cleRetour, JSON.stringify({
                vue: indicateurs.dataset.vueActive, position: defilement.scrollTop / hauteur,
            }));
        } catch {}
    }

    document.addEventListener("calendrier:memoriser-position", memoriserPosition);
    window.addEventListener("pageshow", evenement => {
        const defilement = defilementActif();
        if (evenement.persisted || !defilement.clientHeight) return;
        let retour;
        try {
            retour = JSON.parse(sessionStorage.getItem(cleRetour));
            sessionStorage.removeItem(cleRetour);
        } catch {}
        const position = window.history.state?.positionCalendrier ??
            (window.location.search && retour?.vue === indicateurs.dataset.vueActive ? retour.position : null);
        if (Number.isFinite(position)) defilement.scrollTop = position * hauteurUtile(defilement);
    });
    window.addEventListener("pagehide", () => {
        const defilement = defilementActif();
        const hauteur = hauteurUtile(defilement);
        if (!hauteur || !defilement.clientHeight) return;
        window.history.replaceState({
            ...window.history.state, positionCalendrier: defilement.scrollTop / hauteur,
        }, "");
    });

    document.addEventListener("click", evenement => {
        if (!evenement.defaultPrevented && !evenement.metaKey && !evenement.ctrlKey &&
            !evenement.altKey && !evenement.shiftKey && evenement.target.closest(
                ".calendrier-plus, .calendrier-declarer, a.frise-segment, [data-retour-calendrier], [data-editeur-classique]",
            )) memoriserPosition();
        if (options.open && !options.contains(evenement.target)) options.open = false;
    });
    options.addEventListener("keydown", evenement => {
        if (evenement.key !== "Escape") return;
        evenement.preventDefault();
        options.open = false;
        options.querySelector("summary").focus();
    });

    function modeDuGeste(cible) {
        if (barreTemps.contains(cible) && !cible.closest("form")) return "vue";
        if (cible.closest("button, input, select, textarea, label, details, dialog, .calendrier-menu, .calendrier-plus, .calendrier-agent-actif, .dispo-barre-mobile")) return null;
        if (cible.closest("[data-geste-periode]")) return "periode";
        if (!cible.closest("a:not(.dispo-marque)") && cible.closest("[data-geste-vue]")) return "vue";
        return null;
    }

    function annulerGeste() {
        geste = null;
    }

    // L’origine détermine le mode. L’axe choisi au premier mouvement franc
    // reste verrouillé pendant le reste du geste.
    document.addEventListener("touchstart", evenement => {
        if (evenement.touches.length !== 1) {
            if (geste) ignorerClicJusqua = performance.now() + 400;
            annulerGeste();
            return;
        }
        ignorerClicJusqua = 0;
        annulerGeste();
        if (!mobile.matches || options.open || !mini.hidden || document.querySelector(
            ".dispo-compte[open], dialog[open], .modal-overlay:not([hidden]), .calendrier-combobox-liste[aria-expanded=true]",
        )) return;
        const mode = modeDuGeste(evenement.target);
        if (!mode) return;
        const {clientX: x, clientY: y, identifier} = evenement.touches[0];
        const bord = x < 18 || x > document.documentElement.clientWidth - 18;
        geste = {x, y, identifier, mode, bord, axe: null};
    }, {passive: true});

    function mesurerGeste(doigt) {
        const dx = doigt.clientX - geste.x;
        const dy = doigt.clientY - geste.y;
        const horizontal = Math.abs(dx), vertical = Math.abs(dy);
        if (!geste.axe && Math.max(horizontal, vertical) >= 14) {
            if (horizontal >= 1.5 * vertical) geste.axe = "horizontal";
            else if (vertical >= 1.25 * horizontal) geste.axe = "vertical";
        }
        return {dx, horizontal, vertical};
    }

    document.addEventListener("touchmove", evenement => {
        if (!geste || evenement.touches.length !== 1) return;
        mesurerGeste(evenement.touches[0]);
        if (!geste.bord && geste.axe === "horizontal" && evenement.cancelable) evenement.preventDefault();
    }, {passive: false});

    document.addEventListener("touchend", evenement => {
        if (!geste) return;
        const doigt = Array.from(evenement.changedTouches).find(touche => touche.identifier === geste.identifier);
        if (!doigt || evenement.touches.length) {
            annulerGeste();
            return;
        }
        const {dx, horizontal, vertical} = mesurerGeste(doigt);
        const {mode, axe, bord} = geste;
        annulerGeste();
        if (Math.max(horizontal, vertical) >= 14) ignorerClicJusqua = performance.now() + 400;
        if (bord || axe !== "horizontal" || horizontal < 45 || horizontal < 1.5 * vertical) return;
        if (evenement.cancelable) evenement.preventDefault();
        const pas = dx < 0 ? 1 : -1;
        const lien = mode === "periode"
            ? barreTemps.querySelector(`[data-pas-periode="${pas}"]`)
            : vues[indexVue + pas];
        if (lien && document.dispatchEvent(new CustomEvent("calendrier:naviguer", {
            cancelable: true, detail: {url: lien.href, interaction: evenement.isTrusted},
        }))) window.location.assign(lien.href);
    }, {passive: false});

    document.addEventListener("touchcancel", () => {
        if (geste) ignorerClicJusqua = performance.now() + 400;
        annulerGeste();
    }, {passive: true});

    document.addEventListener("click", evenement => {
        if ((evenement.detail === 0 && evenement.pointerType !== "touch") || performance.now() >= ignorerClicJusqua ||
            !evenement.target.closest("[data-geste-periode], [data-geste-vue]")) return;
        evenement.preventDefault();
        evenement.stopImmediatePropagation();
    }, {capture: true});
})();
