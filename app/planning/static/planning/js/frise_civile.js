"use strict";

const frisesPersonnelles = document.querySelectorAll(".calendrier-semaine, .frise-mobile-grille");
if (frisesPersonnelles.length) {
    const segments = [...document.querySelectorAll(".calendrier-personnel .frise-segment")];

    function ajusterEtiquettes() {
        for (const segment of segments) {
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
    for (const frise of frisesPersonnelles) observateur.observe(frise);
    document.fonts.ready.then(ajusterEtiquettes);

    const infobulle = document.createElement("div");
    infobulle.className = "dispo-surface frise-infobulle";
    // Le libellé complet est déjà porté par le segment pour les lecteurs d'écran.
    infobulle.setAttribute("aria-hidden", "true");
    infobulle.hidden = true;
    document.body.append(infobulle);

    let cible = null;
    let fermeture;

    function masquer() {
        cible = null;
        infobulle.hidden = true;
    }

    function positionner() {
        if (!cible) return;
        const rectangle = cible.getBoundingClientRect();
        const {clientWidth, clientHeight} = document.documentElement;
        if (rectangle.bottom <= 0 || rectangle.top >= clientHeight || rectangle.width === 0) {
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

    function afficher(segment) {
        clearTimeout(fermeture);
        cible = segment;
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

    for (const segment of segments) {
        segment.removeAttribute("title");
        segment.addEventListener("mouseenter", () => afficher(segment));
        segment.addEventListener("mouseleave", quitter);
        segment.addEventListener("focus", () => afficher(segment));
        segment.addEventListener("blur", quitter);
        if (segment.hasAttribute("data-detail-frise")) {
            segment.addEventListener("click", () => {
                segment.focus({preventScroll: true});
                afficher(segment);
            });
        }
    }
    infobulle.addEventListener("mouseenter", () => clearTimeout(fermeture));
    infobulle.addEventListener("mouseleave", quitter);
    document.addEventListener("keydown", evenement => { if (evenement.key === "Escape") masquer(); });
    window.addEventListener("resize", positionner);
    document.addEventListener("scroll", positionner, {passive: true, capture: true});
}
