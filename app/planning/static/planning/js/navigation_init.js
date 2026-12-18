"use strict";

{
    let choix = null;
    try {
        choix = localStorage.getItem("dispo-navigation-compacte");
    } catch {
        // La largeur décide seule lorsque le stockage est indisponible.
    }
    if (choix === "true" || (choix !== "false" && !matchMedia("(min-width: 1100px)").matches)) {
        document.documentElement.dataset.navigationCompacte = "true";
    }
}
