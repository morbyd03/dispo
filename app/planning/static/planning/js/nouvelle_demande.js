"use strict";

for (const formulaire of document.querySelectorAll("[data-nouvelle-demande]")) {
    const selecteur = formulaire.querySelector("#type-demande");
    const zoneSelecteur = formulaire.querySelector("[data-selecteur-demande]");
    const champs = formulaire.querySelector("[data-champs-demande]");
    const etat = formulaire.querySelector("[data-etat-demande]");
    const continuer = formulaire.querySelector("[data-valider-type]");
    const protection = protectionsSaisie.get(formulaire.closest("[data-fiche]"));
    let typeAffiche = selecteur.value;
    let requete;

    function afficherSelecteur() {
        zoneSelecteur.hidden = false;
        selecteur.disabled = false;
        champs.querySelectorAll("[data-resume-type], [data-changer-type]").forEach(element => { element.hidden = true; });
        if (continuer) continuer.hidden = true;
    }

    function afficherChamps(type, url, contenu) {
        champs.innerHTML = contenu;
        formulaire.setAttribute("action", url);
        formulaire.setAttribute("method", type ? "post" : "get");
        typeAffiche = type;
        formulaire.dataset.modifications = "";
        afficherSelecteur();
        activerElementsDemande(champs);
        protection?.actualiser(formulaire);
    }

    async function changerType() {
        const type = selecteur.value;
        requete?.abort();
        requete = null;
        champs.inert = false;
        formulaire.removeAttribute("aria-busy");
        etat.textContent = "";
        if (type === typeAffiche) return;
        if (protection && !protection.quitter(formulaire)) {
            selecteur.value = typeAffiche;
            return;
        }
        if (!type) {
            afficherChamps("", formulaire.dataset.selectionUrl, "");
            return;
        }
        const url = selecteur.selectedOptions[0].dataset.url;
        const controleur = new AbortController();
        requete = controleur;
        champs.inert = true;
        formulaire.setAttribute("aria-busy", "true");
        try {
            const reponse = await fetch(url, {
                headers: {"X-Dispo-Formulaire-Demande": "1"},
                cache: "no-store",
                redirect: "manual",
                signal: controleur.signal,
            });
            if (reponse.type === "opaqueredirect" && !controleur.signal.aborted) {
                location.assign(url);
                return;
            }
            if (!reponse.ok || reponse.headers.get("X-Dispo-Formulaire-Demande") !== "1") {
                throw new Error("Formulaire indisponible");
            }
            const contenu = await reponse.text();
            if (controleur.signal.aborted) return;
            afficherChamps(type, url, contenu);
        } catch {
            if (controleur.signal.aborted) return;
            selecteur.value = typeAffiche;
            etat.textContent = "Le formulaire n’a pas pu être chargé. Sélectionnez de nouveau le type de demande.";
        } finally {
            if (requete === controleur) {
                requete = null;
                champs.inert = false;
                formulaire.removeAttribute("aria-busy");
            }
        }
    }

    afficherSelecteur();
    selecteur.addEventListener("change", changerType);
    formulaire.addEventListener("submit", evenement => {
        if (requete || !typeAffiche) evenement.preventDefault();
    });
}
