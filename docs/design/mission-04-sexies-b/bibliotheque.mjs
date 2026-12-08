import {JOUR, aujourd, moi} from './donnees.mjs';
import {ouvrirDeclaration} from './declaration.mjs';
import {$, $$, alerteChamp, bouton, champ, confirmation, droit, echapper, effacerErreurs, etat,
  icone, lien, message, ouvrirDialogue, titre, toast, vide} from './interface.mjs';

const sections = [
  ['identite', 'Identité'], ['navigation', 'Navigation'], ['actions', 'Boutons'], ['formulaires', 'Formulaires'],
  ['listes', 'Listes et matrices'], ['etats', 'États et messages'], ['recherche', 'Recherche et préférences'],
  ['temps', 'Calendriers et sélecteurs'],
];
const bloc = (id, contenu) => `<section class="card stack library-card" id="composant-${id}"><h2>${sections.find(s => s[0] === id)[1]}</h2>${contenu}</section>`;
function palette() {
  const couleurs = [['Rouge identité', '#c52e3e'], ['Anthracite', '#252b34'], ['Fond clair', '#f4f5f7'],
    ['Surface claire', '#ffffff'], ['Fond sombre', '#181c22'], ['Accent sombre', '#fb7180']];
  return `<div class="swatches">${couleurs.map(([nom, code]) => `<div class="swatch"><i style="background:${code}"></i>
    <strong>${nom}</strong><small>${code}</small></div>`).join('')}</div>
    <p>Inter · texte courant 14 px · titre principal 24 px</p>`;
}

function etatsInteraction() {
  return `<div class="actions">${bouton('Liste vide', 'demo-vide')}${bouton('Aucun résultat', 'demo-aucun')}
    ${bouton('Chargement', 'demo-chargement')}${bouton('Conflit de données', 'demo-conflit', 'secondaire', 'triangle-alert')}
    ${lien('Accès interdit', 'etat/403')}${lien('Page introuvable', 'etat/404')}${lien('Erreur serveur', 'etat/500')}
    ${lien('Connexion indisponible', 'etat/reseau')}</div><div id="demo-etat" aria-live="polite"></div>`;
}
export function bibliotheque(racine, contexte) {
  racine.innerHTML = `${titre('Bibliothèque de composants', 'Conventions validées · mission 04 sexies B')}
    <div class="stack"><nav class="library-nav" aria-label="Composants">${sections.map(([id, texte]) =>
    bouton(texte, 'composant/' + id, 'secondaire compact')).join('')}</nav>
    ${bloc('identite', palette())}
    ${bloc('navigation', `<div class="actions">${lien('Accueil', 'accueil', 'secondaire', 'house')}
      ${lien('Menu mobile', 'menu', 'secondaire', 'menu')}${bouton('Menu personnel', 'demo-compte', 'secondaire', 'user-round')}
      ${bouton('Notifications', 'demo-notifications', 'secondaire', 'bell')}</div>`)}
    ${bloc('actions', `<div class="actions">${bouton('Ajouter', 'demo-ajouter', 'primaire', 'plus')}
      ${bouton('Modifier', 'demo-modifier', 'secondaire', 'pencil')}
      ${bouton('Accepter', 'demo-accepter', 'positive', 'check')}
      ${bouton('Supprimer', 'demo-supprimer', 'danger', 'trash-2')}
      ${bouton('Annuler', 'demo-annuler', 'neutre', 'x')}
      <button type="button" class="btn" disabled>Indisponible</button></div><div id="demo-actions" aria-live="polite"></div>`)}
    ${bloc('formulaires', `<div class="actions">${bouton('Panneau intégré', 'demo-integre', 'secondaire', 'pencil')}
      ${bouton('Panneau latéral', 'demo-lateral', 'secondaire', 'panel-left-open')}
      ${droit('importer') ? lien('Importer un CSV', 'import', 'secondaire', 'file-up') : bouton('Page dédiée', 'demo-page', 'secondaire', 'file-up')}
      ${bouton('Déclarer', 'demo-declarer', 'primaire', 'plus')}</div><div id="formulaire-demo" hidden></div>`)}
    ${bloc('listes', `<div class="actions">${lien('Annuaire', 'annuaire', 'secondaire', 'users')}
      ${droit('agents-lecture') ? lien('Gestion des agents', 'agents', 'secondaire', 'users') : ''}
      ${droit('qualifications') ? lien('Matrices', 'matrices', 'secondaire', 'layout-grid') : bouton('Ouvrir en référent', 'demo-matrice', 'secondaire', 'layout-grid')}
      ${droit('journal') ? lien('Journal des actions', 'journal', 'secondaire', 'history') : ''}</div>`)}
    ${bloc('etats', `<div class="grid-2">${message('succes', 'Modification enregistrée')}${message('info', 'Information')}
      ${message('attention', 'Modifications préparées')}${message('erreur', 'Enregistrement interrompu')}</div>${etatsInteraction()}`)}
    ${bloc('recherche', `<div class="actions">${lien('Rechercher dans l’annuaire', 'annuaire', 'secondaire', 'search')}
      ${lien('Préférences de la galerie', 'reglages', 'secondaire', 'sliders-horizontal')}</div>`)}
    ${bloc('temps', `<div class="actions">${lien('Calendrier personnel', 'dispos', 'secondaire', 'clock-3')}
      ${lien('Planning général', 'planning', 'secondaire', 'calendar-days')}
      ${bouton('Tester un recouvrement', 'demo-recouvrement', 'secondaire', 'layers')}
      ${bouton('Saisir une plage de nuit', 'demo-nuit', 'secondaire', 'moon')}</div>`)}
    </div>`;
  const sortie = $('#demo-actions', racine);
  const etatDemo = $('#demo-etat', racine);
  const zone = $('#formulaire-demo', racine);
  function formulaire(parent, option = {}) {
    parent.hidden = false;
    parent.innerHTML = `<form class="stack ${option.integre ? 'surface-inset' : ''}" novalidate><h3>${option.titre || 'Modifier une fonction'}</h3>
      ${champ('exemple-libelle', 'Libellé', '<input id="exemple-libelle" required>', true)}
      ${champ('exemple-code', 'Code de référence', '<input id="exemple-code" value="EX-01" readonly>')}
      <div class="actions"><button type="button" class="btn secondaire" data-annuler>Annuler</button>
      <button type="submit" class="btn primaire">Enregistrer</button></div></form>`;
    const input = $('#exemple-libelle', parent);
    $('[data-annuler]', parent).onclick = () => {
      if (option.annuler) option.annuler();
      else if (input.value) confirmation('Abandonner la saisie ?', 'Le libellé saisi sera effacé.', 'Abandonner', () => { parent.hidden = true; });
      else parent.hidden = true;
    };
    $('form', parent).onsubmit = evenement => {
      evenement.preventDefault();
      effacerErreurs(evenement.currentTarget);
      if (!input.value.trim()) {
        alerteChamp(input, 'Saisissez un libellé.');
        input.focus();
        return;
      }
      sortie.innerHTML = message('succes', 'Libellé enregistré', echapper(input.value.trim()));
      input.value = '';
      if (option.fermer) option.fermer();
      else parent.hidden = true;
      toast('Libellé enregistré.');
    };
    input.focus({preventScroll: !option.integre});
  }
  const manuels = {
    'demo-compte': contexte.compte,
    'demo-notifications': contexte.notifications,
    'demo-ajouter': () => {
      const modale = ouvrirDialogue('Ajouter une fonction', '<div data-exemple-form></div>');
      formulaire($('[data-exemple-form]', modale), {titre: 'Nouvelle fonction', annuler: () => modale.close(), fermer: () => modale.close()});
    },
    'demo-modifier': () => {
      formulaire(zone, {integre: true});
      $('#exemple-libelle', zone).value = 'Référent';
    },
    'demo-accepter': () => confirmation('Accepter l’exemple ?', 'La demande fictive sera marquée comme acceptée.', 'Accepter', () => {
      sortie.innerHTML = message('succes', 'Demande acceptée');
      toast('Demande acceptée.');
    }, 'positive'),
    'demo-supprimer': () => confirmation('Supprimer l’élément ?', 'Cet élément appartient uniquement à la galerie.', 'Supprimer', () => {
      sortie.innerHTML = message('succes', 'Élément supprimé');
      toast('Élément supprimé.');
    }),
    'demo-annuler': () => {
      zone.hidden = true;
      zone.replaceChildren();
      sortie.innerHTML = message('info', 'Exemple annulé');
    },
    'demo-integre': () => formulaire(zone, {integre: true}),
    'demo-lateral': () => {
      const modale = ouvrirDialogue('Modification simple', '<div data-exemple-form></div>', {
        classe: 'panneau', sale: () => Boolean($('#exemple-libelle', modale)?.value),
      });
      formulaire($('[data-exemple-form]', modale), {
        annuler: () => $('[data-fermer]', modale).click(), fermer: () => modale.close(),
      });
    },
    'demo-page': () => contexte.aller('exemple-complexe'),
    'demo-declarer': () => ouvrirDeclaration(),
    'demo-matrice': () => contexte.changerProfil('referent', 'matrices'),
    'demo-vide': () => { etatDemo.innerHTML = vide('Liste vide', 'Aucun élément n’a encore été ajouté.', 'clipboard-list'); },
    'demo-aucun': () => { etatDemo.innerHTML = vide('Aucun résultat', 'Modifiez vos critères de recherche.'); },
    'demo-chargement': () => {
      etatDemo.innerHTML = `<div class="message info" role="status">${icone('loader-circle', 'spinner')}
        <strong>Chargement</strong>${bouton('Terminer le chargement', 'demo-charge', 'secondaire compact')}</div>`;
      $('[data-action="demo-charge"]', etatDemo).focus();
    },
    'demo-charge': () => { etatDemo.innerHTML = message('succes', 'Chargement terminé'); },
    'demo-conflit': () => ouvrirDeclaration({id: moi, debut: (aujourd + 1) * JOUR + 720,
      fin: (aujourd + 1) * JOUR + 840, code: 'D1', conflit: true}),
    'demo-recouvrement': () => ouvrirDeclaration({id: moi, debut: (aujourd + 1) * JOUR + 720,
      fin: (aujourd + 1) * JOUR + 840, code: 'D1'}),
    'demo-nuit': () => ouvrirDeclaration({id: moi, debut: (aujourd + 1) * JOUR + 1080,
      fin: (aujourd + 2) * JOUR + 360, code: 'A2'}),
  };
  racine.onclick = evenement => {
    const commande = evenement.target.closest('[data-action]')?.dataset.action;
    if (!commande) return;
    if (commande.startsWith('composant/')) {
      const cible = $('#composant-' + commande.split('/')[1], racine);
      cible.tabIndex = -1;
      cible.scrollIntoView({block: 'start'});
      cible.focus({preventScroll: true});
      return;
    }
    manuels[commande]?.();
  };
}

export function exempleComplexe(racine, contexte) {
  racine.innerHTML = `${titre('Exemple de demande groupée')}<form class="card stack">
    <fieldset class="stack"><legend>Fonction</legend>${champ('multi-fonction', 'Fonction demandée', '<input id="multi-fonction" value="Conducteur" required>', true)}</fieldset>
    <fieldset class="stack"><legend>Qualification</legend>${champ('multi-qualif', 'Qualification demandée', '<input id="multi-qualif" value="Conduite" required>', true)}</fieldset>
    <div class="actions">${lien('Annuler', 'bibliotheque')}<button type="submit" class="btn primaire">Vérifier les modifications</button></div></form>`;
  contexte.garderSaisie(() => $('#multi-fonction', racine)?.value !== 'Conducteur' || $('#multi-qualif', racine)?.value !== 'Conduite');
  $('form', racine).onsubmit = evenement => {
    evenement.preventDefault();
    const fonction = $('#multi-fonction', racine).value.trim();
    const qualification = $('#multi-qualif', racine).value.trim();
    if (!fonction || !qualification) return;
    racine.innerHTML = `${titre('Vérifier les modifications')}<section class="card stack"><div class="comparison">
      <div><small>Avant</small><p>Fonction et qualification non attribuées.</p></div>
      <div><small>Après</small><p>${echapper(fonction)} · ${echapper(qualification)}</p></div></div>
      <div class="actions">${bouton('Corriger', 'corriger-demo')}${bouton('Envoyer la demande', 'envoyer-demo', 'primaire')}</div></section>`;
    $('[data-action="corriger-demo"]', racine).onclick = () => {
      exempleComplexe(racine, contexte);
      $('#multi-fonction', racine).value = fonction;
      $('#multi-qualif', racine).value = qualification;
      $('#multi-fonction', racine).focus();
    };
    $('[data-action="envoyer-demo"]', racine).onclick = evenement => {
      evenement.currentTarget.disabled = true;
      contexte.garderSaisie(null);
      const prochainId = Math.max(...etat.demandes.map(item => item.id)) + 1;
      etat.demandes.push({id: prochainId, agent: moi, type: 'Fonction', avant: 'Non attribuée',
        apres: fonction + ' · qualification ' + qualification, etat: 'En attente', date: aujourd});
      contexte.aller('demandes');
      toast('Demande fictive envoyée.');
    };
  };
}
