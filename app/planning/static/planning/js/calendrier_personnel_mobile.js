"use strict";

(() => {
    const calendrier = document.querySelector("[data-calendrier-mobile]");
    if (!calendrier) return;

    const defilement = calendrier.querySelector("[data-frise-mobile]");
    const grille = defilement.querySelector(".frise-mobile-grille");
    const page = document.querySelector(".calendrier-avec-frise-mobile");
    const entete = document.querySelector(".dispo-entete");
    const barre = document.querySelector(".dispo-barre-mobile");
    const options = document.querySelector(".calendrier-options-mobile");
    const bouton = options?.querySelector("[data-basculer-densite]");
    const {vue, date, aujourdHui, minute, urlAjout} = calendrier.dataset;
    const prefixe = "dispo-calendrier-personnel-densite-";
    const cle = prefixe + vue;
    const mobile = window.matchMedia("(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)");
    let initialise = false;
    let geste = null;
    let appui = null;
    let ignorerClicJusqua = 0;
    let hauteurFrise = 0;
    let hauteurVisible = 0;
    let centre = .5;

    function mesurerPage() {
        const fenetre = window.visualViewport;
        if (!mobile.matches || !fenetre || fenetre.scale !== 1) {
            page.style.removeProperty("--hauteur-calendrier-mobile");
            return;
        }
        const haut = page.getBoundingClientRect().top + window.scrollY;
        const bas = barre?.getBoundingClientRect().height ?? 0;
        page.style.setProperty("--hauteur-calendrier-mobile", `${fenetre.height - haut - bas}px`);
    }

    function memoriserCentre() {
        if (!hauteurFrise) return;
        centre = (defilement.scrollTop + hauteurVisible / 2) / hauteurFrise;
    }

    function positionner(proportion, point) {
        hauteurFrise = grille.offsetHeight;
        hauteurVisible = defilement.clientHeight;
        const limite = Math.max(0, hauteurFrise - hauteurVisible);
        defilement.scrollTop = Math.max(0, Math.min(limite, proportion * hauteurFrise - point));
        memoriserCentre();
    }

    function densiteOpposee() {
        return calendrier.dataset.densite === "compacte" ? "detaillee" : "compacte";
    }

    function actualiserBouton() {
        if (bouton) {
            bouton.textContent = densiteOpposee() === "compacte" ? "Affichage compact" : "Affichage détaillé";
            bouton.hidden = false;
        }
    }

    function changerDensite(densite, point) {
        if (densite === calendrier.dataset.densite) return;
        const proportion = (defilement.scrollTop + point) / grille.offsetHeight;
        calendrier.dataset.densite = densite;
        positionner(proportion, point);
        try { localStorage.setItem(cle, densite); } catch {}
        actualiserBouton();
    }

    function initialiser() {
        if (!mobile.matches || initialise) return;
        initialise = true;
        mesurerPage();
        try {
            const preference = localStorage.getItem(cle);
            if (preference === "compacte" || preference === "detaillee") calendrier.dataset.densite = preference;
        } catch {}
        actualiserBouton();
        const autourDeMaintenant = vue === "jour" && date === aujourdHui && calendrier.dataset.densite === "detaillee";
        positionner(autourDeMaintenant ? Number(minute) / 1440 : 0,
            autourDeMaintenant ? defilement.clientHeight / 3 : 0);
    }

    function ecart(touches) {
        return Math.hypot(touches[0].clientX - touches[1].clientX, touches[0].clientY - touches[1].clientY);
    }

    bouton?.addEventListener("click", () => {
        changerDensite(densiteOpposee(), defilement.clientHeight / 2);
        options.open = false;
        options.querySelector("summary").focus();
    });
    defilement.addEventListener("touchstart", evenement => {
        if (evenement.touches.length === 1) {
            const doigt = evenement.touches[0];
            appui = {x: doigt.clientX, y: doigt.clientY, deplace: false};
            return;
        }
        appui = null;
        geste = evenement.touches.length === 2 ? {initial: ecart(evenement.touches), applique: false} : null;
        ignorerClicJusqua = performance.now() + 400;
    }, {passive: true});
    defilement.addEventListener("touchmove", evenement => {
        if (appui && evenement.touches.length === 1) {
            const doigt = evenement.touches[0];
            appui.deplace ||= Math.hypot(doigt.clientX - appui.x, doigt.clientY - appui.y) > 12;
        }
        if (!geste || evenement.touches.length !== 2) return;
        if (evenement.cancelable) evenement.preventDefault();
        ignorerClicJusqua = performance.now() + 400;
        if (geste.applique || !geste.initial) return;
        const ratio = ecart(evenement.touches) / geste.initial;
        if (ratio > .82 && ratio < 1.22) return;
        geste.applique = true;
        const touches = evenement.touches;
        const milieu = (touches[0].clientY + touches[1].clientY) / 2 - defilement.getBoundingClientRect().top;
        const point = Math.max(0, Math.min(milieu, defilement.clientHeight));
        changerDensite(ratio <= .82 ? "compacte" : "detaillee", point);
    }, {passive: false});
    for (const nom of ["touchend", "touchcancel"]) {
        defilement.addEventListener(nom, evenement => {
            if (appui?.deplace) ignorerClicJusqua = performance.now() + 400;
            appui = null;
            if (geste && evenement.touches.length < 2) {
                geste = null;
                ignorerClicJusqua = performance.now() + 400;
            }
        }, {passive: true});
    }

    defilement.addEventListener("click", evenement => {
        if (evenement.detail !== 0 && performance.now() < ignorerClicJusqua) {
            evenement.preventDefault();
            evenement.stopImmediatePropagation();
            return;
        }
        if (evenement.detail === 0 || evenement.target.closest("a, .frise-segment, button")) return;
        const piste = evenement.target.closest("[data-date-frise]");
        if (!urlAjout || !piste || evenement.target.closest("[data-zone-civile]")) return;
        const jour = piste.dataset.dateFrise;
        if (jour < aujourdHui) return;
        const rectangle = piste.getBoundingClientRect();
        const heure = Math.floor((evenement.clientY - rectangle.top) / rectangle.height * 1440);
        if (heure < (jour === aujourdHui ? Number(minute) : 0) || heure >= 1440) return;
        const deuxChiffres = nombre => String(nombre).padStart(2, "0");
        const destination = new URL(urlAjout, window.location.origin);
        destination.searchParams.set("date", jour);
        destination.searchParams.set("heure", deuxChiffres(Math.floor(heure / 60)) + ":" + deuxChiffres(heure % 60));
        window.location.assign(destination);
    }, {capture: true});
    defilement.addEventListener("scroll", () => {
        if (grille.offsetHeight === hauteurFrise && defilement.clientHeight === hauteurVisible) memoriserCentre();
    }, {passive: true});
    new ResizeObserver(() => {
        if (!mobile.matches) return;
        if (grille.offsetHeight !== hauteurFrise || defilement.clientHeight !== hauteurVisible) {
            positionner(centre, defilement.clientHeight / 2);
        }
    }).observe(defilement);
    const cadre = new ResizeObserver(mesurerPage);
    if (entete) cadre.observe(entete);
    if (barre) cadre.observe(barre);
    window.visualViewport?.addEventListener("resize", mesurerPage);
    mobile.addEventListener("change", () => { mesurerPage(); initialiser(); });
    initialiser();
})();
