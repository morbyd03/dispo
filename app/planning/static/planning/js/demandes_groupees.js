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

for (const zone of document.querySelectorAll("[data-champs-demande]")) activerElementsDemande(zone);
// C6-O06 (C6.6) : la décision se prend élément par élément, sur sa ligne ; aucun script collectif.
// Le focus est placé sur la confirmation ouverte (motif ou bouton de confirmation).
document.querySelector(".demande-ligne-confirmation [data-focus-initial]")?.focus();

// C6.6-O02 : depuis la liste, préparer, annuler et confirmer actualisent seulement la zone des résultats
// (cartes, compteurs, historique), sans changer de page ni de position. Sans script, le serveur réaffiche
// la liste filtrée à l'ancre de la ligne. Tous les contrôles restent côté serveur.
function retirerPastilleDemandes() {
    for (const indicateur of document.querySelectorAll(".dispo-indicateur-attente")) {
        const lien = indicateur.closest(".dispo-nav-lien");
        if (lien) lien.title = lien.title.replace(" · Demandes en attente", "");
        indicateur.remove();
    }
    document.querySelector(".dispo-attention")?.remove();
}

function activerDecisionsListe(resultats) {
    if (!resultats || typeof fetch === "undefined") return;
    let enCours = false;

    async function charger(url, options = {}) {
        if (enCours) return;
        enCours = true;
        const position = window.scrollY;
        resultats.setAttribute("aria-busy", "true");
        try {
            const reponse = await fetch(url, {
                ...options, credentials: "same-origin", headers: {"X-Dispo-Resultats": "1"},
            });
            if (reponse.headers.get("X-Dispo-Resultats") !== "1") {
                // Session expirée ou réponse complète : la page entière prend le relais.
                window.location.assign(reponse.url || url);
                return;
            }
            resultats.innerHTML = await reponse.text();
            if (typeof protectionsSaisie !== "undefined") protectionsSaisie.get(resultats)?.actualiser?.();
            window.scrollTo(0, position);
            const total = resultats.querySelector("[data-total-demandes]")?.dataset.totalDemandes;
            if (total === "0") retirerPastilleDemandes();
            const focus = resultats.querySelector(".demande-ligne-confirmation [data-focus-initial]")
                ?? resultats.querySelector("[role=alert], [data-annonce-decision]");
            focus?.focus({preventScroll: true});
        } catch {
            const alerte = document.createElement("p");
            alerte.className = "profil-message dispo-ton-erreur";
            alerte.setAttribute("role", "alert");
            alerte.textContent = "La liste n’a pas pu être actualisée. Rechargez la page pour vérifier l’état des demandes.";
            resultats.prepend(alerte);
        } finally {
            enCours = false;
            resultats.removeAttribute("aria-busy");
        }
    }

    resultats.addEventListener("submit", evenement => {
        const formulaire = evenement.target.closest?.("form.demande-decision");
        if (!formulaire || !formulaire.querySelector('input[name="demande"]')) return;
        evenement.preventDefault();
        if (!formulaire.reportValidity()) return;
        charger(formulaire.getAttribute("action"), {method: "POST", body: new FormData(formulaire, evenement.submitter)});
    });
    resultats.addEventListener("click", evenement => {
        const lien = evenement.target.closest?.("a[data-annuler-decision]");
        if (!lien || !resultats.querySelector('form.demande-decision input[name="demande"]')) return;
        evenement.preventDefault();
        charger(lien.getAttribute("href"));
    });
}

if (typeof document !== "undefined" && document.querySelector?.("#resultats-demandes")) {
    activerDecisionsListe(document.getElementById("resultats-demandes"));
}
