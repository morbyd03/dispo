// Sélecteur intégré Date / Heure / Minute (G17, C6.4c), repris de la galerie C6.2-D.
// Feuille basse ouverte depuis la date ou l'heure d'une borne : trois roues à défilement natif
// (inertie et alignement du système), pas d'une minute, roues indépendantes sans retenue,
// validation explicite. Fermer, Échap ou toucher hors de la feuille annulent sans rien modifier.
// La recherche d'une date éloignée réutilise le mini-calendrier de l'application.
//
// Règles civiles conservées (VER-20) : une heure inexistante est barrée et sautée ; une heure
// répétée n'a qu'une entrée, car le formulaire classique retient la seconde occurrence.

const format = options => new Intl.DateTimeFormat("fr-FR", {timeZone: "UTC", ...options});
const jourCourt = format({weekday: "short", day: "numeric", month: "short"});
const jourAnnee = format({weekday: "short", day: "numeric", month: "short", year: "numeric"});
const jourLong = format({weekday: "long", day: "numeric", month: "long", year: "numeric"});
const moisAnnee = format({month: "short", year: "numeric"});
const JOUR = 86_400_000;
const FENETRE = 400;
const deux = nombre => String(nombre).padStart(2, "0");
const utc = iso => new Date(`${iso}T00:00:00Z`);
const iso = date => date.toISOString().slice(0, 10);
const reduit = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

export function decalerJour(jourIso, pas) {
    const resultat = new Date(utc(jourIso).getTime() + pas * JOUR);
    const annee = resultat.getUTCFullYear();
    return annee >= 1 && annee <= 9999 ? iso(resultat) : null;
}

export function libelleDate(jourIso, aujourdhui) {
    const ecart = Math.round((utc(jourIso) - utc(aujourdhui)) / JOUR);
    if (ecart === 0) return "Aujourd’hui";
    if (ecart === 1) return "Demain";
    return (jourIso.slice(0, 4) === aujourdhui.slice(0, 4) ? jourCourt : jourAnnee).format(utc(jourIso));
}

// Heures civiles d'une journée dans le fuseau de l'installation : 23, 24 ou 25 heures.
export function heuresDuJour(jourIso, fuseau) {
    const lecture = new Intl.DateTimeFormat("en-CA", {
        timeZone: fuseau, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23",
    });
    const occurrences = new Map();
    const depart = utc(jourIso).getTime() - 15 * 3_600_000;
    for (let instant = depart; instant < depart + 54 * 3_600_000; instant += 900_000) {
        const parties = Object.fromEntries(lecture.formatToParts(instant).map(({type, value}) => [type, value]));
        if (`${parties.year}-${parties.month}-${parties.day}` !== jourIso || parties.minute !== "00") continue;
        const heure = Number(parties.hour);
        occurrences.set(heure, (occurrences.get(heure) ?? 0) + 1);
    }
    return Array.from({length: 24}, (_, h) => ({h, inexistante: !occurrences.has(h), repetee: occurrences.get(h) > 1}));
}

function lectureHeure({h, inexistante, repetee}) {
    if (h === 24) return "24 heures, fin de journée";
    if (inexistante) return `${h} heures, inexistante ce jour`;
    return `${h} heures${repetee ? ", heure répétée, seconde occurrence" : ""}`;
}

// Une roue : liste d'entrées, répétée pour un défilement cyclique.
class Roue {
    constructor(element, {cyclique, surChangement, signal}) {
        this.element = element;
        this.liste = element.querySelector(".s-liste");
        this.cyclique = cyclique;
        this.surChangement = surChangement;
        this.entrees = [];
        this.copies = cyclique ? 5 : 1;
        let attente;
        element.addEventListener("scroll", () => {
            this.surChangement(false);
            clearTimeout(attente);
            attente = setTimeout(() => this.stabiliser(), 160);
        }, {passive: true, signal});
        element.addEventListener("scrollend", () => { clearTimeout(attente); this.stabiliser(); }, {signal});
        element.addEventListener("click", evenement => {
            const ligne = evenement.target.closest("[data-index]");
            if (ligne && !ligne.hasAttribute("aria-disabled")) this.placer(Number(ligne.dataset.index), true);
        }, {signal});
    }

    get hauteur() { return this.liste.firstElementChild?.offsetHeight || 44; }

    remplir(entrees, selection) {
        this.entrees = entrees;
        const fragment = document.createDocumentFragment();
        for (let copie = 0; copie < this.copies; copie++) {
            entrees.forEach((entree, rang) => {
                const ligne = document.createElement("div");
                ligne.className = "s-ligne";
                ligne.dataset.index = String(copie * entrees.length + rang);
                ligne.textContent = entree.libelle;
                ligne.setAttribute("aria-hidden", "true");
                if (entree.inactive) ligne.setAttribute("aria-disabled", "true");
                fragment.append(ligne);
            });
        }
        this.liste.replaceChildren(fragment);
        this.placer(this.indexCentral(selection));
    }

    indexCentral(rang) { return (this.cyclique ? Math.floor(this.copies / 2) * this.entrees.length : 0) + rang; }
    // Index actuellement sous le bandeau ; une entrée inactive renvoie à la suivante.
    indexCourant() {
        const maximum = this.liste.children.length - 1;
        let index = Math.min(maximum, Math.max(0, Math.round(this.element.scrollTop / this.hauteur)));
        if (this.entrees[index % this.entrees.length]?.inactive) index = Math.min(maximum, index + 1);
        return index;
    }
    rang() { return this.indexCourant() % this.entrees.length; }
    valeur() { return this.entrees[this.rang()]; }

    placer(index, anime = false) {
        this.element.scrollTo({top: index * this.hauteur, behavior: anime && !reduit() ? "smooth" : "instant"});
        this.surChangement(false);
    }

    // Arrête l'inertie sur la valeur sous le bandeau (validation pendant un défilement rapide).
    figer() { this.element.scrollTo({top: this.indexCourant() * this.hauteur, behavior: "instant"}); }

    // Recentre silencieusement une roue cyclique dans sa copie centrale.
    stabiliser() {
        if (!this.entrees.length) return;
        const index = this.indexCourant();
        if (this.entrees[index % this.entrees.length]?.inactive || Math.abs(this.element.scrollTop - index * this.hauteur) > 1) {
            this.placer(index, true);
            return;
        }
        if (this.cyclique) {
            const central = this.indexCentral(this.rang());
            if (central !== index) this.element.scrollTo({top: central * this.hauteur, behavior: "instant"});
        }
        this.surChangement(true);
    }

    pas(nombre) {
        const n = this.entrees.length;
        let index = this.indexCourant();
        const sens = Math.sign(nombre);
        for (let reste = Math.abs(nombre); reste > 0;) {
            const suivant = index + sens;
            if (!this.cyclique && (suivant < 0 || suivant >= n)) break;
            index = this.cyclique ? this.indexCentral(((suivant % n) + n) % n) : suivant;
            if (!this.entrees[index % n].inactive) reste--;
        }
        this.placer(index);
        this.surChangement(true);
    }
}

// ouvrir() renvoie une promesse : {date, minutes} après « Valider l'heure », ou null sans validation.
export function monterSelecteurRoues(dialogue, {aujourdhui, fuseau}) {
    const $ = selecteur => dialogue.querySelector(selecteur);
    const sortie = $("[data-valeur-roues]");
    const note = $("[data-note-roues]");
    const calendrier = $("[data-mini-calendrier]");
    const roues = $(".s-roues");
    const valider = $("[data-valider-roues]");
    let session = null;

    function ouvrir({titre, date, minutes, fin = false, roueInitiale = "date", declencheur}) {
        session?.fermer(null);
        const cycle = new AbortController();
        const {signal} = cycle;
        let dates = [], rafraichissement = 0, jourAffiche = date, remarqueHeure = "", heurePlacee = null;
        $("[data-titre-roues]").textContent = titre;

        const roueDate = new Roue($('[data-roue-selecteur="date"]'), {cyclique: false, signal, surChangement: stable => changement("date", stable)});
        const roueHeure = new Roue($('[data-roue-selecteur="heure"]'), {cyclique: true, signal, surChangement: stable => changement("heure", stable)});
        const roueMinute = new Roue($('[data-roue-selecteur="minute"]'), {cyclique: true, signal, surChangement: stable => changement("minute", stable)});
        const roueParCle = {date: roueDate, heure: roueHeure, minute: roueMinute};

        function remplirDates(centre) {
            dates = Array.from({length: 2 * FENETRE + 1}, (_, rang) => decalerJour(centre, rang - FENETRE)).filter(Boolean);
            const rang = Math.max(0, dates.indexOf(centre));
            roueDate.remplir(dates.map(jour => ({jour, libelle: libelleDate(jour, aujourdhui)})), rang);
        }

        // Les heures suivent la journée civile choisie ; 24 n'existe qu'en fin.
        function remplirHeures(jourIso, voulue) {
            const heures = heuresDuJour(jourIso, fuseau).map(entree => ({...entree, libelle: deux(entree.h), inactive: entree.inexistante}));
            if (fin) heures.push({h: 24, libelle: "24"});
            let rang = heures.findIndex(entree => entree.h === voulue && !entree.inactive);
            let remarque = "";
            if (rang < 0) {
                rang = heures.findIndex(entree => entree.h > voulue && !entree.inactive);
                if (rang < 0) rang = heures.findIndex(entree => !entree.inactive);
                remarque = `${deux(voulue)}:00–${deux(voulue)}:59 n’existe pas ce jour : l’heure est placée sur ${deux(heures[rang].h)}.`;
            }
            roueHeure.remplir(heures, rang);
            return remarque;
        }

        function valeurs() {
            const jour = roueDate.valeur()?.jour ?? date;
            const h = roueHeure.valeur() ?? {h: 0};
            const minute = h.h === 24 ? 0 : roueMinute.rang();
            return {jour, h, minute};
        }

        function changement(cle, stable) {
            if (cle === "date" && stable) {
                const jour = roueDate.valeur()?.jour;
                if (jour && jour !== jourAffiche) {
                    const avant = roueHeure.valeur();
                    jourAffiche = jour;
                    remarqueHeure = remplirHeures(jour, avant?.h ?? 0);
                    heurePlacee = roueHeure.valeur();
                }
                const rang = roueDate.rang();
                if (rang < 40 || rang > dates.length - 40) remplirDates(roueDate.valeur().jour);
            }
            // Le report d'une heure inexistante reste signalé jusqu'à un nouveau choix d'heure.
            if (cle === "heure" && stable && roueHeure.valeur() !== heurePlacee) remarqueHeure = "";
            cancelAnimationFrame(rafraichissement);
            rafraichissement = requestAnimationFrame(afficher);
        }

        function afficher() {
            const {jour, h, minute} = valeurs();
            const finJournee = h.h === 24;
            roueMinute.element.toggleAttribute("aria-disabled", finJournee);
            roueMinute.element.classList.toggle("s-figee", finJournee);
            const temps = finJournee ? "24:00 · fin de journée" : `${deux(h.h)}:${deux(minute)}`;
            sortie.textContent = `${jourAnnee.format(utc(jour))} · ${temps}`;
            $("[data-mois-roues]").textContent = moisAnnee.format(utc(jour));
            const civiles = heuresDuJour(jour, fuseau);
            const repetee = civiles.find(entree => entree.repetee);
            const sautee = civiles.find(entree => entree.inexistante);
            const remarques = [remarqueHeure,
                repetee ? `${deux(repetee.h)}:00–${deux(repetee.h)}:59 se répète ce jour (passage à l’heure d’hiver) : la seconde occurrence est retenue.` : "",
                sautee && !remarqueHeure ? `${deux(sautee.h)}:00–${deux(sautee.h)}:59 n’existe pas ce jour (passage à l’heure d’été).` : ""].filter(Boolean);
            note.textContent = remarques.join(" ");
            note.hidden = !remarques.length;
            roueDate.element.setAttribute("aria-valuetext", `${libelleDate(jour, aujourdhui)}, ${jourLong.format(utc(jour))}`);
            roueHeure.element.setAttribute("aria-valuetext", lectureHeure(h));
            roueMinute.element.setAttribute("aria-valuetext", finJournee ? "0 minute, imposée par 24:00" : `${minute} minute${minute > 1 ? "s" : ""}`);
        }

        // Clavier physique : flèches ±1, pages ±10 minutes, ±6 heures ou ±7 jours, Début et Fin.
        for (const [cle, roue] of Object.entries(roueParCle)) {
            roue.element.addEventListener("keydown", evenement => {
                const pages = {date: 7, heure: 6, minute: 10}[cle];
                const deplacement = {ArrowDown: 1, ArrowUp: -1, PageDown: pages, PageUp: -pages}[evenement.key];
                if (evenement.key === "Home" || evenement.key === "End") {
                    evenement.preventDefault();
                    if (cle === "date") roue.placer(roue.indexCentral(Math.max(0, dates.indexOf(aujourdhui))));
                    else roue.placer(roue.indexCentral(evenement.key === "Home" ? 0 : roue.entrees.length - 1));
                    roue.surChangement(true);
                    return;
                }
                if (!deplacement || roue.element.hasAttribute("aria-disabled")) return;
                evenement.preventDefault();
                roue.pas(deplacement);
            }, {signal});
        }

        return new Promise(resoudre => {
            let resultat = null, calendrierFerme = 0;
            function fermer(valeur) {
                if (signal.aborted) return;
                resultat = valeur;
                cycle.abort();
                session = null;
                calendrier.dispatchEvent(new Event("calendrier:fermer"));
                roues.hidden = valider.hidden = false;
                if (dialogue.open) dialogue.close();
                document.documentElement.classList.remove("selecteur-roues-ouvert");
                declencheur?.focus({preventScroll: true});
                resoudre(resultat);
            }
            session = {fermer};
            // Échap dans le mini-calendrier le referme seul, sans fermer la feuille.
            dialogue.addEventListener("cancel", evenement => {
                evenement.preventDefault();
                if (!calendrier.hidden || performance.now() - calendrierFerme < 250) return;
                fermer(null);
            }, {signal});
            dialogue.addEventListener("close", () => fermer(null), {signal});
            dialogue.addEventListener("click", evenement => { if (evenement.target === dialogue) fermer(null); }, {signal});
            $("[data-annuler-roues]").addEventListener("click", () => fermer(null), {signal});
            valider.addEventListener("click", () => {
                for (const roue of Object.values(roueParCle)) roue.figer();
                const {jour, h, minute} = valeurs();
                fermer({date: jour, minutes: h.h * 60 + minute});
            }, {signal});
            $(".s-mois").addEventListener("click", () => {
                if (calendrier.hidden) calendrier.dispatchEvent(new CustomEvent("calendrier:ancre", {detail: valeurs().jour}));
            }, {capture: true, signal});
            calendrier.addEventListener("calendrier:visibilite", evenement => {
                roues.hidden = valider.hidden = evenement.detail;
                if (!evenement.detail) calendrierFerme = performance.now();
            }, {signal});
            calendrier.addEventListener("calendrier:choisir-date", evenement => {
                evenement.preventDefault();
                roues.hidden = false;
                remplirDates(evenement.detail);
                changement("date", true);
            }, {signal});

            document.documentElement.classList.add("selecteur-roues-ouvert");
            dialogue.showModal();
            remplirDates(date);
            remarqueHeure = remplirHeures(date, Math.floor(minutes / 60));
            heurePlacee = roueHeure.valeur();
            roueMinute.remplir(Array.from({length: 60}, (_, minute) => ({libelle: deux(minute)})), minutes % 60);
            jourAffiche = date;
            afficher();
            roueParCle[roueInitiale].element.focus({preventScroll: true});
        });
    }

    return {ouvrir};
}
