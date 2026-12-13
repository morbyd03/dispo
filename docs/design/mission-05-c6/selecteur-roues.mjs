// Sélecteur mobile intégré Date / Heure / Minute (G17, D-O07).
// Composant autonome : feuille modale ouverte depuis le bas, trois roues natives
// (défilement, inertie et alignement du système), pas d'une minute, roues
// indépendantes sans retenue, validation explicite. La recherche d'une date
// éloignée réutilise le mini-calendrier de l'application (mini_calendrier.js).
//
// ouvrirSelecteur(options) renvoie une promesse : {date, minutes, occurrence}
// après « Valider l'heure », ou null après une fermeture sans validation.

const formatAnnee = (options) => new Intl.DateTimeFormat('fr-FR', {timeZone: 'UTC', ...options});
const jourCourt = formatAnnee({weekday: 'short', day: 'numeric', month: 'short'});
const jourAnnee = formatAnnee({weekday: 'short', day: 'numeric', month: 'short', year: 'numeric'});
const jourLong = formatAnnee({weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'});
const moisAnnee = formatAnnee({month: 'short', year: 'numeric'});
const JOUR = 86_400_000;
const FENETRE = 400;
const deux = (nombre) => String(nombre).padStart(2, '0');
const utc = (iso) => new Date(`${iso}T00:00:00Z`);
const iso = (date) => date.toISOString().slice(0, 10);
const decaler = (jourIso, pas) => iso(new Date(utc(jourIso).getTime() + pas * JOUR));
const reduit = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
let compteur = 0;

export function libelleDate(jourIso, aujourdhui) {
    const ecart = Math.round((utc(jourIso) - utc(aujourdhui)) / JOUR);
    if (ecart === 0) return 'Aujourd’hui';
    if (ecart === 1) return 'Demain';
    return (jourIso.slice(0, 4) === aujourdhui.slice(0, 4) ? jourCourt : jourAnnee).format(utc(jourIso));
}

const libelleHeure = ({h, occurrence}) => `${deux(h)}${occurrence ? ` (${occurrence})` : ''}`;
function lectureHeure({h, occurrence, decalage, inexistante}) {
    if (h === 24) return '24 heures, fin de journée';
    if (inexistante) return `${h} heures, inexistante ce jour`;
    return `${h} heures${occurrence ? `, ${occurrence === 1 ? 'première' : 'seconde'} occurrence, ${decalage}` : ''}`;
}

// Une roue : liste d'entrées, éventuellement répétée pour un défilement cyclique.
class Roue {
    constructor(element, {cyclique, surChangement}) {
        this.element = element;
        this.liste = element.querySelector('.s-liste');
        this.cyclique = cyclique;
        this.surChangement = surChangement;
        this.entrees = [];
        this.copies = cyclique ? 5 : 1;
        let attente;
        element.addEventListener('scroll', () => {
            this.surChangement(false);
            clearTimeout(attente);
            attente = setTimeout(() => this.stabiliser(), 160);
        }, {passive: true});
        element.addEventListener('scrollend', () => { clearTimeout(attente); this.stabiliser(); });
        element.addEventListener('click', (evenement) => {
            const ligne = evenement.target.closest('[data-index]');
            if (ligne && !ligne.hasAttribute('aria-disabled')) this.placer(Number(ligne.dataset.index), true);
        });
    }

    get hauteur() { return this.liste.firstElementChild?.offsetHeight || 44; }

    remplir(entrees, selection) {
        this.entrees = entrees;
        const fragment = document.createDocumentFragment();
        for (let copie = 0; copie < this.copies; copie++) {
            entrees.forEach((entree, rang) => {
                const ligne = document.createElement('div');
                ligne.className = 's-ligne';
                ligne.dataset.index = String(copie * entrees.length + rang);
                ligne.textContent = entree.libelle;
                ligne.setAttribute('aria-hidden', 'true');
                if (entree.inactive) ligne.setAttribute('aria-disabled', 'true');
                fragment.append(ligne);
            });
        }
        this.liste.replaceChildren(fragment);
        this.placer(this.indexCentral(selection));
    }

    indexCentral(rang) { return (this.cyclique ? Math.floor(this.copies / 2) * this.entrees.length : 0) + rang; }
    // Index actuellement sous le bandeau, au plus proche de la position courante.
    indexCourant() {
        const maximum = this.liste.children.length - 1;
        let index = Math.min(maximum, Math.max(0, Math.round(this.element.scrollTop / this.hauteur)));
        if (this.entrees[index % this.entrees.length]?.inactive) index = Math.min(maximum, index + 1);
        return index;
    }
    rang() { return this.indexCourant() % this.entrees.length; }
    valeur() { return this.entrees[this.rang()]; }

    placer(index, anime = false) {
        this.element.scrollTo({top: index * this.hauteur, behavior: anime && !reduit() ? 'smooth' : 'instant'});
        this.surChangement(false);
    }

    // Arrête l'inertie sur la valeur sous le bandeau (validation immédiate).
    figer() { this.element.scrollTo({top: this.indexCourant() * this.hauteur, behavior: 'instant'}); }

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
            if (central !== index) this.element.scrollTo({top: central * this.hauteur, behavior: 'instant'});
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

function miniCalendrier(id, jourIso, aujourdhui, icone) {
    return `<aside id="${id}" class="dispo-surface mini-calendrier" data-mini-calendrier data-calendrier-saisie
        data-ancre="${jourIso}" data-aujourd-hui="${aujourdhui}" aria-label="Choisir une date" hidden>
        <div class="mini-calendrier-entete">
            <button type="button" class="dispo-bouton" data-pas="-1" aria-label="Mois précédent" title="Mois précédent">${icone('chevron-left')}</button>
            <div class="mini-calendrier-choix">
                <button type="button" class="dispo-bouton" data-choisir-mois aria-expanded="false" aria-controls="${id}-choix-mois"></button>
                <button type="button" class="dispo-bouton" data-choisir-annee aria-expanded="false" aria-controls="${id}-choix-annee" hidden></button>
                <span data-groupe-annees hidden></span>
            </div>
            <button type="button" class="dispo-bouton" data-pas="1" aria-label="Mois suivant" title="Mois suivant">${icone('chevron-right')}</button>
        </div>
        <span id="${id}-mois" class="mini-calendrier-lecteur" data-mois-affiche aria-live="polite"></span>
        <table aria-labelledby="${id}-mois"><thead><tr>
            <th scope="col" abbr="Lundi">Lun</th><th scope="col" abbr="Mardi">Mar</th><th scope="col" abbr="Mercredi">Mer</th>
            <th scope="col" abbr="Jeudi">Jeu</th><th scope="col" abbr="Vendredi">Ven</th><th scope="col" abbr="Samedi">Sam</th>
            <th scope="col" abbr="Dimanche">Dim</th></tr></thead><tbody></tbody></table>
        <div id="${id}-choix-mois" class="mini-calendrier-mois" role="group" aria-label="Choisir un mois" hidden></div>
        <div id="${id}-choix-annee" class="mini-calendrier-annees" role="group" aria-label="Choisir une année" hidden></div>
    </aside>`;
}
export {miniCalendrier};

export function ouvrirSelecteur({titre, date, minutes, occurrence = null, fin = false, aujourdhui, heuresDuJour, icone, declencheur, roueInitiale = 'date'}) {
    const id = `selecteur-${++compteur}`;
    const dialogue = document.createElement('dialog');
    dialogue.className = 'm-feuille s-selecteur';
    dialogue.setAttribute('aria-labelledby', `${id}-titre`);
    dialogue.innerHTML = `<div class="m-feuille-entete">
            <h2 id="${id}-titre">${titre}</h2>
            <button type="button" class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" data-annuler aria-label="Fermer sans modifier" title="Fermer sans modifier">${icone('x')}</button>
        </div>
        <div class="s-recapitulatif">
            <output id="${id}-valeur" aria-live="polite"></output>
            <button type="button" class="dispo-bouton s-mois" id="${id}-calendrier-bouton" aria-controls="${id}-calendrier" aria-expanded="false">
                <span data-mois></span>${icone('calendar-days')}<span class="calendrier-lecteur"> · Choisir une date éloignée</span></button>
        </div>
        <p class="s-note" data-note hidden></p>
        <div class="s-zone">
            <div class="s-roues" role="group" aria-label="${titre} · date et heure">
                ${[['date', 'Date'], ['heure', 'Heure'], ['minute', 'Minute']].map(([cle, libelle]) => `<div class="s-colonne s-colonne-${cle}">
                    <span class="s-titre" id="${id}-${cle}">${libelle}</span>
                    <div class="s-roue" data-roue="${cle}" tabindex="0" role="spinbutton" aria-labelledby="${id}-${cle}"><div class="s-liste"></div></div>
                </div>`).join('')}
                <span class="s-bandeau" aria-hidden="true"></span>
            </div>
            ${miniCalendrier(`${id}-calendrier`, date, aujourdhui, icone)}
        </div>
        <div class="m-feuille-pied"><button type="button" class="dispo-bouton dispo-bouton-principal" data-valider>Valider l’heure</button></div>`;
    document.body.append(dialogue);

    const $ = (selecteur) => dialogue.querySelector(selecteur);
    const sortie = $('output');
    const note = $('[data-note]');
    const calendrier = $('[data-mini-calendrier]');
    const roues = $('.s-roues');
    let dates = [];
    let rafraichissement = 0;
    let demonter = () => {};

    const roueDate = new Roue($('[data-roue="date"]'), {cyclique: false, surChangement: (stable) => changement('date', stable)});
    const roueHeure = new Roue($('[data-roue="heure"]'), {cyclique: true, surChangement: (stable) => changement('heure', stable)});
    const roueMinute = new Roue($('[data-roue="minute"]'), {cyclique: true, surChangement: (stable) => changement('minute', stable)});
    const roueParCle = {date: roueDate, heure: roueHeure, minute: roueMinute};

    function remplirDates(centre) {
        dates = Array.from({length: 2 * FENETRE + 1}, (_, rang) => decaler(centre, rang - FENETRE));
        roueDate.remplir(dates.map((jour) => ({jour, libelle: libelleDate(jour, aujourdhui)})), FENETRE);
    }

    // Les heures suivent la journée civile de la date choisie (23, 24 ou 25 entrées).
    function remplirHeures(jourIso, voulue) {
        const heures = heuresDuJour(jourIso).map((entree) => ({...entree, libelle: libelleHeure(entree), inactive: entree.inexistante}));
        if (fin) heures.push({h: 24, libelle: '24'});
        let rang = heures.findIndex((entree) => entree.h === voulue.h && (entree.occurrence ?? null) === (voulue.occurrence ?? null));
        if (rang < 0) rang = heures.findIndex((entree) => entree.h === voulue.h && !entree.inactive);
        let remarque = '';
        if (rang < 0) {
            rang = heures.findIndex((entree) => entree.h > voulue.h && !entree.inactive);
            remarque = `${deux(voulue.h)}:00–${deux(voulue.h)}:59 n’existe pas ce jour : l’heure est placée sur ${deux(heures[rang].h)}.`;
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

    let jourAffiche = date;
    let remarqueHeure = '';
    let heurePlacee = null;
    function changement(cle, stable) {
        if (cle === 'date' && stable) {
            const jour = roueDate.valeur()?.jour;
            if (jour && jour !== jourAffiche) {
                const avant = roueHeure.valeur();
                jourAffiche = jour;
                remarqueHeure = remplirHeures(jour, avant ?? {h: 0});
                heurePlacee = roueHeure.valeur();
            }
            const rang = roueDate.rang();
            if (rang < 40 || rang > dates.length - 40) remplirDates(roueDate.valeur().jour);
        }
        // Le report d'une heure inexistante reste signalé jusqu'à un nouveau choix d'heure.
        if (cle === 'heure' && stable && roueHeure.valeur() !== heurePlacee) remarqueHeure = '';
        cancelAnimationFrame(rafraichissement);
        rafraichissement = requestAnimationFrame(afficher);
    }

    function afficher() {
        const {jour, h, minute} = valeurs();
        const finJournee = h.h === 24;
        roueMinute.element.toggleAttribute('aria-disabled', finJournee);
        roueMinute.element.classList.toggle('s-figee', finJournee);
        const temps = finJournee ? '24:00 · fin de journée' : `${deux(h.h)}:${deux(minute)}`;
        const precision = h.occurrence ? ` · ${h.occurrence === 1 ? '1ʳᵉ' : '2ᵉ'} occurrence (${h.decalage})` : '';
        sortie.textContent = `${jourAnnee.format(utc(jour))} · ${temps}${precision}`;
        $('[data-mois]').textContent = moisAnnee.format(utc(jour));
        const repetee = heuresDuJour(jour).some((entree) => entree.occurrence);
        const sautee = heuresDuJour(jour).find((entree) => entree.inexistante);
        const remarques = [remarqueHeure,
            repetee ? 'Heure répétée ce jour : 02 (1) précède le passage à l’heure d’hiver, 02 (2) le suit.' : '',
            sautee ? `${deux(sautee.h)}:00–${deux(sautee.h)}:59 n’existe pas ce jour (passage à l’heure d’été).` : ''].filter(Boolean);
        note.textContent = remarques.join(' ');
        note.hidden = !remarques.length;
        roueDate.element.setAttribute('aria-valuetext', `${libelleDate(jour, aujourdhui)}, ${jourLong.format(utc(jour))}`);
        roueHeure.element.setAttribute('aria-valuetext', lectureHeure(h));
        roueMinute.element.setAttribute('aria-valuetext', finJournee ? '0 minute, imposée par 24:00' : `${minute} minute${minute > 1 ? 's' : ''}`);
    }

    // Clavier physique : flèches ±1, pages ±10 minutes, ±6 heures ou ±7 jours.
    for (const [cle, roue] of Object.entries(roueParCle)) {
        roue.element.addEventListener('keydown', (evenement) => {
            const pages = {date: 7, heure: 6, minute: 10}[cle];
            const deplacement = {ArrowDown: 1, ArrowUp: -1, PageDown: pages, PageUp: -pages}[evenement.key];
            if (evenement.key === 'Home' || evenement.key === 'End') {
                evenement.preventDefault();
                if (cle === 'date') roue.placer(roue.indexCentral(dates.indexOf(aujourdhui) >= 0 ? dates.indexOf(aujourdhui) : FENETRE));
                else roue.placer(roue.indexCentral(evenement.key === 'Home' ? 0 : roue.entrees.length - 1));
                roue.surChangement(true);
                return;
            }
            if (!deplacement || roue.element.hasAttribute('aria-disabled')) return;
            evenement.preventDefault();
            roue.pas(deplacement);
        });
    }

    return new Promise((resoudre) => {
        let resultat = null;
        let fermeture = false;
        function fermer(valeur) {
            if (fermeture) return;
            fermeture = true;
            resultat = valeur;
            dialogue.close();
        }
        dialogue.addEventListener('close', () => {
            demonter();
            dialogue.remove();
            document.documentElement.classList.remove('m-verrou');
            declencheur?.focus({preventScroll: true});
            resoudre(resultat);
        });
        // Échap dans le mini-calendrier le referme seul, sans fermer la feuille.
        let calendrierFerme = 0;
        dialogue.addEventListener('cancel', (evenement) => {
            evenement.preventDefault();
            if (!calendrier.hidden || performance.now() - calendrierFerme < 250) return;
            fermer(null);
        });
        dialogue.addEventListener('click', (evenement) => { if (evenement.target === dialogue) fermer(null); });
        $('[data-annuler]').addEventListener('click', () => fermer(null));
        $('[data-valider]').addEventListener('click', () => {
            for (const roue of Object.values(roueParCle)) roue.figer();
            const {jour, h, minute} = valeurs();
            fermer({date: jour, minutes: h.h * 60 + minute, occurrence: h.occurrence ?? null});
        });

        // Date éloignée : le mini-calendrier de l'application, avec choix rapide du mois et de l'année.
        $('.s-mois').addEventListener('click', () => {
            if (calendrier.hidden) calendrier.dispatchEvent(new CustomEvent('calendrier:ancre', {detail: valeurs().jour}));
        }, {capture: true});
        calendrier.addEventListener('calendrier:visibilite', (evenement) => {
            roues.hidden = evenement.detail;
            if (!evenement.detail) calendrierFerme = performance.now();
            $('[data-valider]').hidden = evenement.detail;
        });
        calendrier.addEventListener('calendrier:choisir-date', (evenement) => {
            evenement.preventDefault();
            // Les roues doivent être visibles pour être positionnées.
            roues.hidden = false;
            remplirDates(evenement.detail);
            changement('date', true);
        });

        document.documentElement.classList.add('m-verrou');
        dialogue.showModal();
        demonter = window.monterMiniCalendriers?.(dialogue) ?? (() => {});
        remplirDates(date);
        remarqueHeure = remplirHeures(date, {h: Math.floor(minutes / 60), occurrence});
        heurePlacee = roueHeure.valeur();
        roueMinute.remplir(Array.from({length: 60}, (_, minute) => ({libelle: deux(minute)})), minutes % 60);
        afficher();
        roueParCle[roueInitiale].element.focus({preventScroll: true});
    });
}
