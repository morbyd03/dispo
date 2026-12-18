"use strict";

const selecteurFrise = ".frise-horizontale, .frise-mobile-grille";
const frises = document.querySelectorAll(selecteurFrise);
if (frises.length) {
    const segments = () => document.querySelectorAll(`:is(${selecteurFrise}) .frise-segment:not([data-editeur-visualise])`);

    function ajusterEtiquettes() {
        for (const segment of segments()) {
            const texte = segment.firstElementChild;
            const style = getComputedStyle(texte);
            const espaceHorizontal = parseFloat(style.columnGap);
            const espaceVertical = parseFloat(style.rowGap);
            const rectangle = segment.getBoundingClientRect();
            const largeur = rectangle.width - 2 * espaceHorizontal;
            const hauteur = rectangle.height - 2 * espaceVertical;
            const [code, horaires] = [...texte.children].map(element => element.getBoundingClientRect());

            if (Math.max(code.width, horaires.width) <= largeur &&
                code.height + espaceVertical + horaires.height <= hauteur) {
                segment.dataset.affichage = "empile";
            } else if (code.width + espaceHorizontal + horaires.width <= largeur &&
                       Math.max(code.height, horaires.height) <= hauteur) {
                segment.dataset.affichage = "ligne";
            } else {
                segment.dataset.affichage = code.width <= largeur && code.height <= hauteur ? "code" : "aucun";
            }
        }
    }

    const observateur = new ResizeObserver(ajusterEtiquettes);
    for (const frise of frises) observateur.observe(frise);
    document.fonts.ready.then(ajusterEtiquettes);

    const infobulle = document.createElement("div");
    infobulle.className = "dispo-surface frise-infobulle";
    // Le libellé complet est déjà porté par le segment pour les lecteurs d'écran.
    infobulle.setAttribute("aria-hidden", "true");
    infobulle.hidden = true;
    document.body.append(infobulle);

    let cible = null;
    let survol = false;
    let fermeture;

    const fragmentEditeur = segment => segment?.hasAttribute("data-editeur-fragment");

    function masquer() {
        clearTimeout(fermeture);
        cible = null;
        infobulle.hidden = true;
    }

    function positionner() {
        if (!cible) return;
        const rectangle = cible.getBoundingClientRect();
        const {clientWidth, clientHeight} = document.documentElement;
        const espace = fragmentEditeur(cible)
            ? cible.closest(".calendrier-espace-editeur").getBoundingClientRect() : null;
        if (rectangle.bottom <= Math.max(0, espace?.top ?? 0) ||
            rectangle.top >= Math.min(clientHeight, espace?.bottom ?? clientHeight) || rectangle.width === 0) {
            masquer();
            return;
        }
        const largeur = infobulle.offsetWidth;
        const hauteur = infobulle.offsetHeight;
        const gauche = rectangle.left + (rectangle.width - largeur) / 2;
        const bas = rectangle.bottom + 5;
        infobulle.style.left = `${Math.max(8, Math.min(gauche, clientWidth - largeur - 8))}px`;
        infobulle.style.top = `${bas + hauteur <= clientHeight - 8 ? bas : Math.max(8, rectangle.top - hauteur - 5)}px`;
    }

    function afficher(segment, parSurvol = false) {
        clearTimeout(fermeture);
        cible = segment;
        survol = parSurvol;
        infobulle.classList.toggle("frise-infobulle-editeur", fragmentEditeur(segment));
        infobulle.textContent = segment.getAttribute("aria-label");
        infobulle.hidden = false;
        positionner();
    }

    function quitter() {
        clearTimeout(fermeture);
        fermeture = setTimeout(() => {
            if (cible !== document.activeElement) masquer();
        }, 140);
    }

    const lies = new WeakSet();
    function lier(segment) {
        if (lies.has(segment)) return;
        lies.add(segment);
        segment.removeAttribute("title");
        segment.addEventListener("mouseenter", () => afficher(segment, true));
        segment.addEventListener("focus", () => afficher(segment));
        if (fragmentEditeur(segment)) {
            segment.addEventListener("mouseleave", () => {
                if (cible === segment) masquer();
            });
            segment.addEventListener("blur", () => {
                if (cible === segment && !survol) masquer();
            });
        } else {
            segment.addEventListener("mouseleave", quitter);
            segment.addEventListener("blur", quitter);
        }
        if (segment.hasAttribute("data-detail-frise")) {
            segment.addEventListener("click", () => {
                segment.focus({preventScroll: true});
                afficher(segment);
            });
        }
    }
    for (const segment of segments()) lier(segment);
    document.addEventListener("calendrier:projection", evenement => {
        if (cible && !cible.isConnected) masquer();
        for (const segment of evenement.target.querySelectorAll(".frise-segment")) lier(segment);
        ajusterEtiquettes();
    });
    infobulle.addEventListener("mouseenter", () => clearTimeout(fermeture));
    infobulle.addEventListener("mouseleave", quitter);
    document.querySelector("[data-editeur-hebdomadaire]")?.addEventListener("mouseenter", () => {
        if (fragmentEditeur(cible)) masquer();
    });
    document.addEventListener("calendrier:fragment-selectionne", evenement => {
        if (cible === evenement.target) masquer();
    });
    document.addEventListener("keydown", evenement => { if (evenement.key === "Escape") masquer(); });
    window.addEventListener("resize", positionner);
    document.addEventListener("scroll", () => {
        if (fragmentEditeur(cible) && survol) masquer();
        else positionner();
    }, {passive: true, capture: true});
    window.addEventListener("pagehide", () => {
        if (fragmentEditeur(cible)) masquer();
    });
}
