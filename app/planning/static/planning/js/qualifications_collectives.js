"use strict";

const MARQUEURS = {
    attribuer: {symbole: "+", libelle: "Attribution prévue"},
    modifier: {symbole: "↔", libelle: "Modification des dates prévue"},
    retirer: {symbole: "−", libelle: "Retrait prévu"},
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
    const formulaire = document.getElementById("operation-qualifications");
    const formulaireLot = document.getElementById("previsualiser-lot");
    const barre = document.getElementById("barre-lot");
    if (!formulaire || !formulaireLot || !barre) return;

    const envoyer = document.getElementById("envoyer-lot");
    const effacer = document.getElementById("effacer-lot");
    const information = document.getElementById("information-lot");
    const agents = [...formulaire.querySelectorAll('input[name="agents"]')];
    const compteurAgents = document.getElementById("nombre-agents");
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

    function actualiserBilan() {
        const compteurs = compterOperations(lot);
        for (const [action, nombre] of Object.entries(compteurs)) {
            const compteur = document.getElementById(`total-${action}`);
            if (compteur) compteur.textContent = nombre;
        }
        document.getElementById("total-lot").textContent = lot.size;
        envoyer.disabled = !lot.size || lot.size > limite;
        effacer.disabled = !lot.size;
        if (lot.size > limite) informer(`Le lot est limité à ${limite} modifications.`);
        synchroniserDepart();
    }

    function afficherCellule(cellule) {
        const {element, bouton, boutonDates, marqueur, annonce, etat, cle} = cellule;
        const operation = lot.get(cle);
        const action = operation?.action;
        for (const nom of Object.keys(MARQUEURS)) {
            element.classList.toggle(`prevu-${nom}`, nom === action);
        }
        annonce.textContent = action ? MARQUEURS[action].libelle : "";
        marqueur.hidden = !action;
        marqueur.textContent = action ? MARQUEURS[action].symbole : "";
        if (bouton) {
            bouton.setAttribute("aria-pressed", String(action === "attribuer" || action === "retirer"));
        }
        if (boutonDates) boutonDates.hidden = !etat.attribuee && action !== "attribuer";
    }

    function enregistrerOperation(cellule, operation) {
        if (operation) lot.set(cellule.cle, operation);
        else lot.delete(cellule.cle);
        afficherCellule(cellule);
    }

    function actualiserNombreAgents() {
        const nombre = agents.filter(agent => agent.checked).length;
        compteurAgents.textContent = nombre > 1
            ? `${nombre} agents sélectionnés`
            : `${nombre} agent sélectionné`;
    }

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

    const lotInitial = JSON.parse(document.getElementById("lot-initial-qualifications").textContent);
    for (const operation of lotInitial) {
        const cellule = cellules.get(cleCellule(operation.profil_id, operation.competence_id));
        if (cellule) {
            enregistrerOperation(cellule, calculerOperation(
                cellule.etat, operation.action, operation.date_validation, operation.date_expiration,
            ));
        }
    }
    if (lotInitial.length !== lot.size) {
        informer("Certaines opérations ne sont plus disponibles ou sont sans effet dans la matrice.");
    } else if (lotInitial.length) {
        informer("Modifications reprises dans cet onglet. Prévisualisez le lot avant de quitter la matrice.");
    }
    for (const element of document.querySelectorAll("[data-interactif]")) element.hidden = false;
    barre.hidden = false;
    actualiserBilan();

    formulaire.addEventListener("click", evenement => {
        const bouton = evenement.target.closest("[data-basculer], [data-dates]");
        if (!bouton) return;
        const element = bouton.closest("[data-profil]");
        const cellule = cellules.get(cleCellule(element.dataset.profil, element.dataset.competence));
        const {etat, cle} = cellule;
        const operation = lot.get(cle);
        if (bouton === cellule.bouton) {
            const action = etat.attribuee ? "retirer" : "attribuer";
            enregistrerOperation(cellule, operation?.action === action ? null : calculerOperation(etat, action));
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
    });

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

    if (compteurAgents) {
        function changerSelection(coche) {
            for (const agent of agents) agent.checked = coche;
            actualiserNombreAgents();
        }
        const selectionner = document.getElementById("selectionner-agents");
        const deselectionner = document.getElementById("deselectionner-agents");
        compteurAgents.hidden = selectionner.hidden = deselectionner.hidden = false;
        selectionner.addEventListener("click", () => changerSelection(true));
        deselectionner.addEventListener("click", () => changerSelection(false));
        formulaire.addEventListener("change", actualiserNombreAgents);
        document.getElementById("appliquer-selection").textContent = "Appliquer à la sélection";
        actualiserNombreAgents();
    }

    formulaire.addEventListener("submit", evenement => {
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
    });

    effacer.addEventListener("click", () => {
        for (const cle of lot.keys()) enregistrerOperation(cellules.get(cle), null);
        informer("Modifications annulées.");
        actualiserBilan();
    });
    formulaireLot.addEventListener("submit", evenement => {
        if (!lot.size || lot.size > limite) {
            evenement.preventDefault();
            return;
        }
        formulaireLot.elements.lot.value = JSON.stringify([...lot.values()]);
        window.removeEventListener("beforeunload", avertirAvantDepart);
    });
    document.querySelector(".filtres-agents").addEventListener("submit", evenement => {
        if (!lot.size) return;
        if (!window.confirm("Abandonner les modifications préparées et appliquer les filtres ou le tri ?")) {
            evenement.preventDefault();
            return;
        }
        window.removeEventListener("beforeunload", avertirAvantDepart);
    });
    for (const lien of document.querySelectorAll("[data-changer-mode]")) {
        lien.addEventListener("click", evenement => {
            if (!lot.size || evenement.ctrlKey || evenement.metaKey || evenement.shiftKey || evenement.altKey) return;
            if (!window.confirm("Abandonner les modifications préparées et changer de mode ?")) {
                evenement.preventDefault();
                return;
            }
            window.removeEventListener("beforeunload", avertirAvantDepart);
        });
    }
    window.addEventListener("pageshow", synchroniserDepart);
}

function activerConfirmationQualifications() {
    const formulaire = document.getElementById("confirmer-apercu-qualifications");
    if (!formulaire) return;

    const cases = [...formulaire.querySelectorAll('input[type="checkbox"][required]')];
    const enregistrer = document.getElementById("enregistrer-apercu-qualifications");
    function actualiserConfirmation() {
        enregistrer.disabled = cases.some(caseConfirmation => !caseConfirmation.checked);
    }

    formulaire.addEventListener("change", actualiserConfirmation);
    window.addEventListener("pageshow", actualiserConfirmation);
    actualiserConfirmation();
}

if (typeof document !== "undefined") {
    activerMatrice();
    activerConfirmationQualifications();
}
