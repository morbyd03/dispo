"use strict";

const MARQUEURS = {
    attribuer: {symbole: "✓", libelle: "Attribution prévue", court: "✓ Ajout"},
    modifier: {symbole: "✓", libelle: "Modification des dates prévue", court: "◷ Dates"},
    retirer: {symbole: "×", libelle: "Retrait prévu", court: "× Retrait"},
};

function cleCellule(profil, competence) {
    return `${profil}:${competence}`;
}

function calculerOperation(etat, action, debut = "", fin = "") {
    if (!Object.hasOwn(MARQUEURS, action)) return null;
    const {profil, competence, attribuee, basculer, modifier} = etat;
    if (action === "attribuer" && (attribuee || !basculer)) return null;
    if (action === "retirer" && (!attribuee || !basculer)) return null;
    if (action === "modifier" && (!attribuee || !modifier || (debut === etat.debut && fin === etat.fin))) {
        return null;
    }
    return {
        profil_id: profil, competence_id: competence, action,
        date_validation: action === "retirer" ? "" : debut,
        date_expiration: action === "retirer" ? "" : fin,
    };
}

function compterOperations(lot) {
    const compteurs = {attribuer: 0, modifier: 0, retirer: 0};
    for (const operation of lot.values()) {
        compteurs[operation.action]++;
    }
    return compteurs;
}

function activerMatrice() {
    let formulaire = document.getElementById("operation-qualifications");
    const formulaireLot = document.getElementById("previsualiser-lot");
    const barre = document.getElementById("barre-lot");
    if (!formulaire || !formulaireLot || !barre) return;

    const envoyer = document.getElementById("envoyer-lot");
    const effacer = document.getElementById("effacer-lot");
    const information = document.getElementById("information-lot");
    const resultats = document.getElementById("resultats-matrice");
    const avertissement = document.getElementById("lot-masque");
    const montrerLot = document.getElementById("montrer-lot");
    const montrerColonnes = document.getElementById("montrer-colonnes-lot");
    let agents, compteurAgents, selectionTous;
    const dialogue = document.getElementById("dates-cellule");
    const formulaireDates = document.getElementById("formulaire-dates-cellule");
    const appliquerDates = document.getElementById("appliquer-dates-cellule");
    const annulerDates = document.getElementById("annuler-dates-cellule");
    const fermerDates = document.getElementById("fermer-dates-cellule");
    const aideDates = document.getElementById("aide-dates-cellule");
    const debut = formulaireDates?.elements.date_validation;
    const fin = formulaireDates?.elements.date_expiration;
    const lot = new Map();
    const cellules = new Map();
    const signatures = new Map();
    const cleBrouillon = formulaireLot.dataset.brouillon;
    let brouillonConserve = false;
    const limite = Number(formulaireLot.dataset.limite);
    let celluleCourante;

    function informer(texte) {
        information.textContent = texte;
        information.hidden = !texte;
    }

    function avertirAvantDepart(evenement) {
        evenement.preventDefault();
        evenement.returnValue = true;
    }

    function synchroniserDepart() {
        window.removeEventListener("beforeunload", avertirAvantDepart);
        if (lot.size) window.addEventListener("beforeunload", avertirAvantDepart);
    }

    function lireBrouillon() {
        try {
            const contenu = cleBrouillon && window.sessionStorage.getItem(cleBrouillon);
            return contenu ? JSON.parse(contenu) : [];
        } catch {
            return [];
        }
    }

    function memoriserBrouillon() {
        if (!cleBrouillon) return;
        try {
            if (lot.size) {
                window.sessionStorage.setItem(cleBrouillon, JSON.stringify(
                    [...lot].map(([cle, operation]) => [operation, signatures.get(cle)]),
                ));
            } else {
                window.sessionStorage.removeItem(cleBrouillon);
            }
            brouillonConserve = true;
        } catch {
            brouillonConserve = false;
        }
    }

    function signatureCellule(cellule) {
        return JSON.stringify(cellule.etat);
    }

    function celluleModifiee(cellule) {
        return signatures.get(cellule.cle) !== signatureCellule(cellule);
    }

    function actualiserBilan() {
        barre.hidden = !lot.size;
        const compteurs = compterOperations(lot);
        for (const [action, nombre] of Object.entries(compteurs)) {
            const compteur = document.getElementById(`total-${action}`);
            if (compteur) compteur.textContent = nombre;
        }
        document.getElementById("total-lot").textContent = lot.size;
        let masques = 0;
        let obsoletes = 0;
        for (const cle of lot.keys()) {
            const cellule = cellules.get(cle);
            if (!cellule) masques++;
            else if (celluleModifiee(cellule)) obsoletes++;
        }
        envoyer.disabled = !lot.size || lot.size > limite || Boolean(resultats?.hidden) || masques > 0 || obsoletes > 0;
        effacer.disabled = !lot.size;
        // Masquer une colonne ne retire rien du lot et n'empêche pas sa vérification.
        const colonnes = colonnesMasqueesDuLot();
        if (montrerColonnes) montrerColonnes.hidden = !colonnes.length;
        if (avertissement) {
            avertissement.textContent = [
                masques ? `${masques} modification(s) masquée(s) par les filtres. Réaffichez-les pour vérifier le lot.` : "",
                colonnes.length ? `${colonnes.length} sur des colonnes masquées dans la grille.` : "",
                obsoletes ? `${obsoletes} cellule(s) ont changé. Annulez puis préparez à nouveau les modifications concernées.` : "",
            ].filter(Boolean).join(" ");
            avertissement.hidden = !avertissement.textContent;
            barre.setAttribute("data-alerte", String(!avertissement.hidden));
            montrerLot.hidden = !masques;
        }
        memoriserBrouillon();
        if (lot.size > limite) informer(`Le lot est limité à ${limite} modifications.`);
        synchroniserDepart();
    }

    function colonnesMasqueesDuLot() {
        if (typeof colonnesMasquees === "undefined") return [];
        return [...lot.values()].map(operation => operation.competence_id).filter(id => colonnesMasquees.has(id));
    }

    function annulerOperation(cle) {
        lot.delete(cle);
        signatures.delete(cle);
        if (cellules.has(cle)) afficherCellule(cellules.get(cle));
        actualiserBilan();
    }

    function afficherCellule(cellule) {
        const {element, bouton, boutonDates, marqueur, annonce, etat, cle} = cellule;
        const operation = lot.get(cle);
        const action = operation?.action;
        for (const nom of Object.keys(MARQUEURS)) {
            element.classList.toggle(`prevu-${nom}`, nom === action);
        }
        const obsolete = Boolean(action) && celluleModifiee(cellule);
        element.classList.toggle("operation-obsolete", obsolete);
        annonce.textContent = action ? (obsolete ? "Modification obsolète" : MARQUEURS[action].libelle) : "";
        marqueur.hidden = !action;
        marqueur.textContent = action ? (obsolete ? "! Modification obsolète" : action === "modifier" ?
            "◷ Dates à modifier" : `${MARQUEURS[action].symbole} ${MARQUEURS[action].libelle}`) : "";
        marqueur.setAttribute("data-court", action ? (obsolete ? "! Conflit" : MARQUEURS[action].court) : "");
        if (bouton) {
            bouton.setAttribute("aria-pressed", String(action === "attribuer" || action === "retirer"));
            bouton.setAttribute("aria-description", annonce.textContent);
        }
        if (boutonDates) boutonDates.hidden = obsolete || (!etat.attribuee && action !== "attribuer");
        const date = element.querySelector("[data-date-cellule]");
        if (date) {
            const preparees = !obsolete && (action === "attribuer" || action === "modifier");
            const fin = preparees ? operation.date_expiration : etat.fin;
            const debut = preparees ? operation.date_validation : etat.debut;
            date.hidden = !(fin || debut);
            date.textContent = fin || debut ?
                `${fin ? "Fin" : "Début"} ${(fin || debut).split("-").reverse().join("/")}` : "";
        }
    }

    function enregistrerOperation(cellule, operation) {
        if (operation) {
            lot.set(cellule.cle, operation);
            signatures.set(cellule.cle, signatureCellule(cellule));
        } else {
            lot.delete(cellule.cle);
            signatures.delete(cellule.cle);
        }
        afficherCellule(cellule);
    }

    function actualiserNombreAgents() {
        const nombre = agents.filter(agent => agent.checked).length;
        if (compteurAgents) {
            compteurAgents.textContent = nombre > 1
                ? ` · ${nombre} agents sélectionnés`
                : ` · ${nombre} agent sélectionné`;
        }
        if (selectionTous) {
            selectionTous.checked = Boolean(agents.length) && nombre === agents.length;
            selectionTous.indeterminate = nombre > 0 && nombre < agents.length;
        }
    }

    function monterResultats() {
        formulaire = document.getElementById("operation-qualifications");
        formulaireLot.action = formulaire.getAttribute("action") || location.href;
        agents = [...formulaire.querySelectorAll('input[name="agents"]')];
        compteurAgents = document.getElementById("nombre-agents");
        selectionTous = document.getElementById("selection-tous-agents");
        if (compteurAgents) compteurAgents.hidden = false;
        if (selectionTous) {
            selectionTous.hidden = !agents.length;
            selectionTous.addEventListener("change", () => {
                for (const agent of agents) agent.checked = selectionTous.checked;
                actualiserNombreAgents();
            });
        }
        actualiserNombreAgents();
        formulaire.addEventListener("change", actualiserNombreAgents);
        formulaire.addEventListener("click", agirCellule);
        formulaire.addEventListener("submit", preparerSelection);
        for (const lien of formulaire.querySelectorAll("[data-conserver-lot]")) {
            lien.addEventListener("click", protegerNavigation);
        }
        const appliquer = document.getElementById("appliquer-selection");
        if (appliquer) appliquer.textContent = "Appliquer à la sélection";
        cellules.clear();
        for (const element of formulaire.querySelectorAll("[data-profil][data-competence]")) {
            const bouton = element.querySelector("[data-basculer]");
            const cle = cleCellule(element.dataset.profil, element.dataset.competence);
            const cellule = {
                element, bouton, cle,
                boutonDates: element.querySelector("[data-dates]"),
                marqueur: element.querySelector("[data-marqueur]"),
                annonce: element.querySelector("[data-etat-attente]"),
                etat: {
                    profil: element.dataset.profil,
                    competence: element.dataset.competence,
                    attribuee: element.dataset.attribuee === "oui",
                    debut: element.dataset.debut,
                    fin: element.dataset.fin,
                    revision: element.dataset.revision,
                    basculer: Boolean(bouton),
                    modifier: element.dataset.modifier === "oui",
                },
            };
            cellules.set(cle, cellule);
            if (bouton) {
                bouton.hidden = false;
                element.querySelector("[data-etat-statique]").hidden = true;
            }
            afficherCellule(cellule);
        }
    }

    function agirCellule(evenement) {
        const bouton = evenement.target.closest("[data-basculer], [data-dates]");
        if (!bouton) return;
        const element = bouton.closest("[data-profil]");
        const cellule = cellules.get(cleCellule(element.dataset.profil, element.dataset.competence));
        const {etat, cle} = cellule;
        const operation = lot.get(cle);
        if (bouton === cellule.bouton) {
            const action = etat.attribuee ? "retirer" : "attribuer";
            const annuler = operation && (operation.action === action || celluleModifiee(cellule));
            enregistrerOperation(cellule, annuler ? null : calculerOperation(etat, action));
            informer("");
            actualiserBilan();
            return;
        }

        celluleCourante = cellule;
        document.getElementById("cible-dates-cellule").textContent = element.dataset.libelle;
        const datesModifiables = operation?.action === "attribuer" || (etat.modifier && operation?.action !== "retirer");
        const datesPreparees = operation?.action === "attribuer" || operation?.action === "modifier";
        debut.value = datesPreparees ? operation.date_validation : etat.debut;
        fin.value = datesPreparees ? operation.date_expiration : etat.fin;
        debut.disabled = fin.disabled = !datesModifiables;
        appliquerDates.hidden = aideDates.hidden = !datesModifiables;
        annulerDates.hidden = !datesPreparees;
        fin.setCustomValidity("");
        dialogue.showModal();
    }

    formulaireDates?.addEventListener("input", () => fin.setCustomValidity(""));
    formulaireDates?.addEventListener("submit", evenement => {
        evenement.preventDefault();
        if (!celluleCourante || debut.disabled) return;
        if (debut.value && fin.value && fin.value < debut.value) {
            fin.setCustomValidity("La fin de validité ne peut pas précéder le début.");
            fin.reportValidity();
            return;
        }
        const action = celluleCourante.etat.attribuee ? "modifier" : "attribuer";
        enregistrerOperation(celluleCourante, calculerOperation(celluleCourante.etat, action, debut.value, fin.value));
        dialogue.close();
        informer("");
        actualiserBilan();
    });
    annulerDates?.addEventListener("click", () => {
        const {etat} = celluleCourante;
        enregistrerOperation(celluleCourante, etat.attribuee ? null : calculerOperation(etat, "attribuer"));
        dialogue.close();
        informer("");
        actualiserBilan();
    });
    fermerDates?.addEventListener("click", () => dialogue.close());

    function preparerSelection(evenement) {
        evenement.preventDefault();
        const {competence, action, date_validation, date_expiration, effacer_dates_vides} = formulaire.elements;
        const choisis = agents.filter(agent => agent.checked);
        const debutCollectif = date_validation?.value ?? "";
        const finCollective = date_expiration?.value ?? "";
        if (!choisis.length) {
            informer("Sélectionnez au moins un agent.");
            return;
        }
        if (action.value !== "retirer" && debutCollectif && finCollective && finCollective < debutCollectif) {
            informer("La fin de validité ne peut pas précéder le début.");
            return;
        }
        const modifications = [];
        for (const agent of choisis) {
            const cellule = cellules.get(cleCellule(agent.value, competence.value));
            if (!cellule) continue;
            const ancienne = lot.get(cellule.cle);
            if (action.value === "attribuer" && ancienne?.action === "attribuer") continue;
            let debut = debutCollectif;
            let fin = finCollective;
            if (action.value === "modifier" && cellule.etat.attribuee && cellule.etat.modifier) {
                if (!effacer_dates_vides.checked) {
                    debut ||= ancienne?.action === "modifier" ? ancienne.date_validation : cellule.etat.debut;
                    fin ||= ancienne?.action === "modifier" ? ancienne.date_expiration : cellule.etat.fin;
                }
                if (debut && fin && fin < debut) {
                    informer(`Les dates seraient incohérentes pour ${cellule.element.dataset.libelle}.`);
                    return;
                }
            }
            const operation = calculerOperation(cellule.etat, action.value, debut, fin);
            if (operation || (action.value === "modifier" && ancienne?.action === "modifier")) {
                modifications.push([cellule, operation]);
            }
        }
        for (const [cellule, operation] of modifications) enregistrerOperation(cellule, operation);
        const nombre = modifications.length;
        informer(nombre ? `Sélection appliquée à ${nombre} cellule(s).` : "Aucun changement pour cette sélection.");
        actualiserBilan();
    }

    effacer.addEventListener("click", () => {
        const annulees = [...lot.keys()];
        lot.clear();
        signatures.clear();
        for (const cle of annulees) {
            if (cellules.has(cle)) afficherCellule(cellules.get(cle));
        }
        informer("Modifications annulées.");
        actualiserBilan();
    });
    formulaireLot.addEventListener("submit", evenement => {
        if (envoyer.disabled) {
            evenement.preventDefault();
            return;
        }
        formulaireLot.elements.lot.value = JSON.stringify([...lot.values()]);
        window.removeEventListener("beforeunload", avertirAvantDepart);
    });
    function protegerNavigation(evenement) {
        if (!lot.size || evenement.ctrlKey || evenement.metaKey || evenement.shiftKey || evenement.altKey) return;
        if (!brouillonConserve && !window.confirm("Le brouillon ne peut pas être conservé dans cet onglet. Quitter la matrice ?")) {
            evenement.preventDefault();
            return;
        }
        window.removeEventListener("beforeunload", avertirAvantDepart);
    }

    document.addEventListener("click", evenement => {
        if (evenement.defaultPrevented || evenement.button !== 0) return;
        if (evenement.target.closest?.("[data-conserver-lot]")) protegerNavigation(evenement);
    });
    montrerColonnes?.addEventListener("click", () => {
        resultats.dispatchEvent(new CustomEvent("dispo:afficher-colonnes", {detail: colonnesMasqueesDuLot()}));
    });
    // Le détail est demandé par la page : le lot reste tenu par ce script.
    resultats?.addEventListener("dispo:detail-lot", evenement => {
        for (const [cle, operation] of lot) {
            const cellule = cellules.get(cle);
            evenement.detail.push({
                ligne: operation.profil_id, colonne: operation.competence_id,
                libelle: MARQUEURS[operation.action].libelle,
                dates: [operation.date_validation, operation.date_expiration],
                filtree: !cellule, obsolete: Boolean(cellule) && celluleModifiee(cellule),
                annuler: () => annulerOperation(cle),
            });
        }
    });
    resultats?.addEventListener("dispo:colonnes-modifiees", actualiserBilan);
    resultats?.addEventListener("dispo:matrice-en-attente", actualiserBilan);
    resultats?.addEventListener("dispo:matrice-chargee", () => {
        monterResultats();
        actualiserBilan();
    });
    function restaurerBrouillon() {
        lot.clear();
        signatures.clear();
        for (const [operation, signature] of lireBrouillon()) {
            if (!Object.hasOwn(MARQUEURS, operation.action)) continue;
            const cle = cleCellule(operation.profil_id, operation.competence_id);
            lot.set(cle, operation);
            signatures.set(cle, signature);
        }
        for (const cellule of cellules.values()) afficherCellule(cellule);
    }

    monterResultats();
    const lotInitial = JSON.parse(document.getElementById("lot-initial-qualifications").textContent);
    if (lotInitial.length) {
        for (const operation of lotInitial) {
            const cellule = cellules.get(cleCellule(operation.profil_id, operation.competence_id));
            if (cellule) {
                enregistrerOperation(cellule, calculerOperation(
                    cellule.etat, operation.action, operation.date_validation, operation.date_expiration,
                ));
            }
        }
        informer(lotInitial.length === lot.size
            ? "Modifications reprises dans cet onglet."
            : "Certaines opérations ne sont plus disponibles ou sont sans effet dans la matrice.");
    } else {
        restaurerBrouillon();
    }
    for (const element of document.querySelectorAll("[data-interactif]")) element.hidden = false;
    actualiserBilan();
    window.addEventListener("pageshow", evenement => {
        if (evenement.persisted && brouillonConserve) {
            restaurerBrouillon();
            actualiserBilan();
        }
        synchroniserDepart();
    });
}

function activerConfirmationQualifications() {
    const formulaire = document.getElementById("confirmer-apercu-qualifications");
    if (!formulaire) return;
    if (formulaire.dataset?.brouillon) {
        try {
            window.sessionStorage.removeItem(formulaire.dataset.brouillon);
        } catch {
            // Le brouillon serveur reste accessible par la commande de reprise.
        }
    }

    const cases = [...formulaire.querySelectorAll('input[type="checkbox"][required]')];
    const enregistrer = document.getElementById("enregistrer-apercu-qualifications");
    function actualiserConfirmation() {
        enregistrer.disabled = cases.some(caseConfirmation => !caseConfirmation.checked);
    }

    formulaire.addEventListener("change", actualiserConfirmation);
    window.addEventListener("pageshow", actualiserConfirmation);
    actualiserConfirmation();
}

function activerQualificationsFiche() {
    const formulaire = document.querySelector?.("[data-qualifications-fiche]");
    if (!formulaire) return;
    const bilan = formulaire.querySelector("[data-total-qualifications]");
    const lignes = [...formulaire.querySelectorAll("[data-qualification-fiche]")].map(element => ({
        element,
        choix: element.querySelector('input[type="checkbox"]'),
        dates: element.querySelector("[data-dates-fiche]"),
        champs: [...element.querySelectorAll('input[type="date"]')],
        etat: element.dataset,
        operation: element.querySelector("[data-operation]"),
    }));

    function actualiser() {
        let total = 0;
        for (const {element, choix, dates, champs, etat, operation} of lignes) {
            const attribuee = etat.attribuee === "oui";
            const selectionnee = choix?.checked ?? attribuee;
            let action;
            if (selectionnee !== attribuee) action = selectionnee ? "attribuer" : "retirer";
            else if (selectionnee && champs.length && (champs[0].value !== etat.debut || champs[1].value !== etat.fin)) {
                action = "modifier";
            }
            if (dates) dates.hidden = !selectionnee && !dates.querySelector(".errorlist");
            for (const nom of Object.keys(MARQUEURS)) element.classList.toggle(`prevu-${nom}`, nom === action);
            operation.hidden = !action;
            if (action) {
                operation.querySelector("[data-marqueur]").textContent = MARQUEURS[action].symbole;
                operation.querySelector("[data-etat-attente]").textContent = MARQUEURS[action].libelle;
                total++;
            }
        }
        bilan.textContent = `${total} modification${total > 1 ? "s" : ""} en préparation`;
    }

    formulaire.dataset.qualificationActive = "";
    bilan.hidden = false;
    formulaire.addEventListener("change", actualiser);
    window.addEventListener("pageshow", actualiser);
    actualiser();
}

if (typeof document !== "undefined") {
    activerMatrice();
    activerConfirmationQualifications();
    activerQualificationsFiche();
}
