"use strict";

// Colonnes visibles, largeurs, commandes, mode étendu et vue par ligne des cinq matrices.
// Les cellules restent dans la page : ce script ne change que leur présentation, jamais le lot.
function personnaliserAffichage(page, preferences) {
    const {mode} = page.dataset;
    const racine = document.documentElement;
    const resultats = document.getElementById("resultats-matrice");
    const menu = document.getElementById("menu-matrice");
    const formulaire = page.querySelector("[data-recherche-matrice]");
    const organisation = page.querySelector("[data-ordre-matrice] details");
    const enteteFiche = page.querySelector("[data-entete-fiche]");
    const choixFiche = enteteFiche.querySelector("[data-choix-fiche]");
    const boutonEtendre = page.querySelector('[data-commande="etendre"]');
    const boutonPresentation = page.querySelector('[data-commande="presentation"]');
    const dialogues = new Map([...page.querySelectorAll("[data-dialogue]")].map(d => [d.dataset.dialogue, d]));
    const casesColonnes = [...page.querySelectorAll("[data-visibilite]")];
    const groupesColonnes = [...page.querySelectorAll("[data-groupe-reglage]")];
    const nomsColonnes = new Map(casesColonnes.map(c => [c.dataset.visibilite, c.closest("li").dataset.nom]));
    const nomsLignes = new Map();
    const etroit = matchMedia("(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)");
    const pointeurGrossier = matchMedia("(pointer: coarse)");
    const normaliser = texte => texte.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLocaleLowerCase("fr").trim();
    const idColonne = element => element.dataset.ordreColonne ?? element.dataset.col;

    let grille;
    let table;
    let enFiche = false;
    let ligneFiche = location.hash.startsWith("#agent-") ? location.hash.slice(1) : "";
    let ancreAvantFiche;
    let etendu = false;
    let pageAvantEtendu = 0;
    let glissement = null;
    let depliage = null;
    let disposition = null;
    let observateurFiche = null;
    let attenteFiche = 0;

    // ----- Mesures et défilement -----

    const mesures = id => mesuresColonne(id, mode, {
        etroit: etroit.matches, tactile: etroit.matches || pointeurGrossier.matches,
    });

    function largeur(id) {
        if (glissement?.id === id) return glissement.largeur;
        return largeurAppliquee(preferences.etat().affichage.largeurs[id], mesures(id));
    }

    const entetes = () => [...table.querySelectorAll("thead th")];
    const enteteDe = id => entetes().find(th => idColonne(th) === id);
    const lignes = () => [...table.tBodies[0].rows].filter(ligne => ligne.id || ligne.dataset.creation !== undefined);

    function largeurFigee() {
        return entetes().filter(th => ["selection", "identite"].includes(th.dataset.col))
            .reduce((somme, th) => somme + th.getBoundingClientRect().width, 0);
    }

    function ancrer() {
        if (!table || enFiche) return null;
        const cadre = grille.getBoundingClientRect();
        const haut = table.tHead.getBoundingClientRect().bottom;
        const gauche = cadre.left + largeurFigee();
        const ligne = lignes().find(element => element.getBoundingClientRect().bottom > haut + 1);
        const colonne = grille.scrollLeft ? entetes().find(
            th => th.dataset.ordreColonne && th.getBoundingClientRect().right > gauche + 1,
        ) : null;
        return {
            x: grille.scrollLeft, y: grille.scrollTop,
            ligne, decalageLigne: ligne ? ligne.getBoundingClientRect().top - haut : 0,
            colonne: colonne?.dataset.ordreColonne,
            decalageColonne: colonne ? colonne.getBoundingClientRect().left - gauche : 0,
        };
    }

    // La première ligne et la première colonne lisibles restent en place quand les colonnes changent.
    function reprendre(ancre) {
        if (!ancre || enFiche) return;
        grille.scrollLeft = ancre.x;
        grille.scrollTop = ancre.y;
        const entete = ancre.colonne && enteteDe(ancre.colonne);
        if (entete && !entete.hidden) {
            const gauche = grille.getBoundingClientRect().left + largeurFigee();
            grille.scrollLeft += entete.getBoundingClientRect().left - gauche - ancre.decalageColonne;
        }
        if (ancre.y && ancre.ligne?.isConnected) {
            const haut = table.tHead.getBoundingClientRect().bottom;
            grille.scrollTop += ancre.ligne.getBoundingClientRect().top - haut - ancre.decalageLigne;
        }
    }

    // ----- Colonnes -----

    function appliquerLargeurs() {
        for (const col of table.querySelectorAll("col")) {
            const id = idColonne(col);
            const valeur = largeur(id);
            col.style.inlineSize = `${valeur}px`;
            if (id === "selection" || id === "identite") grille.style.setProperty(`--largeur-${id}`, `${valeur}px`);
        }
        for (const separateur of table.querySelectorAll("[data-largeur]")) {
            const id = separateur.dataset.largeur;
            const {min, max} = mesures(id);
            const valeur = largeur(id);
            separateur.setAttribute("aria-valuemin", min);
            separateur.setAttribute("aria-valuemax", max);
            separateur.setAttribute("aria-valuenow", valeur);
            separateur.setAttribute("aria-valuetext", `${valeur} pixels`);
            separateur.parentElement.toggleAttribute("data-etroite", valeur <= 100);
        }
    }

    function appliquerVisibilite(etat) {
        const masquer = element => {
            const masquee = !enFiche && colonnesMasquees.has(idColonne(element));
            if (element.hidden !== masquee) element.hidden = masquee;
        };
        for (const col of table.querySelectorAll("col")) masquer(col);
        // Un <colgroup> sans colonne visible compterait comme une colonne vide et décalerait les largeurs.
        for (const groupe of table.querySelectorAll("colgroup")) {
            const vide = ![...groupe.children].some(col => !col.hidden);
            if (groupe.hidden !== vide) groupe.hidden = vide;
        }
        for (const ligne of table.rows) {
            for (const cellule of ligne.cells) if (idColonne(cellule)) masquer(cellule);
        }
        for (const entete of table.querySelectorAll("th[data-ordre-groupe]")) {
            const nombre = entetes().filter(
                th => th.dataset.groupeColonne === entete.dataset.ordreGroupe && !th.hidden,
            ).length;
            entete.hidden = !nombre;
            if (nombre) entete.colSpan = nombre;
        }
        const total = [...table.querySelectorAll("col")].filter(col => !col.hidden).length;
        for (const cellule of table.querySelectorAll("tbody td[colspan]")) cellule.colSpan = total;
    }

    function actualiserMasquees(etat) {
        const masquees = [...nomsColonnes.keys()].filter(id => !colonneVisible(id, etat));
        const inchange = masquees.length === colonnesMasquees.size && masquees.every(id => colonnesMasquees.has(id));
        if (inchange) return false;
        colonnesMasquees.clear();
        for (const id of masquees) colonnesMasquees.add(id);
        return true;
    }

    const creerBouton = (texte, proprietes = {}) => Object.assign(
        document.createElement("button"), {type: "button", textContent: texte, ...proprietes},
    );

    // Les en-têtes reçoivent leurs commandes une seule fois par tableau chargé.
    function equiperEntetes() {
        if (table.dataset.equipee !== undefined) return;
        table.dataset.equipee = "";
        for (const entete of entetes()) {
            const id = idColonne(entete);
            if (!id || id === "selection") continue;
            const nom = nomColonne(id);
            const libelle = entete.querySelector(".libelle-colonne");
            const titre = creerBouton("", {className: "titre-colonne", title: nom});
            titre.setAttribute("aria-haspopup", "dialog");
            titre.dataset.intitule = id;
            if (libelle) {
                libelle.replaceWith(titre);
                titre.append(libelle);
            } else {
                // Sur un écran tactile, ce bouton réunit le tri et la largeur.
                const tri = entete.getAttribute("aria-sort");
                titre.textContent = (id === "archives" ? "Archives" : nom)
                    + (tri ? (tri === "ascending" ? " ↑" : " ↓") : "");
                if (entete.querySelector("[data-tri]")) titre.classList.add("entete-tactile");
                else entete.textContent = "";
                entete.append(titre);
            }
            const separateur = document.createElement("div");
            separateur.className = "separateur-colonne";
            separateur.dataset.largeur = id;
            separateur.tabIndex = 0;
            separateur.title = "Redimensionner · double-clic pour ajuster";
            separateur.setAttribute("role", "separator");
            separateur.setAttribute("aria-orientation", "vertical");
            separateur.setAttribute("aria-label", `Largeur · ${nom}`);
            separateur.setAttribute("aria-keyshortcuts", "ArrowLeft ArrowRight Enter Home End");
            entete.append(separateur);
        }
    }

    function nomColonne(id) {
        if (id === "identite") return mode === "gestion" ? "Profil" : "Agent";
        return nomsColonnes.get(id) ?? enteteDe(id)?.querySelector(".libelle-colonne")?.textContent.trim() ?? "Colonne";
    }

    function memoriserNoms() {
        for (const ligne of lignes()) {
            const nom = ligne.querySelector(".nom-ligne");
            if (nom) nomsLignes.set(ligne.id, nom.textContent.trim().replace(/\s+/g, " "));
        }
    }

    function afficher() {
        // En quittant la vue par ligne, la grille retrouve la position qu'elle avait avant.
        const ancre = !grille?.isConnected ? null : enFiche ? ancreAvantFiche : ancrer();
        grille = resultats.querySelector(".conteneur-matrice");
        table = grille?.querySelector("table");
        if (!table) return;
        const etat = preferences.etat();
        const changement = actualiserMasquees(etat);
        equiperEntetes();
        memoriserNoms();
        changerPresentation(etat.affichage.presentation === "fiche");
        appliquerVisibilite(etat);
        appliquerLargeurs();
        afficherFiche();
        actualiserCommandes();
        actualiserPanneaux();
        page.dataset.affichagePret = "";
        reprendre(ancre);
        if (changement) resultats.dispatchEvent(new Event("dispo:colonnes-modifiees"));
    }

    function regler(reglage) {
        if (preferences.regler(reglage)) afficher();
    }

    function reglerLargeur(id, valeur) {
        const {min, max} = mesures(id);
        regler({largeurs: {[id]: Math.round(Math.max(min, Math.min(max, valeur)))}});
    }

    function ajusterAuContenu(id) {
        const toile = document.createElement("canvas").getContext("2d");
        toile.font = `650 14px ${getComputedStyle(table).fontFamily}`;
        const mesurer = texte => toile.measureText(texte.trim().replace(/\s+/g, " ")).width;
        const cellules = lignes().map(ligne => [...ligne.cells].find(cellule => idColonne(cellule) === id)).filter(Boolean);
        let valeur = mesurer(nomColonne(id));
        for (const cellule of cellules) {
            const parties = cellule.matches(".cellule-qualification")
                ? [...cellule.querySelectorAll("[data-court], .validite-cellule small, .dates-cellule > span, .sources-habilitation summary > span")]
                    .filter(partie => !partie.closest("[hidden]"))
                : [];
            valeur = Math.max(valeur, parties.length
                ? parties.reduce((somme, partie) => somme + mesurer(partie.textContent) + 8, 24)
                : mesurer((cellule.querySelector(".nom-ligne") ?? cellule).textContent));
        }
        reglerLargeur(id, valeur + 26);
    }

    // ----- Redimensionnement à la souris, au doigt et au clavier -----

    function finirLargeur(conserver) {
        if (!glissement) return;
        const {id, cible, pointeur, depart, largeur: valeur} = glissement;
        glissement = null;
        cible.removeAttribute("data-glissement");
        if (cible.hasPointerCapture?.(pointeur)) cible.releasePointerCapture(pointeur);
        if (conserver && valeur !== depart) reglerLargeur(id, valeur);
        else appliquerLargeurs();
    }

    resultats.addEventListener("pointerdown", evenement => {
        const cible = evenement.target.closest("[data-largeur]");
        if (!cible || evenement.button !== 0 || !evenement.isPrimary) return;
        evenement.preventDefault();
        const id = cible.dataset.largeur;
        const depart = largeur(id);
        glissement = {id, cible, pointeur: evenement.pointerId, x: evenement.clientX, depart, largeur: depart};
        cible.setPointerCapture(evenement.pointerId);
        cible.setAttribute("data-glissement", "");
        cible.focus({preventScroll: true});
    });
    resultats.addEventListener("pointermove", evenement => {
        if (glissement?.pointeur !== evenement.pointerId) return;
        const {min, max} = mesures(glissement.id);
        glissement.largeur = Math.round(Math.max(min, Math.min(max, glissement.depart + evenement.clientX - glissement.x)));
        appliquerLargeurs();
    });
    resultats.addEventListener("pointerup", evenement => {
        if (glissement?.pointeur === evenement.pointerId) finirLargeur(true);
    });
    for (const type of ["pointercancel", "lostpointercapture"]) {
        resultats.addEventListener(type, evenement => {
            if (glissement?.pointeur === evenement.pointerId) finirLargeur(false);
        });
    }
    resultats.addEventListener("dispo:matrice-en-attente", () => finirLargeur(false));
    window.addEventListener("blur", () => finirLargeur(false));
    resultats.addEventListener("dblclick", evenement => {
        const cible = evenement.target.closest("[data-largeur]");
        if (cible) ajusterAuContenu(cible.dataset.largeur);
    });
    resultats.addEventListener("keydown", evenement => {
        const cible = evenement.target.closest("[data-largeur]");
        if (!cible || evenement.ctrlKey || evenement.altKey || evenement.metaKey) return;
        const id = cible.dataset.largeur;
        const {min, max} = mesures(id);
        const pas = evenement.shiftKey ? 24 : 8;
        const actions = {
            ArrowLeft: () => reglerLargeur(id, largeur(id) - pas),
            ArrowRight: () => reglerLargeur(id, largeur(id) + pas),
            Home: () => reglerLargeur(id, min),
            End: () => reglerLargeur(id, max),
            Enter: () => ajusterAuContenu(id),
        };
        if (!Object.hasOwn(actions, evenement.key)) return;
        evenement.preventDefault();
        actions[evenement.key]();
    });

    // ----- Dialogues -----

    function ouvrir(nom, declencheur) {
        const dialogue = dialogues.get(nom);
        dialogue.declencheur = declencheur;
        dialogue.returnValue = "";
        dialogue.showModal();
        // Une commande principale peut recevoir le focus : elle ne s'active qu'à la demande.
        const initial = dialogue.querySelector("[data-focus-initial]");
        if (initial) initial.focus({focusVisible: true});
        else dialogue.querySelector("h2").focus();
    }

    for (const dialogue of dialogues.values()) {
        dialogue.addEventListener("close", () => {
            const {declencheur} = dialogue;
            if (declencheur?.isConnected && declencheur.getClientRects().length) declencheur.focus({preventScroll: true});
            else if (!declencheur?.isConnected && declencheur?.dataset.intitule) {
                enteteDe(declencheur.dataset.intitule)?.querySelector("[data-intitule]")?.focus({preventScroll: true});
            } else menu.querySelector("summary").focus({preventScroll: true});
        });
    }

    function actualiserPanneaux() {
        for (const choix of casesColonnes) choix.checked = !colonnesMasquees.has(choix.dataset.visibilite);
        for (const groupe of groupesColonnes) {
            const ids = [...groupe.querySelectorAll("[data-visibilite]")].map(choix => choix.dataset.visibilite);
            const {visibles, total, toutes, partiel} = compterVisibles(ids, id => !colonnesMasquees.has(id));
            const choix = groupe.querySelector("[data-visibilite-groupe]");
            choix.checked = toutes;
            choix.indeterminate = partiel;
            groupe.querySelector("[data-compte-colonnes]").textContent = `${visibles}/${total} visibles`;
        }
        const {affichage} = preferences.etat();
        for (const choix of page.querySelectorAll("[data-reglage]")) choix.value = affichage[choix.dataset.reglage];
        actualiserDialogueColonne();
    }

    function filtrerPanneau() {
        const cherche = normaliser(dialogues.get("colonnes").querySelector("[data-recherche-colonnes]").value);
        if (cherche && !depliage) depliage = new Map(groupesColonnes.map(g => [g, g.querySelector("details").open]));
        let trouve = false;
        for (const groupe of groupesColonnes) {
            const groupeTrouve = normaliser(groupe.dataset.nom).includes(cherche);
            let visible = false;
            for (const ligne of groupe.querySelectorAll("li")) {
                ligne.hidden = !groupeTrouve && !normaliser(ligne.dataset.nom).includes(cherche);
                visible ||= !ligne.hidden;
            }
            groupe.hidden = !visible;
            if (cherche) groupe.querySelector("details").open = visible;
            else if (depliage) groupe.querySelector("details").open = depliage.get(groupe);
            trouve ||= visible;
        }
        if (!cherche) depliage = null;
        dialogues.get("colonnes").querySelector("[data-aucune-colonne]").hidden = trouve;
    }

    function ouvrirColonnes(declencheur) {
        // Les groupes suivent l'ordre choisi dans la matrice.
        const liste = groupesColonnes[0]?.parentElement;
        for (const [cle, ids] of preferences.etat().ordre) {
            const groupe = groupesColonnes.find(element => element.dataset.groupeReglage === cle);
            if (!groupe) continue;
            liste.append(groupe);
            const entrees = new Map([...groupe.querySelectorAll("li")].map(
                ligne => [ligne.querySelector("[data-visibilite]").dataset.visibilite, ligne],
            ));
            for (const id of ids) if (entrees.has(id)) groupe.querySelector("ul").append(entrees.get(id));
        }
        dialogues.get("colonnes").querySelector("[data-recherche-colonnes]").value = "";
        filtrerPanneau();
        ouvrir("colonnes", declencheur);
    }

    function actualiserDialogueColonne() {
        const dialogue = dialogues.get("colonne");
        if (!dialogue.open) return;
        const id = dialogue.dataset.colonne;
        const valeur = largeur(id);
        const {min, max} = mesures(id);
        dialogue.querySelector("[data-largeur-colonne]").value = `${valeur} px`;
        for (const bouton of dialogue.querySelectorAll("[data-pas-largeur]")) {
            bouton.setAttribute("aria-disabled", String(Number(bouton.dataset.pasLargeur) < 0 ? valeur === min : valeur === max));
        }
    }

    const liensTri = entete => [...(entete?.querySelectorAll("a[data-tri]") ?? [])];
    const nomTri = lien => lien.getAttribute("aria-label").split(" · ")[0];

    function ouvrirColonne(declencheur) {
        const id = declencheur.dataset.intitule;
        const dialogue = dialogues.get("colonne");
        dialogue.dataset.colonne = id;
        dialogue.querySelector("h2").textContent = nomColonne(id);
        dialogue.querySelector("[data-tris-colonne]").replaceChildren(...liensTri(enteteDe(id)).map(lien => {
            const bouton = creerBouton(`Trier par ${nomTri(lien).toLocaleLowerCase("fr")}`, {className: "dispo-bouton"});
            bouton.addEventListener("click", () => { dialogue.close(); lien.click(); });
            return bouton;
        }));
        ouvrir("colonne", declencheur);
        actualiserDialogueColonne();
    }

    dialogues.get("colonne").addEventListener("click", evenement => {
        const bouton = evenement.target.closest("[data-pas-largeur], [data-ajuster-largeur]");
        if (!bouton || bouton.getAttribute("aria-disabled") === "true") return;
        const id = dialogues.get("colonne").dataset.colonne;
        if (bouton.dataset.pasLargeur) reglerLargeur(id, largeur(id) + Number(bouton.dataset.pasLargeur));
        else ajusterAuContenu(id);
    });

    function ouvrirTri(declencheur) {
        const dialogue = dialogues.get("tri");
        const critere = dialogue.querySelector("[data-critere-tri]");
        const options = liensTri(table.tHead).map(lien => new Option(nomTri(lien), lien.dataset.tri));
        critere.replaceChildren(...options);
        critere.value = formulaire.elements.tri.value;
        dialogue.querySelector("[data-sens-tri]").value = formulaire.elements.ordre.value;
        ouvrir("tri", declencheur);
    }

    dialogues.get("tri").addEventListener("close", evenement => {
        const dialogue = evenement.currentTarget;
        if (dialogue.returnValue !== "appliquer") return;
        const {tri, ordre} = formulaire.elements;
        tri.value = dialogue.querySelector("[data-critere-tri]").value;
        ordre.value = dialogue.querySelector("[data-sens-tri]").value;
        tri.dispatchEvent(new Event("change", {bubbles: true}));
    });

    const legende = page.querySelector(".legende-matrice");
    const contenuLegende = legende.querySelector(".panneau-matrice");
    dialogues.get("legende").addEventListener("close", () => legende.append(contenuLegende));
    function ouvrirLegende(declencheur) {
        dialogues.get("legende").querySelector("[data-corps-legende]").append(contenuLegende);
        ouvrir("legende", declencheur);
    }

    function detaillerLot() {
        const operations = [];
        resultats.dispatchEvent(new CustomEvent("dispo:detail-lot", {detail: operations}));
        dialogues.get("lot").querySelector("[data-detail-lot]").replaceChildren(...operations.map(operation => {
            const element = document.createElement("li");
            const ligne = operation.nom ?? nomsLignes.get(`agent-${operation.ligne}`) ?? `Ligne n° ${operation.ligne}`;
            const titre = document.createElement("strong");
            titre.textContent = operation.colonne ? `${ligne} · ${nomColonne(operation.colonne)}` : ligne;
            const dates = (operation.dates ?? []).map((date, index) => date
                && `${index ? "fin" : "début"} ${date.split("-").reverse().join("/")}`).filter(Boolean);
            const droits = (operation.droits ?? []).map(nomColonne);
            const masquee = (operation.droits ?? [operation.colonne]).some(id => colonnesMasquees.has(id));
            const texte = document.createElement("span");
            texte.textContent = [
                operation.libelle, ...dates, ...(droits.length ? [droits.join(", ")] : []),
                operation.filtree && "hors des résultats", masquee && "colonne masquée", operation.obsolete && "obsolète",
            ].filter(Boolean).join(" · ");
            const annuler = creerBouton("Annuler", {className: "dispo-bouton"});
            annuler.setAttribute("aria-label", `Annuler · ${titre.textContent}`);
            annuler.addEventListener("click", () => {
                operation.annuler();
                if (detaillerLot()) dialogues.get("lot").querySelector("h2").focus();
                else dialogues.get("lot").close();
            });
            element.append(titre, texte, annuler);
            return element;
        }));
        return operations.length;
    }

    // ----- Commandes adaptatives -----

    const colonnesReglables = () => ["identite", ...nomsColonnes.keys()];
    const toutCompact = () => colonnesReglables().every(id => largeur(id) <= mesures(id).compact);

    function actualiserCommandes() {
        const {affichage} = preferences.etat();
        // Le compact est l'affichage par défaut : la même commande développe ou compacte toutes les colonnes.
        const developper = toutCompact();
        for (const bouton of page.querySelectorAll('[data-commande="compacter"]')) {
            bouton.querySelector("[data-texte-compacter]").textContent = developper
                ? "Développer toutes les colonnes" : "Compacter toutes les colonnes";
            bouton.querySelector("[data-icone-compacter]").hidden = developper;
            bouton.querySelector("[data-icone-developper]").hidden = !developper;
        }
        page.dataset.commandes = commandesAppliquees(affichage.commandes, {largeur: innerWidth, hauteur: innerHeight, etendu});
        const {tri, ordre} = formulaire.elements;
        const actif = liensTri(table.tHead).find(lien => lien.dataset.tri === tri.value);
        for (const repere of page.querySelectorAll("[data-tri-courant]")) {
            repere.textContent = actif ? `${nomTri(actif)} ${ordre.value === "desc" ? "↓" : "↑"}` : "";
        }
        actualiserSelection();
    }

    const casesLignes = () => [...resultats.querySelectorAll('input[name="agents"], input[data-ligne]')];
    const caseTous = () => resultats.querySelector("#selection-tous-agents, [data-tous]");

    function actualiserSelection() {
        const cases = casesLignes();
        const nombre = cases.filter(choix => choix.checked).length;
        const resume = resultats.querySelector(".actions-qualifications > summary");
        if (resume) {
            resume.textContent = `Sélection ${nombre}`;
            resume.setAttribute("aria-label", `Action sur la sélection · ${nombre} ligne${nombre > 1 ? "s" : ""}`);
        }
        const tous = enteteFiche.querySelector("[data-selection-resultats]");
        tous.disabled = !cases.length;
        tous.checked = cases.length > 0 && nombre === cases.length;
        tous.indeterminate = nombre > 0 && nombre < cases.length;
    }

    const commandes = {
        tri: ouvrirTri,
        colonnes: ouvrirColonnes,
        legende: ouvrirLegende,
        retablir: declencheur => ouvrir("retablir", declencheur),
        mode: declencheur => ouvrir("mode", declencheur),
        lot: declencheur => { if (detaillerLot()) ouvrir("lot", declencheur); },
        compacter() {
            const valeur = toutCompact() ? "developpee" : "compacte";
            regler({largeurs: Object.fromEntries(colonnesReglables().map(id => [id, valeur]))});
        },
        reorganiser() {
            if (enFiche) regler({presentation: "grille"});
            organisation.open = true;
            page.querySelector("[data-ordre-terminer]").focus({preventScroll: true});
        },
        presentation() {
            regler({presentation: enFiche ? "grille" : "fiche"});
        },
        etendre: basculerEtendu,
    };

    page.addEventListener("click", evenement => {
        const intitule = evenement.target.closest("[data-intitule]");
        if (intitule) ouvrirColonne(intitule);
        const retablir = evenement.target.closest("[data-retablir]");
        if (retablir) regler(retablissement(retablir.dataset.retablir));
        const commande = evenement.target.closest("[data-commande]");
        if (commande) commandes[commande.dataset.commande](commande);
        const pas = evenement.target.closest("[data-fiche-pas]");
        if (pas) changerFiche(Number(pas.dataset.fichePas));
    });

    page.addEventListener("input", evenement => {
        if (evenement.target.matches("[data-recherche-colonnes]")) filtrerPanneau();
    });

    page.addEventListener("change", evenement => {
        const cible = evenement.target;
        if (cible.matches("[data-visibilite]")) {
            regler({visibilite: {[cible.dataset.visibilite]: cible.checked}});
        } else if (cible.matches("[data-visibilite-groupe]")) {
            const ids = [...cible.closest("[data-groupe-reglage]").querySelectorAll("[data-visibilite]")]
                .map(choix => choix.dataset.visibilite);
            regler({visibilite: Object.fromEntries(ids.map(id => [id, cible.checked]))});
        } else if (cible.matches("[data-reglage]")) {
            regler({[cible.dataset.reglage]: cible.value});
        } else if (cible === choixFiche) {
            ligneFiche = cible.value;
            afficherFiche(true);
        } else if (cible.matches("[data-selection-resultats]")) {
            const tous = caseTous();
            tous.checked = cible.checked;
            tous.dispatchEvent(new Event("change", {bubbles: true}));
            actualiserSelection();
        } else if (cible.closest("#resultats-matrice")) {
            actualiserSelection();
        }
    });

    // ----- Vue Par agent ou Par profil : la ligne choisie devient une liste de cellules complètes -----

    const cleLigne = ligne => ligne.id || `creation-${ligne.dataset.creation}`;
    const nomLigne = ligne => nomsLignes.get(ligne.id)
        || `En préparation · ${ligne.querySelector("input").value.trim() || "sans nom"}`;

    function changerPresentation(fiche) {
        if (fiche === enFiche) return;
        if (fiche) ancreAvantFiche = grille.isConnected ? ancrer() : null;
        enFiche = fiche;
        page.dataset.presentation = fiche ? "fiche" : "grille";
        enteteFiche.hidden = !fiche;
        if (fiche) organisation.open = false;
        boutonPresentation.textContent = fiche ? "Matrice" : mode === "gestion" ? "Par profil" : "Par agent";
        boutonPresentation.setAttribute("aria-pressed", String(fiche));
    }

    function ajouterIntitule(cellule, balise, classe, texte) {
        const element = document.createElement(balise);
        element.className = classe;
        element.dataset.ajoutFiche = "";
        element.textContent = texte;
        cellule.prepend(element);
    }

    function nettoyerFiche() {
        for (const ajout of table.querySelectorAll("[data-ajout-fiche]")) ajout.remove();
        for (const ligne of table.querySelectorAll("[data-ligne-fiche]")) {
            for (const cellule of ligne.cells) cellule.style.removeProperty("grid-area");
            ligne.removeAttribute("data-ligne-fiche");
        }
        disposition = null;
        observateurFiche?.disconnect();
        observateurFiche = null;
        for (const titre of table.querySelectorAll('th[role="heading"]')) {
            titre.removeAttribute("role");
            titre.removeAttribute("aria-level");
        }
        for (const archives of table.querySelectorAll("[data-archives-fiche]")) {
            archives.removeAttribute("data-archives-fiche");
            archives.open = false;
        }
        table.removeAttribute("role");
    }

    function afficherFiche(retourEnHaut = false) {
        nettoyerFiche();
        if (!enFiche) return;
        const toutes = lignes();
        const active = toutes.find(ligne => cleLigne(ligne) === ligneFiche) ?? toutes[0];
        choixFiche.replaceChildren(...toutes.map(ligne => {
            const matricule = ligne.querySelector('td[data-col="matricule"]')?.textContent.trim();
            return new Option([nomLigne(ligne), matricule].filter(Boolean).join(" · "), cleLigne(ligne));
        }));
        choixFiche.disabled = !active;
        const position = toutes.indexOf(active);
        enteteFiche.querySelector('[data-fiche-pas="-1"]').disabled = position <= 0;
        enteteFiche.querySelector('[data-fiche-pas="1"]').disabled = position < 0 || position >= toutes.length - 1;
        table.setAttribute("role", "presentation");
        if (!active) {
            table.tBodies[0].rows[0]?.setAttribute("data-ligne-fiche", "");
            return;
        }
        ligneFiche = choixFiche.value = cleLigne(active);
        active.setAttribute("data-ligne-fiche", "");
        const titre = active.querySelector("th.identite-matrice");
        titre?.setAttribute("role", "heading");
        titre?.setAttribute("aria-level", "2");
        active.querySelector(".case-selection input")?.insertAdjacentElement("afterend", Object.assign(
            document.createElement("span"),
            {textContent: mode === "gestion" ? "Sélectionner ce profil" : "Sélectionner cet agent"},
        )).setAttribute("data-ajout-fiche", "");
        // Une carte par catégorie : titre et éléments en lignes compactes. Les cellules restent dans leur ligne ;
        // seuls le cadre, le titre et la ligne d'informations sont ajoutés, puis retirés au retour à la grille.
        const ajout = (classe, contenu) => {
            const element = Object.assign(document.createElement("td"), {className: classe});
            element.dataset.ajoutFiche = "";
            if (contenu) element.append(contenu);
            return element;
        };
        const informations = [...active.cells]
            .filter(cellule => ["matricule", "grade", "statut", "titulaires"].includes(cellule.dataset.col))
            .map(cellule => cellule.dataset.col === "titulaires"
                ? `${cellule.textContent.trim()} titulaire(s)` : cellule.textContent.trim())
            .filter(Boolean);
        const entete = [active.querySelector("td.selection-matrice"), titre].filter(Boolean);
        if (informations.length) {
            const ligneInformations = ajout("informations-fiche");
            ligneInformations.textContent = informations.join(" · ");
            (titre ?? active.cells[0]).after(ligneInformations);
            entete.push(ligneInformations);
        }
        const cartes = [];
        let carte;
        for (const cellule of [...active.cells]) {
            const id = cellule.dataset.ordreColonne;
            const archives = cellule.querySelector("[data-archives]");
            if (id) {
                ajouterIntitule(cellule, "strong", "intitule-fiche", nomColonne(id));
                const groupe = enteteDe(id).dataset.groupeColonne ?? "";
                if (!carte || carte.groupe !== groupe) {
                    const nom = groupesColonnes.find(element => element.dataset.groupeReglage === groupe)?.dataset.nom
                        ?? (mode === "fonctions" ? "Fonctions" : "Colonnes");
                    const intitule = ajout("titre-carte-fiche", Object.assign(document.createElement("h3"), {textContent: nom}));
                    const cadre = ajout("cadre-carte-fiche");
                    cadre.setAttribute("aria-hidden", "true");
                    cellule.before(cadre, intitule);
                    carte = {groupe, cadre, intitule, cellules: []};
                    cartes.push(carte);
                }
                carte.cellules.push(cellule);
            } else if (archives) {
                archives.dataset.archivesFiche = "";
                archives.open = true;
                ajouterIntitule(cellule, "h3", "groupe-fiche", "Qualifications archivées");
                const cadre = ajout("cadre-carte-fiche");
                cadre.setAttribute("aria-hidden", "true");
                cellule.before(cadre);
                cartes.push({groupe: "archives", cadre, intitule: null, cellules: [cellule]});
                carte = null;
            }
        }
        const places = new Set([...entete, ...cartes.flatMap(element => [element.cadre, element.intitule, ...element.cellules])]);
        for (const cellule of [...active.cells]) {
            if (!places.has(cellule) && cellule.getClientRects().length) entete.push(cellule);
        }
        disposition = {ligne: active, entete, cartes};
        // Toute variation de hauteur (état préparé, dates, largeur) relance la disposition.
        observateurFiche = new ResizeObserver(() => {
            cancelAnimationFrame(attenteFiche);
            attenteFiche = requestAnimationFrame(disposerFiche);
        });
        for (const element of places) if (element && !element.classList.contains("cadre-carte-fiche")) observateurFiche.observe(element);
        for (const element of entete) observateurFiche.observe(element);
        disposerFiche();
        if (retourEnHaut) grille.scrollTop = 0;
    }

    // Place les cartes dans la grille de la ligne, faite de pistes de 1 px : chaque élément occupe sa hauteur
    // mesurée, chaque carte s'empile seule et les cartes d'une même rangée partagent leur bord supérieur.
    // Le nombre de colonnes suit la largeur (requêtes de conteneur).
    function disposerFiche() {
        if (!disposition?.ligne.isConnected) return;
        const {ligne, entete, cartes} = disposition;
        const colonnes = Math.max(1, Number.parseInt(getComputedStyle(ligne).getPropertyValue("--cartes-fiche"), 10) || 1);
        const ecart = 12; // Pistes de 1 px : 12 px entre deux rangées de cartes.
        const contenu = carte => [carte.intitule, ...carte.cellules].filter(Boolean);
        // Mesure à la largeur définitive de chaque colonne.
        for (const element of entete) element.style.gridArea = "auto / 1 / auto / -1";
        cartes.forEach((carte, index) => {
            for (const element of [carte.cadre, ...contenu(carte)]) element.style.gridArea = `auto / ${index % colonnes + 1}`;
        });
        const hauteur = element => Math.max(1, Math.ceil(element.getBoundingClientRect().height));
        const mesures = new Map([...entete, ...cartes.flatMap(contenu)].map(element => [element, hauteur(element)]));
        let rangee = 1;
        for (const element of entete) {
            element.style.gridArea = `${rangee} / 1 / span ${mesures.get(element)} / -1`;
            rangee += mesures.get(element);
        }
        for (let debut = 0; debut < cartes.length; debut += colonnes) {
            rangee += ecart;
            let fin = rangee;
            cartes.slice(debut, debut + colonnes).forEach((carte, index) => {
                const colonne = index + 1;
                let ligneCarte = rangee;
                for (const element of contenu(carte)) {
                    element.style.gridArea = `${ligneCarte} / ${colonne} / span ${mesures.get(element)} / span 1`;
                    ligneCarte += mesures.get(element);
                }
                carte.cadre.style.gridArea = `${rangee} / ${colonne} / ${ligneCarte} / span 1`;
                fin = Math.max(fin, ligneCarte);
            });
            rangee = fin;
        }
    }

    function changerFiche(pas) {
        const toutes = lignes();
        const suivante = toutes[toutes.findIndex(ligne => cleLigne(ligne) === ligneFiche) + pas];
        if (!suivante) return;
        ligneFiche = cleLigne(suivante);
        afficherFiche(true);
    }

    // ----- Mode étendu, jamais mémorisé -----

    function basculerEtendu() {
        const ancre = ancrer();
        if (!etendu) pageAvantEtendu = window.scrollY;
        etendu = !etendu;
        racine.toggleAttribute("data-matrice-etendue", etendu);
        for (const element of document.querySelectorAll(".dispo-sidebar, .dispo-entete, .dispo-barre-mobile, .dispo-acces-contenu")) {
            element.inert = etendu;
        }
        const texte = etendu ? "Quitter le mode étendu" : "Agrandir la matrice";
        boutonEtendre.setAttribute("aria-pressed", String(etendu));
        boutonEtendre.setAttribute("aria-label", texte);
        boutonEtendre.title = texte;
        boutonEtendre.querySelector("[data-texte-etendre]").textContent = etendu ? texte : "Agrandir";
        boutonEtendre.querySelector("[data-icone-agrandir]").hidden = etendu;
        boutonEtendre.querySelector("[data-icone-quitter]").hidden = !etendu;
        actualiserCommandes();
        if (!etendu) window.scrollTo(0, pageAvantEtendu);
        reprendre(ancre);
    }

    document.addEventListener("keydown", evenement => {
        if (evenement.key !== "Escape" || evenement.defaultPrevented) return;
        if (glissement) {
            evenement.preventDefault();
            finirLargeur(false);
        } else if (etendu && !document.querySelector("dialog[open]")) {
            evenement.preventDefault();
            basculerEtendu();
            boutonEtendre.focus({preventScroll: true});
        }
    });

    // ----- Cycle de vie -----

    resultats.addEventListener("dispo:preferences-matrice", afficher);
    resultats.addEventListener("dispo:etat-preferences", () => {
        dialogues.get("colonnes").querySelector("[data-etat-affichage]").textContent =
            page.querySelector("[data-ordre-message]").textContent;
    });
    resultats.addEventListener("dispo:afficher-colonnes", evenement => {
        regler({visibilite: Object.fromEntries(evenement.detail.map(id => [id, true]))});
        enteteDe(evenement.detail[0])?.scrollIntoView({block: "nearest", inline: "nearest"});
        menu.querySelector("summary").focus({preventScroll: true});
    });
    resultats.addEventListener("dispo:creations", evenement => {
        if (evenement.detail !== undefined) ligneFiche = `creation-${evenement.detail}`;
        afficher();
    });
    page.querySelector("[data-ordre-terminer]").addEventListener("click", () => {
        menu.querySelector("summary").focus({preventScroll: true});
    });
    for (const media of [etroit, pointeurGrossier]) media.addEventListener("change", afficher);
    window.addEventListener("resize", actualiserCommandes);

    for (const commande of page.querySelectorAll("[data-affichage]")) commande.hidden = false;
    page.dataset.presentation = "grille";
    afficher();
    // Le retour depuis une fiche a placé la ligne avant que les colonnes ne soient réglées.
    if (location.hash.startsWith("#agent-") && !enFiche) {
        document.getElementById(location.hash.slice(1))?.scrollIntoView({block: "start", inline: "nearest"});
    }
}

if (typeof document !== "undefined") {
    const page = document.querySelector(".matrice-travail[data-mode]");
    if (page && preferencesMatrice) personnaliserAffichage(page, preferencesMatrice);
}
