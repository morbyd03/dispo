"use strict";

// Menus « … » : <details> reste utilisable sans ce script, qui ajoute la fermeture attendue d'un menu.
const menusOuverts = () => [...document.querySelectorAll("[data-menu-secondaire][open]")];

function fermerMenu(menu) {
    const focusInterne = menu.contains(document.activeElement);
    menu.open = false;
    if (focusInterne) menu.querySelector("summary").focus();
}

document.addEventListener("toggle", evenement => {
    const menu = evenement.target;
    if (!menu.matches?.("[data-menu-secondaire]") || !menu.open) return;
    for (const autre of menusOuverts()) if (autre !== menu) autre.open = false;
    menu.querySelector("ul").scrollIntoView({block: "nearest"});
}, true);

document.addEventListener("click", evenement => {
    for (const menu of menusOuverts()) {
        if (!menu.contains(evenement.target)) menu.open = false;
        else if (evenement.target.closest(".dispo-entree-menu")) fermerMenu(menu);
    }
});

document.addEventListener("focusout", evenement => {
    const menu = evenement.target.closest?.("[data-menu-secondaire][open]");
    if (menu && evenement.relatedTarget && !menu.contains(evenement.relatedTarget)) menu.open = false;
});

document.addEventListener("keydown", evenement => {
    if (evenement.key !== "Escape" || evenement.defaultPrevented) return;
    const [menu] = menusOuverts();
    if (!menu) return;
    evenement.preventDefault();
    menu.open = false;
    menu.querySelector("summary").focus();
});
