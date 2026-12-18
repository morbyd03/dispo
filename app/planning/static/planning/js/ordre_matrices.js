"use strict";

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
    for (const colgroup of [...table.children].filter(element => element.matches("colgroup"))) ranger(colgroup, "col[data-ordre-colonne]", "ordreColonne", colonnes);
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

function personnaliserMatrice(panneau, resultats, initial) {
    const organisation = panneau.querySelector("details");
    const message = panneau.querySelector("[data-ordre-message]");
    const liste = panneau.querySelector("[data-ordre-choix]");
    const relire = panneau.querySelector("[data-ordre-relire]");
    const reessayer = panneau.querySelector("[data-ordre-reessayer]");
    let table;
    let glissement;
    const preferences = creerPreferencesMatrice({
        url: panneau.dataset.ordreMatrice,
        jeton: () => resultats.querySelector('[name="csrfmiddlewaretoken"]')?.value,
        signaler,
        initial,
    });

    function identifier(poignee) {
        const entete = poignee.closest("th");
        return {groupe: entete.dataset.groupeColonne ?? entete.dataset.ordreGroupe,
            colonne: entete.dataset.ordreColonne ?? null};
    }

    function poignees() {
        return [...(table?.querySelectorAll("[data-poignee]") ?? [])];
    }

    // Un pas franchit les colonnes masquées : le déplacement se voit toujours.
    function poigneesVisibles() {
        return poignees().filter(poignee => !poignee.closest("th").hidden);
    }

    function appliquer() {
        nettoyerGlissement();
        table = resultats.querySelector("table");
        const courante = document.activeElement;
        afficherOrdreMatrice(table, preferences.etat().ordre);
        if (courante?.isConnected && document.activeElement !== courante) courante.focus({preventScroll: true});
        const valeur = liste.value;
        for (const poignee of poignees()) poignee.hidden = !preferences.pret() || !organisation.open;
        const options = poigneesVisibles().map(poignee => {
            const {groupe, colonne} = identifier(poignee);
            return new Option(poignee.getAttribute("aria-label"), JSON.stringify([groupe, colonne]));
        });
        liste.replaceChildren(...options);
        if (options.some(option => option.value === valeur)) liste.value = valeur;
        // L'affichage partage les mêmes préférences : il est recalculé après l'ordre.
        resultats.dispatchEvent(new Event("dispo:preferences-matrice"));
    }

    function signaler({code, ordre = true, explicite, restauration, reprise, erreur, abandons}) {
        const quoi = ordre ? "l’ordre" : "l’affichage";
        const disparu = " Un élément a disparu : son réglage est abandonné.";
        if (code === "lu") {
            appliquer();
            message.textContent = explicite ? "Ordre enregistré chargé." : "";
        } else if (code === "lecture-impossible") {
            message.textContent = "Impossible de lire les préférences enregistrées.";
        } else if (code === "enregistrement") {
            // Un réglage d'affichage est déjà visible : seul un échec mérite un message.
            message.textContent = ordre ? `Enregistrement de ${quoi}…` : "";
        } else if (code === "relu") {
            appliquer();
        } else if (code === "enregistre") {
            appliquer();
            message.textContent = (restauration ? "Ordre officiel restauré."
                : ordre ? "Ordre enregistré." : "") + (abandons ? disparu : "");
        } else if (code === "abandon") {
            message.textContent = disparu.trim();
        } else if (code === "refus") {
            appliquer();
            message.textContent = erreur || (ordre ? "L’ordre n’a pas pu être enregistré."
                : "L’affichage n’a pas pu être enregistré.");
        } else if (code === "incertain") {
            message.textContent = `L’enregistrement de ${quoi} n’a pas pu être confirmé.`;
        }
        if (code === "relu") return;
        relire.hidden = !["lecture-impossible", "refus", "incertain"].includes(code);
        reessayer.hidden = !(code === "incertain" || (code === "refus" && reprise));
        resultats.dispatchEvent(new Event("dispo:etat-preferences"));
    }

    function deplacer(groupe, colonne, cible) {
        if (!preferences.deplacer(groupe, colonne, cible)) return false;
        appliquer();
        return true;
    }

    function deplacerDUnPas(groupe, colonne, sens) {
        const visibles = poigneesVisibles().map(identifier).filter(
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
        if (!poignee || evenement.button !== 0 || !evenement.isPrimary || preferences.restaurationEnCours() || glissement) return;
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
        if (!glissement || evenement.key !== "Escape") return;
        evenement.preventDefault();
        nettoyerGlissement();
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
    panneau.querySelector("[data-ordre-officiel]").addEventListener("click", () => preferences.restaurerOrdre());
    relire.addEventListener("click", () => preferences.charger(true));
    reessayer.addEventListener("click", () => preferences.reessayer());
    resultats.addEventListener("dispo:matrice-chargee", appliquer);
    window.addEventListener("pageshow", evenement => { if (evenement.persisted) preferences.charger(); });
    window.addEventListener("focus", () => preferences.charger());
    organisation.addEventListener("toggle", appliquer);
    panneau.querySelector("[data-ordre-terminer]").addEventListener("click", () => { organisation.open = false; });
    panneau.hidden = false;
    if (initial) appliquer();
    else preferences.charger();
    return preferences;
}

// Ordre et affichage partagent un seul état, une révision et une file d'écritures.
let preferencesMatrice = null;

if (typeof document !== "undefined") {
    const panneau = document.querySelector("[data-ordre-matrice]");
    const initial = document.getElementById("preference-matrice");
    if (panneau) {
        preferencesMatrice = personnaliserMatrice(
            panneau, document.getElementById("resultats-matrice"), initial && JSON.parse(initial.textContent),
        );
    }
}
if (typeof module !== "undefined") module.exports = {afficherOrdreMatrice, cibleGlissement};
