# Livraison mission 05 · lot E, EB — Parcours « Copie dates »

Réalisé le 27 décembre 2026 sur `fonctionnalite/lot-e`, après le commit
de EA (`3a33969`, CI « Tests Dispo » réussie).

**EB est clos** : commit `98ad39a`, CI « Tests Dispo » réussie. La revue visuelle des captures a été validée par le
responsable du projet le 27 décembre 2026. Le commit et le push sur
`fonctionnalite/lot-e` sont autorisés. Aucune recette humaine
intermédiaire n’est nécessaire ; la recette humaine sera commune à EB et
EC, sur le parcours de copie complet. Conformément à la méthode de
validation du 27 décembre 2026, EB a été validé par des tests
automatisés ciblés, des contrôles visuels automatisés sur PC et mobile
émulé et des captures de l’interface réellement intégrée.

## Revue visuelle et observations

Revue visuelle validée. Quatre observations ergonomiques sont à traiter
pendant EC :

- **EB-O01** : sur mobile, conserver le titre dans l’en-tête général et
  les trois indicateurs d’étape avec leur barre active. Supprimer les
  titres redondants « Copie dates », « Dates sources » et « Dates
  cibles » dans le contenu, en préservant la structure sémantique
  nécessaire à l’accessibilité. Même principe pour l’étape Aperçu.
- **EB-O02** : maintenir autant que possible l’alignement vertical des
  deux calendriers PC, notamment en présence des messages de
  restriction, sans espace vide excessif.
- **EB-O03** : ne pas afficher durablement les messages redondants de
  navigation, tels que « Mois suivant. ». Conserver les annonces
  d’accessibilité et les messages utiles.
- **EB-O04** : préférer un vocabulaire intuitif, par exemple « début de
  copie » plutôt que « ancre », et « 2 copies · 6 journées cibles » dans
  le compteur. La terminologie technique interne peut être conservée.
[Cahier des charges du lot E](CDC_MISSION_05_E.md) ·
[Livraison EA](LIVRAISON_MISSION_05_EA.md) ·
[Architecture](ARCHITECTURE.md#évolution-mission-05--lot-e-eb)

## Réalisations

### Interface

- La commande **Copie dates** existante ouvre sur PC la modale de
  déclaration (`modale_disponibilite.mjs`) en version large : jusqu’à
  78 rem, sinon toute la largeur disponible moins les marges.
- Les deux calendriers EA sont côte à côte : sources à gauche, cibles à
  droite. Il n’y a pas d’onglets. Chaque calendrier a sa propre
  navigation mensuelle. À 1 024 px, les deux restent côte à côte sans
  débordement.
- Aucune date n’est présélectionnée. Les deux calendriers s’ouvrent sur
  le mois du contexte de navigation (Q2).
- L’interface n’a ni cadre « Dates sélectionnées », ni liste exhaustive,
  ni légende permanente (G8). Elle conserve :
  - les compteurs du composant, avec les dates hors du mois affiché et le
    nombre par mois ;
  - la commande « Tout désélectionner » ;
  - une phrase de synthèse par volet.
- Les cibles distinguent :
  - les **ancres**, avec le cadre continu de sélection (G11) ;
  - les **journées calculées**, avec un cadre pointillé distinct de
    l’aperçu du geste ;
  - les **départs incompatibles**, hachurés, avec leur raison annoncée.
- Le compteur des cibles indique « N ancres · M journées cibles ».
- Sur mobile, la même page fonctionne en parcours séquentiel. Un
  indicateur d’étapes accompagne trois étapes :
  1. sources, avec « Annuler » et « Suivant » ;
  2. cibles, avec « Précédent » et « Prévisualiser » ;
  3. aperçu, avec « Revenir à la sélection ».
- Les sélections sont conservées d’une étape à l’autre. Les gestes EA
  restent actifs : appui, appui long puis glissement, balayage horizontal
  pour changer de mois.

### Règles de sélection

- La première source chronologique est l’origine du motif. Les écarts
  calendaires entre sources sont conservés.
- Chaque ancre reçoit une occurrence complète du motif. Le numéro de
  semaine cible ancre le motif au lundi de la semaine.
- Les collisions sont empêchées dès la sélection : une ancre dont
  l’occurrence chevaucherait une autre est refusée, et la raison est
  annoncée. En glissé, les ancres sont retenues progressivement.
- Si les sources changent après le choix des ancres, les collisions sont
  recalculées. Les ancres en conflit sont signalées en rouge et la
  prévisualisation est bloquée. Rien n’est retiré silencieusement.
- Le plafond de 1 500 journées est respecté. La limite de 100 dates de
  l’ancien formulaire est levée.
- Les cibles commencent demain. Les sources passées d’un autre agent
  dépendent du droit d’historique. Le serveur reste seul juge.

### Aperçu, confirmation et protections

- **Prévisualiser** calcule l’aperçu côté serveur et l’affiche dans la
  même modale. Il réutilise provisoirement l’aperçu classique existant,
  en attendant l’aperçu collectif de EC. Seule la confirmation écrit.
- La confirmation suit le contrat classique (C5 et D) :
  - envoi chiffré dans l’onglet ;
  - conflit 409 suivi d’un nouvel aperçu ;
  - refus 403 ;
  - réponse incertaine avec « Vérifier le résultat » ;
  - rejeu idempotent.
- Statuts archivés :
  - le serveur demande un remplacement actif pour chacun, avec la palette
    de tuiles existante ;
  - aucun remplacement n’est présélectionné ;
  - la prévisualisation reste bloquée tant qu’un choix manque ;
  - les choix sont conservés si les sources changent.
- **Q4** : le serveur exige un accusé explicite pour toute copie qui
  décale un jour de semaine.
  - L’aperçu nomme chaque ancre décalée et le jour de même rang que la
    source. Il ne recale rien automatiquement.
  - La case « Je confirme la copie sur un jour de semaine différent » est
    obligatoire.
  - Sans accusé, le serveur répond 400 sans rien écrire.
- Fermeture accidentelle :
  - Échap, « Annuler » et la navigation demandent confirmation dès qu’une
    sélection existe ;
  - une période en cours ou le choix des mois intercepte Échap sans
    fermer la modale ;
  - une confirmation en cours empêche la fermeture.
- Page arrière :
  - la modale `dialog[open]` neutralise les gestes du calendrier
    personnel ;
  - les raccourcis Ctrl + Z et Ctrl + Y de l’éditeur hebdomadaire
    s’effacent désormais devant toute modale ouverte.
- Après confirmation, la modale se ferme, le calendrier est actualisé et
  le message de réussite s’affiche.

### Retraits (Q3)

- `CopieJourneeForm` et sa limite de 100 dates.
- `copier_journee.html`.
- `base_copie_integree.html`, orphelin.
- Le support de recette EA : vue, route, gabarit
  `selection_dates_recette.html` et styles.
- Le libellé « Copier une journée » de `navigation.py`, devenu
  « Copie dates ».

La route `copier-journee/` (`copier_journee`) est conservée (Q5).

## Fichiers principaux

| Fichier | Nature |
|---|---|
| `app/planning/templates/planning/copier_dates.html` | Créé : page et contenu de modale. |
| `app/planning/static/planning/js/copie_dates.mjs` | Créé : motif, collisions, étapes, aperçu, confirmation. |
| `app/planning/static/planning/css/copie_dates.css` | Créé : modale large, repères des cibles, étapes mobiles. |
| `app/planning/static/planning/js/selection_dates.mjs` | Étendu : options `contrainte`, `decorer`, `libelleNombre`, méthodes `basculer` et `actualiser`, montage différé. |
| `app/planning/static/planning/js/modale_disponibilite.mjs` | Modale commune déclaration et copie. |
| `app/planning/views.py` | Vue `copier_journee_disponibilites` réécrite, accusé de décalage, retrait de la recette EA. |
| `app/planning/services/ecritures_disponibilites.py` | `AccuseDecalageRequis` et contrôle Q4 dans `_confirmer`. |
| `app/planning/templates/planning/_apercu_classique_disponibilites.html` | Bloc de décalage et case d’accusé. |
| `app/planning/test_copie_dates.py`, `app/planning/tests_js/copie_dates.test.mjs` | Tests créés. |

Autres fichiers modifiés :

- `forms.py`, `urls.py` et `navigation.py` ;
- les gabarits `mes_disponibilites.html` et
  `_commandes_calendrier_personnel.html` ;
- les modules `declaration_disponibilite.mjs`, pour la reprise d’une
  confirmation avec accusé, et `editeur_hebdomadaire.mjs` ;
- `selection_dates.css` ;
- `recette/mesures_disponibilites.py` et
  `tests_outils_disponibilites.py`, pour l’accusé de décalage ;
- les tests existants qui visaient l’ancien formulaire.

## Tests

| Contrôle | Résultat |
|---|---|
| Django ciblé (`test_copie_dates`, `test_selection_dates`, `test_disponibilites`, `test_statuts_disponibilite`, `test_navigation`, `test_preferences_calendrier`, `test_ecritures_disponibilites`, `test_declaration_disponibilite`, `test_calendrier_personnel`, `test_recette_disponibilites`, `test_semaine_personnelle`) | 157 exécutés, réussis ; 3 ignorés |
| Les 3 tests ignorés, avec `config.settings_concurrence` (`test_ecritures_disponibilites`, `test_statuts_disponibilite`, `test_copie_dates`) | 52 réussis, aucun ignoré |
| JavaScript (`node --test`, tous les fichiers) | 139 réussis |
| Contrôles automatisés Chromium (PC 1 440 et 1 024 px, mobile 390 px, clair et sombre) | 57/57 conformes, aucune erreur JavaScript |

Les 3 tests ignorés de la suite standard sont les tests de concurrence,
qui exigent SQLite sur fichier.

Les suites globales n’ont pas été relancées. Elles sont réservées à EE.

Les contrôles automatisés couvrent notamment :

- la coexistence des calendriers et l’indépendance des navigations ;
- l’absence de présélection, d’onglets, de liste et de légende ;
- le clic glissé et le numéro de semaine ;
- les journées calculées et les départs incompatibles ;
- la collision refusée à la sélection, puis recalculée quand les sources
  changent ;
- Échap avec confirmation refusée, sélections conservées ;
- l’inertie de la page arrière ;
- l’aperçu, le décalage et son accusé obligatoire ;
- le retour à la sélection sans perte ;
- l’écriture et l’actualisation du calendrier ;
- la substitution obligatoire, puis enregistrée ;
- sur mobile : le menu « … », les trois étapes, le balayage, les retours
  sans perte et la sortie protégée.

Deux anomalies du composant EA, latentes jusqu’ici, ont été trouvées et
corrigées :

- le clic sur un jour était pris pour un clic de semaine en mode
  `data-semaine="evenement"`, parce que l’attribut est porté par la
  racine ;
- l’état désactivé d’une contrainte était écrit `aria-disabled=""` au
  lieu de `"true"`.

## Captures

Elles se trouvent dans [captures/mission-05-eb](captures/mission-05-eb/).
Les données sont fictives (jeu B4).

**PC**

- `pc-ouverture-clair` : ouverture, sans présélection.
- `pc-selection-clair`, `pc-selection-sombre` et
  `pc-selection-1024-clair` : sources, ancres, journées calculées et
  départs incompatibles.
- `pc-collision-clair` : sources modifiées, ancres en conflit et
  prévisualisation bloquée.
- `pc-apercu-decalage-clair` et `pc-apercu-decalage-sombre` : aperçu dans
  la modale, décalage et accusé.
- `pc-substitution-clair` et `pc-apercu-substitution-clair` : statut
  archivé.

**Mobile**

- `mobile-sources-sombre` : étape 1.
- `mobile-cibles-clair` et `mobile-cibles-sombre` : étape 2.
- `mobile-apercu-clair` et `mobile-apercu-sombre` : étape 3.

## Décisions techniques

- **Accusé Q4 à la confirmation.** L’accusé n’est pas signé dans la
  preuve. Il accompagne la confirmation (`accuse_decalage=1`), et
  `_confirmer` le contrôle sur le plan recalculé. Un rejeu dont le reçu
  existe n’est pas concerné. L’aperçu reste donc consultable avant
  l’accusé, qui porte sur une seule case pour toute l’opération.
- **Outils de mesure et de test.** L’outil de mesure B4 et
  `tests_outils_disponibilites.copier_journee` confirment avec l’accusé,
  comme un agent qui coche la case. `confirmer_vue` ne l’envoie que
  lorsque l’aperçu le demande. Les tests dédiés vérifient le refus sans
  accusé.
- **Modale commune.** `modale_disponibilite.mjs` ouvre indifféremment
  `[data-declaration]` et `[data-copie-dates]`. Elle hérite ainsi de la
  protection de départ du brouillon hebdomadaire (`declaration:ouvrir`)
  et de l’actualisation du calendrier après succès. Sur mobile, la même
  URL donne la page autonome.
- **Confirmation.** Les fonctions de `confirmation_classique.mjs` sont
  réutilisées. La boucle de confirmation de `copie_dates.mjs` reprend le
  contrat de `declaration_disponibilite.mjs` sans le modifier. Leur
  mutualisation est à envisager en EC, quand l’aperçu collectif
  remplacera l’aperçu provisoire.
- **Extension de EA.** Le composant EA est étendu par options, pas
  dupliqué.
  - Une contrainte de parcours rend une date non sélectionnable, ou
    signale en collision une date déjà choisie.
  - Les retraits ne dépendent que des bornes.
  - Le montage automatique ignore `[data-montage-differe]`.

## Limites et points ouverts

- L’aperçu est encore l’aperçu classique, sous forme d’une liste par
  jour. L’aperçu mensuel Avant / Après, la synthèse et les conséquences
  explicites relèvent de EC. Avec beaucoup de cibles, la liste des
  remplacements devient longue.
- La copie de dates nécessite JavaScript. Une page sans script affiche un
  message.
- Les imports entre modules (`import … from "./x.mjs"`) ne sont pas
  réécrits par l’empreinte des fichiers statiques. C’est le cas dans tout
  le projet, sans lien avec EB.
- L’instance de contrôle était éphémère et locale, et a été supprimée.
  Aucune instance n’est ouverte pour une recette humaine de EB.

## Suite

EC est autorisé et intègre EB-O01 à EB-O04 :
[Livraison EC](LIVRAISON_MISSION_05_EC.md). La recette humaine sera
commune à EB, EC et ED, au début de EE.

Conception avec ChatGPT (OpenAI) et Codex ; réalisation de EB avec
Claude (Anthropic).
