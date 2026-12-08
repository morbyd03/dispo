"use strict";

const fiche = document.querySelector("[data-fiche]");
if (fiche) {
    const navigation = fiche.querySelector("[data-onglets]");
    const onglets = [...navigation.querySelectorAll("a")];
    const rubriques = [...fiche.querySelectorAll("[data-rubrique-fiche]")];
    const bureau = matchMedia("(min-width: 801px)");
    let active = fiche.dataset.rubrique;

    function afficher(id) {
        if (!rubriques.some(rubrique => rubrique.id === id)) return;
        active = id;
        for (const [index, rubrique] of rubriques.entries()) {
            const onglet = onglets[index];
            const panneau = rubrique.querySelector(".fiche-panneau");
            const selection = rubrique.id === active;
            rubrique.hidden = bureau.matches && !selection;
            if (bureau.matches) {
                rubrique.open = true;
                onglet.setAttribute("aria-selected", String(selection));
                onglet.tabIndex = selection ? 0 : -1;
                panneau.tabIndex = 0;
            } else {
                if (selection) rubrique.open = true;
                panneau.removeAttribute("tabindex");
            }
        }
    }

    function adapter() {
        const ongletsVisibles = bureau.matches;
        fiche.dataset.mode = ongletsVisibles ? "onglets" : "accordeons";
        navigation.hidden = !ongletsVisibles;
        if (ongletsVisibles) navigation.setAttribute("role", "tablist");
        else navigation.removeAttribute("role");
        for (const [index, rubrique] of rubriques.entries()) {
            const onglet = onglets[index];
            const panneau = rubrique.querySelector(".fiche-panneau");
            if (ongletsVisibles) {
                onglet.setAttribute("role", "tab");
                onglet.setAttribute("aria-controls", panneau.id);
                panneau.setAttribute("role", "tabpanel");
                panneau.setAttribute("aria-labelledby", onglet.id);
            } else {
                rubrique.open = rubrique.id === active;
                panneau.removeAttribute("role");
                panneau.removeAttribute("aria-labelledby");
            }
        }
        afficher(active);
    }

    function lireAncre() {
        const id = location.hash.slice(1);
        afficher(id || fiche.dataset.rubrique);
    }

    function activerOnglet(onglet) {
        history.replaceState(history.state, "", onglet.hash);
        afficher(onglet.hash.slice(1));
    }

    for (const onglet of onglets) {
        onglet.addEventListener("click", evenement => {
            if (evenement.ctrlKey || evenement.metaKey || evenement.shiftKey || evenement.altKey) return;
            evenement.preventDefault();
            activerOnglet(onglet);
        });
    }
    navigation.addEventListener("keydown", evenement => {
        const index = onglets.indexOf(evenement.target);
        if (index < 0) return;
        const positions = {
            ArrowLeft: (index + onglets.length - 1) % onglets.length,
            ArrowRight: (index + 1) % onglets.length,
            Home: 0,
            End: onglets.length - 1,
        };
        if (!Object.hasOwn(positions, evenement.key)) return;
        evenement.preventDefault();
        const onglet = onglets[positions[evenement.key]];
        activerOnglet(onglet);
        onglet.focus();
    });
    for (const rubrique of rubriques) {
        rubrique.querySelector("summary").addEventListener("click", () => {
            if (!bureau.matches && !rubrique.open) {
                active = rubrique.id;
                history.replaceState(history.state, "", "#" + active);
            }
        });
    }
    bureau.addEventListener("change", adapter);
    window.addEventListener("hashchange", lireAncre);
    lireAncre();
    adapter();
}

const projectionHabilitations = document.querySelector("#projection-habilitations");
if (projectionHabilitations) {
    const fiche = projectionHabilitations.closest("form");
    const config = JSON.parse(projectionHabilitations.textContent);
    const panneau = fiche.querySelector("[data-projection]");
    panneau.hidden = false;
    function projeter() {
        const choix = new FormData(fiche);
        const directs = new Set(choix.getAll("delegations"));
        const profils = choix.getAll("profils").flatMap(pk => config.profils[pk] || []);
        const effectifs = new Set();
        const liste = panneau.querySelector("ul");
        liste.replaceChildren();
        for (const [code, [libelle, dependances]] of Object.entries(config.droits)) {
            if (config.actif && (choix.has("administrateur_dispo") || directs.has(code) || profils.includes(code))
                    && dependances.every(d => effectifs.has(d))) {
                effectifs.add(code);
                const li = document.createElement("li");
                li.textContent = libelle;
                liste.append(li);
            }
        }
        if (!effectifs.size) {
            const li = document.createElement("li");
            li.textContent = "Aucun droit supplémentaire";
            liste.append(li);
        }
    }
    fiche.addEventListener("change", projeter);
    projeter();
}
