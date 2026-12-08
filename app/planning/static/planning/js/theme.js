(() => {
    const racine = document.documentElement;
    const cle = "dispo-theme";
    let preference = lirePreference();

    function lirePreference() {
        try {
            const valeur = localStorage.getItem(cle);
            if (valeur === "light" || valeur === "dark") return valeur;
        } catch {
            // Le réglage système reste disponible sans stockage.
        }
        return "system";
    }

    function appliquerPreference() {
        racine.dataset.theme = preference;
    }

    appliquerPreference();

    document.addEventListener("DOMContentLoaded", () => {
        const selecteurs = document.querySelectorAll("[data-preference-theme]");

        function actualiser() {
            appliquerPreference();
            for (const selecteur of selecteurs) {
                selecteur.value = preference;
                selecteur.closest("[data-controle-theme]").hidden = false;
            }
        }

        for (const selecteur of selecteurs) {
            selecteur.addEventListener("change", () => {
                preference = selecteur.value;
                try {
                    if (preference === "system") localStorage.removeItem(cle);
                    else localStorage.setItem(cle, preference);
                } catch {
                    // Le choix s’applique à la page même sans persistance.
                }
                actualiser();
            });
        }

        window.addEventListener("storage", evenement => {
            if (evenement.storageArea === localStorage &&
                (evenement.key === cle || evenement.key === null)) {
                preference = lirePreference();
                actualiser();
            }
        });

        actualiser();
    });
})();
