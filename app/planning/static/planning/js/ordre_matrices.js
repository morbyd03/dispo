"use strict";

function deplacerMatrice(ordre, groupe, colonne, avant) {
    const source = colonne === null ? ordre : ordre.find(([cle]) => cle === groupe)?.[1];
    if (!source) return false;
    const identifiant = element => colonne === null ? element[0] : element;
    const position = source.findIndex(element => identifiant(element) === (colonne ?? groupe));
    const cible = source.findIndex(element => identifiant(element) === avant);
    if (position < 0 || cible < 0 || cible === position) return false;
    source.splice(cible, 0, ...source.splice(position, 1));
    return true;
}

function afficherOrdreMatrice(table, ordre) {
    const groupes = ordre.map(([id]) => id);
    const colonnes = ordre.flatMap(([, ids]) => ids);
    const connus = new Set(colonnes);
    function ranger(parent, selecteur, cle, sequence) {
        const elements = [...parent.children].filter(element => element.matches(selecteur));
        if (elements.length < 2) return;
        const parCle = new Map(elements.map(element => [element.dataset[cle], element]));
        const suivants = [...sequence.map(id => parCle.get(id)).filter(Boolean),
            ...elements.filter(element => !(cle === "ordreColonne" ? connus.has(element.dataset[cle]) : groupes.includes(element.dataset[cle])))];
        if (suivants.every((element, index) => elements[index] === element)) return;
        const borne = elements.at(-1).nextElementSibling;
        for (const element of suivants) parent.insertBefore(element, borne);
    }
    ranger(table, "colgroup[data-ordre-groupe]", "ordreGroupe", groupes);
    for (const ligne of table.rows) {
        ranger(ligne, "[data-ordre-groupe]", "ordreGroupe", groupes);
        ranger(ligne, "[data-ordre-colonne]", "ordreColonne", colonnes);
    }
}

function cibleGlissement(candidats, origine, x, limites) {
    const borner = valeur => Math.max(limites.left, Math.min(limites.right, valeur));
    const point = borner(x);
    const depart = candidats.indexOf(origine);
    for (const [index, entete] of candidats.entries()) {
        const cadre = entete.getBoundingClientRect();
        if (point < cadre.left || point > cadre.right) continue;
        if (index === depart) return null;
        return {entete, bord: borner(index < depart ? cadre.left : cadre.right)};
    }
    return null;
}

function creerRetourGlissement(entete, categorie) {
    const calque = document.createElement("div");
    calque.className = "dispo-glissement-matrice";
    calque.setAttribute("aria-hidden", "true");
    const apercu = document.createElement("div");
    apercu.className = "dispo-glissement-apercu";
    const type = document.createElement("small");
    type.textContent = categorie ? "Catégorie" : "Colonne";
    const libelle = document.createElement("strong");
    libelle.textContent = entete.textContent.trim().replace(/\s+/g, " ");
    apercu.append(type, libelle);
    const repere = document.createElement("span");
    repere.className = "dispo-glissement-repere";
    repere.hidden = true;
    calque.append(apercu, repere);
    document.body.append(calque);
    entete.setAttribute("data-glissement-source", "");
    return {calque, apercu, repere};
}

function personnaliserMatrice(panneau, resultats) {
    const message = panneau.querySelector("[data-ordre-message]");
    const liste = panneau.querySelector("[data-ordre-choix]");
    const relire = panneau.querySelector("[data-ordre-relire]");
    const reessayer = panneau.querySelector("[data-ordre-reessayer]");
    let table;
    let ordre = [];
    let revision;
    let lecture = 0;
    let generation = 0;
    let modifie = false;
    let sauvegarde = false;
    let attente = false;
    let repriseRestauration = false;
    let glissement;

    function identifier(poignee) {
        const entete = poignee.closest("th");
        return {groupe: entete.dataset.groupeColonne ?? entete.dataset.ordreGroupe,
            colonne: entete.dataset.ordreColonne ?? null};
    }

    function poignees() {
        return [...(table?.querySelectorAll("[data-poignee]") ?? [])];
    }

    function appliquer() {
        nettoyerGlissement();
        table = resultats.querySelector("table");
        if (!table) return;
        const courante = document.activeElement;
        afficherOrdreMatrice(table, ordre);
        if (courante?.isConnected && document.activeElement !== courante) courante.focus({preventScroll: true});
        const valeur = liste.value;
        const options = poignees().map(poignee => {
            poignee.hidden = revision === undefined;
            const {groupe, colonne} = identifier(poignee);
            return new Option(poignee.getAttribute("aria-label"), JSON.stringify([groupe, colonne]));
        });
        liste.replaceChildren(...options);
        if (options.some(option => option.value === valeur)) liste.value = valeur;
        panneau.hidden = !options.length && revision !== undefined;
    }

    async function charger(explicite = false) {
        if (sauvegarde || (modifie && !explicite)) return;
        const numero = ++lecture;
        const debut = generation;
        try {
            const reponse = await fetch(panneau.dataset.ordreMatrice, {cache: "no-store"});
            if (!reponse.ok) throw new Error();
            const etat = await reponse.json();
            if (numero !== lecture || debut !== generation || sauvegarde) return;
            ordre = etat.ordre;
            revision = etat.revision;
            modifie = false;
            relire.hidden = true;
            reessayer.hidden = true;
            appliquer();
            message.textContent = explicite ? "Ordre enregistré chargé." : "";
        } catch {
            if (numero !== lecture || debut !== generation) return;
            message.textContent = "Impossible de lire l’ordre enregistré.";
            relire.hidden = false;
            panneau.querySelector("details").open = true;
        }
    }

    async function enregistrer(restaurer = false) {
        if (revision === undefined || sauvegarde) return;
        const jeton = resultats.querySelector('[name="csrfmiddlewaretoken"]')?.value;
        const numero = generation;
        sauvegarde = true;
        attente = restaurer;
        repriseRestauration = restaurer;
        message.textContent = "Enregistrement de l’ordre…";
        reessayer.hidden = true;
        try {
            const reponse = await fetch(panneau.dataset.ordreMatrice, {
                method: "POST", cache: "no-store",
                headers: {"Content-Type": "application/json", "X-CSRFToken": jeton},
                body: JSON.stringify({ordre: restaurer ? [] : ordre, revision}),
            });
            const etat = await reponse.json();
            if (!reponse.ok) {
                message.textContent = etat.erreur || "L’ordre n’a pas pu être enregistré.";
                relire.hidden = false;
                reessayer.hidden = reponse.status < 500;
                return;
            }
            revision = etat.revision;
            relire.hidden = true;
            if (numero === generation) {
                ordre = etat.ordre;
                modifie = false;
                appliquer();
                message.textContent = restaurer ? "Ordre officiel restauré." : "Ordre enregistré.";
            }
        } catch {
            message.textContent = "L’enregistrement de l’ordre n’a pas pu être confirmé.";
            reessayer.hidden = false;
            return;
        } finally {
            sauvegarde = false;
            attente = false;
        }
        if (modifie) enregistrer();
    }

    function deplacer(groupe, colonne, cible) {
        if (attente || !deplacerMatrice(ordre, groupe, colonne, cible)) return false;
        generation++;
        modifie = true;
        appliquer();
        enregistrer();
        return true;
    }

    function deplacerDUnPas(groupe, colonne, sens) {
        const visibles = poignees().map(identifier).filter(
            element => colonne === null ? element.colonne === null : element.colonne !== null && element.groupe === groupe,
        ).map(element => element.colonne ?? element.groupe);
        const cible = visibles[visibles.indexOf(colonne ?? groupe) + sens];
        if (cible !== undefined) deplacer(groupe, colonne, cible);
    }

    resultats.addEventListener("keydown", evenement => {
        const poignee = evenement.target.closest("[data-poignee]");
        if (!poignee || !["ArrowLeft", "ArrowRight"].includes(evenement.key)) return;
        evenement.preventDefault();
        const {groupe, colonne} = identifier(poignee);
        deplacerDUnPas(groupe, colonne, evenement.key === "ArrowLeft" ? -1 : 1);
        poignee.scrollIntoView({block: "nearest", inline: "nearest"});
    });

    resultats.addEventListener("pointerdown", evenement => {
        const poignee = evenement.target.closest("[data-poignee]");
        if (!poignee || evenement.button !== 0 || !evenement.isPrimary || attente || glissement) return;
        const cadre = poignee.closest(".conteneur-matrice");
        const origine = identifier(poignee);
        const candidats = poignees().filter(element => {
            const cible = identifier(element);
            return origine.colonne === null ? cible.colonne === null
                : cible.colonne !== null && cible.groupe === origine.groupe;
        }).map(element => element.closest("th"));
        glissement = {
            poignee, cadre, origine, candidats, source: poignee.closest("th"),
            id: evenement.pointerId, depart: evenement.clientX,
            x: evenement.clientX, y: evenement.clientY,
        };
        poignee.setPointerCapture(evenement.pointerId);
    });

    function suivre() {
        const {cadre, x, y, retour, candidats, source} = glissement;
        const limites = cadre.getBoundingClientRect();
        if (x > limites.right - 32) cadre.scrollLeft += 10;
        if (x < limites.left + 32) cadre.scrollLeft -= 10;

        const cible = cibleGlissement(candidats, source, x, limites);
        const {calque, apercu, repere} = retour;
        const gauche = Math.max(8, Math.min(calque.clientWidth - apercu.offsetWidth - 8, x + 12));
        const haut = Math.max(8, Math.min(calque.clientHeight - apercu.offsetHeight - 8, y - apercu.offsetHeight - 12));
        apercu.style.transform = `translate(${gauche}px, ${haut}px)`;
        repere.hidden = !cible;
        if (cible) {
            const entete = cible.entete.getBoundingClientRect();
            const debut = Math.max(limites.top, entete.top, 0);
            const bord = Math.min(limites.right - 3, Math.max(limites.left, cible.bord - 1));
            repere.style.transform = `translate(${bord}px, ${debut}px)`;
            repere.style.height = `${Math.max(0, limites.bottom - debut)}px`;
        }
        glissement.image = requestAnimationFrame(suivre);
    }

    resultats.addEventListener("pointermove", evenement => {
        if (glissement?.id !== evenement.pointerId) return;
        glissement.x = evenement.clientX;
        glissement.y = evenement.clientY;
        if (!glissement.retour && Math.abs(glissement.x - glissement.depart) >= 6) {
            glissement.retour = creerRetourGlissement(glissement.source, glissement.origine.colonne === null);
            glissement.poignee.setAttribute("data-glissement", "");
            suivre();
        }
    });

    function nettoyerGlissement() {
        if (!glissement) return;
        const {poignee, source, retour, image, id} = glissement;
        glissement = null;
        cancelAnimationFrame(image);
        poignee.removeAttribute("data-glissement");
        source.removeAttribute("data-glissement-source");
        retour?.calque.remove();
        if (poignee.hasPointerCapture(id)) poignee.releasePointerCapture(id);
    }

    function finir(evenement) {
        if (glissement?.id !== evenement.pointerId) return;
        const {origine, candidats, retour, cadre, source} = glissement;
        const limites = cadre.getBoundingClientRect();
        const cible = retour && evenement.type === "pointerup"
            ? cibleGlissement(candidats, source, evenement.clientX, limites) : null;
        nettoyerGlissement();
        if (!cible) return;

        const positions = new Map();
        if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
            for (const entete of candidats) {
                if (entete === source) continue;
                const avant = entete.getBoundingClientRect();
                if (avant.right > limites.left && avant.left < limites.right) positions.set(entete, avant.left);
            }
        }
        const {groupe, colonne} = identifier(cible.entete.querySelector("[data-poignee]"));
        if (!deplacer(origine.groupe, origine.colonne, colonne ?? groupe)) return;
        for (const [entete, position] of positions) {
            const decalage = position - entete.getBoundingClientRect().left;
            if (decalage !== 0) entete.animate(
                [{transform: `translateX(${decalage}px)`}, {transform: "translateX(0)"}],
                {duration: 120, easing: "ease-out"},
            );
        }
    }

    for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) {
        resultats.addEventListener(type, finir);
    }
    document.addEventListener("keydown", evenement => {
        if (glissement && evenement.key === "Escape") nettoyerGlissement();
    });
    resultats.addEventListener("dispo:matrice-en-attente", nettoyerGlissement);
    window.addEventListener("blur", nettoyerGlissement);
    window.addEventListener("pagehide", nettoyerGlissement);
    panneau.addEventListener("click", evenement => {
        const commande = evenement.target.closest("[data-ordre-deplacer]");
        if (commande && liste.value) {
            const [groupe, colonne] = JSON.parse(liste.value);
            deplacerDUnPas(groupe, colonne, Number(commande.dataset.ordreDeplacer));
        }
    });
    panneau.querySelector("[data-ordre-officiel]").addEventListener("click", () => {
        if (sauvegarde || revision === undefined) return;
        generation++;
        modifie = true;
        enregistrer(true);
    });
    relire.addEventListener("click", () => charger(true));
    reessayer.addEventListener("click", () => enregistrer(repriseRestauration));
    resultats.addEventListener("dispo:matrice-chargee", appliquer);
    window.addEventListener("pageshow", evenement => { if (evenement.persisted) charger(); });
    window.addEventListener("focus", () => charger());
    panneau.hidden = false;
    charger();
}

if (typeof document !== "undefined") {
    const panneau = document.querySelector("[data-ordre-matrice]");
    if (panneau) personnaliserMatrice(panneau, document.getElementById("resultats-matrice"));
}
if (typeof module !== "undefined") module.exports = {deplacerMatrice, afficherOrdreMatrice, cibleGlissement};
