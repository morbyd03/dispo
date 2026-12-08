"use strict";

try {
    if (localStorage.getItem("dispo-navigation-compacte") === "true") {
        document.documentElement.dataset.navigationCompacte = "true";
    }
} catch {
    // Conserver la navigation déployée lorsque le stockage est indisponible.
}
