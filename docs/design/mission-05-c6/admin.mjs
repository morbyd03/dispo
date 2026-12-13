// Espace 04 · composants administratifs. Trois rendus :
// - actuel : reproduction statique des gabarits d'administration, avec les feuilles réelles ;
// - b08 : la galerie B08 originale, ouverte sur la page la plus proche du scénario ;
// - proposition : même balisage que l'actuel, plus la couche admin.css (G9, G11, G12, G10 validé).
// Le même balisage sert au PC et au mobile : les feuilles de l'application gèrent le responsive.
import {agents, centre, demande, etatsCompte, moi} from './admin-donnees.mjs';
import {lireValeurs, pagesB08, scenarios} from './admin-reglages.mjs';

const parametres = new URLSearchParams(location.search);
const variante = ['actuel', 'b08', 'proposition'].includes(parametres.get('style')) ? parametres.get('style') : 'actuel';
const scenario = Object.hasOwn(scenarios, parametres.get('scenario')) ? parametres.get('scenario') : 'gestion';
const sombre = parametres.get('theme') === 'dark';
const app = '../../../app/planning/static/planning/';
const racine = document.querySelector('#admin');
const proposition = variante === 'proposition';

// B08 : la galerie originale, sans modification ; seul son thème est aligné sur la galerie C6.
if (variante === 'b08') {
    try { localStorage.setItem('dispo-sexies-b:theme', JSON.stringify(sombre ? 'sombre' : 'clair')); } catch { /* thème système */ }
    location.replace(`../mission-04-sexies-b/index.html#${pagesB08[scenario]}`);
}

const icone = (nom) => `<svg class="dispo-icone" aria-hidden="true" focusable="false"><use href="${app}vendor/lucide/lucide.svg#${nom}"></use></svg>`;
const avatar = (taille) => `<img class="avatar-profil" src="${app}avatar.svg" width="${taille}" height="${taille}" alt="">`;
const grade = (nom) => `<span class="dispo-grade"><span>${nom}</span></span>`;
const etatCompte = (etat) => etat === 'desactive' ? '<span class="inactif">Désactivé</span>' : etatsCompte[etat];
const message = (ton, titre, texte) => `<div class="dispo-message dispo-ton-${ton}" role="${ton === 'erreur' ? 'alert' : 'status'}"><strong>${titre}</strong><div>${texte}</div></div>`;

// ---------------------------------------------------------------------------
// Coquille : base.html, _marque.html, _entete_navigation.html et barre mobile.
const familles = [
    ['Quotidien', [['Mes disponibilités', 'clock-3'], ['Planning de l’équipe', 'calendar-days']]],
    ['Centre', [['Annuaire', 'users'], ['Mon profil', 'user-round']]],
    ['Gestion', [['Demandes à traiter', 'clipboard-list'], ['Référentiels', 'notebook-tabs'], ['Fonctions et qualifications', 'layout-grid'],
        ['Habilitations', 'shield-check'], ['Journal des actions', 'history']]],
];
const actifs = {gestion: 'Annuaire', fiche: 'Mon profil', formulaire: 'Annuaire', demande: 'Demandes à traiter', confirmation: 'Mon profil', etats: ''};
const fils = {gestion: 'Annuaire', fiche: 'Mon profil', formulaire: 'Ajouter un agent', demande: 'Demandes à traiter', confirmation: 'Mon profil', etats: 'Planche d’états'};

function coquille(contenu) {
    const actif = actifs[scenario];
    const navigation = familles.map(([groupe, liens]) => `<section class="dispo-nav-groupe"><h2>${groupe}</h2><ul>${liens.map(([titre, nom]) =>
        `<li><a class="dispo-nav-lien" href="#" title="${titre}"${titre === actif ? ' aria-current="page"' : ''}>${icone(nom)}<span class="dispo-nav-texte">${titre}</span></a></li>`).join('')}</ul></section>`).join('');
    const marque = `<a class="dispo-marque" href="#" aria-label="diSPo · ${centre}"><img src="${app}logo_dispo.svg" width="40" height="40" alt=""><span class="dispo-marque-texte"><strong>diSPo</strong><small>${centre}</small></span></a>`;
    const mobile = [['Planning', 'calendar-days'], ['Mes dispos', 'clock-3'], ['Menu', 'menu']].map(([titre, nom]) =>
        `<a class="dispo-nav-lien" href="#" title="${titre}"${titre === 'Menu' ? ' aria-current="page"' : ''}>${icone(nom)}<span class="dispo-nav-texte">${titre}</span></a>`).join('');
    return `<a class="dispo-acces-contenu" href="#dispo-contenu">Aller au contenu</a><div class="dispo-layout"><aside class="dispo-sidebar">${marque}
        <nav id="dispo-rubriques" aria-label="Navigation principale">${navigation}</nav></aside>
        <div class="dispo-colonne"><header class="dispo-entete"><nav class="dispo-fil" aria-label="Fil d’Ariane"><span aria-current="page">${fils[scenario]}</span></nav>
        <div class="dispo-titre-mobile">${marque}</div>
        <button type="button" class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" aria-label="Menu personnel" title="Menu personnel">${icone('user-round')}</button></header>
        <div class="dispo-content" id="dispo-contenu" tabindex="-1">${contenu}</div></div></div>
        <nav class="dispo-barre-mobile" aria-label="Navigation mobile">${mobile}</nav>`;
}

// ---------------------------------------------------------------------------
// Écrans (classes des gabarits réels).
function gestion() {
    const tri = (libelle, actif) => `<th scope="col" class="colonne-triable"${actif ? ' aria-sort="ascending"' : ''}><a href="#" aria-label="${libelle} · Trier">${libelle}${actif ? ' <span aria-hidden="true">↑</span>' : ''}</a></th>`;
    const lignes = agents.map((agent) => `<tr id="agent-${agent.matricule}"${agent.matricule === '00042' ? ' class="c6-selection" aria-current="true"' : ''}>
        <td class="annuaire-photo">${avatar(48)}</td>
        <td class="annuaire-nom"><a href="#" class="annuaire-fiche">${agent.nom}<span class="annuaire-mobile"> ${agent.prenom}</span></a></td>
        <td class="annuaire-bureau"><a href="#" class="annuaire-fiche">${agent.prenom}</a></td>
        <td class="annuaire-matricule">${proposition
            // Proposition : libellé abrégé à l'écran, nom complet pour les lecteurs d'écran.
            ? '<span class="annuaire-mobile"><span aria-hidden="true">Mat. </span><span class="texte-accessible">Matricule </span></span>'
            : '<span class="annuaire-mobile">Matricule </span>'}${agent.matricule}</td>
        <td class="annuaire-grade">${grade(agent.grade)}</td>
        <td class="annuaire-fonctions${agent.fonctions.length ? '' : ' annuaire-bureau'}">${agent.fonctions.join(', ') || '—'}</td>
        <td class="annuaire-contact${agent.tel ? '' : ' annuaire-bureau'}">${agent.tel ? `<a href="tel:${agent.tel.replaceAll(' ', '')}">${icone('smartphone')}<span>${agent.tel}</span></a>` : '—'}</td>
        <td class="annuaire-contact"><a href="mailto:${agent.email}">${icone('mail')}<span>${agent.email}</span></a></td>
        <td class="annuaire-etat${agent.etat === 'actif' ? ' c6-etat-actif' : ''}">${etatCompte(agent.etat)}</td></tr>`).join('');
    // C6.2-E-O02 · proposition : commandes secondaires de la liste regroupées dans un menu « … » sur mobile.
    const options = proposition ? `<div class="c6-options-liste"><button type="button" class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone c6-options"
        aria-label="Options de l’annuaire" title="Options de l’annuaire" aria-expanded="false" aria-controls="c6-menu-liste" data-action="menu-liste">${icone('ellipsis')}</button>
        <ul class="dispo-surface c6-menu-liste" id="c6-menu-liste" aria-label="Options de l’annuaire" hidden>
        <li><button type="button" class="c6-entree" data-action="ajouter">${icone('plus')} Ajouter un agent</button></li>
        <li><button type="button" class="c6-entree" data-action="exporter">${icone('archive')} Exporter</button></li>
        <li class="c6-separateur" role="separator"></li>
        <li><button type="button" class="c6-entree" data-action="feuille-filtres">${icone('list-filter')} Filtres <span class="c6-compte">1 actif</span></button></li>
        <li><button type="button" class="c6-entree" data-action="feuille-tri">${icone('arrow-up-down')} Tri <span class="c6-compte">Nom, croissant</span></button></li>
        <li><button type="button" class="c6-entree" data-action="reinitialiser">${icone('refresh-cw')} Réinitialiser les filtres</button></li></ul></div>` : '';
    return `<main class="interface-agents annuaire">
        <header class="entete-interface-agents dispo-entete-creation"><h1>Annuaire</h1>${options}<div class="actions-interface-agents">
        <a href="#" class="dispo-bouton dispo-bouton-principal">${icone('plus')} Ajouter un agent</a>
        <a href="#" class="dispo-bouton">${icone('archive')} Exporter</a></div></header>
        <form class="recherche-annuaire" onsubmit="return false">
        <div class="recherche-annuaire-champ"><label class="texte-accessible" for="recherche">Rechercher un agent</label>
        <input type="search" id="recherche" name="recherche" placeholder="Nom, prénom ou matricule"></div>
        <details class="recherche-annuaire-filtres"><summary>Filtres <span>(1)</span></summary><div class="champs-interface-agents">
        <label><span class="texte-accessible">Grade</span><select><option>Tous les grades</option><option>Sergent</option></select></label>
        <label><span class="texte-accessible">Fonction</span><select><option>Toutes les fonctions</option><option>Conducteur</option></select></label>
        <label class="case-interface-agents"><input type="checkbox" checked> Désactivés inclus</label></div></details>
        <details class="recherche-annuaire-tri"><summary>Tri <span>· Nom</span></summary><div class="champs-interface-agents">
        <label>Trier par<select><option>Nom</option></select></label><label>Ordre<select><option>Croissant</option></select></label></div></details>
        <div class="dispo-criteres" aria-label="Filtres actifs"><span class="dispo-etiquette">Désactivés inclus</span></div>
        <a class="bouton-agents" href="#">Réinitialiser</a><button class="bouton-agents" type="submit">Filtrer</button></form>
        <p id="resultats-annuaire">${agents.length} résultats</p><p class="c6-annonce" role="status"></p>${proposition ? feuillesListe() : ''}
        <div class="conteneur-tableau-agents" data-mesure="tableau"><table class="tableau-agents annuaire-agents" aria-label="Agents de l’annuaire" aria-describedby="resultats-annuaire">
        <thead><tr><th scope="col">Photo</th>${tri('Nom', true)}${tri('Prénom')}${tri('Matricule')}${tri('Grade')}<th scope="col">Fonctions</th>
        <th scope="col">Téléphone</th><th scope="col">Adresse e-mail</th>${tri('État du compte')}</tr></thead><tbody>${lignes}</tbody></table></div></main>`;
}

// Filtres et tri ouverts depuis le menu « … » (mêmes champs que le formulaire de recherche).
function feuillesListe() {
    const feuille = (id, titre, champs) => `<dialog class="dispo-dialogue c6-feuille" id="${id}" aria-labelledby="${id}-titre"><div class="dispo-dialogue-entete"><h2 id="${id}-titre">${titre}</h2>
        <button type="button" class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" aria-label="Fermer" data-action="fermer-feuille">${icone('x')}</button></div>
        <div class="dispo-formulaire-vertical">${champs}<div class="dispo-actions"><button type="button" class="dispo-bouton dispo-bouton-principal" data-action="appliquer">Appliquer</button>
        <button type="button" class="dispo-bouton" data-action="fermer-feuille">Annuler</button></div></div></dialog>`;
    return feuille('c6-filtres', 'Filtres', `<div class="dispo-champ"><label for="f-grade">Grade</label><select id="f-grade"><option>Tous les grades</option><option>Sergent</option></select></div>
        <div class="dispo-champ"><label for="f-fonction">Fonction</label><select id="f-fonction"><option>Toutes les fonctions</option><option>Conducteur</option></select></div>
        <label class="c6-case"><input type="checkbox" checked> Désactivés inclus</label>`)
        + feuille('c6-tri', 'Tri', `<div class="dispo-champ"><label for="t-critere">Trier par</label><select id="t-critere"><option>Nom</option><option>Matricule</option><option>Grade</option></select></div>
        <div class="dispo-champ"><label for="t-ordre">Ordre</label><select id="t-ordre"><option>Croissant</option><option>Décroissant</option></select></div>`);
}

function fiche() {
    const rubriques = {identite: 'Identité', fonctions: 'Fonctions', qualifications: 'Qualifications', 'compte-securite': 'Compte et sécurité'};
    const crayon = proposition
        ? `<details class="dispo-actions-secondaires c6-crayon"><summary class="crayon-fiche" aria-label="Modifier l’identité" title="Modifier l’identité">${icone('pencil')}</summary>
            <div class="dispo-surface c6-menu-crayon"><a href="#" class="dispo-bouton dispo-bouton-neutre">Téléphone</a>
            <a href="#compte-securite" class="dispo-bouton dispo-bouton-neutre" data-action="email">Adresse e-mail</a></div></details>`
        : `<a class="crayon-fiche" href="#" aria-label="Modifier l’identité" title="Modifier l’identité">${icone('pencil')}</a>`;
    const contenus = {
        identite: `<div class="fiche-entete-identite"><h2 class="fiche-titre-rubrique">Identité</h2>${crayon}</div>
            <dl class="identite-fiche"><div><dt>Nom</dt><dd>${moi.nom}</dd></div><div><dt>Prénom</dt><dd>${moi.prenom}</dd></div>
            <div><dt>Matricule</dt><dd>${moi.matricule}</dd></div><div><dt>Téléphone</dt><dd><a href="#">${moi.tel}</a></dd></div>
            <div><dt>Adresse e-mail</dt><dd><a href="#">${moi.email}</a></dd></div></dl>`,
        fonctions: `<h2 class="fiche-titre-rubrique">Fonctions</h2><ul><li>Chef de centre</li><li>Chef d’agrès</li></ul>`,
        qualifications: `<h2 class="fiche-titre-rubrique">Qualifications</h2><table class="c6-tableau"><thead><tr><th scope="col">Qualification</th><th scope="col">Échéance</th><th scope="col">État</th></tr></thead><tbody>
            <tr><td>Secours à personne</td><td>30 juin 2027</td><td><span class="dispo-etiquette dispo-ton-succes">Valide</span></td></tr>
            <tr><td>Secours routier</td><td>15 janvier 2027</td><td><span class="dispo-etiquette dispo-ton-alerte">Échéance proche</span></td></tr>
            <tr><td>Conduite tout-terrain</td><td>2 novembre 2026</td><td><span class="dispo-etiquette dispo-ton-erreur">Expirée</span></td></tr></tbody></table>`,
        'compte-securite': `<h2 class="fiche-titre-rubrique">Compte et sécurité</h2><div class="fiche-actions">
            <details class="fiche-action-compte" name="securite-personnelle" data-email><summary class="fiche-action"><span>Adresse e-mail<small>${moi.email}</small></span>
            <span class="fiche-action-commande">Modifier <span class="fiche-chevron" aria-hidden="true">›</span></span></summary>
            <div class="fiche-formulaire-compte"><h3>Modifier l’adresse e-mail</h3><p>Un code de vérification est envoyé à la nouvelle adresse.</p>
            <form class="dispo-formulaire-vertical" onsubmit="return false"><div class="dispo-champ"><label for="nouvelle-adresse">Nouvelle adresse e-mail <span class="dispo-aide">(obligatoire)</span></label>
            <input type="email" id="nouvelle-adresse" autocomplete="off"></div><div class="dispo-champ"><label for="mot-de-passe">Mot de passe actuel <span class="dispo-aide">(obligatoire)</span></label>
            <input type="password" id="mot-de-passe" autocomplete="off"></div><div class="dispo-actions"><button class="bouton-agents bouton-agents-principal" type="submit">Envoyer le code</button>
            <button class="bouton-agents" type="button" data-action="fermer-email">Annuler</button></div></form></div></details>
            <details class="fiche-action-compte" name="securite-personnelle"><summary class="fiche-action"><span>Mot de passe<small>Modifié le 3 novembre 2026</small></span>
            <span class="fiche-action-commande">Modifier <span class="fiche-chevron" aria-hidden="true">›</span></span></summary><div class="fiche-formulaire-compte"><p>Formulaire existant, non reproduit.</p></div></details></div>
            <div class="fiche-action-sensible"><p>Supprimer la photo du profil retire l’image de l’annuaire.</p><button class="bouton-agents bouton-agents-danger" type="button" data-action="confirmer">${icone('trash-2')} Supprimer la photo</button></div>`,
    };
    const actif = etat.rubrique;
    return `<main class="interface-agents profil-container fiche-agent" data-fiche data-mode="${bureau() ? 'onglets' : 'accordeons'}">
        <header class="profil-card entete-fiche-agent">${avatar(80)}<div class="identite-entete"><p class="libelle-profil">Mon profil</p>
        <h1 class="nom-fiche-agent">${moi.prenom} ${moi.nom}</h1><div class="profil-actions">${grade(moi.grade)}<span>Actif</span></div></div></header>
        <nav class="fiche-onglets" aria-label="Rubriques de la fiche"${bureau() ? '' : ' hidden'}>${Object.entries(rubriques).map(([cle, titre]) =>
            `<a id="onglet-${cle}" href="#${cle}" data-onglet="${cle}" aria-selected="${cle === actif}">${titre}</a>`).join('')}</nav>
        <div class="fiche-rubriques">${Object.entries(rubriques).map(([cle, titre]) =>
            `<details id="${cle}" class="profil-card fiche-rubrique"${cle === actif || !bureau() && cle === 'identite' ? ' open' : ''}${bureau() && cle !== actif ? ' hidden' : ''}>
            <summary>${titre}</summary><div class="fiche-panneau" id="panneau-${cle}">${contenus[cle]}</div></details>`).join('')}</div></main>`;
}

function formulaire() {
    const champ = (id, libelle, entree, {obligatoire, erreur, aide} = {}) => `<div class="dispo-champ"><label for="${id}">${libelle}${obligatoire ? ' <span class="dispo-aide">(obligatoire)</span>' : ''}</label>
        ${entree.replace('<input', `<input id="${id}"${erreur ? ` aria-invalid="true" aria-describedby="${id}-erreur"` : aide ? ` aria-describedby="${id}-aide"` : ''}`).replace('<select', `<select id="${id}"`)}
        ${aide ? `<span class="dispo-aide" id="${id}-aide">${aide}</span>` : ''}${erreur ? `<ul class="errorlist" id="${id}-erreur"><li>${erreur}</li></ul>` : ''}</div>`;
    return `<main class="dispo-page dispo-formulaire interface-agents"><h1>Ajouter un agent</h1>
        ${message('erreur', 'Erreur', 'Le formulaire contient 2 erreurs. <a href="#matricule">Matricule</a> · <a href="#courriel">Adresse e-mail</a>')}
        <form class="dispo-formulaire-vertical" onsubmit="return false" novalidate>
        <fieldset class="dispo-groupe-champs"><legend>Identité</legend>
        ${champ('matricule', 'Matricule', '<input type="text" value="00042" inputmode="numeric">', {obligatoire: true, erreur: 'Ce matricule est déjà attribué à MARTIN Léa.'})}
        ${champ('nom', 'Nom', '<input type="text" value="DURAND">', {obligatoire: true})}
        ${champ('prenom', 'Prénom', '<input type="text" value="Jules">', {obligatoire: true})}</fieldset>
        <fieldset class="dispo-groupe-champs"><legend>Coordonnées</legend>
        ${champ('courriel', 'Adresse e-mail', '<input type="email" value="jules.durand@">', {obligatoire: true, erreur: 'Saisissez une adresse e-mail valide.'})}
        ${champ('telephone', 'Téléphone', '<input type="tel">', {aide: 'Facultatif. Visible dans l’annuaire selon les réglages du centre.'})}</fieldset>
        <fieldset class="dispo-groupe-champs"><legend>Affectation</legend>
        ${champ('grade', 'Grade', '<select><option>Sapeur</option><option>Caporal</option><option>Sergent</option></select>')}
        ${champ('centre', 'Centre', `<select disabled><option>${centre}</option></select>`, {aide: 'Une instance représente un seul centre.'})}
        <fieldset class="c6-choix"><legend>Invitation</legend><label><input type="radio" name="invitation" checked> Envoyer l’invitation maintenant</label>
        <label><input type="radio" name="invitation"> Envoyer plus tard</label></fieldset>
        <label class="c6-case"><input type="checkbox" checked> Agent mobilisable</label></fieldset>
        <div class="dispo-actions"><button class="dispo-bouton dispo-bouton-principal" type="submit">Enregistrer l’agent</button><a class="dispo-bouton" href="#">Annuler</a></div>
        </form></main>`;
}

function traitement(element, index) {
    const refus = index === 1;
    return `<fieldset class="fiche-groupe demande-element"><legend>${element.reference} · ${element.operation}</legend>
        <div class="c6-choix" role="radiogroup" aria-label="Décision"><label><input type="radio" name="decision-${index}"${refus ? '' : ' checked'}> Accepter</label>
        <label><input type="radio" name="decision-${index}"${refus ? ' checked' : ''}> Refuser</label></div>
        ${refus ? `<div class="dispo-champ"><label for="motif-${index}">Motif du refus <span class="dispo-aide">(obligatoire)</span></label>
        <textarea id="motif-${index}" aria-invalid="true" aria-describedby="motif-${index}-erreur"></textarea><ul class="errorlist" id="motif-${index}-erreur"><li>Indiquez le motif du refus.</li></ul></div>` : ''}</fieldset>`;
}
function demandeTraitement() {
    const elements = demande.elements.map((element) => `<section class="fiche-groupe demande-element"><h4>${element.reference} · ${element.operation}</h4>
        <dl class="profil-comparaison"><div><dt>Situation officielle au dépôt</dt><dd>${element.officielle}</dd></div><div><dt>Situation demandée</dt><dd>${element.proposee}</dd></div></dl>
        ${element.blocage ? message('alerte', 'Avertissement', `Acceptation impossible. ${element.blocage}`) : ''}</section>`).join('');
    return `<main class="interface-agents"><header class="entete-interface-agents"><h1>Demandes à traiter</h1></header>
        ${message('info', 'Information', '2 demandes en attente · 1 demande clôturée cette semaine.')}
        <article class="profil-card c6-demande"><header class="c6-demande-entete"><div><h2>${demande.agent.nom} ${demande.agent.prenom} · ${demande.agent.matricule}</h2>
        <p class="dispo-texte-secondaire">${demande.numero} · déposée le ${demande.depot}</p></div><span class="etat-demande etat-demande-attente dispo-etiquette">En attente</span></header>
        ${elements}<p><strong>Commentaire de l’agent</strong><br>${demande.commentaire}</p>
        <details class="fiche-groupe" open><summary>Préparer une décision</summary><form class="fiche-edition champs-fiche dispo-formulaire-vertical" onsubmit="return false">
        ${message('erreur', 'Erreur', 'La décision n’est pas enregistrée : un motif de refus manque.')}
        <fieldset class="demande-actions-collectives"><legend>Décisions pour le dossier entier</legend><div class="profil-actions">
        <button class="dispo-bouton dispo-bouton-positif" type="button">Tout accepter</button><button class="dispo-bouton dispo-bouton-danger" type="button">Tout refuser</button></div></fieldset>
        ${demande.elements.map(traitement).join('')}
        <div class="dispo-champ"><label for="commentaire">Commentaire du responsable</label><textarea id="commentaire"></textarea></div>
        <div class="dispo-actions"><button class="dispo-bouton dispo-bouton-principal" type="submit">Enregistrer la décision</button><a class="dispo-bouton" href="#">Annuler</a></div></form></details></article></main>`;
}

function dialogue() {
    return `<dialog class="dispo-dialogue" id="c6-confirmation" aria-labelledby="c6-confirmation-titre" aria-describedby="c6-confirmation-texte">
        <div class="dispo-dialogue-entete"><h2 id="c6-confirmation-titre">Supprimer la photo ?</h2>
        <button type="button" class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone" aria-label="Fermer" data-action="annuler">${icone('x')}</button></div>
        <p id="c6-confirmation-texte">La photo de ${moi.prenom} ${moi.nom} sera retirée de l’annuaire et de la fiche. Cette action est définitive.</p>
        <div class="dispo-actions"><button type="button" class="dispo-bouton" data-action="annuler" autofocus>Annuler</button>
        <button type="button" class="dispo-bouton dispo-bouton-danger" data-action="supprimer">${icone('trash-2')} Confirmer la suppression</button></div></dialog>`;
}

function planche() {
    const boutons = (etatClasse, desactive) => `<div class="dispo-actions">
        <button class="dispo-bouton dispo-bouton-principal ${etatClasse}"${desactive}>Enregistrer</button>
        <button class="dispo-bouton ${etatClasse}"${desactive}>Annuler</button>
        <button class="dispo-bouton ${etatClasse}"${desactive}>${icone('archive')} Exporter</button>
        <button class="dispo-bouton dispo-bouton-positif ${etatClasse}"${desactive}>Accepter</button>
        <button class="dispo-bouton dispo-bouton-danger ${etatClasse}"${desactive}>${icone('trash-2')} Supprimer</button>
        <button class="dispo-bouton dispo-bouton-neutre dispo-bouton-icone ${etatClasse}" aria-label="Modifier"${desactive}>${icone('pencil')}</button></div>`;
    const ligne = (agent, classe, coche) => `<tr class="${classe}"${coche ? ' aria-selected="true"' : ''}><td><input type="checkbox" aria-label="Sélectionner ${agent.nom} ${agent.prenom}"${coche ? ' checked' : ''}${classe.includes('c6-focus') ? ' class="c6-focus"' : ''}></td>
        <td>${agent.nom} ${agent.prenom}</td><td>${agent.matricule}</td><td>${grade(agent.grade)}</td><td>${etatCompte(agent.etat)}</td></tr>`;
    return `<main class="dispo-page interface-agents c6-planche"><h1>Planche d’états</h1>
        <p>Titre de page, titre de section, texte courant et informations secondaires dans la taille retenue.</p>
        <section><h2>Typographie</h2><p>Texte courant · disponibilités déclarées pour la semaine 51.</p><p class="dispo-texte-secondaire">Information secondaire · mis à jour le 16 décembre 2026.</p>
        <div class="dispo-champ"><label for="p-libelle">Libellé de champ <span class="dispo-aide">(obligatoire)</span></label><input id="p-libelle" type="text" aria-describedby="p-aide"><span class="dispo-aide" id="p-aide">Texte d’aide.</span></div></section>
        <section><h2>Commandes</h2><h3>Repos</h3>${boutons('', '')}<h3>Survol (simulé)</h3>${boutons('c6-survol', '')}<h3>Focus clavier (simulé)</h3>${boutons('c6-focus', '')}<h3>Désactivé</h3>${boutons('', ' disabled')}</section>
        <section><h2>Champs</h2><div class="c6-grille-champs">
        <div class="dispo-champ"><label for="p-repos">Repos</label><input id="p-repos" type="text" value="00042"></div>
        <div class="dispo-champ"><label for="p-focus">Focus</label><input id="p-focus" class="c6-focus" type="text" value="00042"></div>
        <div class="dispo-champ"><label for="p-erreur">Erreur</label><input id="p-erreur" type="text" value="0042" aria-invalid="true" aria-describedby="p-erreur-texte"><ul class="errorlist" id="p-erreur-texte"><li>Le matricule comporte 5 chiffres.</li></ul></div>
        <div class="dispo-champ"><label for="p-lecture">Lecture seule</label><input id="p-lecture" type="text" value="00042" readonly></div>
        <div class="dispo-champ"><label for="p-liste">Liste</label><select id="p-liste"><option>Sergent</option></select></div>
        <div class="dispo-champ"><label for="p-inactif">Désactivé</label><select id="p-inactif" disabled><option>${centre}</option></select></div>
        <fieldset class="c6-choix"><legend>Choix</legend><label><input type="radio" name="p-radio" checked> Accepter</label><label><input type="radio" name="p-radio"> Refuser</label></fieldset>
        <label class="c6-case"><input type="checkbox" checked> Agent mobilisable</label></div></section>
        <section><h2>Onglets</h2><nav class="fiche-onglets" aria-label="Exemple d’onglets"><a href="#" aria-selected="true">Identité</a><a href="#" aria-selected="false">Fonctions</a>
        <a href="#" aria-selected="false" class="c6-survol">Qualifications (survol)</a><a href="#" aria-selected="false" class="c6-focus">Compte (focus)</a></nav></section>
        <section><h2>Badges et messages</h2><p class="dispo-actions"><span class="dispo-etiquette dispo-ton-succes">Valide</span><span class="dispo-etiquette dispo-ton-alerte">Échéance proche</span>
        <span class="dispo-etiquette dispo-ton-erreur">Expirée</span><span class="dispo-etiquette dispo-ton-info">En attente</span><span class="dispo-etiquette">Archivée</span></p>
        ${message('info', 'Information', 'Les modifications seront visibles dans l’annuaire.')}${message('succes', 'Succès', 'L’agent a été enregistré.')}
        ${message('alerte', 'Avertissement', 'La qualification Secours routier arrive à échéance le 15 janvier 2027.')}${message('erreur', 'Erreur', 'Le matricule est déjà attribué.')}</section>
        <section><h2>Sélection individuelle et collective</h2><p class="c6-barre-selection" role="status"><strong>2 agents sélectionnés</strong>
        <button class="dispo-bouton" type="button">Attribuer une qualification</button><button class="dispo-bouton dispo-bouton-neutre" type="button">Tout désélectionner</button></p>
        <div class="conteneur-tableau-agents"><table class="tableau-agents c6-tableau-selection" aria-label="Sélection d’agents"><thead><tr><th scope="col"><input type="checkbox" aria-label="Tout sélectionner" class="c6-partiel"></th>
        <th scope="col">Agent</th><th scope="col">Matricule</th><th scope="col">Grade</th><th scope="col">Compte</th></tr></thead><tbody>
        ${ligne(agents[1], 'c6-selection', true)}${ligne(agents[2], 'c6-selection', true)}${ligne(agents[3], 'c6-survol', false)}${ligne(agents[4], 'c6-focus-ligne', false)}${ligne(agents[6], '', false)}
        </tbody></table></div><p class="dispo-texte-secondaire">Lignes 1 et 2 sélectionnées · ligne 3 survolée · ligne 4 avec le focus clavier.</p></section></main>`;
}

// ---------------------------------------------------------------------------
// Rendu et interactions (les mêmes dans l'actuel et la proposition, sauf le crayon C6-O05).
const etat = {rubrique: scenario === 'confirmation' ? 'compte-securite' : 'identite'};
const bureau = () => matchMedia('(min-width: 801px)').matches;
const ecrans = {gestion, fiche, formulaire, demande: demandeTraitement, confirmation: fiche, etats: planche};

function rendre(focus) {
    racine.innerHTML = coquille(ecrans[scenario]()) + (scenario === 'fiche' || scenario === 'confirmation' ? dialogue() : '');
    racine.querySelector('.c6-partiel')?.setAttribute('aria-checked', 'mixed');
    if (racine.querySelector('.c6-partiel')) racine.querySelector('.c6-partiel').indeterminate = true;
    if (focus) document.querySelector(focus)?.focus();
}

function basculerMenu(ouvert, sansFocus = false) {
    const menu = document.querySelector('#c6-menu-liste');
    const bouton = document.querySelector('.c6-options');
    menu.hidden = !ouvert;
    bouton.setAttribute('aria-expanded', String(ouvert));
    if (ouvert) menu.querySelector('button').focus();
    else if (!sansFocus) bouton.focus();
}
function annoncer(texte) {
    const zone = document.querySelector('.c6-annonce');
    if (zone) zone.textContent = texte;
}
// Fermer une feuille de filtres ou de tri rend le focus au bouton « … ».
document.addEventListener('close', (evenement) => {
    if (evenement.target.matches?.('.c6-feuille')) document.querySelector('.c6-options')?.focus();
}, true);

function ouvrirDialogue(declencheur) {
    const fenetre = document.querySelector('#c6-confirmation');
    fenetre.showModal();
    fenetre.addEventListener('close', () => (declencheur ?? document.querySelector('[data-action="confirmer"]'))?.focus(), {once: true});
}

function activer() {
    document.addEventListener('click', (evenement) => {
        const onglet = evenement.target.closest('[data-onglet]');
        if (onglet) {
            evenement.preventDefault();
            etat.rubrique = onglet.dataset.onglet;
            rendre(`[data-onglet="${etat.rubrique}"]`);
            return;
        }
        const action = evenement.target.closest('[data-action]')?.dataset.action;
        const menu = document.querySelector('#c6-menu-liste');
        if (menu && !menu.hidden && !evenement.target.closest('.c6-options-liste')) basculerMenu(false);
        if (action === 'menu-liste') {
            basculerMenu(menu.hidden);
        } else if (['ajouter', 'exporter', 'reinitialiser', 'feuille-filtres', 'feuille-tri'].includes(action)) {
            basculerMenu(false, action.startsWith('feuille'));
            if (action === 'feuille-filtres') document.querySelector('#c6-filtres').showModal();
            else if (action === 'feuille-tri') document.querySelector('#c6-tri').showModal();
            else if (action === 'reinitialiser') { document.querySelector('.dispo-criteres').hidden = true; annoncer('Filtres réinitialisés.'); }
            else annoncer(action === 'ajouter' ? 'Simulation · ouverture du formulaire d’ajout.' : 'Simulation · export des agents.');
        } else if (action === 'fermer-feuille' || action === 'appliquer') {
            evenement.target.closest('dialog').close();
            if (action === 'appliquer') annoncer('Critères appliqués (simulation).');
        } else if (action === 'email') {
            // C6-O05 : le crayon de l'identité ouvre le formulaire existant de Compte et sécurité.
            evenement.preventDefault();
            etat.rubrique = 'compte-securite';
            rendre();
            const details = document.querySelector('#compte-securite');
            details.open = true;
            document.querySelector('[data-email]').open = true;
            document.querySelector('#nouvelle-adresse').focus();
        } else if (action === 'fermer-email') {
            document.querySelector('[data-email]').open = false;
            document.querySelector('[data-email] summary').focus();
        } else if (action === 'confirmer') {
            ouvrirDialogue(evenement.target.closest('button'));
        } else if (action === 'annuler' || action === 'supprimer') {
            document.querySelector('#c6-confirmation').close();
        } else if (evenement.target.closest('a[href="#"], a[href^="tel:"], a[href^="mailto:"]')) {
            evenement.preventDefault();
        }
    });
    document.addEventListener('keydown', (evenement) => {
        if (evenement.key === 'Escape' && document.querySelector('#c6-menu-liste:not([hidden])')) basculerMenu(false);
        const crayon = evenement.target.closest?.('.c6-crayon');
        if (evenement.key === 'Escape' && crayon?.open) {
            crayon.open = false;
            crayon.querySelector('summary').focus();
        }
    });
    let mode = bureau();
    matchMedia('(min-width: 801px)').addEventListener('change', () => {
        if (mode === bureau()) return;
        mode = bureau();
        rendre();
    });
}

function appliquer(valeurs) {
    Object.assign(document.documentElement.dataset, valeurs);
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

if (variante !== 'b08') {
    document.documentElement.dataset.theme = sombre ? 'dark' : 'light';
    document.documentElement.dataset.variante = variante;
    document.documentElement.dataset.scenario = scenario;
    const feuilles = ['theme.css', 'navigation.css', 'composants.css', 'gestion_agents.css', 'annuaire.css', 'fiche_agent.css', 'profil.css']
        .map((nom) => `${app}css/${nom}`);
    let signalerPret = () => {};
    const pret = new Promise((ok) => { signalerPret = ok; setTimeout(ok, 1200); });
    if (proposition) {
        appliquer(lireValeurs());
        window.addEventListener('message', (evenement) => {
            if (evenement.origin !== location.origin || evenement.data?.type !== 'reglages-admin') return;
            appliquer(lireValeurs(evenement.data.valeurs));
            signalerPret();
        });
    }
    charger([...feuilles, 'admin.css']).then(async () => {
        document.body.className = 'dispo-authentifie dispo-avec-barre';
        rendre();
        activer();
        if (proposition && parent !== window) await pret;
        document.body.hidden = false;
        if (scenario === 'confirmation') requestAnimationFrame(() => ouvrirDialogue());
    }).catch((erreur) => {
        document.body.hidden = false;
        racine.textContent = erreur.message;
    });
}
