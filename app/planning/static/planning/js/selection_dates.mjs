// Calendrier de sélection de dates commun au lot E (copie et suppression collectives).
// La logique de sélection est pure et testée ; le montage DOM lit les mini-frises
// mensuelles du serveur, qui reste seul juge lors de l'aperçu et de la confirmation.

const JOUR_MS = 86400000;
const DELAI_APPUI_LONG = 450;
const SEUIL_DEPLACEMENT = 10;
// Mêmes seuils et même zone mobile que le balayage du calendrier personnel (C4/C6).
export const BALAYAGE = {axe: 14, seuil: 45, bord: 18};
const MEDIA_MOBILE = "(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)";

export const depuisIso = iso => new Date(iso + "T00:00:00Z");
export const versIso = date => date.toISOString().slice(0, 10);
export const decalerIso = (iso, jours) => versIso(new Date(depuisIso(iso).getTime() + jours * JOUR_MS));
export const moisDe = iso => iso.slice(0, 7);

export function decalerMois(mois, pas) {
    const [annee, numero] = mois.split("-").map(Number);
    const total = annee * 12 + numero - 1 + pas;
    return `${String(Math.floor(total / 12)).padStart(4, "0")}-${String(total % 12 + 1).padStart(2, "0")}`;
}

export function joursEntre(a, b) {
    const [debut, fin] = a <= b ? [a, b] : [b, a];
    const jours = [];
    for (let iso = debut; iso <= fin; iso = decalerIso(iso, 1)) jours.push(iso);
    return jours;
}

export function lundiDe(iso) {
    return decalerIso(iso, -((depuisIso(iso).getUTCDay() + 6) % 7));
}

export function dansBornes(iso, bornes) {
    return !(bornes?.debut && iso < bornes.debut) && !(bornes?.fin && iso > bornes.fin);
}

// Le geste porte sur toutes les dates comprises entre ses deux extrémités,
// à partir de l'état de base : revenir en arrière réduit la période sans
// altérer les autres sélections préexistantes.
// Le prédicat reçoit aussi la sélection en cours de construction (contraintes progressives, EB).
export function appliquerPlage(base, origine, extremite, ajouter, selectionnable) {
    const selection = new Set(base);
    for (const iso of joursEntre(origine, extremite)) {
        if (!selectionnable(iso, selection)) continue;
        if (ajouter) selection.add(iso);
        else selection.delete(iso);
    }
    return selection;
}

export function basculer(base, iso, selectionnable) {
    const selection = new Set(base);
    if (selection.has(iso)) selection.delete(iso);
    else if (selectionnable(iso)) selection.add(iso);
    return selection;
}

// Semaine ISO : sélectionne les jours sélectionnables manquants, ou retire
// toute la semaine lorsqu'ils sont déjà tous sélectionnés.
export function basculerSemaine(base, lundi, selectionnable) {
    const jours = joursEntre(lundi, decalerIso(lundi, 6));
    const eligibles = jours.filter(iso => selectionnable(iso));
    const complete = eligibles.length > 0 && eligibles.every(iso => base.has(iso));
    const selection = new Set(base);
    for (const iso of complete ? jours : eligibles) {
        if (complete) selection.delete(iso);
        else selection.add(iso);
    }
    return selection;
}

export const intentionDepuis = (selection, iso) => !selection.has(iso);

// L'axe est choisi au premier mouvement franc puis reste verrouillé.
export function axeDuGeste(dx, dy, axe = null) {
    if (axe) return axe;
    const horizontal = Math.abs(dx), vertical = Math.abs(dy);
    if (Math.max(horizontal, vertical) < BALAYAGE.axe) return null;
    if (horizontal >= 1.5 * vertical) return "horizontal";
    if (vertical >= 1.25 * horizontal) return "vertical";
    return null;
}

// Pas de mois d'un balayage terminé : 1 vers la gauche (mois suivant), -1 vers la droite, 0 sinon.
export function pasDuBalayage(dx, dy, axe) {
    const horizontal = Math.abs(dx);
    if (axe !== "horizontal" || horizontal < BALAYAGE.seuil || horizontal < 1.5 * Math.abs(dy)) return 0;
    return dx < 0 ? 1 : -1;
}

const formatJour = new Intl.DateTimeFormat("fr-FR", {weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC"});
const formatMois = new Intl.DateTimeFormat("fr-FR", {month: "long", year: "numeric", timeZone: "UTC"});
const formatMoisCourt = new Intl.DateTimeFormat("fr-FR", {month: "short", timeZone: "UTC"});
const formatNomMois = new Intl.DateTimeFormat("fr-FR", {month: "long", timeZone: "UTC"});
const formatJourCourt = new Intl.DateTimeFormat("fr-FR", {day: "numeric", month: "long", timeZone: "UTC"});
const ENTETES = [["Lun", "Lundi"], ["Mar", "Mardi"], ["Mer", "Mercredi"], ["Jeu", "Jeudi"], ["Ven", "Vendredi"], ["Sam", "Samedi"], ["Dim", "Dimanche"]];

export function raisonIndisponible(raison, usage, iso, bornes) {
    if (raison === "inexistante") return "date civile inexistante";
    if (raison === "consultation") return "consultation non autorisée";
    if (usage === "cible") return "à partir de demain uniquement";
    if (usage === "suppression") return "date passée";
    return bornes?.debut && iso < bornes.debut ? "historique non consultable" : "agent désactivé";
}

export function libelleNombre(nombre) {
    if (!nombre) return "Aucune date sélectionnée";
    return nombre === 1 ? "1 date sélectionnée" : `${nombre} dates sélectionnées`;
}

function element(nom, classe, texte) {
    const noeud = document.createElement(nom);
    if (classe) noeud.className = classe;
    if (texte !== undefined) noeud.textContent = texte;
    return noeud;
}

function bouton(classe, texte, libelle) {
    const noeud = element("button", classe, texte);
    noeud.type = "button";
    if (libelle) {
        noeud.setAttribute("aria-label", libelle);
        noeud.title = libelle;
    }
    return noeud;
}

function icone(nom) {
    const modele = document.getElementById(`selection-dates-icone-${nom}`);
    return modele ? modele.content.cloneNode(true) : document.createTextNode(nom === "precedent" ? "‹" : "›");
}

function miniFrise(donnees) {
    const frise = element("span", "mini-frise-personnelle" + (donnees.sans_axe ? " mini-frise-sans-axe" : ""));
    frise.setAttribute("aria-hidden", "true");
    const disponibilites = frise.appendChild(element("span", "mini-frise-disponibilites"));
    if (donnees.zone) {
        const zone = disponibilites.appendChild(element("span", `mini-frise-zone frise-${donnees.zone.type}`));
        zone.style.setProperty("--gauche", donnees.zone.gauche);
        zone.style.setProperty("--largeur", donnees.zone.largeur);
    }
    for (const segment of donnees.segments) {
        const classes = ["mini-frise-segment"];
        if (segment.niveau) classes.push(`mini-frise-occurrence-${segment.niveau}`);
        if (segment.frontiere) classes.push("mini-frise-frontiere");
        if (segment.archive) classes.push("mini-frise-archive");
        const bloc = disponibilites.appendChild(element("span", classes.join(" ")));
        bloc.style.setProperty("--gauche", segment.gauche);
        bloc.style.setProperty("--largeur", segment.largeur);
        bloc.style.setProperty("--couleur-statut", segment.couleur);
    }
    return frise;
}

// Options des parcours (EB, ED) : ``contrainte(iso, selection)`` renvoie la raison pour laquelle
// une date ne peut pas rejoindre (ou rester dans) la sélection, ``decorer(cellule, iso)`` ajoute
// des repères propres au parcours (avec la sélection validée), ``libelleNombre(n)`` remplace le
// libellé du compteur.
// ``plage(debut, fin, origine)`` (EC bis, cibles de copie) reçoit les ajouts par plage (Du… au…,
// clic glissé, Maj + clic, Maj + flèche, appui long) au lieu de les appliquer date par date ;
// elle renvoie le message à afficher. ``complement`` ({nombre(), effacer()}) associe à
// « Tout désélectionner » les sélections tenues par le parcours. Sans ces options (sources, ED),
// le comportement est inchangé.
export function monterSelectionDates(racine, {
    contrainte = null, decorer = null, libelleNombre: libelle = libelleNombre, plage: surPlage = null, complement = null,
} = {}) {
    const {url, usage, agent} = racine.dataset;
    const semaineMode = racine.dataset.semaine || "basculer";
    const cache = new Map();
    let mois = racine.dataset.mois;
    let selection = new Set();
    let bornes = null;
    let vue = "jours";
    let anneeChoix = mois.slice(0, 4);
    let focus = null;
    let ancre = null;
    let debutPeriode = null;
    let geste = null;
    // Le clic natif qui suit un geste déjà traité est ignoré une seule fois.
    let clicApresGeste = false;
    let requete = null;

    racine.replaceChildren();
    racine.classList.add("selection-dates");
    const entete = racine.appendChild(element("div", "mini-calendrier-entete selection-dates-entete"));
    const precedent = entete.appendChild(bouton("dispo-bouton", "", "Mois précédent"));
    precedent.append(icone("precedent"));
    const titre = entete.appendChild(bouton("dispo-bouton selection-dates-titre", ""));
    titre.setAttribute("aria-expanded", "false");
    const suivant = entete.appendChild(bouton("dispo-bouton", "", "Mois suivant"));
    suivant.append(icone("suivant"));

    const outils = racine.appendChild(element("div", "selection-dates-outils"));
    // EC-O03 : « Du… au… » ; les consignes de début et de fin ne s'affichent que pendant le choix.
    const periode = outils.appendChild(bouton("dispo-bouton", "Du… au…"));
    periode.setAttribute("aria-pressed", "false");
    periode.title = "Choisir une période : date de début, puis date de fin";
    const compteur = outils.appendChild(element("span", "selection-dates-compteur"));
    compteur.setAttribute("aria-live", "polite");
    const effacer = outils.appendChild(bouton("dispo-bouton", "Tout désélectionner"));

    const consigne = racine.appendChild(element("p", "selection-dates-consigne"));
    consigne.setAttribute("aria-live", "polite");
    // Annonces de navigation pour les technologies d'assistance seules (EB-O03).
    const annonce = racine.appendChild(element("p", "selection-dates-lecteur"));
    annonce.setAttribute("aria-live", "polite");

    const choixMois = racine.appendChild(element("div", "mini-calendrier-mois selection-dates-choix-mois"));
    choixMois.hidden = true;
    const boutonsMois = Array.from({length: 12}, (_, index) => {
        const exemple = new Date(Date.UTC(2000, index, 1));
        const option = choixMois.appendChild(bouton("dispo-bouton"));
        option.dataset.numero = String(index + 1).padStart(2, "0");
        option.dataset.nom = formatNomMois.format(exemple);
        option.append(element("span", "", formatMoisCourt.format(exemple)), element("span", "selection-dates-badge"));
        return option;
    });

    const tableau = racine.appendChild(element("table", "selection-dates-grille"));
    const identifiant = `${racine.id || "selection-dates"}-mois`;
    const legende = tableau.appendChild(element("caption", "selection-dates-lecteur"));
    legende.id = identifiant;
    const ligneEntete = tableau.createTHead().insertRow();
    const sem = ligneEntete.appendChild(element("th", "", "Sem."));
    sem.scope = "col";
    sem.abbr = "Semaine ISO";
    for (const [court, long] of ENTETES) {
        const cellule = ligneEntete.appendChild(element("th", "", court));
        cellule.scope = "col";
        cellule.abbr = long;
    }
    const corps = tableau.createTBody();
    const etat = racine.appendChild(element("p", "selection-dates-etat"));
    etat.setAttribute("role", "status");
    const reessayer = racine.appendChild(bouton("dispo-bouton", "Réessayer"));
    reessayer.hidden = true;

    const jourConnu = iso => cache.get(moisDe(iso))?.jours.get(iso);
    const jourVisible = iso => corps.querySelector(`[data-date="${iso}"]`);

    function selectionnableBase(iso) {
        const connu = jourConnu(iso);
        if (connu) return connu.selectionnable;
        return dansBornes(iso, bornes);
    }

    function selectionnable(iso, base = selection) {
        return selectionnableBase(iso) && !contrainte?.(iso, base);
    }

    // Les retraits ne dépendent que des bornes : une date contrainte reste toujours retirable.
    const plage = (base, origine, extremite, ajouter) => appliquerPlage(
        base, origine, extremite, ajouter, (iso, courant) => ajouter ? selectionnable(iso, courant) : selectionnableBase(iso),
    );

    // Ajout par plage : confié au parcours lorsqu'il le demande (EC bis), sinon date par date.
    function ajouterPlage(base, origine, extremite, ajouter, message = null) {
        if (ajouter && surPlage) {
            const [debut, fin] = origine <= extremite ? [origine, extremite] : [extremite, origine];
            const reponse = surPlage(debut, fin, origine);
            actualiserCellules();
            return reponse;
        }
        changer(plage(base, origine, extremite, ajouter), message);
        return null;
    }

    // Aperçu d'un geste confié au parcours : la plage brute, sans contrainte.
    const apercuGeste = (base, origine, extremite, ajouter) => ajouter && surPlage
        ? new Set([...base, ...joursEntre(origine, extremite)])
        : plage(base, origine, extremite, ajouter);

    function annoncer(texte, {discret = false, visible = null} = {}) {
        // Une annonce discrète efface aussi la consigne visible, devenue caduque ;
        // ``visible`` affiche une autre consigne que le texte annoncé.
        consigne.textContent = visible ?? (discret ? "" : texte);
        annonce.textContent = discret || visible !== null ? texte : "";
    }

    function publier() {
        const dates = [...selection].sort();
        const horsMois = dates.filter(iso => moisDe(iso) !== mois).length;
        compteur.textContent = libelle(dates.length) + (horsMois && dates.length !== horsMois
            ? ` · dont ${horsMois} hors de ce mois` : horsMois ? " · hors de ce mois" : "");
        effacer.disabled = dates.length === 0 && !complement?.nombre();
        racine.dispatchEvent(new CustomEvent("selection-dates:changement", {detail: {dates}, bubbles: true}));
    }

    function actualiserCellules(apercu = null) {
        for (const cellule of corps.querySelectorAll("[data-date]")) {
            const iso = cellule.dataset.date;
            const choisie = selection.has(iso);
            cellule.setAttribute("aria-pressed", String(choisie));
            const futur = apercu ? apercu.has(iso) : choisie;
            cellule.dataset.apercu = apercu && futur !== choisie ? (futur ? "ajout" : "retrait") : "";
            cellule.toggleAttribute("data-debut-periode", iso === debutPeriode);
            if (contrainte) {
                const raison = selectionnableBase(iso) ? contrainte(iso, selection) : null;
                cellule.toggleAttribute("data-incompatible", Boolean(raison) && !choisie);
                cellule.toggleAttribute("data-collision", Boolean(raison) && choisie);
                if (selectionnableBase(iso)) {
                    if (raison && !choisie) cellule.setAttribute("aria-disabled", "true");
                    else cellule.removeAttribute("aria-disabled");
                }
                cellule.setAttribute("aria-label", cellule.dataset.libelle + (raison ? ` · ${choisie ? "" : "non sélectionnable : "}${raison}` : ""));
            }
            decorer?.(cellule, iso, selection);
        }
        for (const ligne of corps.rows) {
            const semaine = ligne.querySelector("[data-semaine]");
            const lundi = semaine.dataset.semaine;
            if (semaineMode === "evenement") {
                // Le parcours décide de l'effet ; en copie (EB), le numéro ancre le motif au lundi.
                const ancre = selection.has(lundi);
                semaine.setAttribute("aria-pressed", String(ancre));
                semaine.setAttribute("aria-label", `${semaine.dataset.libelle} : ${ancre ? "retirer le lundi" : "choisir le lundi"}`);
                continue;
            }
            const eligibles = joursEntre(lundi, decalerIso(lundi, 6)).filter(iso => selectionnable(iso));
            const complete = eligibles.length > 0 && eligibles.every(iso => selection.has(iso));
            semaine.setAttribute("aria-pressed", String(complete));
            semaine.setAttribute("aria-label", `${semaine.dataset.libelle} : ${complete ? "désélectionner" : "sélectionner"} la semaine`);
        }
        for (const option of boutonsMois) {
            const prefixe = `${anneeChoix}-${option.dataset.numero}`;
            const nombre = [...selection].filter(iso => moisDe(iso) === prefixe).length;
            option.lastChild.textContent = nombre ? String(nombre) : "";
            option.setAttribute("aria-label", `${option.dataset.nom} ${anneeChoix}${nombre ? ` · ${libelleNombre(nombre).toLowerCase()}` : ""}`);
            option.toggleAttribute("aria-current", prefixe === mois);
        }
    }

    function changer(nouvelle, message) {
        selection = nouvelle;
        actualiserCellules();
        publier();
        // ECbis-O01 : un message contextuel ne survit pas à une sélection qui l'a rendu caduc.
        if (message) annoncer(message);
        else if (!debutPeriode) annoncer("", {discret: true});
    }

    function libelleJour(jour) {
        const date = depuisIso(jour.date);
        const morceaux = [formatJour.format(date)];
        if (jour.aujourd_hui) morceaux.push("aujourd’hui");
        morceaux.push(jour.etat);
        for (const statut of jour.statuts) {
            morceaux.push(statut.code + (statut.libelle !== statut.code ? `, ${statut.libelle}` : "") + (statut.archive ? ", archivé" : ""));
        }
        if (jour.mini_frise.zone) morceaux.push(jour.mini_frise.zone.libelle);
        if (!jour.selectionnable) morceaux.push("non sélectionnable : " + raisonIndisponible(jour.raison, usage, jour.date, bornes));
        return morceaux.join(" · ");
    }

    function dessiner(donnees) {
        const lignes = document.createDocumentFragment();
        for (const semaine of donnees.semaines) {
            const ligne = lignes.appendChild(element("tr"));
            const entetLigne = ligne.appendChild(element("th"));
            entetLigne.scope = "row";
            const commande = entetLigne.appendChild(bouton("selection-dates-semaine", String(semaine.numero)));
            commande.dataset.semaine = semaine.lundi;
            commande.dataset.libelle = `Semaine ${semaine.numero} de ${semaine.annee}, du ${formatJourCourt.format(depuisIso(semaine.lundi))} au ${formatJourCourt.format(depuisIso(decalerIso(semaine.lundi, 6)))}`;
            for (const jour of semaine.jours) {
                const cellule = ligne.appendChild(element("td"));
                const date = depuisIso(jour.date);
                const classes = ["selection-jour"];
                if (jour.hors_mois) classes.push("selection-jour-hors");
                if (date.getUTCDay() % 6 === 0) classes.push("selection-jour-weekend");
                if (jour.aujourd_hui) classes.push("selection-jour-aujourdhui");
                const commandeJour = cellule.appendChild(bouton(classes.join(" ")));
                commandeJour.dataset.date = jour.date;
                commandeJour.tabIndex = -1;
                commandeJour.dataset.libelle = libelleJour(jour);
                commandeJour.setAttribute("aria-label", commandeJour.dataset.libelle);
                if (!jour.selectionnable) commandeJour.setAttribute("aria-disabled", "true");
                if (jour.aujourd_hui) commandeJour.setAttribute("aria-current", "date");
                const numero = commandeJour.appendChild(element("time", "", String(date.getUTCDate())));
                numero.dateTime = jour.date;
                numero.setAttribute("aria-hidden", "true");
                commandeJour.append(miniFrise(jour.mini_frise));
            }
        }
        corps.replaceChildren(lignes);
        const libelle = formatMois.format(depuisIso(mois + "-01"));
        titre.textContent = libelle;
        titre.setAttribute("aria-label", `Choisir un mois · ${libelle}`);
        legende.textContent = `Calendrier de sélection · ${libelle}`;
        const cible = (focus && moisDe(focus) === mois && jourVisible(focus)) ||
            corps.querySelector(`[data-date="${donnees.aujourd_hui}"]:not(.selection-jour-hors)`) ||
            corps.querySelector(".selection-jour:not(.selection-jour-hors)");
        cible.tabIndex = 0;
        actualiserCellules();
        publier();
    }

    async function charger(nouveauMois, {focaliser = false} = {}) {
        mois = nouveauMois;
        racine.dataset.mois = mois;
        requete?.abort();
        const enCours = new AbortController();
        requete = enCours;
        reessayer.hidden = true;
        let donnees = cache.get(mois);
        if (!donnees) {
            racine.setAttribute("aria-busy", "true");
            etat.textContent = "Chargement du mois…";
            const parametres = new URLSearchParams({usage, mois});
            if (agent) parametres.set("agent", agent);
            try {
                const reponse = await fetch(`${url}?${parametres}`, {
                    headers: {Accept: "application/json"}, credentials: "same-origin", signal: enCours.signal,
                });
                if (reponse.status === 403) throw new Error("Accès refusé à ce calendrier.");
                const type = reponse.headers.get("Content-Type") || "";
                if (!type.includes("application/json")) throw new Error("Session expirée : rechargez la page.");
                const corpsReponse = await reponse.json();
                if (!reponse.ok) throw new Error(corpsReponse.erreur || "Lecture impossible.");
                donnees = {...corpsReponse, jours: new Map(corpsReponse.semaines.flatMap(s => s.jours).map(j => [j.date, j]))};
                cache.set(mois, donnees);
            } catch (erreur) {
                if (enCours.signal.aborted) return;
                racine.removeAttribute("aria-busy");
                etat.textContent = erreur instanceof TypeError ? "Réseau indisponible. Les sélections sont conservées." : erreur.message;
                reessayer.hidden = false;
                return;
            }
        }
        if (requete !== enCours) return;
        bornes = donnees.bornes;
        racine.removeAttribute("aria-busy");
        etat.textContent = "";
        dessiner(donnees);
        if (focaliser) corps.querySelector('[data-date][tabindex="0"]')?.focus({preventScroll: true});
    }

    function afficherVue(nouvelle) {
        vue = nouvelle;
        const jours = vue === "jours";
        tableau.hidden = !jours;
        choixMois.hidden = jours;
        titre.setAttribute("aria-expanded", String(!jours));
        if (jours) {
            precedent.setAttribute("aria-label", "Mois précédent");
            suivant.setAttribute("aria-label", "Mois suivant");
            titre.textContent = formatMois.format(depuisIso(mois + "-01"));
        } else {
            precedent.setAttribute("aria-label", "Année précédente");
            suivant.setAttribute("aria-label", "Année suivante");
            titre.textContent = anneeChoix;
            actualiserCellules();
        }
        precedent.title = precedent.getAttribute("aria-label");
        suivant.title = suivant.getAttribute("aria-label");
    }

    function deplacer(pas) {
        if (vue === "jours") {
            focus = null;
            charger(decalerMois(mois, pas));
        } else {
            anneeChoix = decalerMois(`${anneeChoix}-01`, 12 * pas).slice(0, 4);
            afficherVue("mois");
        }
    }

    function focaliserJour(iso) {
        focus = iso;
        if (moisDe(iso) !== mois) {
            charger(moisDe(iso), {focaliser: true});
            return;
        }
        corps.querySelector('[data-date][tabindex="0"]')?.setAttribute("tabindex", "-1");
        const cellule = jourVisible(iso);
        cellule.tabIndex = 0;
        cellule.focus({preventScroll: false});
    }

    // Une sélection simple, au clavier ou par appui court.
    function activer(iso, etendre) {
        if (debutPeriode) {
            const ajouter = intentionDepuis(selection, debutPeriode);
            const origine = debutPeriode;
            debutPeriode = null;
            const reponse = ajouterPlage(selection, origine, iso, ajouter);
            const message = reponse ?? `Du ${formatJourCourt.format(depuisIso(origine <= iso ? origine : iso))} au ${formatJourCourt.format(depuisIso(origine <= iso ? iso : origine))} : ${ajouter ? "sélectionnés" : "désélectionnés"}.`;
            // Mode Du… au… toujours actif : la consigne revient à la date de début.
            annoncer(message, {visible: reponse ?? (periode.getAttribute("aria-pressed") === "true" ? "Choisissez la date de début." : "")});
            ancre = iso;
            return;
        }
        if (periode.getAttribute("aria-pressed") === "true") {
            debutPeriode = iso;
            actualiserCellules();
            annoncer(`Début : ${formatJourCourt.format(depuisIso(iso))}. Choisissez la date de fin.`, {visible: "Choisissez la date de fin."});
            return;
        }
        if (etendre && ancre) {
            const reponse = ajouterPlage(selection, ancre, iso, true);
            if (reponse) annoncer(reponse);
            return;
        }
        if (!selectionnable(iso) && !selection.has(iso)) {
            const raison = selectionnableBase(iso) ? contrainte(iso, selection)
                : raisonIndisponible(jourConnu(iso)?.raison, usage, iso, bornes);
            annoncer("Date non sélectionnable : " + raison + ".");
            return;
        }
        ancre = iso;
        changer(basculer(selection, iso, selectionnable));
    }

    function celluleSous(x, y) {
        return document.elementFromPoint(x, y)?.closest?.(".selection-dates-grille [data-date]");
    }

    function commencerGeste(iso) {
        geste = {origine: iso, extremite: iso, ajouter: intentionDepuis(selection, iso), base: selection};
        actualiserCellules(apercuGeste(selection, iso, iso, geste.ajouter));
        racine.classList.add("selection-dates-geste");
    }

    function suivreGeste(x, y) {
        const cellule = celluleSous(x, y);
        if (!geste || !cellule || cellule.dataset.date === geste.extremite) return;
        geste.extremite = cellule.dataset.date;
        actualiserCellules(apercuGeste(geste.base, geste.origine, geste.extremite, geste.ajouter));
    }

    function terminerGeste(valider) {
        if (!geste) return;
        const {origine, extremite, ajouter, base} = geste;
        geste = null;
        racine.classList.remove("selection-dates-geste");
        clicApresGeste = true;
        if (!valider) {
            actualiserCellules();
            return;
        }
        ancre = extremite;
        if (origine === extremite) {
            activer(origine, false);
            return;
        }
        const reponse = ajouterPlage(base, origine, extremite, ajouter);
        if (reponse) annoncer(reponse);
    }

    // Souris et stylet : clic glissé et Maj + clic.
    corps.addEventListener("pointerdown", evenement => {
        clicApresGeste = false;
        const cellule = evenement.target.closest("[data-date]");
        if (!cellule || evenement.button !== 0 || evenement.pointerType === "touch") return;
        if (evenement.shiftKey || debutPeriode || periode.getAttribute("aria-pressed") === "true") return;
        evenement.preventDefault();
        cellule.focus({preventScroll: true});
        focus = cellule.dataset.date;
        corps.setPointerCapture?.(evenement.pointerId);
        commencerGeste(cellule.dataset.date);
    });
    corps.addEventListener("pointermove", evenement => {
        if (geste && evenement.pointerType !== "touch") suivreGeste(evenement.clientX, evenement.clientY);
    });
    corps.addEventListener("pointerup", evenement => {
        if (evenement.pointerType !== "touch") terminerGeste(true);
    });
    corps.addEventListener("pointercancel", evenement => {
        if (evenement.pointerType !== "touch") terminerGeste(false);
    });
    corps.addEventListener("lostpointercapture", () => {
        if (geste && !geste.tactile) terminerGeste(true);
    });

    // Tactile (EA-O01). Appui simple : clic natif. Appui long puis glissement : période.
    // Balayage horizontal franc : mois voisin, selon les règles du calendrier personnel
    // (calendrier_personnel.js). Balayage vertical : défilement natif (touch-action: pan-y).
    const mobile = window.matchMedia(MEDIA_MOBILE);
    let appui = null;
    function finAppui(valider, evenement) {
        if (!appui) return;
        clearTimeout(appui.minuteur);
        const courant = appui;
        appui = null;
        if (courant.actif) {
            terminerGeste(valider);
            annoncer("");
            return;
        }
        const doigt = evenement && [...evenement.changedTouches].find(t => t.identifier === courant.identifiant);
        if (!valider || !doigt) return;
        const dx = doigt.clientX - courant.x, dy = doigt.clientY - courant.y;
        if (Math.max(Math.abs(dx), Math.abs(dy)) >= BALAYAGE.axe) clicApresGeste = true;
        const pas = courant.balayage ? pasDuBalayage(dx, dy, axeDuGeste(dx, dy, courant.axe)) : 0;
        if (!pas) return;
        if (evenement.cancelable) evenement.preventDefault();
        focus = null;
        charger(decalerMois(mois, pas));
        annoncer(pas > 0 ? "Mois suivant." : "Mois précédent.", {discret: true});
    }
    tableau.addEventListener("touchstart", evenement => {
        clicApresGeste = false;
        if (appui) {
            clearTimeout(appui.minuteur);
            if (appui.actif) terminerGeste(false);
            appui = null;
        }
        if (evenement.touches.length !== 1) return;
        const {clientX: x, clientY: y, identifier} = evenement.touches[0];
        const largeur = document.documentElement.clientWidth;
        appui = {
            x, y, identifiant: identifier, axe: null, actif: false,
            balayage: mobile.matches && x >= BALAYAGE.bord && x <= largeur - BALAYAGE.bord,
        };
        const cellule = evenement.target.closest("[data-date]");
        if (!cellule || debutPeriode || periode.getAttribute("aria-pressed") === "true") return;
        appui.minuteur = setTimeout(() => {
            if (!appui || appui.axe) return;
            appui.actif = true;
            commencerGeste(cellule.dataset.date);
            geste.tactile = true;
            navigator.vibrate?.(12);
            annoncer("Glissez pour étendre la période, puis relâchez.");
        }, DELAI_APPUI_LONG);
    }, {passive: true});
    tableau.addEventListener("touchmove", evenement => {
        if (!appui || evenement.touches.length !== 1) return;
        const {clientX: x, clientY: y} = evenement.touches[0];
        if (appui.actif) {
            if (evenement.cancelable) evenement.preventDefault();
            suivreGeste(x, y);
            return;
        }
        const dx = x - appui.x, dy = y - appui.y;
        if (Math.hypot(dx, dy) > SEUIL_DEPLACEMENT) clearTimeout(appui.minuteur);
        appui.axe = axeDuGeste(dx, dy, appui.axe);
        if (appui.balayage && appui.axe === "horizontal" && evenement.cancelable) evenement.preventDefault();
    }, {passive: false});
    tableau.addEventListener("touchend", evenement => finAppui(true, evenement), {passive: false});
    tableau.addEventListener("touchcancel", () => finAppui(false), {passive: true});
    corps.addEventListener("contextmenu", evenement => {
        if (evenement.target.closest("[data-date]")) evenement.preventDefault();
    });

    // Clavier, appuis simples et technologies d'assistance : activation native du bouton.
    corps.addEventListener("click", evenement => {
        if (clicApresGeste && evenement.detail !== 0) {
            clicApresGeste = false;
            return;
        }
        const semaine = evenement.target.closest(".selection-dates-semaine");
        if (semaine) {
            if (semaineMode === "evenement") {
                racine.dispatchEvent(new CustomEvent("selection-dates:semaine", {detail: {lundi: semaine.dataset.semaine}, bubbles: true}));
                return;
            }
            changer(basculerSemaine(selection, semaine.dataset.semaine, selectionnable),
                semaine.getAttribute("aria-pressed") === "true" ? "Semaine désélectionnée." : "Semaine sélectionnée.");
            return;
        }
        const cellule = evenement.target.closest("[data-date]");
        if (!cellule) return;
        focus = cellule.dataset.date;
        corps.querySelector('[data-date][tabindex="0"]')?.setAttribute("tabindex", "-1");
        cellule.tabIndex = 0;
        activer(cellule.dataset.date, evenement.shiftKey);
    });

    corps.addEventListener("keydown", evenement => {
        const cellule = evenement.target.closest("[data-date]");
        if (!cellule) return;
        const iso = cellule.dataset.date;
        const jourSemaine = (depuisIso(iso).getUTCDay() + 6) % 7;
        const pas = {ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7, Home: -jourSemaine, End: 6 - jourSemaine}[evenement.key];
        if (pas !== undefined) {
            evenement.preventDefault();
            const destination = decalerIso(iso, pas);
            if (evenement.shiftKey) {
                const reponse = ajouterPlage(selection, ancre ?? iso, destination, true);
                if (reponse) annoncer(reponse);
            }
            focaliserJour(destination);
        } else if (evenement.key === "PageUp" || evenement.key === "PageDown") {
            evenement.preventDefault();
            const autre = decalerMois(moisDe(iso), evenement.key === "PageUp" ? -1 : 1);
            const jour = Math.min(Number(iso.slice(8)), new Date(Date.UTC(+autre.slice(0, 4), +autre.slice(5), 0)).getUTCDate());
            focaliserJour(`${autre}-${String(jour).padStart(2, "0")}`);
        } else if (evenement.key === "Escape" && debutPeriode) {
            evenement.preventDefault();
            debutPeriode = null;
            actualiserCellules();
            annoncer("Période annulée.", {visible: periode.getAttribute("aria-pressed") === "true" ? "Choisissez la date de début." : ""});
        }
    });

    precedent.addEventListener("click", () => deplacer(-1));
    suivant.addEventListener("click", () => deplacer(1));
    titre.addEventListener("click", () => {
        if (vue === "jours") anneeChoix = mois.slice(0, 4);
        afficherVue(vue === "jours" ? "mois" : "jours");
        (vue === "mois" ? boutonsMois.find(option => option.hasAttribute("aria-current")) ?? boutonsMois[0] : titre).focus();
    });
    for (const option of boutonsMois) {
        option.addEventListener("click", () => {
            afficherVue("jours");
            focus = null;
            charger(`${anneeChoix}-${option.dataset.numero}`, {focaliser: true});
        });
    }
    choixMois.addEventListener("keydown", evenement => {
        if (evenement.key === "Escape") {
            evenement.preventDefault();
            afficherVue("jours");
            titre.focus();
        }
    });
    periode.addEventListener("click", () => {
        const actif = periode.getAttribute("aria-pressed") !== "true";
        periode.setAttribute("aria-pressed", String(actif));
        debutPeriode = null;
        actualiserCellules();
        if (actif) annoncer("Choisissez la date de début.");
        else annoncer("Choix Du… au… désactivé.", {discret: true});
    });
    effacer.addEventListener("click", () => {
        debutPeriode = null;
        ancre = null;
        complement?.effacer();
        changer(new Set(), "Toutes les dates ont été désélectionnées.");
    });
    reessayer.addEventListener("click", () => charger(mois));

    // Interface publique destinée aux parcours EB et ED.
    racine.selectionDates = {
        dates: () => [...selection].sort(),
        definir: dates => changer(new Set(dates)),
        effacer: () => changer(new Set()),
        mois: () => mois,
        // Bascule une date comme un appui simple, avec les mêmes annonces (semaine cible, EB).
        basculer: iso => activer(iso, false),
        actualiser: () => {
            actualiserCellules();
            publier();
        },
        // Efface le message contextuel devenu caduc après un changement tenu par le parcours.
        effacerMessage: () => { if (!debutPeriode) annoncer("", {discret: true}); },
    };
    charger(mois);
    return racine.selectionDates;
}

if (typeof document !== "undefined") {
    // Les parcours qui fournissent des options montent eux-mêmes leurs calendriers.
    for (const racine of document.querySelectorAll("[data-selection-dates]:not([data-montage-differe])")) monterSelectionDates(racine);
}
