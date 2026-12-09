"use strict";

for (const message of document.querySelectorAll("[data-toast]")) {
    const bouton = message.querySelector("[data-fermer-toast]");
    let delai;
    function masquer() {
        if (document.activeElement === bouton) {
            const titre = message.closest("main")?.querySelector("h1");
            if (titre) {
                titre.setAttribute("tabindex", "-1");
                titre.focus();
            }
        }
        message.hidden = true;
    }
    function programmer() {
        clearTimeout(delai);
        if (!message.matches(":hover, :focus-within")) delai = setTimeout(masquer, 10000);
    }
    for (const evenement of ["mouseenter", "mouseleave", "focusin", "focusout"]) {
        message.addEventListener(evenement, () => requestAnimationFrame(programmer));
    }
    bouton.hidden = false;
    bouton.addEventListener("click", masquer);
    programmer();
}
