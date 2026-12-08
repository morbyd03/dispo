"use strict";

function activerElementsDemande(zone) {
    const filtres = zone.querySelector("[data-filtres-elements]");
    if (!filtres) return;
    filtres.querySelector("[data-filtrer-elements]").hidden = true;
    const recherche = filtres.querySelector("[data-recherche-elements]");
    const categorie = filtres.querySelector("[data-categorie-elements]");
    const lignes = [...zone.querySelectorAll("[data-cible-demande]")];
    const recapitulatif = zone.querySelector("[data-recapitulatif-demande]");
    const liste = recapitulatif.querySelector("[data-elements-prepares]");
    const compteur = zone.querySelector("[data-compteur-preparation]");
    const envoi = zone.querySelector("[data-envoi-demande]");
    const normaliser = valeur => valeur.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();

    function filtrer() {
        const terme = normaliser(recherche.value.trim());
        let visibles = 0;
        for (const ligne of lignes) {
            ligne.hidden = !normaliser(`${ligne.dataset.nom} ${ligne.dataset.code}`).includes(terme)
                || Boolean(categorie?.value && categorie.value !== ligne.dataset.categorie);
            if (!ligne.hidden) visibles++;
        }
        for (const groupe of zone.querySelectorAll("[data-groupe-cibles]")) {
            groupe.hidden = !groupe.querySelector("[data-cible-demande]:not([hidden])");
        }
        zone.querySelector("[data-aucune-cible]").hidden = visibles !== 0 || !lignes.length;
    }

    function actualiser() {
        let nombre = 0;
        liste.replaceChildren();
        for (const ligne of lignes) {
            const operation = ligne.querySelector("[data-operation-demande]");
            if (!operation) continue;
            const dates = ligne.querySelector("[data-dates-demande]");
            const propositionLigne = ligne.querySelector("[data-proposition-ligne]");
            const preparee = Boolean(operation.value);
            const utiliseDates = preparee && operation.value !== "retirer";
            if (dates) dates.hidden = !utiliseDates && !dates.querySelector(".errorlist");
            propositionLigne.hidden = !preparee;
            if (!preparee) continue;
            nombre++;
            const element = document.createElement("li");
            const libelle = operation.selectedOptions[0].textContent;
            const valeursDates = dates && utiliseDates
                ? [...dates.querySelectorAll("input")].map(champ => champ.value || "non renseignée") : [];
            const details = valeursDates.length ? ` · Validation ${valeursDates[0]} · Expiration ${valeursDates[1]}` : "";
            propositionLigne.textContent = `Préparé · ${libelle}${details}`;
            const titre = document.createElement("strong");
            titre.textContent = ligne.dataset.nom;
            const situation = document.createElement("div");
            const valeur = ligne.querySelector("[data-situation-demande]").textContent.replace(/\s+/g, " ").trim();
            situation.textContent = `Situation officielle · ${valeur}`;
            const proposition = document.createElement("div");
            proposition.textContent = `Demandé · ${libelle}${details}`;
            element.append(titre, situation, proposition);
            const retirer = document.createElement("button");
            retirer.type = "button";
            retirer.className = "bouton-agents";
            retirer.textContent = "Retirer";
            retirer.setAttribute("aria-label", `Retirer la modification de ${ligne.dataset.nom}`);
            retirer.addEventListener("click", () => {
                operation.value = "";
                operation.dispatchEvent(new Event("change", {bubbles: true}));
                if (ligne.hidden) recherche.focus();
                else {
                    ligne.querySelector("details").open = true;
                    operation.focus();
                }
            });
            element.append(retirer);
            liste.append(element);
        }
        compteur.textContent = `${nombre} modification${nombre === 1 ? "" : "s"}`;
        compteur.hidden = false;
        recapitulatif.hidden = nombre === 0;
        envoi.classList.toggle("demande-envoi-fixe", nombre > 1);
    }

    recherche.addEventListener("input", filtrer);
    recherche.addEventListener("keydown", evenement => {
        if (evenement.key === "Enter") evenement.preventDefault();
    });
    categorie?.addEventListener("change", filtrer);
    for (const ligne of lignes) ligne.addEventListener("change", actualiser);
    actualiser();
}

function activerDecisionsDemande(zone) {
    for (const formulaire of zone.querySelectorAll("[data-decisions-demande]")) {
        const compteur = formulaire.querySelector("[data-compteurs-decision]");
        const choix = [...formulaire.querySelectorAll("[data-decision-element]")];
        const preparer = formulaire.querySelector("[data-preparer-decision]");
        const personnel = formulaire.elements.confirmer_personnel;

        function actualiser() {
            let acceptes = 0;
            let refuses = 0;
            let complets = true;
            for (const decision of choix) {
                const motif = decision.closest("[data-ligne-decision]").querySelector("[data-motif-element]");
                motif.required = decision.value === "refuse";
                if (decision.value === "accepte") acceptes++;
                if (decision.value === "refuse") refuses++;
                if (!decision.value || (motif.required && !motif.value.trim())) complets = false;
            }
            compteur.textContent = `${acceptes} accepté(s) · ${refuses} refusé(s) · ${choix.length - acceptes - refuses} sans décision`;
            preparer.disabled = !complets || Boolean(personnel && !personnel.checked);
        }

        for (const bouton of formulaire.querySelectorAll("[data-decider-tout]")) {
            const decision = bouton.dataset.deciderTout;
            const cibles = choix.filter(champ => [...champ.options].some(option => option.value === decision));
            bouton.disabled = cibles.length === 0;
            bouton.addEventListener("click", () => {
                for (const champ of cibles) {
                    champ.value = decision;
                    champ.dispatchEvent(new Event("change", {bubbles: true}));
                }
            });
        }
        const actions = formulaire.querySelector("[data-actions-collectives]");
        if (actions) actions.hidden = false;
        formulaire.addEventListener("change", actualiser);
        formulaire.addEventListener("input", actualiser);
        compteur.hidden = false;
        actualiser();
    }
}

for (const zone of document.querySelectorAll("[data-champs-demande]")) activerElementsDemande(zone);
for (const zone of document.querySelectorAll("#resultats-demandes")) {
    activerDecisionsDemande(zone);
    zone.addEventListener("dispo:resultats-charges", () => activerDecisionsDemande(zone));
}
