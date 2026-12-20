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
    // Menu « … » de la barre (G7). Les liens de vue sont ceux du sélecteur, ou ceux du menu
    // lorsque l'agent a masqué le sélecteur : le balayage de la barre change toujours de vue.
    const options = barreTemps.querySelector(".calendrier-options");
    const vueActive = barreTemps.dataset.vueActive;
    const vues = [...barreTemps.querySelectorAll("[data-lien-vue]")];
    const indexVue = vues.findIndex(lien => lien.dataset.lienVue === vueActive);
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
        // Le menu « … » s'ouvre au-dessus de la barre : sa hauteur utile en dépend.
        page.style.setProperty("--hauteur-barre-calendrier", `${barreTemps.getBoundingClientRect().height}px`);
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
    cadre.observe(barreTemps);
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
                vue: vueActive, position: defilement.scrollTop / hauteur,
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
            (window.location.search && retour?.vue === vueActive ? retour.position : null);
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
    });

    // Puce d'agent de l'en-tête (G7) : sur mobile, la ligne du sélecteur d'agent reste repliée
    // jusqu'à son ouverture. Sans ce script, la ligne reste affichée.
    const puceAgent = document.querySelector("[data-puce-agent]");
    const ligneAgent = page.querySelector(".calendrier-agent-actif");
    function deplierAgent(ouvert, {focus = false} = {}) {
        page.classList.toggle("calendrier-agent-replie", !ouvert);
        puceAgent.setAttribute("aria-expanded", String(ouvert));
        if (!ouvert) {
            if (focus) puceAgent.focus();
            return;
        }
        const liste = ligneAgent.querySelector(".calendrier-combobox:not([hidden]) .calendrier-combobox-liste");
        if (liste?.getClientRects().length) {
            liste.focus({preventScroll: true});
            liste.click();
        } else {
            ligneAgent.querySelector("a, button:not([hidden]), select")?.focus();
        }
    }
    if (puceAgent && ligneAgent) {
        page.classList.add("calendrier-agent-replie");
        puceAgent.hidden = false;
        puceAgent.addEventListener("click", () => deplierAgent(page.classList.contains("calendrier-agent-replie")));
        document.addEventListener("pointerdown", evenement => {
            if (!page.classList.contains("calendrier-agent-replie") && !ligneAgent.contains(evenement.target) &&
                !puceAgent.contains(evenement.target)) deplierAgent(false);
        });
        for (const element of [ligneAgent, puceAgent]) {
            element.addEventListener("keydown", evenement => {
                if (evenement.key === "Escape" && !evenement.defaultPrevented && mobile.matches &&
                    !page.classList.contains("calendrier-agent-replie")) {
                    evenement.preventDefault();
                    deplierAgent(false, {focus: true});
                }
            });
        }
    }

    function modeDuGeste(cible) {
        if (cible.closest(".calendrier-options")) return null;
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
