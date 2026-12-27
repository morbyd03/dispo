// Parcours « Copie dates » (lot E, EB) : deux calendriers de sélection EA, sources et ancres
// cibles, puis aperçu et confirmation serveur. Le calcul du motif et des collisions ne sert
// qu'à guider la sélection ; le serveur reste seul juge à l'aperçu et à la confirmation.
import {monterSelectionDates, decalerIso, depuisIso} from "./selection_dates.mjs";
import {monterApercuCollectif} from "./apercu_collectif.mjs";
import {cleConfirmationClassique, lireConfirmationClassique, ecrireConfirmationClassique,
    effacerConfirmationClassique, confirmationHebdomadaireEnCours, confirmationClassiqueEnCours}
    from "./confirmation_classique.mjs";

const JOUR_MS = 86400000;
const MEDIA_MOBILE = "(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)";
const formatJour = new Intl.DateTimeFormat("fr-FR", {weekday: "long", day: "numeric", month: "long", timeZone: "UTC"});
const formatCourt = new Intl.DateTimeFormat("fr-FR", {weekday: "short", day: "numeric", month: "short", timeZone: "UTC"});

export const ecartJours = (a, b) => Math.round((depuisIso(b) - depuisIso(a)) / JOUR_MS);

// Décalages calendaires des sources par rapport à la première (origine du motif).
export function decalagesMotif(sources) {
    const tri = [...new Set(sources)].sort();
    return tri.map(iso => ecartJours(tri[0], iso));
}

// Écarts interdits entre deux ancres : deux occurrences du motif se superposeraient.
export function ecartsInterdits(decalages) {
    const ecarts = new Set();
    for (let i = 0; i < decalages.length; i++) {
        for (let j = i + 1; j < decalages.length; j++) {
            const ecart = decalages[j] - decalages[i];
            ecarts.add(ecart);
            ecarts.add(-ecart);
        }
    }
    return ecarts;
}

// Premier début de copie (« ancre » en interne) dont l'occurrence chevaucherait celle commençant en ``iso``.
export function ancreEnConflit(iso, ancres, ecarts) {
    if (!ecarts.size) return null;
    if (ancres.size < ecarts.size) {
        for (const autre of ancres) if (autre !== iso && ecarts.has(ecartJours(iso, autre))) return autre;
        return null;
    }
    for (const ecart of ecarts) {
        const autre = decalerIso(iso, ecart);
        if (ancres.has(autre)) return autre;
    }
    return null;
}

export function ancresEnCollision(ancres, ecarts) {
    const ensemble = new Set(ancres);
    return new Set([...ensemble].filter(iso => ancreEnConflit(iso, ensemble, ecarts)));
}

// Journées cibles effectives : chaque ancre reçoit une occurrence complète du motif.
export function joursCibles(ancres, decalages) {
    const cibles = new Map();
    for (const ancre of ancres) {
        for (const decalage of decalages) cibles.set(decalerIso(ancre, decalage), ancre);
    }
    return cibles;
}

// EC bis : rythme de répétition = étendue calendaire du motif, sans arrondi.
export const rythmeMotif = decalages => decalages.length ? decalages.at(-1) + 1 : 0;

// Journées d'une période : le motif repart de son début tous les ``rythme`` jours, écarts
// conservés, et s'arrête à la fin (dernier motif éventuellement incomplet). Valeur : début
// de l'occurrence. Même calcul que le serveur (motif_copie).
export function joursPeriode(debut, fin, decalages) {
    const jours = new Map();
    const rythme = rythmeMotif(decalages);
    if (!rythme) return jours;
    for (let occurrence = debut; occurrence <= fin; occurrence = decalerIso(occurrence, rythme)) {
        for (const decalage of decalages) {
            const jour = decalerIso(occurrence, decalage);
            if (jour <= fin) jours.set(jour, occurrence);
        }
    }
    return jours;
}

// Couverture des périodes : jour → {periode, occurrence}.
export function couverturePeriodes(periodes, decalages) {
    const couverture = new Map();
    for (const periode of periodes) {
        for (const [jour, occurrence] of joursPeriode(periode.debut, periode.fin, decalages)) {
            couverture.set(jour, {periode, occurrence});
        }
    }
    return couverture;
}

// Occurrences tronquées par la fin de leur période.
export function motifsIncomplets(periodes, decalages) {
    const incomplets = [];
    for (const periode of periodes) {
        const parOccurrence = new Map();
        for (const occurrence of joursPeriode(periode.debut, periode.fin, decalages).values()) {
            parOccurrence.set(occurrence, (parOccurrence.get(occurrence) ?? 0) + 1);
        }
        for (const [occurrence, nombre] of parOccurrence) if (nombre < decalages.length) incomplets.push(occurrence);
    }
    return incomplets;
}

// Raison du refus d'une nouvelle période, jamais résolue en silence : chevauchement d'une
// période existante ou d'une journée cible d'une copie manuelle.
export function refusPeriode(debut, fin, periodes, ciblesManuelles) {
    const autre = periodes.find(p => p.debut <= fin && debut <= p.fin);
    if (autre) return {periode: autre};
    for (const [jour, ancre] of ciblesManuelles) if (jour >= debut && jour <= fin) return {ancre};
    return null;
}

// Vocabulaire visible (EB-O04) : « début de copie » et « copie » plutôt qu'« ancre ».
export function libelleCibles(ancres, sources, {periodes = 0, journeesPeriodes = 0} = {}) {
    if (!ancres && !periodes) return "Aucune copie";
    const parties = [];
    if (ancres) parties.push(ancres === 1 ? "1 copie" : `${ancres} copies`);
    if (periodes) parties.push(periodes === 1 ? "1 période" : `${periodes} périodes`);
    const jours = ancres * sources + journeesPeriodes;
    if (sources) parties.push(jours === 1 ? "1 journée cible" : `${jours} journées cibles`);
    return parties.join(" · ");
}

export function monterCopieDates(page, {fermer, succes} = {}) {
    const cycle = new AbortController();
    const {signal} = cycle;
    const formulaire = page.querySelector("[data-formulaire-copie]");
    const zoneApercu = page.querySelector("[data-zone-apercu-copie]");
    const erreurs = page.querySelector("[data-erreurs-copie]");
    const zoneSubstitutions = page.querySelector("[data-substitutions-copie]");
    const resumeSources = page.querySelector("[data-resume-sources]");
    const resumeCibles = page.querySelector("[data-resume-cibles]");
    const boutonApercu = page.querySelector("[data-previsualiser]");
    const suivant = page.querySelector("[data-etape-suivante]");
    const precedent = page.querySelector("[data-etape-precedente]");
    const racineSources = page.querySelector("#copie-sources");
    const racineCibles = page.querySelector("#copie-cibles");
    const zonePeriodes = page.querySelector("[data-periodes-copie]");
    const listePeriodes = zonePeriodes?.querySelector("ul");
    const rythmePeriodes = zonePeriodes?.querySelector("[data-rythme]");
    const plafond = Number(page.dataset.plafond) || 1500;
    const endpoint = page.dataset.urlConfirmer;
    const compte = document.body.dataset.compteBrouillon;
    const mobile = window.matchMedia(MEDIA_MOBILE);
    // En modale, la protection est propre à ce contenu ; sur la page autonome, elle est montée au chargement.
    const protection = fermer ? window.protegerModifications?.(page) : null;
    const choixSubstitutions = new Map();

    let sources = [], ancres = [];
    // EC bis : périodes de répétition bornée, tenues hors de la sélection du calendrier.
    let periodes = [], couverture = new Map();
    let decalages = [], ecarts = new Set();
    let ciblesMemo = {selection: null, cibles: new Map()};
    let enCours = false, confirmationEnCours = false;
    let attente = null, cleCrypto = null, stockageLisible = false;

    const plural = (n, un, plusieurs) => n === 1 ? un : `${n} ${plusieurs}`;
    const jourLong = iso => formatJour.format(depuisIso(iso));
    const jourCourt = iso => formatCourt.format(depuisIso(iso));
    const libellePeriode = p => `du ${jourCourt(p.debut)} au ${jourCourt(p.fin)}`;
    // Raisons de refus : dates en toutes lettres (pas d'abréviation avant le point final).
    const periodeLongue = p => `du ${jourLong(p.debut)} au ${jourLong(p.fin)}`;
    const libelleRythme = () => {
        const rythme = rythmeMotif(decalages);
        return rythme === 1 ? "chaque jour" : `tous les ${rythme} jours`;
    };

    function majCouverture() {
        couverture = couverturePeriodes(periodes, decalages);
    }

    // Collision d'une copie manuelle avec une période : signalée et bloquante, jamais résolue.
    function periodeTouchee(iso) {
        for (const decalage of decalages) {
            const couvert = couverture.get(decalerIso(iso, decalage));
            if (couvert) return couvert.periode;
        }
        return null;
    }

    function ajouterPeriode(debut, fin) {
        if (!sources.length) return "Choisissez d’abord une date source.";
        const refus = refusPeriode(debut, fin, periodes, ciblesDe(new Set(ancres)));
        if (refus?.periode) return `Période refusée : elle chevauche la période ${periodeLongue(refus.periode)}.`;
        if (refus) return `Période refusée : elle chevauche la copie commençant le ${jourLong(refus.ancre)}.`;
        const candidates = [...periodes, {debut, fin}].sort((a, b) => a.debut < b.debut ? -1 : 1);
        if (ancres.length * sources.length + couverturePeriodes(candidates, decalages).size > plafond) {
            return "Période refusée : plafond de 1 500 journées cibles atteint.";
        }
        periodes = candidates;
        majCouverture();
        ciblesCal.actualiser();
        majEtat();
        const incomplet = motifsIncomplets([{debut, fin}], decalages).length ? " Le dernier motif est incomplet." : "";
        return `Période ${periodeLongue({debut, fin})} ajoutée : motif répété ${libelleRythme()}.${incomplet}`;
    }

    function retirerPeriode(index) {
        const [retiree] = periodes.splice(index, 1);
        majCouverture();
        ciblesCal.actualiser();
        ciblesCal.effacerMessage();
        majEtat();
        erreurs.textContent = "";
        resumeCibles.textContent = `Période ${periodeLongue(retiree)} retirée.`;
        (listePeriodes.querySelector(`li:nth-child(${Math.min(index + 1, periodes.length)}) button`)
            ?? racineCibles.querySelector('.selection-dates-grille [tabindex="0"]'))?.focus();
    }

    function afficherPeriodes() {
        if (!zonePeriodes) return;
        zonePeriodes.hidden = !periodes.length;
        rythmePeriodes.textContent = sources.length
            ? `Motif de ${plural(rythmeMotif(decalages), "1 jour", "jours")}, répété ${libelleRythme()} depuis le début de chaque période, sans la dépasser.`
            : "";
        const incomplets = new Set(motifsIncomplets(periodes, decalages));
        const enCollision = new Set(ancres.map(periodeTouchee).filter(Boolean));
        listePeriodes.replaceChildren(...periodes.map((periode, index) => {
            const element = document.createElement("li");
            const texte = element.appendChild(document.createElement("span"));
            texte.textContent = libellePeriode(periode).replace(/^d/, "D");
            const tronque = [...joursPeriode(periode.debut, periode.fin, decalages).values()].some(o => incomplets.has(o));
            if (tronque) {
                const note = element.appendChild(document.createElement("span"));
                note.className = "dispo-etiquette";
                note.textContent = "dernier motif incomplet";
            }
            if (enCollision.has(periode)) element.dataset.collision = "";
            const retrait = element.appendChild(document.createElement("button"));
            retrait.type = "button";
            retrait.className = "dispo-bouton dispo-bouton-neutre dispo-bouton-icone";
            retrait.textContent = "×";
            retrait.setAttribute("aria-label", `Retirer la période ${libellePeriode(periode)}`);
            retrait.addEventListener("click", () => retirerPeriode(index));
            return element;
        }));
    }

    function ciblesDe(selection) {
        if (ciblesMemo.selection !== selection || ciblesMemo.decalages !== decalages) {
            ciblesMemo = {selection, decalages, cibles: joursCibles(selection, decalages)};
        }
        return ciblesMemo.cibles;
    }

    function contrainteSources(iso, base) {
        if (!ancres.length && !periodes.length) return null;
        const futur = base.has(iso) ? base : new Set([...base, iso]);
        const total = futur.size * ancres.length + (periodes.length ? couverturePeriodes(periodes, decalagesMotif([...futur])).size : 0);
        return total > plafond ? "plafond de 1 500 journées cibles atteint" : null;
    }

    function contrainteCibles(iso, base) {
        if (!sources.length) return "choisissez d’abord une date source";
        const couvert = couverture.get(iso);
        // Un appui sur une journée couverte ne retire jamais la période (retrait par la liste).
        if (couvert && !base.has(iso)) return `couverte par la période ${periodeLongue(couvert.periode)}`;
        const nombre = base.has(iso) ? base.size : base.size + 1;
        if (nombre * sources.length + couverture.size > plafond) return "plafond de 1 500 journées cibles atteint";
        const autre = ancreEnConflit(iso, base, ecarts);
        if (autre) return `chevauche la copie commençant le ${jourLong(autre)}`;
        const periode = periodeTouchee(iso);
        return periode ? `chevauche la période ${periodeLongue(periode)}` : null;
    }

    function decorerCible(cellule, iso, selection) {
        const ancre = ciblesDe(selection).get(iso);
        const couvert = couverture.get(iso);
        cellule.toggleAttribute("data-debut-occurrence", couvert?.occurrence === iso);
        if (couvert && !selection.has(iso) && !ancre) {
            cellule.dataset.cible = "periode";
            // Le libellé porte déjà la raison « couverte par la période… » (contrainte).
            if (couvert.occurrence === iso) cellule.setAttribute("aria-label", `${cellule.getAttribute("aria-label")} · début d’un motif`);
            return;
        }
        const role = selection.has(iso) ? "ancre" : ancre ? "calculee" : "";
        cellule.dataset.cible = role;
        if (role === "calculee") {
            cellule.setAttribute("aria-label", `${cellule.getAttribute("aria-label")} · journée cible de la copie commençant le ${jourLong(ancre)}`);
        } else if (role === "ancre") {
            cellule.setAttribute("aria-label", `${cellule.getAttribute("aria-label")} · début de copie`);
        }
    }

    const sourcesCal = monterSelectionDates(racineSources, {
        contrainte: contrainteSources,
        libelleNombre: n => n ? plural(n, "1 date source", "dates sources") : "Aucune date source",
    });
    const ciblesCal = monterSelectionDates(racineCibles, {
        contrainte: contrainteCibles,
        decorer: decorerCible,
        libelleNombre: n => libelleCibles(n, sources.length, {periodes: periodes.length, journeesPeriodes: couverture.size}),
        // EC bis : Du… au…, clic glissé, Maj + clic et appui long créent une période bornée.
        plage: ajouterPeriode,
        complement: {
            nombre: () => periodes.length,
            effacer: () => {
                periodes = [];
                ciblesCal.effacerMessage();
                majCouverture();
                majEtat();
            },
        },
    });

    function etape(nom, {focus = true} = {}) {
        page.dataset.etape = nom;
        for (const indicateur of page.querySelectorAll("[data-indicateur-etape]")) {
            if (indicateur.dataset.indicateurEtape === nom) indicateur.setAttribute("aria-current", "step");
            else indicateur.removeAttribute("aria-current");
        }
        if (focus && nom !== "apercu" && mobile.matches) {
            page.querySelector(`[data-volet="${nom}"] h2`)?.focus({preventScroll: false});
        }
    }

    function signaler(message) {
        erreurs.textContent = message;
    }

    function majEtat() {
        const collisions = ancresEnCollision(ancres, ecarts);
        for (const ancre of ancres) if (periodeTouchee(ancre)) collisions.add(ancre);
        const depasse = sources.length * ancres.length + couverture.size > plafond;
        formulaire.elements.sources.value = sources.join(",");
        formulaire.elements.ancres.value = ancres.join(",");
        formulaire.elements.periodes.value = periodes.map(p => `${p.debut}/${p.fin}`).join(",");
        afficherPeriodes();
        // La protection de saisie compare les valeurs du formulaire : signaler le changement.
        formulaire.dispatchEvent(new Event("change", {bubbles: true}));
        if (!sources.length) {
            resumeSources.textContent = "Choisissez les journées à reproduire.";
        } else {
            const etendue = decalages.at(-1) + 1;
            resumeSources.textContent = `Le motif commence le ${jourLong(sources[0])}` +
                (etendue > 1 ? ` et couvre ${etendue} jours calendaires.` : ".");
        }
        if (!sources.length) {
            resumeCibles.textContent = "Choisissez d’abord les dates sources.";
        } else if (collisions.size) {
            resumeCibles.textContent = `${plural(collisions.size, "1 copie en chevauche une autre", "copies chevauchent d’autres copies ou des périodes")} avec le motif actuel. Retirez les débuts de copie signalés.`;
        } else if (depasse) {
            resumeCibles.textContent = "La copie est limitée à 1 500 journées cibles. Retirez des sources ou des débuts de copie.";
        } else if (!ancres.length && !periodes.length) {
            resumeCibles.textContent = `Chaque date choisie marque le début d’une copie complète du motif. Une période répète le motif ${libelleRythme()}.`;
        } else {
            resumeCibles.textContent = "Chaque journée cible sera remplacée par sa journée source, même vide.";
        }
        suivant.disabled = !sources.length;
        // Substitution d'un statut archivé : chaque choix est obligatoire avant l'aperçu.
        const substitutionsIncompletes = [...zoneSubstitutions.querySelectorAll("fieldset")]
            .some(groupe => !groupe.querySelector("input:checked"));
        boutonApercu.disabled = enCours || Boolean(attente) || !stockageLisible ||
            !sources.length || !(ancres.length || periodes.length) || collisions.size > 0 || depasse || substitutionsIncompletes;
    }

    racineSources.addEventListener("selection-dates:changement", evenement => {
        const avant = sources.join();
        sources = evenement.detail.dates;
        if (sources.join() === avant) return;
        decalages = decalagesMotif(sources);
        ecarts = ecartsInterdits(decalages);
        // Le rythme suit le motif : les périodes gardent leurs bornes, leur contenu est recalculé.
        majCouverture();
        ciblesCal?.effacerMessage();
        // Les statuts archivés dépendent des sources : le choix est redemandé par le serveur.
        for (const choix of zoneSubstitutions.querySelectorAll("input:checked")) choixSubstitutions.set(choix.name, choix.value);
        zoneSubstitutions.replaceChildren();
        signaler("");
        ciblesCal?.actualiser();
        majEtat();
    });
    zoneSubstitutions.addEventListener("change", majEtat);
    racineCibles.addEventListener("selection-dates:changement", evenement => {
        ancres = evenement.detail.dates;
        signaler("");
        majEtat();
    });
    // Le numéro de semaine cible ancre le motif au lundi de cette semaine.
    racineCibles.addEventListener("selection-dates:semaine", evenement => {
        ciblesCal.basculer(evenement.detail.lundi);
    });

    suivant.addEventListener("click", () => { if (sources.length) etape("cibles"); });
    precedent.addEventListener("click", () => etape("sources"));

    // Aperçu et confirmation, selon les contrats du parcours classique (C5, D).

    function paquet(html, selecteur) {
        return new DOMParser().parseFromString(html, "text/html").querySelector(selecteur);
    }

    function csrf() {
        return formulaire.elements.csrfmiddlewaretoken.value;
    }

    function urlConfirmer(url) {
        const cible = new URL(url, location.href);
        if (cible.origin !== location.origin || cible.pathname !== endpoint || cible.hash) throw new Error("Destination invalide");
        return cible;
    }

    function nommerModale(titre) {
        if (fermer && titre) page.closest("dialog")?.setAttribute("aria-label", titre.textContent.trim());
    }

    function messageApercu(message) {
        const texte = document.createElement("p");
        texte.setAttribute("role", "alert");
        texte.className = "dispo-message dispo-ton-alerte";
        texte.textContent = message;
        const titre = zoneApercu.querySelector("h1");
        if (titre) titre.after(texte);
        else zoneApercu.prepend(texte);
    }

    function voirApercu(contenu) {
        formulaire.hidden = true;
        formulaire.setAttribute("data-previsualisation", "");
        if (!attente) {
            const revenir = document.createElement("button");
            revenir.type = "button";
            revenir.className = "dispo-bouton dispo-bouton-neutre";
            revenir.dataset.revenirSelection = "";
            revenir.textContent = "Revenir à la sélection";
            const actions = contenu.querySelector("[data-actions-apercu]");
            if (actions) actions.insertBefore(revenir, actions.querySelector("[data-annuler-declaration]"));
            else contenu.append(revenir);
        }
        zoneApercu.replaceChildren(contenu);
        zoneApercu.hidden = false;
        monterApercuCollectif(zoneApercu.querySelector("[data-apercu-collectif]"));
        etape("apercu");
        page.dispatchEvent(new Event("saisie:actualiser"));
        const titre = zoneApercu.querySelector("h1, h2");
        nommerModale(titre);
        titre?.focus({preventScroll: true});
        page.scrollIntoView?.({block: "start"});
    }

    function voirAttente(message) {
        const contenu = document.createElement("div");
        const titre = document.createElement("h1");
        titre.tabIndex = -1;
        titre.textContent = "Confirmation à vérifier";
        const avertissement = document.createElement("p");
        avertissement.setAttribute("role", "status");
        avertissement.textContent = message;
        const actions = document.createElement("div");
        actions.className = "declaration-actions";
        const reprise = document.createElement("button");
        reprise.type = "button";
        reprise.dataset.reprendreConfirmation = "";
        reprise.className = "dispo-bouton dispo-bouton-principal";
        reprise.textContent = "Vérifier le résultat";
        const sortie = document.createElement("button");
        sortie.type = "button";
        sortie.dataset.annulerDeclaration = "";
        sortie.className = "dispo-bouton dispo-bouton-neutre";
        sortie.textContent = "Fermer";
        actions.append(reprise, sortie);
        contenu.append(titre, avertissement, actions);
        voirApercu(contenu);
    }

    function revenirSelection() {
        formulaire.hidden = false;
        formulaire.removeAttribute("data-previsualisation");
        zoneApercu.hidden = true;
        zoneApercu.replaceChildren();
        nommerModale(page.querySelector("h1"));
        page.dispatchEvent(new Event("saisie:actualiser"));
        etape(mobile.matches ? "cibles" : "sources", {focus: false});
        majEtat();
        boutonApercu.focus({preventScroll: true});
    }

    async function preparer() {
        if (enCours || attente || signal.aborted) return;
        enCours = true;
        signaler("");
        majEtat();
        formulaire.setAttribute("aria-busy", "true");
        boutonApercu.textContent = "Calcul de l’aperçu…";
        try {
            const reponse = await fetch(formulaire.action, {
                method: "POST", body: new FormData(formulaire), signal, redirect: "error", cache: "no-store",
                headers: {"Accept": "text/html", "X-Requested-With": "XMLHttpRequest"},
            });
            if (reponse.status === 403) throw new Error("Accès refusé. Vos droits ont peut-être changé.");
            if (!reponse.ok) throw new Error();
            const html = await reponse.text();
            if (signal.aborted) return;
            const contenu = paquet(html, "[data-apercu-declaration]");
            if (contenu) {
                voirApercu(contenu);
                return;
            }
            const documentRecu = new DOMParser().parseFromString(html, "text/html");
            const message = documentRecu.querySelector("[data-erreurs-copie]")?.textContent.trim();
            if (!message) throw new Error();
            signaler(message);
            const substitutions = documentRecu.querySelector("[data-substitutions-copie]");
            if (substitutions?.children.length) {
                zoneSubstitutions.replaceChildren(...substitutions.childNodes);
                for (const [nom, valeur] of choixSubstitutions) {
                    const choix = zoneSubstitutions.querySelector(`input[name="${CSS.escape(nom)}"][value="${CSS.escape(valeur)}"]`);
                    if (choix) choix.checked = true;
                }
                zoneSubstitutions.querySelector("input:not(:checked)")?.focus();
            }
        } catch (erreur) {
            if (!signal.aborted) signaler(erreur.message || "L’aperçu n’a pas pu être calculé. Les sélections sont conservées. Vérifiez la connexion et la session.");
        } finally {
            enCours = false;
            formulaire.removeAttribute("aria-busy");
            boutonApercu.textContent = "Prévisualiser";
            if (!signal.aborted) majEtat();
        }
    }

    async function confirmer(envoi, premiere) {
        if (enCours || signal.aborted) return;
        let url;
        enCours = confirmationEnCours = true;
        try {
            url = urlConfirmer(envoi.url);
            if (premiere) {
                if (confirmationClassiqueEnCours(compte) || confirmationHebdomadaireEnCours(compte)) {
                    throw new Error("Résolvez d’abord la confirmation déjà en cours dans cet onglet.");
                }
                await ecrireConfirmationClassique(compte, envoi, cleCrypto);
            }
        } catch {
            enCours = confirmationEnCours = false;
            messageApercu("Aucun envoi effectué. Vérifiez le stockage de cet onglet ou la confirmation déjà en cours.");
            return;
        }
        attente = envoi;
        for (const bouton of zoneApercu.querySelectorAll("button")) bouton.disabled = true;
        const corps = new URLSearchParams({
            csrfmiddlewaretoken: csrf(), parcours: "classique", preuve: envoi.preuve, automatique: "0",
        });
        if (envoi.accuseDecalage) corps.set("accuse_decalage", "1");
        try {
            const reponse = await fetch(url, {
                method: "POST", redirect: "error", cache: "no-store", body: corps,
                headers: {"Accept": "application/json", "X-Requested-With": "XMLHttpRequest",
                          "X-Dispo-Affichage": fermer ? "modale" : "page"},
            });
            const json = reponse.headers.get("Content-Type")?.includes("application/json");
            if (reponse.status === 200 && json) {
                const resultat = await reponse.json();
                if (resultat.etat !== "confirme" || typeof resultat.retour !== "string" ||
                    !resultat.retour.startsWith("/") || resultat.retour.startsWith("//")) throw new Error();
                effacerConfirmationClassique(compte);
                attente = null;
                page.dispatchEvent(new Event("saisie:enregistree"));
                if (succes) succes(resultat);
                else location.assign(resultat.retour);
                return;
            }
            if (reponse.status === 409) {
                const conflit = paquet(await reponse.text(), "[data-apercu-declaration][data-conflit]");
                if (conflit && !conflit.hasAttribute("data-restauration-base")) {
                    effacerConfirmationClassique(compte);
                    attente = null;
                    voirApercu(conflit);
                    return;
                }
                if (conflit) {
                    voirAttente("La base a été restaurée. L’ancien résultat ne peut être confirmé.");
                    return;
                }
            }
            if ([400, 403].includes(reponse.status) && json) {
                const resultat = await reponse.json();
                if (premiere && ["acces_refuse", "accuse_decalage_requis"].includes(resultat.etat)) {
                    effacerConfirmationClassique(compte);
                    attente = null;
                    if (resultat.etat === "acces_refuse") {
                        revenirSelection();
                        signaler("Enregistrement refusé. Vos droits ou le contexte de la confirmation ont changé.");
                    } else {
                        for (const bouton of zoneApercu.querySelectorAll("button")) bouton.disabled = false;
                        messageApercu("Confirmez explicitement la copie sur un jour de semaine différent.");
                    }
                    return;
                }
            }
            throw new Error();
        } catch {
            voirAttente("Résultat inconnu. Vérifiez la même confirmation. Si la session a expiré, reconnectez-vous avec le même compte.");
        } finally {
            enCours = confirmationEnCours = false;
            if (!signal.aborted) majEtat();
        }
    }

    formulaire.addEventListener("submit", evenement => {
        evenement.preventDefault();
        if (!boutonApercu.disabled) preparer();
    }, {signal});

    zoneApercu.addEventListener("submit", evenement => {
        const cible = evenement.target;
        if (!cible.hasAttribute("data-confirmer-declaration")) return;
        evenement.preventDefault();
        if (attente) return;
        confirmer({
            url: cible.action, preuve: cible.elements.preuve.value, automatique: false,
            accuseDecalage: Boolean(cible.elements.accuse_decalage?.checked),
        }, true);
    }, {signal});

    page.addEventListener("click", evenement => {
        if (evenement.button || evenement.metaKey || evenement.ctrlKey || evenement.altKey || evenement.shiftKey) return;
        const cible = evenement.target.closest("button, a");
        if (!cible) return;
        if (cible.matches("[data-annuler-copie], [data-annuler-declaration]")) {
            if (fermer) {
                evenement.preventDefault();
                fermer();
            } else if (cible.hasAttribute("data-annuler-declaration")) {
                // Page autonome : même sortie que la commande Annuler de la sélection.
                evenement.preventDefault();
                page.querySelector("[data-annuler-copie]").click();
            }
        } else if (cible.hasAttribute("data-revenir-selection")) {
            revenirSelection();
        } else if (cible.hasAttribute("data-reprendre-confirmation") && attente) {
            confirmer(attente, false);
        }
    }, {signal});

    async function initialiser() {
        try {
            cleCrypto = await cleConfirmationClassique(page.dataset.cleConfirmation);
            attente = await lireConfirmationClassique(compte, cleCrypto);
            if (signal.aborted) return;
            stockageLisible = true;
            if (attente) {
                urlConfirmer(attente.url);
                voirAttente("Vérifiez la confirmation précédente avant une nouvelle copie.");
            }
        } catch {
            if (signal.aborted) return;
            stockageLisible = false;
            signaler("Le navigateur ne permet pas de retrouver la confirmation. La copie est indisponible.");
        }
        majEtat();
    }

    etape("sources", {focus: false});
    majEtat();
    initialiser();
    return {
        peutFermer() {
            if (confirmationEnCours) return false;
            if (attente) return window.confirm("Quitter et conserver la confirmation à vérifier dans cet onglet ?");
            return protection?.quitter() ?? true;
        },
        terminer() {
            cycle.abort();
            protection?.arreter();
        },
    };
}

const autonome = typeof document !== "undefined" ? document.querySelector("main > [data-copie-dates]") : null;
if (autonome) monterCopieDates(autonome);
