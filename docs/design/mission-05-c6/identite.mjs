// Espace 06 · identité visuelle (C6.2-G). Trois rendus :
// - actuel : reproduction de _marque.html, base.html et registration/base_compte.html ;
//   DISPO_LOGO remplace l'icône calendrier, DISPO_NAME vaut « Dispo » par défaut, aucun favicon ;
// - b08 : galerie B08 originale pour la navigation, emblème B08 brut pour les autres usages ;
// - proposition : emblème B08, identités de diSPo et du centre distinguées (G13, G14).
// Données et logos exclusivement fictifs. Aucune ressource de l'application n'est modifiée.
import {lireValeurs, nomApplication, nomsCentre, pagesB08, scenarios} from './identite-reglages.mjs';
import {ouvrirB08} from './b08-apercu.mjs';

const parametres = new URLSearchParams(location.search);
const variante = ['actuel', 'b08', 'proposition'].includes(parametres.get('style')) ? parametres.get('style') : 'actuel';
const scenario = Object.hasOwn(scenarios, parametres.get('scenario')) ? parametres.get('scenario') : 'pc';
const sombre = parametres.get('theme') === 'dark';
const app = '../../../app/planning/static/planning/';
const b08 = '../mission-04-sexies-b/ressources/';
const racine = document.querySelector('#identite');
const proposition = variante === 'proposition';

const ressources = {
    embleme: `${b08}embleme.svg`,
    emblemePetit: 'identite/embleme-petit.svg',
    embleme16: 'identite/embleme-16.svg',
    masquable: 'identite/icone-masquable.svg',
    badge: 'identite/badge-monochrome.svg',
    calendrier: `${app}logo_dispo.svg`,
    logos: {carre: 'identite/logo-centre-carre.svg', horizontal: 'identite/logo-centre-horizontal.svg'},
};

// B08 : galerie originale pour les scénarios de navigation ; ses préférences locales sont
// imposées le temps de l'ouverture, puis rétablies par la galerie (b08-apercu.mjs).
if (variante === 'b08' && pagesB08[scenario]) {
    ouvrirB08({theme: sombre ? 'sombre' : 'clair', 'menu-replie': scenario === 'reduit', 'logo-centre': true}, pagesB08[scenario]);
}

let valeurs = lireValeurs();
const echapper = (texte) => String(texte).replace(/[&<>"]/g, (c) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
const icone = (nom, sprite = `${app}vendor/lucide/lucide.svg`) => `<svg class="dispo-icone" aria-hidden="true" focusable="false"><use href="${sprite}#${nom}"></use></svg>`;
const nom = () => nomApplication(variante, valeurs);
const centre = () => nomsCentre[valeurs.nomCentre];
const logo = () => ressources.logos[valeurs.logoCentre] ?? null;
const forme = () => logo() ? valeurs.logoCentre : 'aucun';
// Emblème à la taille d'affichage (G13) : gamme adaptée en trois paliers ou emblème B08 seul.
const emblemeA = (taille) => {
    if (valeurs.petiteTaille !== 'adaptee' || taille > 32) return ressources.embleme;
    return taille <= 20 ? ressources.embleme16 : ressources.emblemePetit;
};
const titreDocument = () => `Accueil · ${nom()}`;

// ---------------------------------------------------------------------------
// Marque : _marque.html (actuel) ou identité distinguée (proposition).
function marque(contexte) {
    if (!proposition) {
        return `<a class="dispo-marque" href="#" aria-label="${echapper(`${nom()} · ${centre()} · Accueil`)}" title="${echapper(centre())}">
            <img src="${logo() ?? ressources.calendrier}" width="40" height="40" alt="">
            <span class="dispo-marque-texte"><strong>${echapper(nom())}</strong><small>${echapper(centre())}</small></span></a>`;
    }
    const remplace = valeurs.placement === 'b' && logo();
    const taille = contexte === 'mobile' ? 32 : 40;
    let visuel = `<img class="c6-embleme" src="${emblemeA(taille)}" width="${taille}" height="${taille}" alt="">`;
    if (remplace) {
        visuel = `<img class="c6-logo c6-logo-${forme()}" src="${logo()}" alt="">`;
        // Le logo horizontal ne tient pas dans le menu réduit : l'emblème diSPo le remplace.
        if (forme() === 'horizontal') visuel += `<img class="c6-embleme c6-repli" src="${ressources.embleme}" width="40" height="40" alt="">`;
    }
    const mention = remplace ? `<img class="c6-mini" src="${emblemeA(16)}" width="16" height="16" alt="">` : '';
    return `<a class="dispo-marque c6-marque" data-forme="${remplace ? forme() : 'embleme'}" href="#" aria-label="${echapper(`${nom()} · ${centre()} · Accueil`)}" title="${echapper(centre())}">
        ${visuel}<span class="dispo-marque-texte"><strong>${mention}${echapper(nom())}</strong><small>${echapper(centre())}</small></span></a>`;
}

// G13 a : logo du centre en complément, au pied du menu latéral développé.
function piedCentre() {
    if (!proposition || valeurs.placement !== 'a' || !logo()) return '';
    return `<div class="c6-centre-pied"><img class="c6-logo c6-logo-${forme()}" src="${logo()}" alt="${echapper(`Logo · ${centre()}`)}"></div>`;
}

const familles = [
    ['Quotidien', [['Accueil', 'house'], ['Mes disponibilités', 'clock-3'], ['Planning de l’équipe', 'calendar-days']]],
    ['Centre', [['Annuaire', 'users'], ['Mon profil', 'user-round']]],
    ['Gestion', [['Demandes à traiter', 'clipboard-list'], ['Référentiels', 'notebook-tabs'], ['Habilitations', 'shield-check']]],
];

function coquille() {
    const navigation = familles.map(([groupe, liens]) => `<section class="dispo-nav-groupe"><h2>${groupe}</h2><ul>${liens.map(([titre, nomIcone]) =>
        `<li><a class="dispo-nav-lien" href="#" title="${titre}"${titre === 'Accueil' ? ' aria-current="page"' : ''}>${icone(nomIcone)}<span class="dispo-nav-texte">${titre}</span></a></li>`).join('')}</ul></section>`).join('');
    const mobile = [['Accueil', 'house'], ['Planning', 'calendar-days'], ['Mes dispos', 'clock-3'], ['Menu', 'menu']].map(([titre, nomIcone]) =>
        `<a class="dispo-nav-lien" href="#" title="${titre}"${titre === 'Accueil' ? ' aria-current="page"' : ''}>${icone(nomIcone)}<span class="dispo-nav-texte">${titre}</span></a>`).join('');
    const cartes = [['Mes prochaines disponibilités', 3], ['Planning de l’équipe', 4], ['Demandes en attente', 2]].map(([titre, lignes]) =>
        `<section class="dispo-surface dispo-panneau c6-carte"><h2>${titre}</h2>${'<p class="c6-ligne-fictive" aria-hidden="true"></p>'.repeat(lignes)}</section>`).join('');
    return `<a class="dispo-acces-contenu" href="#dispo-contenu">Aller au contenu</a><div class="dispo-layout"><aside class="dispo-sidebar">${marque('pc')}
        <nav id="dispo-rubriques" aria-label="Navigation principale">${navigation}</nav>${piedCentre()}
        <button type="button" class="dispo-bouton dispo-bouton-neutre dispo-replier" aria-controls="dispo-rubriques" aria-expanded="${scenario !== 'reduit'}">
            <span class="dispo-replier-ouvert">${icone('panel-left-close')}</span><span class="dispo-replier-compact">${icone('panel-left-open')}</span>
            <span class="dispo-nav-texte">Réduire le menu</span></button></aside>
        <div class="dispo-colonne"><header class="dispo-entete"><nav class="dispo-fil" aria-label="Fil d’Ariane"><span aria-current="page">Accueil</span></nav>
        <div class="dispo-titre-mobile">${marque('mobile')}</div>
        <button type="button" class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" aria-label="Menu personnel" title="Menu personnel">${icone('user-round')}</button></header>
        <main class="dispo-content" id="dispo-contenu" tabindex="-1"><h1>Accueil</h1><div class="c6-cartes">${cartes}</div>
        <p class="c6-note">Contenu fictif · seule l’identité est comparée ici.</p></main></div></div>
        <nav class="dispo-barre-mobile" aria-label="Navigation mobile">${mobile}</nav>`;
}

// ---------------------------------------------------------------------------
// Connexion : registration/base_compte.html et login.html.
function formulaireConnexion() {
    return `<p class="subtitle dispo-texte-secondaire">Connexion des agents</p>
        <form class="dispo-formulaire-vertical" onsubmit="return false">
            <div class="dispo-champ"><label for="identifiant">Identifiant</label><input id="identifiant" autocomplete="off" value=""></div>
            <div class="dispo-champ"><label for="mot-de-passe">Mot de passe</label><input id="mot-de-passe" type="password" autocomplete="off"></div>
            <div class="dispo-champ"><label for="rester"><input id="rester" type="checkbox"> Rester connecté</label>
                <p class="dispo-texte-secondaire">Sur un appareil personnel, jusqu’à 30 jours sans utilisation.</p></div>
            <button class="dispo-bouton dispo-bouton-principal" type="submit">Se connecter</button>
            <p class="login-aide"><a href="#">Mot de passe oublié ?</a></p></form>`;
}

function connexion() {
    if (variante === 'b08') {
        return `<main class="c6-planche"><h1>B08</h1><p>B08 ne comporte pas d’écran de connexion. La page la plus proche, « Session simulée terminée », s’ouvre dans
            <a href="../mission-04-sexies-b/index.html#deconnexion" target="_top">la galerie B08 originale</a>.</p></main>`;
    }
    if (!proposition) {
        return `<main class="login-card dispo-surface dispo-panneau c6-connexion-actuelle">
            <img class="logo" src="${logo() ?? ressources.calendrier}" alt="Logo du centre">
            <h1>${echapper(nom())}</h1><p class="dispo-centre">${echapper(centre())}</p>${formulaireConnexion()}</main>`;
    }
    const logotype = (taille) => `<span class="c6-logotype"><img src="${emblemeA(taille)}" width="${taille}" height="${taille}" alt="">${echapper(nom())}</span>`;
    let identite;
    if (logo() && valeurs.placement === 'b') {
        identite = `<img class="c6-logo c6-logo-${forme()} c6-logo-connexion" src="${logo()}" alt="${echapper(`Logo · ${centre()}`)}">
            <p class="dispo-centre c6-centre-connexion">${echapper(centre())}</p><h1 class="c6-titre-connexion c6-titre-secondaire">${logotype(28)}</h1>`;
    } else {
        const complement = logo() ? `<img class="c6-logo c6-logo-${forme()} c6-logo-complement" src="${logo()}" alt="${echapper(`Logo · ${centre()}`)}">` : '';
        identite = `<h1 class="c6-titre-connexion">${logotype(56)}</h1><div class="c6-centre-connexion">${complement}<p class="dispo-centre">${echapper(centre())}</p></div>`;
    }
    return `<main class="login-card dispo-surface dispo-panneau c6-connexion"><header class="c6-identite-connexion">${identite}</header>${formulaireConnexion()}</main>`;
}

// ---------------------------------------------------------------------------
// Planche des icônes. Les rendus « pixels » sont de vraies rastérisations à la taille cible,
// agrandies sans lissage : on voit ce que le navigateur affichera.
const pixels = (src, taille, zoom, libelle) => `<figure class="c6-pixels"><canvas data-src="${src}" data-taille="${taille}" width="${taille}" height="${taille}"
    style="inline-size:${taille * zoom}px;block-size:${taille * zoom}px" role="img" aria-label="${echapper(libelle)}"></canvas><figcaption>${echapper(libelle)}</figcaption></figure>`;

function onglet(theme, favicon) {
    const visuel = favicon ? `<img src="${favicon}" width="16" height="16" alt="">` : `<span class="c6-favicon-absent" aria-hidden="true"></span>`;
    return `<div class="c6-navigateur" data-chrome="${theme}"><div class="c6-onglet c6-onglet-actif">${visuel}<span>${echapper(titreDocument())}</span></div>
        <div class="c6-onglet"><span class="c6-favicon-absent" aria-hidden="true"></span><span>Autre site</span></div></div>`;
}

function icones() {
    if (variante === 'b08') {
        return `<main class="c6-planche"><h1>B08 · emblème brut</h1>
            <p>B08 n’emploie l’emblème qu’à 42 px dans la marque (avec « logo fictif du centre ») et ne définit ni favicon ni icône d’application.</p>
            <section><h2>Emblème réduit sans adaptation</h2><div class="c6-rangee">${[48, 32, 16].map((t) => pixels(ressources.embleme, t, t < 48 ? 64 / t * 2 : 2, `${t} px`)).join('')}</div></section></main>`;
    }
    if (!proposition) {
        return `<main class="c6-planche"><h1>Application actuelle</h1>
            <section><h2>Onglet du navigateur</h2><p>Aucune balise <code>rel="icon"</code> ni fichier <code>favicon.ico</code> : le navigateur affiche son icône générique et journalise une erreur 404 (relevé quinquies C1 ter).</p>
            <div class="c6-onglets">${onglet('clair', null)}${onglet('sombre', null)}</div></section>
            <section><h2>Icônes d’application</h2><p>Ni manifeste ni icône PWA sur <code>main</code>. La seule ressource d’identité est <code>logo_dispo.svg</code> (calendrier coché, <code>#b91c1c</code> hors palette P2), remplacée par <code>DISPO_LOGO</code> lorsqu’il est défini.</p>
            <div class="c6-rangee">${[48, 32, 16].map((t) => pixels(ressources.calendrier, t, t < 48 ? 64 / t * 2 : 2, `logo_dispo.svg · ${t} px`)).join('')}</div></section></main>`;
    }
    const favicon = emblemeA(16);
    const masques = [['cercle', 'Cercle (Android)'], ['ecureuil', 'Carré arrondi (Android, iOS)'], ['goutte', 'Goutte (Android)']];
    return `<main class="c6-planche"><h1>Proposition C6 · favicon et icônes</h1>
        <section><h2>Onglet du navigateur</h2><p>Favicon SVG unique, sur fond plein : lisible sur les barres claires et sombres, sans variante de thème.</p>
            <div class="c6-onglets">${onglet('clair', favicon)}${onglet('sombre', favicon)}</div></section>
        <section><h2>Lisibilité aux petites tailles · pixels réels agrandis</h2>
            <div class="c6-comparaison-pixels">
                <div><h3>Emblème B08 réduit tel quel</h3><div class="c6-rangee">${pixels(ressources.embleme, 16, 8, '16 px')}${pixels(ressources.embleme, 32, 4, '32 px')}${pixels(ressources.embleme, 48, 2, '48 px')}</div></div>
                <div><h3>Gamme adaptée</h3><div class="c6-rangee">${pixels(ressources.embleme16, 16, 8, '16 px · bouclier plein')}${pixels(ressources.emblemePetit, 32, 4, '32 px · traits épaissis')}${pixels(ressources.embleme, 48, 2, '48 px · emblème B08')}</div></div>
            </div>
            <div class="c6-rangee c6-reelles" aria-label="Tailles réelles">${[16, 24, 32, 48, 64].map((t) => `<figure><img src="${emblemeA(t)}" width="${t}" height="${t}" alt=""><figcaption>${t} px</figcaption></figure>`).join('')}</div></section>
        <section><h2>Icône standard (purpose « any ») et icône masquable</h2>
            <div class="c6-rangee">
                <figure class="c6-icone-app"><img src="${ressources.embleme}" width="96" height="96" alt=""><figcaption>Standard · emblème B08, coins arrondis, fond transparent</figcaption></figure>
                <figure class="c6-icone-app c6-zone"><span class="c6-zone-cadre"><img src="${ressources.masquable}" width="96" height="96" alt=""></span><figcaption>Masquable · plein cadre, zone de sécurité de 80 % en pointillés</figcaption></figure>
                ${masques.map(([id, libelle]) => `<figure class="c6-icone-app"><img class="c6-masque-${id}" src="${ressources.masquable}" width="72" height="72" alt=""><figcaption>${libelle}</figcaption></figure>`).join('')}
                <figure class="c6-icone-app"><img class="c6-masque-ios" src="${ressources.masquable}" width="72" height="72" alt=""><figcaption>apple-touch-icon 180 · même source</figcaption></figure>
            </div></section>
        <section><h2>Badge de notification (monochrome)</h2><p>Préparation des notifications push : silhouette seule, colorée par le système.</p>
            <div class="c6-rangee c6-badges"><span class="c6-barre-etat"><span class="c6-badge" style="--badge:url(${ressources.badge})"></span>09:41</span>
                <span class="c6-barre-etat c6-barre-sombre"><span class="c6-badge" style="--badge:url(${ressources.badge})"></span>09:41</span></div></section></main>`;
}

// ---------------------------------------------------------------------------
// Écran d'accueil d'un smartphone : applications fictives et génériques autour de diSPo.
function accueil() {
    if (variante === 'b08') return `<main class="c6-planche"><h1>B08</h1><p>B08 ne définit pas d’icône d’application : sans objet.</p></main>`;
    const voisines = [['Courrier', 'mail', '#3d6fb6'], ['Réglages', 'settings', '#6b7280'], ['Agenda', 'calendar', '#2f855a'], ['Lecture', 'book-open', '#b7791f'],
        ['Notes', 'notebook-tabs', '#7c5cbf'], ['Recherche', 'search', '#0e7490'], ['Contacts', 'users', '#9d4b73'], ['Albums', 'layers', '#4b5563'],
        ['Fichiers', 'archive', '#a16207'], ['Météo', 'sun', '#2563eb'], ['Outils', 'sliders-horizontal', '#475569']];
    const tuile = ([libelle, glyphe, couleur]) => `<li><span class="c6-app" style="--fond:${couleur}">${icone(glyphe, `${b08}lucide.svg`)}</span><span class="c6-app-nom">${libelle}</span></li>`;
    const dispo = (systeme) => {
        if (!proposition) return `<li class="c6-app-dispo"><span class="c6-app c6-app-generee" aria-hidden="true">${echapper(nom().charAt(0))}</span><span class="c6-app-nom">${echapper(nom())}</span></li>`;
        return `<li class="c6-app-dispo"><img class="c6-app c6-masque-${systeme === 'ios' ? 'ios' : 'cercle'}" src="${ressources.masquable}" alt=""><span class="c6-app-nom">${echapper(nom())}</span></li>`;
    };
    const ecran = (systeme, titre) => {
        const tuiles = voisines.map(tuile);
        tuiles.splice(5, 0, dispo(systeme));
        return `<figure class="c6-telephone" data-systeme="${systeme}"><div class="c6-ecran-accueil"><div class="c6-barre-etat-tel"><span>09:41</span><span class="c6-badge" style="--badge:url(${ressources.badge})" ${proposition ? '' : 'hidden'}></span></div>
            <ul class="c6-grille-apps">${tuiles.join('')}</ul></div><figcaption>${titre}</figcaption></figure>`;
    };
    const note = proposition
        ? 'Icône masquable découpée par le système, nom court issu du manifeste (G14).'
        : 'Sans manifeste ni icône, le système génère une vignette (lettre ou capture) et reprend le titre de la page. Rendu approximatif.';
    return `<main class="c6-planche c6-planche-accueil"><h1>Écran d’accueil · ${proposition ? 'Proposition C6' : 'Application actuelle'}</h1><p>${note}</p>
        <div class="c6-telephones">${ecran('android', 'Android · masque circulaire')}${ecran('ios', 'iOS · coins arrondis')}</div></main>`;
}

// ---------------------------------------------------------------------------
function dessinerPixels() {
    return Promise.all([...racine.querySelectorAll('canvas[data-src]')].map((toile) => new Promise((ok) => {
        const image = new Image();
        image.addEventListener('load', () => {
            const taille = Number(toile.dataset.taille);
            const contexte = toile.getContext('2d');
            contexte.clearRect(0, 0, taille, taille);
            contexte.drawImage(image, 0, 0, taille, taille);
            ok();
        }, {once: true});
        image.addEventListener('error', ok, {once: true});
        image.src = toile.dataset.src;
    })));
}

function rendre() {
    document.title = scenario === 'icones' ? titreDocument() : `${scenarios[scenario]} · identité`;
    document.documentElement.dataset.placement = valeurs.placement;
    document.documentElement.dataset.logo = forme();
    if (['pc', 'reduit', 'mobile'].includes(scenario)) {
        document.body.className = 'dispo-authentifie dispo-avec-barre';
        racine.innerHTML = coquille();
    } else {
        document.body.className = scenario === 'connexion' ? 'c6-page-connexion' : 'c6-page-planche';
        racine.innerHTML = ({connexion, icones, accueil})[scenario]();
    }
    return dessinerPixels();
}

function charger(feuilles) {
    return Promise.all(feuilles.map((href) => new Promise((ok, echec) => {
        const lien = document.createElement('link');
        lien.rel = 'stylesheet';
        lien.href = href;
        lien.addEventListener('load', ok, {once: true});
        lien.addEventListener('error', () => echec(new Error(`Feuille de styles indisponible · ${href}`)), {once: true});
        document.head.append(lien);
    })));
}

// G15 (proposition) : repli automatique du menu sous 1 100 px ; le scénario « réduit » l'impose.
function replier() {
    const compacte = scenario === 'reduit' || (proposition && matchMedia('(max-width: 1099px)').matches);
    if (compacte) document.documentElement.dataset.navigationCompacte = 'true';
    else delete document.documentElement.dataset.navigationCompacte;
}

const redirige = variante === 'b08' && Boolean(pagesB08[scenario]);
if (!redirige) {
    document.documentElement.dataset.theme = sombre ? 'dark' : 'light';
    document.documentElement.dataset.variante = variante;
    document.documentElement.dataset.scenario = scenario;
    replier();
    matchMedia('(max-width: 1099px)').addEventListener('change', replier);
    const feuilles = variante === 'b08' ? [] : ['theme.css', 'navigation.css', 'composants.css'].map((nomFeuille) => `${app}css/${nomFeuille}`);
    let signalerPret = () => {};
    const pret = new Promise((ok) => { signalerPret = ok; setTimeout(ok, 1200); });
    window.addEventListener('message', (evenement) => {
        if (evenement.origin !== location.origin || evenement.data?.type !== 'reglages-identite') return;
        valeurs = lireValeurs(evenement.data.valeurs);
        if (document.body.hidden) signalerPret();
        else rendre();
    });
    charger([...feuilles, 'identite.css']).then(async () => {
        if (parent !== window) await pret;
        await rendre();
        document.body.hidden = false;
    }).catch((erreur) => {
        document.body.hidden = false;
        racine.textContent = erreur.message;
    });
}
