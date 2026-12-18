"use strict";

function effacerLotConfirme(cle, identifiant) {
    try {
        const dernier = JSON.parse(sessionStorage.getItem(cle + ".apercu"));
        if (dernier && identifiant === dernier.id && sessionStorage.getItem(cle) === dernier.contenu) {
            sessionStorage.removeItem(cle);
            sessionStorage.removeItem(cle + ".apercu");
        }
    } catch { /* Stockage facultatif. */ }
}

function presentationCellule(present, operation, revision, mode, herite = false) {
    if (operation && operation[1] !== revision) return ["!", "Modification obsolète", "obsolete"];
    if (operation) return operation[2] ? ["✓", "Attribution prévue", "attribution"] : ["×", "Retrait prévu", "retrait"];
    if (present) return ["✓", mode === "individuelles" ? "Droit direct" : "Attribué", "present"];
    return ["–", herite ? "Sans droit direct" : "Absent", "absent"];
}

const LIBELLES_COURTS = {
    "Modification obsolète": "Conflit", "Attribution prévue": "Ajout", "Retrait prévu": "Retrait",
    "Droit direct": "Direct", "Attribué": "Attr.", "Sans droit direct": "Sans dir.", "Absent": "Abs.",
};

function afficherEtatCellule(conteneur, [symbole, libelle, ton]) {
    conteneur.querySelector("[data-symbole]").textContent = symbole;
    conteneur.querySelector("[data-libelle-cellule]").textContent = libelle;
    conteneur.dataset.tonCellule = ton;
    conteneur.dataset.court = LIBELLES_COURTS[libelle];
    conteneur.title = libelle;
    return libelle;
}

function activerMatriceDroits(racine) {
    racine.dataset.interactif = "";
    const mode = racine.dataset.matriceDroits;
    const prefixe = "dispo.c3." + racine.dataset.stockage + ".";
    const table = racine.querySelector("#resultats-matrice");
    const apercu = racine.querySelector('[form="lot-droits"][type="submit"],button[form="lot-droits"]');
    const lire = onglet => {
        try {
            return JSON.parse(sessionStorage.getItem(prefixe + onglet)) || {cellules: [], creations: []};
        } catch { return {cellules: [], creations: []}; }
    };
    const cle = prefixe + mode;
    effacerLotConfirme(cle, racine.dataset.termine);
    const lot = JSON.parse(document.getElementById("restauration-lot").textContent) || lire(mode);
    const cellules = new Map(lot.cellules.map(op => [op[0], op]));
    const creations = lot.creations;
    let navigation = false;
    let attente = false;
    const colonneDe = cle => cle.split("/")[1];
    const estMasquee = colonne => typeof colonnesMasquees !== "undefined" && colonnesMasquees.has(colonne);
    function conserver() {
        try { sessionStorage.setItem(prefixe + mode, JSON.stringify({cellules: [...cellules.values()], creations})); }
        catch { racine.querySelector("[data-etat-recherche]").textContent = "Le navigateur ne peut pas conserver le lot entre les pages."; }
    }
    function actualiser() {
        const visibles = new Set();
        table.querySelectorAll("[data-action]").forEach(b => b.hidden = false);
        let conflits = 0;
        for (const champ of table.querySelectorAll("[data-cle]")) {
            const cle = champ.dataset.cle;
            visibles.add(cle);
            const op = cellules.get(cle);
            const present = champ.dataset.present === "1";
            const conflit = op && op[1] !== champ.dataset.revision;
            if (conflit) conflits++;
            champ.checked = Boolean(op);
            const commande = champ.closest("label");
            const etat = commande.querySelector(".etat-cellule-matrice");
            const libelle = afficherEtatCellule(etat, presentationCellule(
                present, op, champ.dataset.revision, mode, champ.dataset.herite === "1",
            ));
            const action = op ? "Annuler la modification" : present ? "Préparer le retrait" : "Préparer l’attribution";
            champ.setAttribute("aria-label", `${action} · ${commande.title} · ${libelle}`);
        }
        const lignes = [...table.querySelectorAll("[data-ligne]")];
        const selection = lignes.filter(c => c.checked).length;
        const tous = table.querySelector("[data-tous]");
        for (const c of [...lignes, tous, table.querySelector("[data-collectif]")]) c.hidden = false;
        tous.checked = selection > 0 && selection === lignes.length;
        tous.indeterminate = selection > 0 && selection < lignes.length;
        table.querySelector("[data-selection]").textContent = " · " + selection + " sélectionnée(s)";
        const nombre = cellules.size + creations.length;
        const barre = racine.querySelector("[data-barre-lot]");
        barre.hidden = !nombre;
        // Absente de la page à cause d'un filtre : bloquant. Colonne masquée par préférence : seulement signalé.
        const masquees = [...cellules.keys()].filter(c => !visibles.has(c)).length;
        const surColonnes = [...cellules.keys()].filter(c => estMasquee(colonneDe(c))).length
            + creations.filter(profil => profil.droits.some(estMasquee)).length;
        racine.querySelector("[data-bilan]").textContent = nombre + " modification(s) préparée(s)"
            + (masquees ? " · " + masquees + " masquée(s) par les filtres. Réaffichez-les pour vérifier le lot." : "")
            + (surColonnes ? " · " + surColonnes + " sur des colonnes masquées dans la grille" : "")
            + (conflits ? " · " + conflits + " obsolète(s)" : "");
        barre.setAttribute("data-alerte", String(masquees + surColonnes + conflits > 0));
        racine.querySelector("#montrer-lot").hidden = !masquees;
        racine.querySelector("#montrer-colonnes-lot").hidden = !surColonnes;
        racine.querySelector("[data-abandon]").hidden = !nombre;
        apercu.disabled = !nombre || attente || masquees > 0 || conflits > 0 || creations.some(p => !p.nom.trim());
        for (const lien of racine.querySelectorAll("[data-onglet]")) {
            const autre = lire(lien.dataset.onglet);
            const n = lien.dataset.onglet === mode ? nombre : autre.cellules.length + autre.creations.length;
            lien.querySelector("span").textContent = n ? "(" + n + ")" : "";
        }
    }
    function preparer(champ, valeur) {
        const cle = champ.dataset.cle;
        if (cellules.has(cle) && cellules.get(cle)[1] !== champ.dataset.revision) return;
        if (valeur === (champ.dataset.present === "1")) cellules.delete(cle);
        else if (!cellules.has(cle)) cellules.set(cle, [cle, champ.dataset.revision, valeur]);
    }
    function lignesNouvelles() {
        if (mode !== "gestion") return;
        const corps = table.querySelector("tbody");
        corps.querySelectorAll("[data-creation]").forEach(l => l.remove());
        const options = table.querySelectorAll("[data-code-droit]");
        const vide = corps.querySelector("[data-aucune-ligne]");
        if (vide) vide.hidden = creations.length > 0;
        creations.forEach((profil, index) => {
            const ligne = corps.insertRow(index);
            ligne.dataset.creation = index;
            const retirer = document.createElement("button");
            retirer.type = "button";
            retirer.className = "bouton-agents";
            retirer.textContent = "×";
            retirer.setAttribute("aria-label", "Annuler la création de " + profil.nom);
            retirer.onclick = () => { creations.splice(index, 1); creationsModifiees(); };
            ligne.insertCell().append(retirer);
            ligne.cells[0].className = "selection-matrice";
            ligne.cells[0].dataset.col = "selection";
            const nom = document.createElement("input");
            nom.value = profil.nom;
            nom.maxLength = 150;
            nom.setAttribute("aria-label", "Nom du nouveau profil");
            nom.oninput = () => { profil.nom = nom.value; enregistrer(); };
            ligne.insertCell().append(nom);
            ligne.cells[1].className = "identite-matrice";
            ligne.cells[1].dataset.col = "identite";
            const titulaires = ligne.insertCell();
            titulaires.textContent = "0";
            titulaires.dataset.col = "titulaires";
            for (const option of options) {
                const code = option.dataset.codeDroit;
                const libelle = option.textContent.trim();
                const bouton = document.createElement("button");
                bouton.type = "button";
                bouton.className = "etat-cellule-matrice droit-nouveau-profil";
                const symbole = document.createElement("span");
                symbole.dataset.symbole = "";
                symbole.className = "glyphe-cellule-matrice";
                symbole.setAttribute("aria-hidden", "true");
                const texte = document.createElement("span");
                texte.dataset.libelleCellule = "";
                bouton.append(symbole, texte);
                const afficher = () => {
                    const choisi = profil.droits.includes(code);
                    const libelleEtat = afficherEtatCellule(bouton, presentationCellule(false, choisi ? [code, "", true] : null, "", mode));
                    bouton.setAttribute("aria-pressed", String(choisi));
                    bouton.setAttribute("aria-label", libelle + " · " + libelleEtat);
                };
                bouton.onclick = () => {
                    const indice = profil.droits.indexOf(code);
                    if (indice < 0) profil.droits.push(code);
                    else profil.droits.splice(indice, 1);
                    afficher();
                    enregistrer();
                };
                afficher();
                const cellule = ligne.insertCell();
                cellule.className = "cellule-qualification";
                cellule.dataset.ordreColonne = code;
                cellule.append(bouton);
            }
        });
    }
    function enregistrer() { conserver(); actualiser(); }
    // Les lignes des profils à créer sont reconstruites : leur présentation l'est aussi.
    function creationsModifiees(active) {
        lignesNouvelles();
        enregistrer();
        table.dispatchEvent(new CustomEvent("dispo:creations", {detail: active}));
    }
    racine.querySelector("[data-ajouter]")?.removeAttribute("hidden");
    racine.addEventListener("change", e => {
        if (e.target.matches("[data-cle]")) {
            const c = e.target;
            if (cellules.has(c.dataset.cle)) cellules.delete(c.dataset.cle);
            else preparer(c, c.dataset.present !== "1");
            enregistrer();
        } else if (e.target.matches("[data-tous],[data-ligne]")) {
            if (e.target.matches("[data-tous]")) table.querySelectorAll("[data-ligne]").forEach(c => c.checked = e.target.checked);
            actualiser();
        }
    });
    racine.addEventListener("click", e => {
        const action = e.target.closest("[data-action]");
        if (action) {
            const colonne = table.querySelector("[name=colonne]").value;
            for (const c of table.querySelectorAll("[data-ligne]:checked")) {
                for (const champ of c.closest("tr").querySelectorAll("[data-cle]")) {
                    if (champ.dataset.cle.split("/")[1] === colonne) preparer(champ, action.dataset.action === "oui");
                }
            }
            enregistrer();
        }
        if (e.target.closest("[data-ajouter]")) {
            creations.push({nom: "", droits: []});
            creationsModifiees(creations.length - 1);
            const nom = [...table.querySelectorAll('[data-creation] .identite-matrice input')].at(-1);
            nom.scrollIntoView({block: "center", inline: "nearest"});
            nom.focus({preventScroll: true});
        }
        if (e.target.closest("[data-abandon]") && confirm("Abandonner ce lot de modifications ?")) {
            creations.length = 0; cellules.clear(); creationsModifiees();
        }
        if (e.target.closest("#montrer-colonnes-lot")) {
            const concernees = [...[...cellules.keys()].map(colonneDe), ...creations.flatMap(profil => profil.droits)];
            table.dispatchEvent(new CustomEvent("dispo:afficher-colonnes", {detail: concernees.filter(estMasquee)}));
        }
        if (e.target.closest("[data-onglet],.identite-matrice a")) {
            try { navigation = sessionStorage.getItem(prefixe + mode) !== null; } catch { navigation = false; }
        }
    });
    racine.addEventListener("submit", e => {
        if (e.target.id !== "lot-droits") return;
        if (apercu.disabled) { e.preventDefault(); return; }
        const champ = document.createElement("input");
        champ.type = "hidden"; champ.name = "lot";
        champ.value = JSON.stringify({cellules: [...cellules.values()], creations});
        e.target.append(champ);
        e.target.querySelectorAll("[name=cellule], [name=selection]").forEach(c => c.disabled = true);
        navigation = true;
    });
    const panneau = racine.querySelector("[data-panneau-profil]");
    if (panneau?.showModal) {
        const contenu = panneau.querySelector("[data-contenu-panneau]");
        let chargement;
        let protection;
        panneau.addEventListener("cancel", e => {
            if (protection && !protection.quitter()) e.preventDefault();
        });
        panneau.addEventListener("close", () => {
            chargement?.abort();
            protection?.arreter();
            protection = null;
        });
        table.addEventListener("click", async e => {
            const lien = e.target.closest("[data-ouvrir-profil]");
            if (!lien || e.button !== 0 || e.ctrlKey || e.shiftKey || e.altKey || e.metaKey) return;
            e.preventDefault();
            chargement?.abort();
            const controleur = new AbortController();
            chargement = controleur;
            contenu.textContent = "Chargement du profil…";
            panneau.showModal();
            try {
                const reponse = await fetch(lien.href, {
                    headers: {"X-Dispo-Panneau-Profil": "1"}, signal: controleur.signal,
                });
                if (!reponse.ok || reponse.headers.get("X-Dispo-Panneau-Profil") !== "1") {
                    throw new Error("Panneau indisponible");
                }
                const html = await reponse.text();
                if (controleur.signal.aborted) return;
                contenu.innerHTML = html;
                protection = protegerModifications(contenu);
                contenu.querySelector("#titre-panneau-profil").focus();
            } catch {
                if (controleur.signal.aborted) return;
                const secours = document.createElement("a");
                secours.href = lien.href;
                secours.className = "bouton-agents";
                secours.textContent = "Ouvrir la page du profil";
                contenu.textContent = "Le panneau est indisponible. ";
                contenu.append(secours);
            }
        });
        panneau.addEventListener("submit", e => {
            if (e.target.method === "post") navigation = true;
        });
        panneau.addEventListener("click", e => {
            if (e.target.closest("a")) {
                try { navigation = sessionStorage.getItem(cle) !== null; } catch { navigation = false; }
            }
        });
    }
    // Le détail est demandé par la page : le lot reste tenu par ce script.
    table.addEventListener("dispo:detail-lot", e => {
        const champs = new Map([...table.querySelectorAll("[data-cle]")].map(champ => [champ.dataset.cle, champ]));
        for (const [cle, op] of cellules) {
            const champ = champs.get(cle);
            e.detail.push({
                ligne: cle.split("/")[0], colonne: colonneDe(cle),
                libelle: op[2] ? "Attribution prévue" : "Retrait prévu",
                filtree: !champ, obsolete: Boolean(champ) && champ.dataset.revision !== op[1],
                annuler: () => { cellules.delete(cle); enregistrer(); },
            });
        }
        for (const profil of creations) {
            e.detail.push({
                nom: profil.nom.trim() || "Profil sans nom", libelle: "Création prévue", droits: [...profil.droits],
                annuler: () => { creations.splice(creations.indexOf(profil), 1); creationsModifiees(); },
            });
        }
    });
    table.addEventListener("dispo:colonnes-modifiees", actualiser);
    table.addEventListener("dispo:matrice-en-attente", () => { attente = true; apercu.disabled = true; });
    table.addEventListener("dispo:matrice-chargee", () => { attente = false; lignesNouvelles(); actualiser(); });
    window.addEventListener("beforeunload", e => {
        if (!navigation && (cellules.size || creations.length)) { e.preventDefault(); e.returnValue = ""; }
    });
    window.addEventListener("pageshow", () => { navigation = false; });
    conserver(); lignesNouvelles(); actualiser();
}
for (const racine of document.querySelectorAll("[data-matrice-droits]")) activerMatriceDroits(racine);

for (const form of document.querySelectorAll("[data-apercu-droits]")) {
    const cle = "dispo.c3." + form.dataset.stockage + "." + form.dataset.apercuDroits;
    try {
        sessionStorage.setItem(cle + ".apercu", JSON.stringify({id: form.dataset.identifiant, contenu: sessionStorage.getItem(cle)}));
    } catch { /* Le formulaire serveur reste utilisable. */ }
}
