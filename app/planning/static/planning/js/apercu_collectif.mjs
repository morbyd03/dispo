// Aperçu collectif du lot E (EC) : bascule Avant / Après, masquage des journées inchangées,
// détail d'une journée et disponibilité des commandes de confirmation. Toutes les données
// (effets, mini-frises, plages) sont calculées par le serveur ; ce module ne fait qu'afficher.

// Une commande de confirmation reste désactivée tant qu'une condition obligatoire manque
// (accusé du décalage des jours de semaine). Le serveur reste seul juge à la confirmation.
export function conditionsRemplies(formulaire) {
    return [...formulaire.querySelectorAll("input[required]")].every(champ => champ.checked || (champ.type !== "checkbox" && champ.value));
}

function synchroniserConfirmation(formulaire) {
    const envoi = formulaire.querySelector('button[type="submit"]');
    if (envoi) envoi.disabled = !conditionsRemplies(formulaire);
}

export function monterApercuCollectif(racine) {
    if (!racine || racine.dataset.monte) return;
    racine.dataset.monte = "";
    // ECbis-O02 : avertissements toujours repliés à l'ouverture, le calendrier passe d'abord.
    for (const avertissements of racine.querySelectorAll(".apercu-collectif-consequences")) avertissements.open = false;
    const zone = racine.querySelector("[data-detail-jour]");
    let ouvert = null;

    function basculerEtat(etat) {
        racine.dataset.etat = etat;
        for (const bouton of racine.querySelectorAll("[data-etat-apercu]")) {
            bouton.setAttribute("aria-pressed", String(bouton.dataset.etatApercu === etat));
        }
    }

    function fermerDetail({focus = false} = {}) {
        if (!ouvert) return;
        ouvert.setAttribute("aria-expanded", "false");
        if (focus) ouvert.focus();
        ouvert = null;
        zone.hidden = true;
        zone.replaceChildren();
    }

    function ouvrirDetail(cellule) {
        const modele = racine.querySelector(`[data-detail="${cellule.dataset.date}"]`);
        if (!modele) return;
        if (ouvert) ouvert.setAttribute("aria-expanded", "false");
        ouvert = cellule;
        cellule.setAttribute("aria-expanded", "true");
        const detail = modele.cloneNode(true);
        detail.removeAttribute("data-detail");
        const entete = document.createElement("div");
        entete.className = "apercu-collectif-detail-entete";
        const titre = detail.querySelector("h4");
        entete.append(titre);
        const fermer = document.createElement("button");
        fermer.type = "button";
        fermer.className = "dispo-bouton dispo-bouton-neutre";
        fermer.dataset.fermerDetail = "";
        fermer.textContent = "Fermer";
        fermer.setAttribute("aria-label", "Fermer le détail de la journée");
        entete.append(fermer);
        detail.prepend(entete);
        zone.dataset.effet = cellule.dataset.effet;
        zone.replaceChildren(...detail.childNodes);
        zone.hidden = false;
        zone.scrollIntoView?.({block: "start"});
    }

    racine.addEventListener("click", evenement => {
        const etat = evenement.target.closest("[data-etat-apercu]");
        if (etat) {
            basculerEtat(etat.dataset.etatApercu);
            return;
        }
        if (evenement.target.closest("[data-fermer-detail]")) {
            fermerDetail({focus: true});
            return;
        }
        const cellule = evenement.target.closest("button[data-date]");
        if (cellule) {
            if (cellule === ouvert) fermerDetail();
            else ouvrirDetail(cellule);
        }
    });
    racine.addEventListener("change", evenement => {
        if (evenement.target.matches("[data-masquer-inchangees]")) {
            racine.toggleAttribute("data-masquer-inchangees", evenement.target.checked);
        }
    });

    // Commandes de confirmation de l'aperçu (même bloc [data-apercu-declaration]).
    const apercu = racine.closest("[data-apercu-declaration]") ?? racine.parentElement;
    for (const formulaire of apercu?.querySelectorAll("[data-actions-apercu] form") ?? []) {
        synchroniserConfirmation(formulaire);
        formulaire.addEventListener("change", () => synchroniserConfirmation(formulaire));
    }
}

if (typeof document !== "undefined") {
    for (const racine of document.querySelectorAll("[data-apercu-collectif]")) monterApercuCollectif(racine);
}
