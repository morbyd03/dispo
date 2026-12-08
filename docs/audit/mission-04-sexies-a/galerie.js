'use strict';

const donnees = window.auditSexiesA;
const lire = id => document.getElementById(id);
const normaliser = valeur => valeur.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLocaleLowerCase('fr').trim();
const filtres = ['recherche', 'famille', 'priorite', 'nature', 'statut', 'format', 'theme'];
const connus = ['OBS-001', 'OBS-003', 'OBS-007', 'OBS-012', 'OBS-034', 'OBS-035'];
const cibles = new Map(donnees.interfaces.map(item => [item.id, item]));
const visionneuse = lire('visionneuse');
let dernierDeclencheur;

function creer(nom, texte, classe) {
    const element = document.createElement(nom);
    if (texte) element.textContent = texte;
    if (classe) element.className = classe;
    return element;
}

function lien(libelle, href) {
    const a = creer('a', libelle);
    a.href = href;
    return a;
}

function options(id, premier, valeurs) {
    const champ = lire(id);
    champ.add(new Option(premier, ''));
    for (const valeur of valeurs) champ.add(new Option(valeur, valeur));
}

function ligne(dl, titre, contenu) {
    dl.append(creer('dt', titre), creer('dd', contenu));
}

function voirImage(capture, pageEntiere, declencheur) {
    const chemin = pageEntiere ? capture.entiere : capture.fichier;
    const titre = `${capture.id} · ${libelleEtat(capture.etat)} · ${capture.largeur} × ${capture.hauteur} · ${capture.theme}`;
    const image = lire('grande-image');
    image.src = chemin;
    image.alt = titre + (pageEntiere ? ', page entière' : '');
    lire('titre-image').textContent = image.alt;
    lire('image-originale').href = chemin;
    dernierDeclencheur = declencheur;
    visionneuse.showModal();
    lire('fermer').focus();
    image.parentElement.scrollTo(0, 0);
}

lire('fermer').onclick = () => visionneuse.close();
visionneuse.onclose = () => {
    lire('grande-image').removeAttribute('src');
    dernierDeclencheur?.focus();
};

function ajouterObservation(observation) {
    const bloc = creer('div', '', 'obs');
    bloc.id = observation.id;
    bloc.append(creer('h3', `${observation.id} · ${observation.titre}`),
        creer('p', `${observation.priorite} · ${observation.nature} · ${observation.portee} · ${observation.configurations}`, 'meta'),
        creer('p', observation.constat), creer('p', observation.consequence), creer('p', observation.piste));
    const preuves = creer('p');
    for (const preuve of observation.images) {
        const a = lien(`${preuve.id} · ${libelleEtat(preuve.etat)} · ${preuve.largeur} · ${preuve.theme}`, preuve.fichier);
        a.addEventListener('click', evenement => {
            if (evenement.ctrlKey || evenement.metaKey || evenement.shiftKey) return;
            evenement.preventDefault();
            voirImage(preuve, false, a);
        });
        preuves.append(a);
    }
    bloc.append(preuves);
    return bloc;
}

const libelleEtat = valeur => valeur.replaceAll('-', ' ').replace(/^./, lettre => lettre.toUpperCase());

function miniature(capture) {
    const figure = creer('figure');
    const bouton = creer('button');
    bouton.type = 'button';
    const texte = `${capture.largeur} × ${capture.hauteur} · ${capture.theme}`;
    const image = creer('img');
    image.src = capture.fichier;
    image.alt = `${cibles.get(capture.id).nom} · ${libelleEtat(capture.etat)} · ${texte}`;
    image.width = capture.largeur;
    image.height = capture.hauteur;
    image.loading = 'lazy';
    image.decoding = 'async';
    bouton.append(image);
    bouton.onclick = () => voirImage(capture, false, bouton);
    const legende = creer('figcaption', texte);
    const taille = creer('div');
    const originale = lien('Taille réelle', capture.fichier);
    originale.onclick = evenement => {
        evenement.preventDefault();
        voirImage(capture, false, originale);
    };
    taille.append(originale);
    if (capture.entiere) {
        const lienEntiere = lien('Page entière', capture.entiere);
        lienEntiere.onclick = evenement => {
            evenement.preventDefault();
            voirImage(capture, true, lienEntiere);
        };
        taille.append(lienEntiere);
    }
    legende.append(taille);
    figure.append(bouton, legende);
    return figure;
}

function ajouterCaptures(fiche, panneau) {
    const largeur = lire('format').value;
    const theme = lire('theme').value;
    const comparaison = lire('comparer').checked && !theme;
    const captures = fiche.captures.filter(c => (!largeur || c.largeur === Number(largeur)) && (!theme || c.theme === theme));
    if (!captures.length) {
        panneau.append(creer('p', fiche.captures.length ? 'Aucune capture dans cette sélection de format et de thème.' : fiche.bilan));
        return;
    }
    const series = Map.groupBy(captures, capture => comparaison ? `${capture.etat} · ${capture.largeur} × ${capture.hauteur}` : capture.etat);
    for (const [etat, serie] of series) {
        const section = creer('div', '', 'serie');
        section.append(creer('h3', libelleEtat(etat)));
        const grille = creer('div', '', comparaison ? 'comparaison' + (serie.length === 1 ? ' seule' : '') : 'captures');
        grille.append(...serie.map(miniature));
        section.append(grille);
        panneau.append(section);
    }
}

function construirePanneau(fiche, panneau, observations) {
    const dl = creer('dl', '', 'info');
    ligne(dl, 'Finalité', fiche.but);
    ligne(dl, 'Route ou accès', fiche.route);
    ligne(dl, 'Profil de contrôle', fiche.compte);
    ligne(dl, 'Accès', fiche.droits);
    ligne(dl, 'Gabarits', fiche.gabarits);
    ligne(dl, 'États et contexte', fiche.etats);
    ligne(dl, 'Couverture', fiche.bilan);
    const liens = creer('p');
    liens.append(lien('Grille de revue TSV', 'grille.tsv'), document.createTextNode(' · '),
        lien('Inventaire TSV', 'interfaces.tsv'));
    panneau.append(dl, liens);
    if (observations.length) {
        const constats = creer('details');
        constats.append(creer('summary', `${observations.length} observation(s) associée(s)`));
        constats.append(...observations.map(ajouterObservation));
        panneau.append(constats);
    }
    if (fiche.controles.length) {
        const controles = creer('details');
        controles.append(creer('summary', 'Contrôles Firefox et HTTP'));
        const liste = creer('ul');
        for (const controle of fiche.controles) {
            liste.append(creer('li', controle.controle + ' · ' + (controle.resultat === true ? 'Vérifié' : JSON.stringify(controle.resultat))));
        }
        controles.append(liste);
        panneau.append(controles);
    }
    ajouterCaptures(fiche, panneau);
}

function rendre() {
    const requete = normaliser(lire('recherche').value);
    const famille = lire('famille').value;
    const priorite = lire('priorite').value;
    const nature = lire('nature').value;
    const statut = lire('statut').value;
    const liste = lire('liste');
    const ouverts = new Set([...liste.querySelectorAll('article:has(> details[open])')].map(e => e.id));
    liste.replaceChildren();
    let nombre = 0;
    for (const fiche of donnees.interfaces) {
        const observations = fiche.observations.filter(o => (!priorite || o.priorite === priorite) && (!nature || o.nature === nature));
        const texte = normaliser([fiche.id, fiche.nom, fiche.route, fiche.famille, ...observations.flatMap(o => [o.id, o.titre])].join(' '));
        if ((requete && !requete.split(/\s+/).every(mot => texte.includes(mot))) ||
            (famille && fiche.famille !== famille) || (statut && fiche.statut !== statut) ||
            ((priorite || nature) && !observations.length)) continue;
        nombre++;
        const article = creer('article');
        article.id = fiche.id;
        const details = creer('details');
        const sommaire = creer('summary');
        sommaire.append(creer('span', fiche.id, 'id'), document.createTextNode(fiche.nom),
            creer('span', `${fiche.statut} · ${fiche.captures.length} vues`, 'statut ' + (fiche.statut === 'Partiel' ? 'partiel' : fiche.statut === 'Non examiné' ? 'absent' : '')));
        const panneau = creer('div');
        const ouvrir = () => {
            if (!panneau.childElementCount) construirePanneau(fiche, panneau, observations);
        };
        details.append(sommaire, panneau);
        details.addEventListener('toggle', () => { if (details.open) ouvrir(); });
        if (ouverts.has(fiche.id)) { details.open = true; ouvrir(); }
        article.append(details);
        liste.append(article);
    }
    lire('compteur').textContent = nombre ? `${nombre} interface(s) · ouvrez une ligne pour voir ses captures et observations.` : 'Aucune interface ne correspond aux filtres.';
    for (const bouton of lire('familles').querySelectorAll('button')) bouton.setAttribute('aria-pressed', String(bouton.value === famille));
}

function reinitialiser() {
    for (const id of filtres) lire(id).value = '';
    lire('comparer').checked = true;
}

options('famille', 'Toutes les familles', Object.keys(donnees.familles));
options('priorite', 'Toutes les priorités', ['P0', 'P1', 'P2', 'P3']);
options('nature', 'Toutes les natures', Object.keys(donnees.natures));
options('statut', 'Tous les états', ['Audité', 'Partiel', 'Non examiné']);
lire('chiffres').textContent = `${donnees.total} interfaces · ${donnees.captures} captures Firefox · ${donnees.observations.length} observations`;
for (const [etat, nombre] of Object.entries(donnees.couverture)) {
    lire('couverture').append(creer('li', `${etat} · ${nombre}`));
}
for (const [famille, nombre] of Object.entries(donnees.familles)) {
    const bouton = creer('button', `${famille} (${nombre})`);
    bouton.type = 'button';
    bouton.value = famille;
    bouton.onclick = () => {
        lire('famille').value = lire('famille').value === famille ? '' : famille;
        rendre();
    };
    lire('familles').append(bouton);
}
for (const observation of donnees.observations.filter(o => connus.includes(o.id))) {
    const bouton = creer('button', observation.titre);
    bouton.type = 'button';
    bouton.append(creer('span', `${observation.id} · ${observation.priorite} · ${observation.interfaces.length} interface(s)`));
    bouton.onclick = () => {
        reinitialiser();
        lire('recherche').value = observation.id;
        rendre();
        const premier = lire('liste').querySelector('article > details');
        if (premier) premier.open = true;
        lire('resultats').scrollIntoView();
        premier?.querySelector('summary').focus();
    };
    lire('transversaux').append(bouton);
}
for (const id of filtres.concat('comparer')) lire(id).addEventListener('input', rendre);
lire('filtrer').addEventListener('submit', evenement => { evenement.preventDefault(); rendre(); });
lire('filtrer').addEventListener('reset', () => setTimeout(rendre, 0));
rendre();
