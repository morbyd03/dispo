"use strict";

function activerRecherche(formulaire) {
    const resultats = document.getElementById(formulaire.dataset.rechercheDynamique);
    const etat = formulaire.parentElement.querySelector("[data-etat-recherche]");
    const nomRecherche = formulaire.dataset.champRecherche || "recherche";
    const recherche = formulaire.elements[nomRecherche];
    const tri = formulaire.elements.tri;
    const ordre = formulaire.elements.ordre;
    const compteurFiltres = formulaire.querySelector("[data-nombre-filtres]");
    const criteresActifs = formulaire.querySelector("[data-criteres-actifs]");
    const indicationTri = formulaire.querySelector("[data-indication-tri]");
    const matrice = formulaire.hasAttribute?.("data-recherche-matrice");
    const protection = typeof protectionsSaisie === "undefined" ? null : protectionsSaisie.get(resultats);
    let adresseAffichee = location.href;
    let temporisation;
    let requete;
    const selection = new Set();
    const champsSelection = () => resultats.querySelectorAll('input[name="agents"], input[data-ligne]');
    const identifiantSelection = champ => champ.value.split("|", 1)[0];

    function memoriserSelection() {
        for (const champ of champsSelection()) {
            const id = identifiantSelection(champ);
            if (champ.checked) selection.add(id);
            else selection.delete(id);
        }
    }

    function restaurerSelection() {
        let visibles = 0;
        for (const champ of champsSelection()) {
            champ.checked = selection.has(identifiantSelection(champ));
            if (champ.checked) visibles++;
        }
        const masquees = selection.size - visibles;
        if (masquees) etat.textContent = `${masquees} sélection(s) hors des filtres, conservée(s) pour le retour.`;
    }

    function adresse() {
        const url = new URL(formulaire.getAttribute("action"), document.baseURI);
        for (const [nom, valeur] of new FormData(formulaire)) {
            if (valeur) url.searchParams.append(nom, valeur);
        }
        return url;
    }

    function actualiserIndications() {
        const filtres = [...new FormData(formulaire)].filter(
            ([nom, valeur]) => valeur && ![nomRecherche, "tri", "ordre"].includes(nom),
        );
        if (compteurFiltres) compteurFiltres.textContent = filtres.length ? `(${filtres.length})` : "";
        if (criteresActifs) {
            criteresActifs.replaceChildren();
            for (const [nom] of filtres) {
                const champ = formulaire.elements[nom];
                const texte = champ.selectedOptions?.[0]?.textContent || champ.labels?.[0]?.textContent;
                const bouton = document.createElement("button");
                bouton.type = "button";
                bouton.className = "dispo-bouton dispo-bouton-neutre";
                bouton.textContent = (texte?.trim() || nom) + " ×";
                bouton.setAttribute("aria-label", "Retirer le filtre " + (texte?.trim() || nom));
                bouton.addEventListener("click", () => {
                    if (champ.type === "checkbox") champ.checked = false;
                    else champ.value = "";
                    champ.focus();
                    champ.dispatchEvent(new Event("change", {bubbles: true}));
                    formulaire.querySelector("[data-reinitialiser]")?.focus();
                });
                criteresActifs.append(bouton);
            }
            criteresActifs.hidden = !filtres.length;
        }
        if (indicationTri && tri && ordre) {
            indicationTri.textContent = `${tri.selectedOptions[0].textContent} ${ordre.value === "desc" ? "↓" : "↑"}`;
        }
    }

    function interrompre() {
        clearTimeout(temporisation);
        requete?.abort();
    }

    function mettreEnAttente() {
        if (!matrice) return;
        etat.textContent = "Chargement des résultats…";
        resultats.hidden = true;
        resultats.dispatchEvent(new Event("dispo:matrice-en-attente"));
    }

    function synchroniserChamps(url) {
        const parametres = new URL(url).searchParams;
        for (const champ of formulaire.elements) {
            if (!champ.name) continue;
            const valeur = parametres.get(champ.name);
            if (champ.type === "checkbox") {
                champ.checked = parametres.has(champ.name) && !["", "0", "false"].includes(valeur.toLowerCase());
            } else {
                champ.value = valeur ?? champ.dataset?.defaut ?? "";
                if (champ.tagName === "SELECT" && champ.selectedIndex < 0) champ.selectedIndex = 0;
            }
        }
        actualiserIndications();
    }

    function conserverSaisie() {
        if (!protection?.modifie()) return false;
        synchroniserChamps(adresseAffichee);
        if (location.href !== adresseAffichee) history.pushState(null, "", adresseAffichee);
        etat.textContent = "La saisie a été conservée. Terminez votre décision ou effacez votre saisie avant de changer les filtres.";
        return true;
    }

    async function charger(url, historique = true, focusTri = null) {
        interrompre();
        if (conserverSaisie()) {
            resultats.removeAttribute("aria-busy");
            return;
        }
        mettreEnAttente();
        const controleur = new AbortController();
        requete = controleur;
        if (!matrice) etat.textContent = "Chargement des résultats…";
        resultats.setAttribute("aria-busy", "true");
        try {
            const reponse = await fetch(url, {
                headers: {"X-Dispo-Resultats": "1"},
                cache: "no-store",
                redirect: "manual",
                signal: controleur.signal,
            });
            if (controleur.signal.aborted || conserverSaisie()) return;
            if (reponse.type === "opaqueredirect" || [401, 403, 404].includes(reponse.status)) {
                resultats.replaceChildren();
                location.assign(url);
                return;
            }
            if (!reponse.ok || reponse.headers.get("X-Dispo-Resultats") !== "1") {
                throw new Error("Résultats indisponibles");
            }
            const html = await reponse.text();
            if (controleur.signal.aborted || conserverSaisie()) return;
            if (matrice) memoriserSelection();
            resultats.innerHTML = html;
            protection?.actualiser();
            resultats.dispatchEvent(new Event("dispo:resultats-charges"));
            adresseAffichee = url.href;
            resultats.hidden = false;
            etat.textContent = "";
            if (matrice) {
                restaurerSelection();
                const options = resultats.querySelector("[data-options-qualification]")?.content.querySelector("select");
                if (options) formulaire.elements.qualification.replaceChildren(...options.children);
                resultats.dispatchEvent(new Event("dispo:matrice-chargee"));
            }
            resultats.querySelector("[data-compteur]")?.setAttribute("role", "status");
            if (historique && url.href !== location.href) history.pushState(null, "", url);
            if (focusTri) {
                [...resultats.querySelectorAll("[data-tri]")]
                    .find(lien => lien.dataset.tri === focusTri)?.focus({preventScroll: true});
            }
        } catch {
            if (!controleur.signal.aborted) {
                etat.textContent = "La recherche a échoué. Réessayez.";
            }
        } finally {
            if (requete === controleur && !controleur.signal.aborted) {
                resultats.removeAttribute("aria-busy");
            }
        }
    }

    formulaire.querySelector("[data-valider-recherche]").hidden = true;
    formulaire.dataset.active = "";
    const mobile = matchMedia("(max-width: 1000px)");
    const adapter = () => {
        for (const panneau of formulaire.querySelectorAll("[data-panneau-filtres]")) {
            panneau.open = !mobile.matches;
        }
    };
    mobile.addEventListener("change", adapter);
    adapter();
    actualiserIndications();

    formulaire.addEventListener("submit", evenement => {
        evenement.preventDefault();
        charger(adresse());
    });
    let composition = false;
    const programmer = () => {
        interrompre();
        mettreEnAttente();
        temporisation = setTimeout(() => charger(adresse()), 300);
    };
    recherche.addEventListener("compositionstart", () => { composition = true; interrompre(); });
    recherche.addEventListener("compositionend", () => { composition = false; programmer(); });
    recherche.addEventListener("input", () => { if (!composition) programmer(); });
    formulaire.addEventListener("change", evenement => {
        if (evenement.target === recherche) return;
        if (matrice && evenement.target === formulaire.elements.categorie) {
            formulaire.elements.qualification.value = "";
        }
        actualiserIndications();
        charger(adresse());
    });
    const simple = evenement => evenement.button === 0
        && !evenement.metaKey && !evenement.altKey && !evenement.ctrlKey && !evenement.shiftKey;
    function reinitialiser(evenement) {
        if (!simple(evenement)) return;
        evenement.preventDefault();
        const url = new URL(evenement.currentTarget.href);
        synchroniserChamps(url);
        charger(url);
    }
    formulaire.querySelector("[data-reinitialiser]")?.addEventListener("click", reinitialiser);
    if (matrice) document.getElementById("montrer-lot")?.addEventListener("click", reinitialiser);
    resultats.addEventListener("click", evenement => {
        const lien = evenement.target.closest("[data-tri]");
        if (!lien || !simple(evenement) || !tri || !ordre) return;
        evenement.preventDefault();
        ordre.value = tri.value === lien.dataset.tri && ordre.value === "asc" ? "desc" : "asc";
        tri.value = lien.dataset.tri;
        actualiserIndications();
        charger(adresse(), true, document.activeElement === lien ? tri.value : null);
    });
    window.addEventListener("popstate", () => {
        synchroniserChamps(location.href);
        charger(new URL(location.href), false);
    });
    window.addEventListener("pagehide", evenement => {
        interrompre();
        if (evenement.persisted && !protection) resultats.hidden = true;
    });
    window.addEventListener("pageshow", evenement => {
        if (evenement.persisted) {
            synchroniserChamps(location.href);
            charger(new URL(location.href), false);
        }
    });
}

for (const formulaire of document.querySelectorAll("[data-recherche-dynamique]")) {
    activerRecherche(formulaire);
}
