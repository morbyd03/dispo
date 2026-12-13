import {dimensions, echantillon, espaces, frisesPC, reference} from './catalogue.mjs';
import {arbitrages, avisPossibles, lireValeurs, proportions, scenarios, valeursReference} from './frises-reglages.mjs';

const cle = 'dispo-galerie-c6-v1';
const saisir = (id) => document.getElementById(id);
const cadres = saisir('cadres');
const champs = {
    theme: saisir('theme'), dimension: saisir('dimensions'), mode: saisir('mode'),
    a: saisir('variante-a'), b: saisir('variante-b'), choix: saisir('choix'),
};
const panneaux = [...cadres.querySelectorAll('[data-panneau]')];
const bascules = [...saisir('bascule').querySelectorAll('button')];
const valeursDimensions = new Map(dimensions.map(([largeur, hauteur]) => [`${largeur}x${hauteur}`, {largeur, hauteur, libelle: `${largeur} × ${hauteur}`} ]));
const dimensionsPC = [...valeursDimensions].filter(([, mesure]) => mesure.largeur >= 1024);
const libelleDimension = (id) => valeursDimensions.get(id)?.libelle ?? 'Largeur disponible';
const defauts = () => ({theme: 'light', dimension: 'souple', mode: 'auto', visible: 'a', comparatifs: {},
    frises: {scenario: 'edition', dimension: '1280x800', valeurs: {...valeursReference}, avis: {}}});

let stockageDisponible = true;
let etat = lireEtat();
let espace;
let comparaison;
let cleComparaison;
let selection;

function lireEtat() {
    const initial = defauts();
    try {
        const lu = JSON.parse(localStorage.getItem(cle));
        if (lu?.theme === 'dark') initial.theme = 'dark';
        if (valeursDimensions.has(lu?.dimension)) initial.dimension = lu.dimension;
        if (lu?.mode === 'bascule') initial.mode = 'bascule';
        if (lu?.visible === 'b') initial.visible = 'b';
        if (lu?.comparatifs && typeof lu.comparatifs === 'object' && !Array.isArray(lu.comparatifs)) {
            initial.comparatifs = lu.comparatifs;
        }
        const frises = lu?.frises;
        if (Object.hasOwn(scenarios, frises?.scenario)) initial.frises.scenario = frises.scenario;
        if (dimensionsPC.some(([id]) => id === frises?.dimension)) initial.frises.dimension = frises.dimension;
        initial.frises.valeurs = lireValeurs(frises?.valeurs);
        for (const {id} of arbitrages) {
            if (Object.hasOwn(avisPossibles, frises?.avis?.[id])) initial.frises.avis[id] = frises.avis[id];
        }
    } catch (erreur) {
        if (!(erreur instanceof SyntaxError)) stockageDisponible = false;
    }
    return initial;
}

function memoriser() {
    try {
        localStorage.setItem(cle, JSON.stringify(etat));
    } catch {
        stockageDisponible = false;
    }
    actualiserAide();
}

function actualiserAide() {
    saisir('aide-choix').textContent = stockageDisponible
        ? 'Le choix est enregistré dans ce navigateur. Les décisions validées figurent au registre.'
        : 'Le stockage local est indisponible. Téléchargez la synthèse pour conserver vos choix.';
}

function option(select, valeur, libelle) {
    select.add(new Option(libelle, valeur));
}

function variante(comparatif, id) {
    return comparatif.variantes.find((item) => item.id === id);
}

const estFrise = () => comparaison === frisesPC;
const dimensionActive = () => estFrise() ? etat.frises.dimension : etat.dimension;

function construireReglages() {
    for (const [id, libelle] of Object.entries(scenarios)) option(saisir('scenario'), id, libelle);
    const selectProportions = saisir('proportions');
    option(selectProportions, '', 'Choisir un repère à appliquer');
    for (const [id, {titre}] of Object.entries(proportions)) option(selectProportions, id, titre);
    for (const {id, titre, champs: definitions} of arbitrages) {
        const groupe = document.createElement('fieldset');
        const legende = document.createElement('legend');
        legende.textContent = `${id} · ${titre}`;
        groupe.append(legende);
        for (const {cle: nom, titre: libelle, options, min, max} of definitions) {
            const label = document.createElement('label');
            label.className = 'champ';
            label.textContent = options ? libelle : `${libelle} (px)`;
            const controle = document.createElement(options ? 'select' : 'input');
            controle.dataset.reglage = nom;
            if (options) {
                for (const [valeur, texte] of Object.entries(options)) option(controle, valeur, texte);
            } else {
                controle.type = 'number';
                controle.min = min;
                controle.max = max;
                controle.required = true;
                controle.addEventListener('change', () => { controle.value = etat.frises.valeurs[nom]; });
            }
            label.append(controle);
            groupe.append(label);
        }
        const avis = document.createElement('label');
        avis.className = 'champ avis-frise';
        avis.textContent = 'Préférence provisoire';
        const select = document.createElement('select');
        select.dataset.avis = id;
        option(select, '', 'À arbitrer');
        for (const [valeur, libelle] of Object.entries(avisPossibles)) option(select, valeur, libelle);
        avis.append(select);
        groupe.append(avis);
        saisir('arbitrages-frises').append(groupe);
    }
}

function actualiserReglages() {
    saisir('choix-scenario').hidden = !estFrise();
    saisir('reglages-frises').hidden = !estFrise();
    champs.dimension.replaceChildren();
    if (!estFrise()) option(champs.dimension, 'souple', 'Largeur disponible');
    for (const [id, mesure] of estFrise() ? dimensionsPC : valeursDimensions) option(champs.dimension, id, mesure.libelle);
    saisir('scenario').value = etat.frises.scenario;
    for (const controle of saisir('arbitrages-frises').querySelectorAll('[data-reglage]')) controle.value = etat.frises.valeurs[controle.dataset.reglage];
    for (const controle of saisir('arbitrages-frises').querySelectorAll('[data-avis]')) controle.value = etat.frises.avis[controle.dataset.avis] || '';
}

function transmettreReglages(cadre) {
    if (estFrise() && cadre.dataset.variante === 'proposition') {
        cadre.contentWindow?.postMessage({type: 'reglages-frises', valeurs: etat.frises.valeurs}, location.origin);
    }
}

function construireNavigation() {
    const liste = document.createElement('ul');
    espaces.forEach((item, index) => {
        const ligne = document.createElement('li');
        const lien = document.createElement('a');
        const numero = document.createElement('span');
        numero.className = 'numero-espace';
        numero.textContent = String(index + 1).padStart(2, '0');
        numero.setAttribute('aria-hidden', 'true');
        lien.href = `#${item.id}`;
        lien.dataset.espace = item.id;
        lien.append(numero, item.titre);
        ligne.append(lien);
        liste.append(ligne);
    });
    saisir('espaces').append(liste);
}

function ouvrirEspace() {
    // Le lien d’évitement déplace le focus sans changer d’espace.
    const id = location.hash.slice(1);
    if (id === 'contenu' && espace) return;
    espace = espaces.find((item) => item.id === id) ?? espaces[0];
    comparaison = espace.comparaison ?? echantillon;
    cleComparaison = `${espace.id}.${comparaison.id}`;
    const memorisee = etat.comparatifs[cleComparaison];
    const a = variante(comparaison, memorisee?.a)?.id ?? comparaison.variantes[0].id;
    const b = comparaison.variantes.find((item) => item.id === memorisee?.b && item.id !== a)
        ?? comparaison.variantes.find((item) => item.id !== a);
    selection = {a, b: b.id, choix: memorisee?.choix};

    for (const lien of saisir('espaces').querySelectorAll('a')) {
        if (lien.dataset.espace === espace.id) lien.setAttribute('aria-current', 'page');
        else lien.removeAttribute('aria-current');
    }
    saisir('phase-espace').textContent = estFrise() ? 'Mission 05 · C6.2-B' : 'Mission 05 · C6.2-A';
    saisir('titre-espace').textContent = espace.titre;
    saisir('description-espace').textContent = espace.description;
    saisir('titre-comparateur').textContent = comparaison.titre;
    saisir('perimetre-comparateur').textContent = comparaison.description;
    const liste = saisir('references');
    liste.replaceChildren();
    for (const ref of espace.references) {
        const {statut, lien} = reference(ref, espace.id);
        const entree = document.createElement('li');
        const ancre = document.createElement('a');
        ancre.href = lien;
        ancre.textContent = `${ref} · ${statut}`;
        entree.append(ancre);
        liste.append(entree);
    }
    for (const champ of [champs.a, champs.b, champs.choix]) {
        champ.replaceChildren();
        if (champ === champs.choix) option(champ, '', 'Aucune préférence');
        for (const item of comparaison.variantes) option(champ, item.id, item.titre);
    }
    actualiserReglages();
    actualiser();
}

function actualiser() {
    document.documentElement.dataset.theme = etat.theme;
    champs.theme.value = etat.theme;
    champs.dimension.value = dimensionActive();
    champs.mode.value = etat.mode;
    champs.choix.value = variante(comparaison, selection.choix?.variante)?.id ?? '';

    for (const panneau of panneaux) {
        const cote = panneau.dataset.panneau;
        const autre = cote === 'a' ? 'b' : 'a';
        const item = variante(comparaison, selection[cote]);
        champs[cote].value = item.id;
        for (const choix of champs[cote].options) choix.disabled = choix.value === selection[autre];

        const titre = panneau.querySelector('h3');
        titre.textContent = item.titre;
        panneau.querySelector('[data-statut]').textContent = item.statut;
        const cadre = panneau.querySelector('iframe');
        cadre.title = `Rendu ${cote.toUpperCase()} · ${item.titre}`;
        cadre.dataset.variante = item.id;
        const destination = new URL(item.page, location.href);
        destination.searchParams.set('theme', etat.theme);
        if (estFrise()) destination.searchParams.set('scenario', etat.frises.scenario);
        if (cadre.src !== destination.href) cadre.src = destination.href;
        transmettreReglages(cadre);
    }
    actualiserAide();
    disposerCadres();
}

function disposerCadres() {
    const dimension = valeursDimensions.get(dimensionActive());
    const intervalle = Number.parseFloat(getComputedStyle(cadres).columnGap);
    const minimum = dimension ? 2 * dimension.largeur + intervalle + 4 : 720;
    const coteACote = etat.mode === 'auto' && cadres.clientWidth >= minimum;
    cadres.dataset.disposition = coteACote ? 'cote-a-cote' : 'bascule';
    cadres.style.setProperty('--largeur-cadre', dimension ? `${dimension.largeur}px` : '100%');
    cadres.style.setProperty('--hauteur-cadre', dimension ? `${dimension.hauteur}px` : '15rem');
    saisir('bascule').hidden = coteACote;

    for (const panneau of panneaux) {
        const cote = panneau.dataset.panneau;
        panneau.hidden = !coteACote && cote !== etat.visible;
        const fenetre = panneau.querySelector('.fenetre-rendu');
        const deborde = !panneau.hidden && dimension && fenetre.clientWidth < dimension.largeur;
        if (deborde) {
            fenetre.tabIndex = 0;
            fenetre.setAttribute('role', 'region');
            fenetre.setAttribute('aria-label', `Défilement horizontal du rendu ${cote.toUpperCase()}`);
        } else {
            fenetre.removeAttribute('tabindex');
            fenetre.removeAttribute('role');
            fenetre.removeAttribute('aria-label');
        }
    }
    for (const bouton of bascules) bouton.setAttribute('aria-pressed', String(bouton.dataset.rendu === etat.visible));
    const mode = coteACote ? 'Côte à côte' : 'Bascule';
    const taille = dimension ? `${dimension.libelle} px CSS à taille réelle` : 'Largeur disponible';
    saisir('affichage').textContent = `${mode} · ${taille}`;
}

function synthese() {
    const lignes = ['# diSPo · Galerie comparative C6', '',
        'Choix provisoires locaux. La validation relève du pilotage.', ''];
    for (const item of espaces) {
        const comparatif = item.comparaison ?? echantillon;
        const choix = etat.comparatifs[`${item.id}.${comparatif.id}`]?.choix;
        const retenue = variante(comparatif, choix?.variante);
        lignes.push(`## ${item.titre}`, '', `- Références · ${item.references.map((ref) => `${ref} (${reference(ref, item.id).statut})`).join(', ')}`);
        if (comparatif === frisesPC) lignes.push('- Préférence validée par le responsable · Proposition C6 avec les réglages du registre.');
        if (retenue) {
            lignes.push(`- Comparatif · ${comparatif.titre}`, `- Choix provisoire · ${retenue.titre}`,
                `- Contexte · ${libelleDimension(choix.dimension)}, thème ${choix.theme === 'dark' ? 'sombre' : 'clair'}, ${choix.disposition === 'cote-a-cote' ? 'côte à côte' : 'bascule'}`);
        } else {
            lignes.push('- Aucune préférence consignée.');
        }
        if (comparatif === frisesPC) {
            lignes.push(`- Dernier scénario · ${scenarios[etat.frises.scenario]} · ${libelleDimension(etat.frises.dimension)} px CSS · thème ${etat.theme === 'dark' ? 'sombre' : 'clair'}`,
                '', '| Arbitrage | Réglages de la proposition C6 | Préférence provisoire |', '|---|---|---|');
            for (const {id, titre, champs: definitions} of arbitrages) {
                const reglages = definitions.map(({cle: nom, titre: libelle, options}) => {
                    const valeur = etat.frises.valeurs[nom];
                    return `${libelle} ${options ? options[valeur] : `${valeur} px`}`;
                });
                lignes.push(`| ${id} · ${titre} | ${reglages.join(' · ')} | ${avisPossibles[etat.frises.avis[id]] ?? 'À arbitrer'} |`);
            }
        }
        lignes.push('');
    }
    return lignes.join('\n');
}

function exporter() {
    const url = URL.createObjectURL(new Blob([synthese()], {type: 'text/markdown;charset=utf-8'}));
    const lien = document.createElement('a');
    lien.href = url;
    lien.download = 'dispo-c6-choix-provisoires.md';
    document.body.append(lien);
    lien.click();
    lien.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    saisir('annonce').textContent = 'Synthèse des choix provisoires préparée.';
}

construireNavigation();
construireReglages();
for (const cadre of cadres.querySelectorAll('iframe')) cadre.addEventListener('load', () => transmettreReglages(cadre));
saisir('atelier').hidden = false;
champs.theme.disabled = false;
ouvrirEspace();
new ResizeObserver(disposerCadres).observe(cadres);
window.addEventListener('hashchange', ouvrirEspace);

for (const nom of ['theme', 'dimension', 'mode']) {
    champs[nom].addEventListener('change', () => {
        const cible = nom === 'dimension' && estFrise() ? etat.frises : etat;
        cible[nom] = champs[nom].value;
        actualiser();
        memoriser();
    });
}

saisir('scenario').addEventListener('change', (evenement) => {
    etat.frises.scenario = evenement.target.value;
    actualiser();
    memoriser();
});

saisir('arbitrages-frises').addEventListener('input', (evenement) => {
    const {reglage, avis} = evenement.target.dataset;
    if (reglage && evenement.target.checkValidity()) {
        etat.frises.valeurs = lireValeurs({...etat.frises.valeurs, [reglage]: evenement.target.value});
        for (const cadre of cadres.querySelectorAll('iframe')) transmettreReglages(cadre);
    } else if (avis) {
        etat.frises.avis[avis] = evenement.target.value;
    } else return;
    memoriser();
});

saisir('proportions').addEventListener('change', (evenement) => {
    etat.frises.valeurs = {...etat.frises.valeurs, ...proportions[evenement.target.value].valeurs};
    evenement.target.value = '';
    actualiserReglages();
    actualiser();
    memoriser();
});

saisir('restaurer-frises').addEventListener('click', () => {
    etat.frises.valeurs = {...valeursReference};
    actualiserReglages();
    actualiser();
    memoriser();
    saisir('annonce').textContent = 'Réglages C6 validés restaurés.';
});

for (const cote of ['a', 'b']) {
    champs[cote].addEventListener('change', () => {
        selection[cote] = champs[cote].value;
        etat.visible = cote;
        etat.comparatifs[cleComparaison] = selection;
        actualiser();
        memoriser();
    });
}

for (const bouton of bascules) {
    bouton.addEventListener('click', () => {
        etat.visible = bouton.dataset.rendu;
        disposerCadres();
        memoriser();
    });
}

champs.choix.addEventListener('change', () => {
    selection.choix = champs.choix.value ? {
        variante: champs.choix.value,
        theme: etat.theme,
        dimension: dimensionActive(),
        disposition: cadres.dataset.disposition,
    } : undefined;
    etat.comparatifs[cleComparaison] = selection;
    memoriser();
    saisir('annonce').textContent = selection.choix ? 'Préférence provisoire mise à jour.' : 'Préférence retirée.';
});

saisir('exporter').addEventListener('click', exporter);
saisir('reinitialiser').addEventListener('click', () => {
    etat = defauts();
    memoriser();
    ouvrirEspace();
    saisir('annonce').textContent = 'Préférences et choix provisoires réinitialisés.';
});
