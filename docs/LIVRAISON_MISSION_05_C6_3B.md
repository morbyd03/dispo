# Mission 05 · C6.3b — Navigation, administration et matrices

Rapport de livraison, issu du journal de développement progressif. Base :
`e1a0c32` sur `fonctionnalite/profils-agents`. Aucun commit intermédiaire :
toute la livraison est préparée pour un commit de clôture unique.
Réalisé avec la collaboration de ChatGPT (OpenAI), Codex et Claude Code.

> **Références après neutralisation (18 décembre 2026).** Base `b96d996`
> (ancien `e1a0c32`), commit de clôture `5018053` (ancien `342a8a4`). Les
> autres SHA de ce rapport sont les anciens :
> [table de correspondance](CORRESPONDANCE_SHA_2026-12-18.md).

## Avancement

| Étape | Contenu | État |
|---|---|---|
| C6.3b-1 | Navigation générale G10 et G15, hauteurs d’en-tête | **Validée** le 17 décembre 2026 |
| C6.3b-2 | Portée administrative, G9, G11, G12 | **Validée** le 17 décembre 2026 |
| C6.3b-3 | Menu « … », annuaire mobile, autres listes, C6-O05 | **Validée** le 17 décembre 2026 |
| C6.3b-4 | Préférences des matrices, migration `0038` | **Validée techniquement** le 17 décembre 2026 |
| C6.3b-5 | Matrices : structure, hauteur, identification, archives | **Validée** le 17 décembre 2026, recette 5/5 |
| C6.3b-6 | Matrices : colonnes, largeurs, commandes, mode étendu | **Validée définitivement** le 17 décembre 2026 |
| C6.3b-7 | Suites globales, documentation, recette finale | **Validée** le 18 décembre 2026, recette finale F01 à F04 |

## Décisions de cadrage

- A1 : migration additive `0038` acceptée, en C6.3b-4 seulement. Sa
  compatibilité avec l’image précédente et sa réversibilité seront
  vérifiées concrètement.
- A2 : 14 / 20 / 16 px et bordures discrètes en administration seulement.
  Les écrans opérationnels attendent C6.4.
- A3 : en-tête du calendrier mobile à 56 px.
- A4 : lien « Exporter les agents » dans le menu « … » de l’annuaire pour
  les comptes habilités, en C6.3b-3.
- A5 : onglets entre matrices conservés.
- Les contrôles intermédiaires restent ciblés. Les suites globales et les
  comparaisons exhaustives sont réservées à C6.3b-7.

## C6.3b-1 · Navigation générale

**Modifications**
- `navigation.css` : en-tête de 64 px sur PC, 56 px et zone sûre sur
  mobile, styles G10 du menu, déploiement superposé.
- `navigation_init.js`, `navigation.js` : repli automatique sous 1 100 px,
  choix manuel prioritaire et mémorisé, déploiement temporaire au survol
  ou au clavier, fermeture après 350 ms ou par Échap.
- `calendrier_personnel_mobile.css` : suppression de la surcharge de 50 px.
- `annuaire.css`, `fiche_agent.css`, `profil.css` : marges de défilement
  calculées d’après la hauteur d’en-tête.
- Nouveau fichier de tests `tests_js/navigation.test.js` (six cas).

**Mesures**

| Point | Avant | Après |
|---|---|---|
| En-tête PC / calendrier mobile | 56 / 50 px | 64 / 56 px |
| Largeur utile du mois à 1 024 px | 766 px | 928 px |
| Hauteur du mois à 1 280 × 600 | 440 px | 432 px |
| Hauteur du jour à 390 × 844 | 581 px | 575 px |
| Contenu pendant le déploiement au survol | — | immobile |

**Tests** : 97 cas JavaScript et 28 cas Django ciblés réussis.

**Recette humaine** : N01 à N05 validées, 5/5, sans observation.

## C6.3b-2 · Composants administratifs

**Modifications**
- `composants.css` : portée administrative explicite sur
  `.interface-agents` et `.dispo-administratif`. Elle porte les tailles G9,
  la bordure des boutons secondaires et la sélection neutre. Les onglets et
  les séparateurs y sont définis une seule fois.
- `theme.css` : une variable nouvelle, `--bordure-bouton`, égale par défaut
  à la bordure des champs. Les écrans opérationnels ne changent pas.
- `annuaire.css`, `gestion_agents.css`, `fiche_agent.css`, `profil.css`,
  `referentiels.css`, `navigation.css` : tailles locales, zébrures, fonds
  roses de sélection et cadres imbriqués retirés.
- `ajouter_agent.html`, `changer_mot_de_passe.html` : classe
  `dispo-administratif`. Le dialogue d’ajout hérite de la même portée.

**Rendu**
- Onglets de la fiche et des référentiels : soulignement de 3 px en couleur
  d’accent. Agent retrouvé au retour de sa fiche : fond neutre et barre
  latérale foncée. Le focus clavier garde son contour bleu.
- Une carte par bloc et des séparateurs fins à l’intérieur. Le tableau du
  journal reçoit la carte commune.
- Couleurs métier, champs contrastés et traitements inchangés.

**Mesures**

| Point | Avant | Après |
|---|---|---|
| Texte / titre de page / titre de section | 15 / 24 / 18 px | 14 / 20 / 16 px |
| Nom sur la fiche, PC | 32,8 px | 20 px |
| Lignes de l’annuaire à 1 280 px | 64 à 103 px | 48 à 70 px |
| Identités coupées au milieu d’un mot, 1 280 px | 12 | 0 |
| Défilement du tableau à 1 024 px, nom très long | 34 px | 0 |
| Résumés repliables sur mobile | 39 px | 44 px au moins |

Les lignes de tableau ont un minimum de 40 px. Une photo ou une cellule sur
plusieurs lignes les agrandit. Un nom très long passe à la ligne entre ses
parties, sans troncature. Il n’est coupé dans un mot que si celui-ci
dépasse la largeur de la carte.

**Tests et contrôles**
- 69 cas Django ciblés et 97 cas JavaScript réussis, aucun ignoré.
- Pages représentatives contrôlées avant et après sous Firefox, en clair ou
  en sombre, à 1 440, 1 280, 1 024, 390 et 320 px. Aucun débordement
  horizontal de page.
- Calendrier, déclaration et planning : typographie, boutons et largeurs
  mesurés à l’identique.
- Navigation de C6.3b-1 : parcours clavier témoin conforme.

**Recette humaine** : A01 à A05 validées, 5/5. Impression graphique conforme à
la direction retenue, sans observation.

## C6.3b-3 · Menus secondaires, annuaire mobile et crayon d’Identité

**Modifications**
- `composants/menu_secondaire.html` et `menus_secondaires.js` : menu « … »
  commun, utilisable sans JavaScript. Il se ferme au toucher extérieur, par
  Échap et après un choix. Il remplace l’ancien menu des référentiels.
- Annuaire, demandes et journal, sur mobile : titre, recherche, nombre de
  résultats et filtres actifs restent visibles. Filtres, tri et
  réinitialisation passent dans le menu.
- `recherche_dynamique.js` : Filtres et Tri ouvrent une feuille qui
  accueille les champs du formulaire existant. « Appliquer » lance une seule
  recherche, « Annuler » rend les valeurs précédentes.
- Annuaire : « Ajouter un agent » et « Exporter les agents » selon les
  habilitations. Le second est un lien vers la page existante (A4).
- Annuaire mobile : carte compacte, « Mat. » et grade sur une ligne,
  « Actif » non répété, « À activer » et « Désactivé » conservés.
- Référentiels et statuts, sur mobile : Modifier, Archiver, Réactiver et
  Supprimer dans le menu de chaque carte, selon les droits. Les boutons
  restent visibles sur PC.
- Journal : le tri mobile utilise deux listes du formulaire au lieu de liens
  séparés.
- C6-O05 : sur son propre profil, le crayon propose « Téléphone » (ou
  « Identité et téléphone » pour un gestionnaire) et « Adresse e-mail ». Ce
  dernier ouvre le formulaire existant de Compte et sécurité. Le crayon
  d’une autre fiche ne change pas.

**Adresse e-mail absente** : le parcours existant la prend déjà en charge.
L’agent peut en enregistrer une première par le même code de vérification.
Aucun message n’est envoyé à une ancienne adresse. Seul l’affichage
change : « Non renseignée ». Aucun traitement serveur n’est modifié.

**Mesures**

| Point | Avant | Après |
|---|---|---|
| Cartes de l’annuaire à 390 px | 189 à 230 px | 137 à 176 px |
| Cartes de l’annuaire à 320 px | non mesuré | 137 à 198 px |
| Entrées de menu et liens des cartes | — | 44 px au moins |

**Tests et contrôles**
- 329 cas Django ciblés lancés : 325 réussis, quatre ignorés car ils
  exigent une base sur disque (configuration de concurrence, C6.3b-7). 101 cas JavaScript réussis, dont quatre nouveaux.
  Trois tests Django ajoutés : crayon, menu selon les droits, adresse
  absente.
- Firefox à 320, 390, 430 et 1 280 px : menus dans l’écran, aucun
  débordement, focus rendu au bouton, filtres et tri appliqués, annulés puis
  réinitialisés, formulaire e-mail unique et visible.

**Recette humaine** : M01 à M05 validées sur OnePlus 15 physique, 5/5, sans
observation. VER-15 contrôlée en M05 : le menu latéral ne se déploie pas au
simple toucher. L’instance réseau temporaire de la recette a été arrêtée.

## C6.3b-4 · Préférences des matrices

Aucun changement visuel. L’interface des réglages arrive en C6.3b-6.

**Modifications**
- Migration additive `0038_affichage_matrices` : champ `affichage` de
  `PreferenceOrdreMatrice`, vide par défaut dans Django et dans la base.
- `preferences_matrices.py` : validation, fusion et lecture de la
  visibilité, des largeurs (40 à 380 px ou « compacte »), du mode de
  commandes et de la présentation.
- `preferences_matrices.js` : client commun à l’ordre et à l’affichage.
  `ordre_matrices.js` lui confie ses échanges avec le serveur.

**Décisions**
- Seuls les choix explicites sont enregistrés. Une nouvelle colonne métier
  reste donc visible. Les valeurs par défaut des maquettes sont fournies par
  l’API : matricule, grade et statut masqués, titulaires masqués en gestion,
  qualifications archivées affichées.
- Une écriture d’affichage ne contient que le changement. Le serveur le
  fusionne avec l’état enregistré.
- Après un conflit 409, le client relit l’état, y rejoue le seul
  changement en attente et réessaie une fois. Au second conflit, il garde le
  changement et propose de réessayer.
- Un rétablissement complet n’efface pas des réglages plus récents du même
  type sans nouvelle demande de l’utilisateur.
- Les réglages et la place d’une qualification archivée sont conservés, y
  compris quand un appareil envoie l’ancien format. Ils reviennent à la
  réactivation. Seul un rétablissement explicite les efface.

**Tests et contrôles**

| Contrôle | Résultat |
|---|---|
| Django ciblé (préférences, qualifications, habilitations) | 72 lancés : 71 réussis, un ignoré |
| Configuration de concurrence (préférences, qualifications) | 19/19, dont le test ignoré ci-dessus |
| JavaScript | 110/110, dont neuf nouveaux |
| `makemigrations --check`, `check`, `git diff --check` | Conformes |
| Migration `0037 → 0038 → 0037 → 0038`, base peuplée | Ordres et révisions intacts, intégrité et clés étrangères conformes |
| Image C6.3a finale sur la base migrée | Démarrage, lecture, modification et création réussis, `affichage` conservé |
| Firefox, cinq matrices à 1 280 et 390 px | 0 pixel d’écart avec C6.3b-3 |
| Firefox, déplacement au clavier après un réglage concurrent | Les deux changements conservés, ordre retrouvé après rechargement |

Bases et conteneurs jetables uniquement. La base locale active n’a pas été
migrée.

**Validation** : technique, sans recette humaine supplémentaire. Les limites
de retour arrière ci-dessous sont acceptées.

**Limites de retour arrière**
- Le retour à `0037` supprime les réglages d’affichage. L’ordre est conservé.
- L’image C6.3a ne connaît pas la conservation des archives : si elle
  enregistre un ordre, la place des qualifications archivées est perdue.

## C6.3b-5 · Structure commune des matrices

**Modifications**
- `matrices.css` : présentation unique des cinq matrices. Les règles de
  grille correspondantes sont retirées de `qualifications_collectives.css`
  et de `habilitations.css`.
- La grille occupe la hauteur restante de la fenêtre. Titre, onglets et
  commandes tiennent sur deux rangées sur ordinateur. Filtres, légende et
  action sur la sélection s’ouvrent au-dessus de la grille.
- `identites_matrices.py` : colonne « Agent » unique et figée, avec ses deux
  tris. Le matricule s’affiche pour les homonymes, les identités incomplètes
  et sur écran tactile. Un homonyme masqué par un filtre est pris en compte.
- Archives : un compteur ouvre le détail en lecture seule (qualification,
  catégorie, dates). Sans JavaScript, il se déplie dans la cellule.
- En-têtes horizontaux complets, une largeur par type de colonne, onglets
  communs à l’administration, ligne sélectionnée neutre avec barre foncée.
- `matrices_affichage.js` : en-têtes figés, panneaux et dialogue des
  archives. Les scripts de lot gardent leurs protections et leurs signatures.

**Décisions**
- Matricule, grade, statut et titulaires restent affichés. Leur masquage et
  la commande pour les retrouver arrivent ensemble en C6.3b-6.
- La date enregistrée et le calendrier forment une seule commande, sur une
  ligne. Le mot « Dates » reste affiché en l’absence de date.
- Les poignées n’apparaissent que pendant la réorganisation.
- Sur mobile, l’onglet actif tient lieu de titre visible.

**Écarts avec la proposition C6.2-F**
- Noms et intitulés ne sont jamais tronqués, conformément à l’arbitrage de
  C6.3b-2. La galerie les limitait à deux lignes.
- Les onglets entre matrices sont conservés (A5).

**Mesures** : lignes entières visibles, sans lot, données fictives
(23 agents, 15 profils).

| Matrice | 1280 × 600 avant | Après | Galerie | 1366 × 768 | 1024 × 768 | 390 × 844 | 320 × 568 |
|---|---|---|---|---|---|---|---|
| Fonctions | 1 | 8 | 7 | 12 (11) | 11 (11) | 9 (8) | 3 (3) |
| Qualifications | 0 | 5 | 3 | 8 (5) | 7 (5) | 5 (7) | 2 (2) |
| Profils | 0 | 7 | 8 | 11 (12) | 10 (12) | 8 (7) | 3 (2) |
| Individuelles | 0 | 5 | 5 | 9 (8) | 8 (8) | 6 (7) | 2 (2) |
| Gestion | 0 | 7 | 6 | 11 (9) | 10 (9) | 9 (6) | 3 (1) |

Galerie entre parenthèses. Les catalogues fictifs diffèrent : la comparaison
porte sur l’ordre de grandeur.
- Profils : une ligne de moins à 1280 × 600, car un intitulé très long porte
  l’en-tête à 92 px et une identité occupe trois lignes.
- Qualifications et Individuelles à 390 px : la galerie abrège les états et
  masque les dates dans les cellules étroites. Ce compactage relève de C6.3b-6.
- Avec un lot préparé à 1280 × 600 : 7, 3, 6, 4 et 6 lignes.

**Tests et contrôles**

| Contrôle | Résultat |
|---|---|
| Django ciblé, 16 modules | 236 lancés : 232 réussis, quatre ignorés (concurrence, base sur disque requise) |
| JavaScript | 111/111, dont un nouveau |
| `makemigrations --check`, `check`, `git diff --check` | Conformes |
| Parcours Firefox (lots, tris, filtres, panneaux, archives, clavier) | 41/41 |
| Page de vérification d’un lot, ordinateur et mobile | 4/4 |
| Débordement de page, identité ou intitulé coupé | Aucun, cinq matrices et cinq formats |
| Chromium, 1280 × 600 et 390 × 844 tactile émulé | Mêmes lignes entières que Firefox |

Dans les cinq matrices, un lot préparé est conservé après un tri. Après un
filtre qui le masque, il est signalé et son envoi reste bloqué. Le repérage
des homonymes ajoute une requête, quel que soit le nombre d’agents.

**Recette humaine** : B01 à B05, 5/5 conformes, aucune observation.

## C6.3b-6 · Colonnes, largeurs et commandes des matrices

**État** : réalisée, en attente de la recette humaine et de la validation.
Suspendue une fois pour quota, puis reprise le même jour à partir de ce
journal.

### Modifications réalisées

- **Colonnes visibles** : panneau avec recherche et groupes à trois états,
  masquage individuel ou par groupe. Il liste tout le catalogue actif, même
  quand un filtre est posé.
- **Largeurs** : souris, doigt, clavier, double-clic ou dialogue de la
  colonne ; compactage de toutes les colonnes.
- **Commandes** : développées ou réunies dans le menu « … » selon la place,
  choix mémorisable. Filtres, tri, légende et réorganisation y sont repris.
- **Mode étendu**, non mémorisé. Échap ferme d’abord le dialogue ou le menu.
- **Vue Par agent / Par profil** : mêmes cellules, même lot, toutes les
  colonnes affichées, y compris les masquées.
- **Rétablir l’affichage** : « Largeurs », « Visibilité » ou « Tout rétablir »
  (O05). L’ordre garde sa commande propre, « Restaurer l’ordre officiel ».
- **Persistance** par l’API de C6.3b-4. La préférence est fournie dans la
  page : une requête de plus, constante.
- **Lots** : une opération sur une colonne masquée reste dans le lot,
  signalée et envoyable. Une opération écartée par un filtre bloque toujours
  l’envoi. Ajout de « Détail du lot » et « Afficher les colonnes du lot ».
- **C6.3b-5-O01** : message sorti de la barre masquée.
- **Réorganisation** : un pas franchit les colonnes masquées.
- **Affichage compact par défaut** (arbitrage du responsable, voir plus bas).
- **Vue par ligne en cartes** regroupées par catégorie (O07).

Fichiers nouveaux : `matrices_reglages.js`, `matrices_colonnes.js`,
`_menu_matrice.html`, cinq gabarits dans `composants/`,
`test_affichage_matrices.py`, `matrices_reglages.test.js`. Principaux fichiers
modifiés : `matrices.css`, `ordre_matrices.js`, `preferences_matrices.js`,
`recherche_dynamique.js`, les deux scripts de lot et les vues des matrices.

### Écarts avec la galerie C6.2-F

- Colonne « Archives » de 100 px au lieu de 182, comme validé en C6.3b-5.
- Identité compacte de 108 px au lieu de 96 sur mobile, pour garder les noms
  entiers.

### Tests et résultats

| Contrôle | Résultat |
|---|---|
| Tests JavaScript | 120 réussis sur 120 |
| Tests Django ciblés, 16 modules | 239 exécutés, aucun échec, 2 ignorés |
| Parcours Firefox sur les cinq matrices | 81 sur 81 |
| Acquis de C6.3b-5 dans Firefox | 9 sur 9 |
| Chromium, 1 280 × 600 et 390 × 844 | Aucun débordement de page |
| `git diff --check` | Conforme |

Ces résultats précèdent les deux retouches CSS des cellules étroites. Après
ces retouches, les contrôles directement concernés ont été relancés :

| Contrôle | Résultat |
|---|---|
| Acquis de C6.3b-5 dans Firefox (dates, cibles de 44 px, « Ajout » compacté, vue par agent, paysage) | 9 sur 9 |
| Mesures des cinq matrices à 390, 320 et 1 280 × 600 px | Aucun débordement, 0 erreur de console |
| `makemigrations --check --dry-run` et `check` (conteneur jetable) | Aucun changement, aucun problème |
| `git diff --check` | Conforme |

Seul `matrices.css` a changé depuis : les tests JavaScript et Django n’ont pas
été relancés.

Le lot comportant une colonne masquée est prévisualisé en entier dans
Fonctions, Qualifications, Profils et Individuelles. Sa confirmation complète
est testée pour Qualifications. Les plafonds de requêtes de deux tests passent
de 15 à 16 et de 10 à 11, pour la requête constante ajoutée.

### Mesures

Lignes entières · colonnes métier visibles, avec l’affichage compact par
défaut (arbitrage ci-dessous) :

| Matrice | 1 280 × 600 défaut | étendu | étendu développé | 1 366 × 768 défaut | 390 × 844 défaut | étendu | étendu développé | 320 × 568 défaut |
|---|---|---|---|---|---|---|---|---|
| Fonctions | 8 · 4 | 10 · 4 | 10 · 4 | 12 · 4 | 10 · 3 | 11 · 3 | 11 · 1 | 4 · 2 |
| Qualifications | 8 · 8 | 9 · 11 | 6 · 6 | 12 · 9 | 9 · 2 | 11 · 2 | 11 · 1 | 3 · 1 |
| Profils | 6 · 11 | 8 · 14 | 9 · 6 | 10 · 12 | 8 · 3 | 9 · 3 | 9 · 1 | 3 · 2 |
| Individuelles | 7 · 8 | 8 · 11 | 6 · 6 | 11 · 9 | 9 · 2 | 10 · 2 | 6 · 1 | 3 · 1 |
| Gestion | 7 · 11 | 9 · 14 | 9 · 6 | 11 · 12 | 9 · 3 | 10 · 3 | 10 · 1 | 3 · 2 |

Avant l’arbitrage, à 1 280 × 600 : Fonctions 9 · 4, Qualifications 5 · 4,
Profils 7 · 5, Individuelles 5 · 4, Gestion 7 · 5. Le compact double environ
les colonnes visibles. En contrepartie, Fonctions et Profils perdent une ligne :
la colonne « Agent » de 162 px replie davantage les noms longs, et les
intitulés de 72 px tiennent sur deux lignes d’en-tête. Aucun débordement de
page, aucune erreur de console.

### C6.3b-6-O01 · Lignes perdues au compactage tactile, résolue

**Constat** : à 390 px, Qualifications étendue passait de 11 à 6 lignes une
fois compactée.

**Cause** : la cellule compactée mesure 96 px, dont 92 utiles. L’état et le
bouton de date font 44 px chacun, séparés de 2,4 px. Le bloc de date
conservait 1,6 px de marge de début, prévue pour la date écrite, alors que
celle-ci est masquée dans les cellules étroites. Total : 92,4 px. La date
passait à la ligne pour 0,4 px et la ligne montait de 45 à 89 px. La première
retouche réduisait la marge de fin et la marge des boutons d’état : utile pour
les états longs, insuffisante seule.

**Correctif** (`matrices.css`) : variable `--debut-bouton-dates`, mise à 0
dans les cellules de 154 px ou moins, où la date écrite est déjà masquée.
Ailleurs, rien ne change.

**Résultat** : 11 lignes à 390 px et 5 à 320 px, deux cibles de 44 px
conservées. Les autres matrices et le format 1 280 × 600 sont inchangés.

### C6.3b-6-O02 · En-tête démesuré après masquage, résolue

**Constat** (recette R01, Qualifications sur PC) : après masquage, la ligne
des en-têtes occupait environ un quart de l’écran. Reproduit à 1 366 × 768 en
masquant un groupe : l’en-tête passait de 65 à 381 px.

**Cause** : chaque groupe de colonnes, ainsi que « Archives », possède son
propre `<colgroup>`. Quand toutes ses `<col>` sont masquées, le navigateur
compte ce `<colgroup>` vide comme une colonne. Les largeurs des `<col>`
suivantes se décalaient d’un cran, et une colonne visible tombait à 0 px. Son
intitulé s’empilait alors lettre par lettre. Masquer « Archives » seule, ou un
droit seul dans son domaine, produisait le même effet. Les `colspan`,
`rowspan` et cellules masquées étaient corrects. Le parcours de C6.3b-6
contrôlait l’alignement des colonnes, mais pas la hauteur de l’en-tête.

**Correctif** (`matrices_colonnes.js`, `appliquerVisibilite`) : un `<colgroup>`
sans colonne visible est masqué à son tour.

**Vérification** : nouveau banc sur les cinq matrices, à 1 366 × 768 et
390 × 844. Masquage d’une colonne seule dans son groupe, d’une colonne
ordinaire, d’un groupe entier, puis rechargement. À chaque étape, contrôle
de la hauteur d’en-tête, de l’absence de cellule de moins de 30 px, de la
largeur de chaque groupe et de l’alignement : 10 sur 10. Non-régressions :
parcours de C6.3b-6 81 sur 81, tests JavaScript 120 sur 120,
`git diff --check` conforme.

### C6.3b-6-O03 et O04 · Séparateurs et intitulés décalés, résolues avec O02

**Constats** (recette) : certains séparateurs élargissaient la colonne située
à droite (O03) ; les intitulés restaient collés à gauche pendant le
redimensionnement (O04).

**Cause commune** : celle de O02. Reproduit sur une copie des sources sans le
correctif O02, après masquage d’un groupe :
- tirer le séparateur de la colonne 11 élargissait « Agent » ;
- celui de la colonne 14 élargissait la colonne 9 ;
- celui de la colonne 9 élargissait la colonne 12.

Le `<colgroup>` vide décalait d’un cran toutes les largeurs : chaque réglage
s’appliquait à la colonne voisine, les intitulés ne suivaient plus leurs
cellules et une colonne tombait à 0 px. La correspondance entre identifiants,
cellules d’en-tête, `<col>` et poignées était correcte. Seul le décompte des
colonnes par le navigateur était faussé.

**Vérification après correctif** : nouveau banc sur les cinq matrices. Chaque
séparateur visible, y compris le plus à droite, est tiré à la souris. Il ne
doit régler que sa colonne, dans ses bornes, rester au bord de sa cellule
d’en-tête et laisser l’intitulé en place, avec et sans groupe masqué. Les
écritures sont journalisées, puis la page est rechargée : 27 sur 27 avec O05.

### Échec de confirmation de l’enregistrement, relevé avec O03 et O04

**Constat** : message « L’enregistrement de l’affichage n’a pas pu être
confirmé. »

**Cause** : mes relances de l’instance de recette (18104) pendant la recette.
Chaque relance recrée la base fictive : la session ouverte disparaît.
L’écriture suivante est redirigée vers la page de connexion, qui répond 200 en
HTML au lieu de JSON. Le client signale alors, à juste titre, qu’il ne peut pas
confirmer. Reproduit à l’identique sur une instance séparée. Ce n’est pas un
défaut de l’application.

**Persistance réelle** : toutes les écritures du banc reçoivent 200 et les
largeurs, visibilités, compactages et ordres sont retrouvés après rechargement,
dans les cinq matrices.

**Mesure de méthode** : les bancs utilisent désormais une instance distincte
(18106). L’instance de recette n’est plus relancée sans annonce.

### C6.3b-6-O05 · « Tout rétablir », résolue

« Largeurs et visibilité » devient « Tout rétablir ». La commande rétablit les
largeurs, donc le compactage, et la visibilité par défaut. « Largeurs » et
« Visibilité » restent disponibles, ainsi que « Restaurer l’ordre officiel »
pour l’ordre. Vérifié dans Qualifications avec deux modifications en attente,
deux lignes sélectionnées et un ordre personnel :
- le lot, la sélection et l’ordre restent intacts ;
- les largeurs reviennent au compact ;
- matricule, grade et statut sont de nouveau masqués, toutes les colonnes
  métier visibles ;
- l’état est retrouvé après rechargement.

### C6.3b-6-O06 · Dernier séparateur insaisissable, résolue

Relevée par le banc d’O03. En butée de défilement horizontal, le séparateur de
la colonne la plus à droite ne répondait pas. Sous Linux, Firefox superpose sa
barre de défilement au contenu : elle capte les 13 derniers pixels du bord
droit, où se trouve ce séparateur de 9 px. Correctif : une marge de fin de
1 rem après le tableau, en vue grille seulement (`matrices.css`).

### Arbitrage du responsable · Affichage compact par défaut

Le compact devient l’affichage par défaut des cinq matrices, sur PC et mobile.
- Une largeur non enregistrée vaut la largeur compacte. Les largeurs déjà
  enregistrées, en pixels ou « compacte », sont respectées.
- « Largeurs » et « Tout rétablir » ramènent à ce défaut.
- La commande globale devient une bascule : « Compacter toutes les colonnes »
  ou « Développer toutes les colonnes ». Elle enregistre la valeur relative
  `developpee`, qui suit le support comme `compacte`. Le serveur l’accepte
  désormais. Toute autre chaîne reste refusée.
- Chaque colonne reste réglable seule : glissement, clavier, double-clic,
  « Élargir », « Ajuster au contenu ».
- Lisibilité : états abrégés sans perte (« Bientôt », « Expirée »,
  « Ajout »), dates par leur bouton, détails des archives et cibles tactiles
  de 44 px conservés. Les contrôles des acquis de C6.3b-5 restent à 9 sur 9.

Fichiers : `matrices_reglages.js` (`developpe` remplace `defaut`),
`matrices_colonnes.js`, `_menu_matrice.html`, `preferences_matrices.py`, tests
`matrices_reglages.test.js` et `test_preferences_matrices.py` adaptés à
l’arbitrage.

### C6.3b-6-O07 · Vue par ligne en cartes par catégorie, résolue

La vue Par agent / Par profil affichait une colonne par ligne. Une première
version présentait une carte par élément. Le responsable l’a corrigée :
**une carte représente une catégorie entière**. Les qualifications, fonctions,
profils ou droits y sont des lignes compactes. Les cartes de catégorie se
disposent en grille : deux à quatre par rangée sur PC selon la largeur
(seuils de conteneur 38, 58 et 80 rem), une par rangée sur smartphone. La
présentation est commune aux cinq matrices.

- **Ligne compacte** : intitulé complet à gauche, état, dates et commandes à
  droite, séparateur fin entre deux lignes. Les archives forment leur propre
  carte (« Qualifications archivées »).
- **En-tête de fiche** : sélection, identité, puis une ligne d’informations
  (matricule · grade · statut, ou nombre de titulaires) qui remplace les
  colonnes d’identification.
- **Cellules conservées** : les cellules restent celles de la grille, dans
  leur ligne. Lot, sélection, dates, archives et contrôles sont inchangés.
  `matrices_colonnes.js` ajoute le cadre, le titre de chaque carte et la ligne
  d’informations, puis place chaque cellule dans la grille de la ligne
  (`disposerFiche`). Tout est retiré au retour à la grille.
- **Disposition** : la ligne devient une grille à pistes de 1 px. Chaque
  élément occupe sa hauteur mesurée, chaque carte s’empile seule et les cartes
  d’une même rangée partagent leur bord supérieur. Un observateur de taille
  relance la disposition quand une hauteur change : état préparé, dates,
  largeur de la fenêtre.
- **Fonds** : les lignes des cartes sont transparentes sur le cadre. La
  sélection se lit sur l’en-tête de la fiche (fond neutre et barre). Les fonds
  de modification en attente gardent la priorité (spécificité supérieure).

Défauts corrigés en cours de route : la première version répétait l’intitulé
de la première cellule de chaque catégorie, car le parcours portait sur une
collection vivante. Ensuite, la sélection colorait toutes les lignes des
cartes, et le cadre disparaissait.

Banc dédié, cinq matrices à 1 366 × 768 et 390 × 844, thème clair et sombre,
plus un passage de 1 366 à 390 px sans rechargement : **51 sur 51**. Il
contrôle :
- une carte par catégorie, avec un titre chacune ;
- plusieurs cartes par rangée sur PC, une seule sur smartphone ;
- chaque ligne dans le cadre de sa carte, sans chevauchement ;
- des lignes compactes, avec intitulés uniques et complets, sans coupure ni
  débordement ;
- toutes les cellules présentes ;
- la modification en attente signalée sur sa ligne, les dates accessibles et
  la sélection ;
- le retour à la grille sans résidu.

### Étude · Cartes par catégorie dans la fiche agent et Mon profil

Demandée par le responsable pour les onglets Fonctions, Qualifications et
Habilitations. **Non réalisée dans C6.3b**, car elle dépasse raisonnablement
l’étape. Ces onglets, communs à la fiche agent et à Mon profil
(`fiche_agent.html`), reposent sur quatre gabarits distincts :
- `_qualifications_detenues.html` : lecture, groupes repliables et listes ;
- `_fiche_qualifications.html` : formulaire d’édition avec dates par
  qualification ;
- `_fiche_fonctions.html` : liste, puis formulaire de cases ;
- `_fiche_habilitations.html` : profils, droits effectifs, formulaire et
  projection.

Trois scripts en dépendent : `fiche_agent.js`, `filtres_choix.js` et la partie
« fiche » de `qualifications_collectives.js`. Leur passage en cartes demande
de revoir ces gabarits en lecture et en édition, sans toucher aux formulaires
ni aux contrôles.

Travail restant, **obligatoire avant la v0.2** :
1. Extraire de `matrices.css` un composant commun de grille de cartes par
   catégorie (rangées, titres, carte, états, modification en attente) dans
   `composants.css`. La vue par ligne des matrices l’utilisera sans
   changement visible.
2. L’appliquer en lecture aux quatre gabarits : une carte par qualification,
   fonction ou droit, regroupées par catégorie ou domaine, avec intitulés
   complets, état, dates et origines des droits.
3. L’appliquer en édition sans fusionner les traitements : mêmes champs, mêmes
   jetons de révision et d’empreinte, mêmes aperçus, mêmes demandes et mêmes
   contrôles d’habilitation, seule la présentation change.
4. Adapter les scripts aux nouveaux conteneurs (filtre de choix, projection
   des droits, opérations en attente), puis relancer `test_annuaire_fiches`,
   `test_profil_personnel`, `test_interfaces_droits` et les tests JavaScript.
5. Recette PC et mobile, clair et sombre, en lecture et en édition, pour un
   agent, un gestionnaire et un administrateur.

### « Tout rétablir » en commande principale

Demande du responsable. Dans le dialogue « Rétablir l’affichage », « Tout
rétablir » prend le style de bouton principal de Dispo. « Largeurs » et
« Visibilité » restent des boutons secondaires. À l’ouverture, le focus va sur
« Tout rétablir » (`data-focus-initial`, `focus({focusVisible: true})`) sans
déclencher l’action. Le contour de focus commun s’affiche même après une
ouverture à la souris. Échap ferme sans rien rétablir.

Banc à 1 366 px en clair et à 390 px en sombre : 8 sur 8. Il contrôle le style
principal sur la seule commande « Tout rétablir », le focus initial, l’absence
d’action à l’ouverture, la fermeture par Échap et l’activation du bouton
focalisé. **Limite du banc** : Firefox sans interface ne donne pas le focus
système à la fenêtre et n’active pas les boutons par Entrée ou Espace, quel
que soit le bouton (contrôle témoin sur « Agrandir » et « Annuler »). Le contour
visible et l’activation au clavier restent à vérifier en recette humaine.

### C6.3b-6-O08 · Confirmation de départ sans modification, résolue

Observation de recette : depuis Mon profil, onglet Préférences, le navigateur
demandait une confirmation avant de quitter la page, sans modification.

**Déclencheur** : le gestionnaire de mots de passe du navigateur. Le
formulaire « Adresse e-mail » de Compte et sécurité ressemble à un formulaire
de connexion : un champ e-mail suivi d’un mot de passe `current-password`.
Quand un identifiant est enregistré pour le site, Firefox remplit ce champ
e-mail, ce mot de passe et l’« ancien mot de passe » du formulaire de
changement de mot de passe. Il le fait après le chargement, donc après le
relevé initial de `protection_saisie.js`. Firefox émet alors `input` et
`change`. La protection y voit une saisie et arme `beforeunload`. La
confirmation apparaît en quittant la page depuis n’importe quel onglet ;
Préférences n’est que l’onglet d’où l’on part. Reproduit dans un profil Firefox
temporaire, avec un identifiant fictif enregistré et le gestionnaire de mots de
passe réactivé : protection armée dès le chargement.

**Antériorité** : défaut antérieur à C6.3b. `protection_saisie.js`, ces
formulaires et leurs gabarits sont identiques à `e1a0c32`. Ils proviennent de
commits antérieurs à la mission.

**Correctif** (`protection_saisie.js`) : un champ que le navigateur a rempli
(`:autofill`, ou `:-webkit-autofill`) n’est pas compté comme une saisie.
Firefox pose cet état après ses événements : la protection relit donc aussi
l’état juste après la tâche en cours. Dès que la personne modifie le champ, le
navigateur lui retire cet état et la protection s’applique de nouveau. Aucune
autre règle n’est assouplie : saisie reprise après erreur, aperçu, soumission
et retour arrière restent protégés. **Limite** : une valeur choisie dans la
liste de saisie automatique du navigateur, sans autre modification, ne
déclenche pas l’avertissement. Elle se retrouve par le même choix.

Contrôles :
- test JavaScript ajouté à `fiche_agent.test.js`. Il échoue avec la version
  antérieure du script (témoin) et réussit avec le correctif ;
- Firefox avec identifiant fictif enregistré, 17 sur 17 : remplissage au
  chargement sans protection armée ; huit onglets de Mon profil, Préférences
  compris ; fiche d’un autre agent et ses cinq onglets ; protection armée
  après une vraie modification du champ e-mail rempli, du téléphone et d’un
  nouveau mot de passe.

### Captures conservées

`b6-apres-compact-defaut-1280x600`, `b6-apres-colonnes-visibles-1366`,
`b6-apres-lot-colonne-masquee-1366`, `b6-apres-etendu-1280x600`,
`b6-apres-par-agent-1366` (cartes par catégorie, une modification en attente),
`b6-apres-par-profil-390`, `b6-apres-par-profil-gestion-1366-sombre`,
`b6-apres-message-lot-vide-390`. Les deux captures de la vue par ligne ont été
remplacées après la correction d’O07.

### Tests après O02 à O08

| Contrôle | Résultat |
|---|---|
| Banc O02, en-têtes après masquage, cinq matrices, 1 366 et 390 px | 10 sur 10 |
| Banc séparateurs, écritures, persistance et O05 | 27 sur 27 |
| Banc O07, cartes par catégorie, cinq matrices, clair et sombre | 51 sur 51 |
| Banc « Tout rétablir », principal et focus initial | 8 sur 8, focus visible à vérifier en recette |
| Banc O08, remplissage par le navigateur, Mon profil et fiche agent | 17 sur 17 |
| Parcours complet de C6.3b-6, adapté au compact par défaut | 84 sur 84 |
| Acquis de C6.3b-5 | 9 sur 9 |
| Tests JavaScript | 121 sur 121 |
| Tests Django ciblés, 9 modules (avant O07 à O08, sans Python modifié depuis) | 134 exécutés, aucun échec, 1 ignoré |
| `makemigrations --check --dry-run` et `check` (même remarque) | Aucun changement, aucun problème |
| `git diff --check` | Conforme |

Les attentes du parcours ont été adaptées au seul changement de défaut validé
(départ à 72 px au lieu de 144 px, « Agent » à 162 px). Aucun contrôle n’a été
retiré. Suites globales non exécutées, réservées à C6.3b-7.

### Recette humaine (3 à 5 minutes)

Instance de recette 127.0.0.1:18104, relancée avec les sources finales :
reconnexion nécessaire. Données fictives. PC à 100 % ; mobile en mode
adaptatif de Firefox (390 × 844, tactile simulé), l’accès par le réseau local
n’étant pas autorisé pour cette étape.

| N° | Parcours | Attendu |
|---|---|---|
| R01 | Qualifications, PC : vérifier le compact par défaut. « … », « Développer toutes les colonnes », puis « Compacter ». « Colonnes visibles » : masquer un groupe, puis « Archives » ; recharger | En-tête stable, colonnes alignées, réglages retrouvés |
| R02 | Préparer deux attributions, masquer la colonne de l’une, « Détail du lot », « Vérifier les modifications » | « 1 sur des colonnes masquées », envoi possible, aperçu des deux opérations. Annuler ensuite |
| R03 | Tirer plusieurs séparateurs, dont le dernier à droite en butée de défilement ; puis « Rétablir l’affichage » : vérifier le focus visible sur « Tout rétablir », puis Entrée | Seule la colonne tirée change ; « Tout rétablir » principal et focalisé, rien n’est rétabli avant Entrée ; retour au compact et à la visibilité par défaut ; lot conservé |
| R04 | « Agrandir », Échap ; « Par agent » : préparer une modification dans une carte, ouvrir ses dates, agent suivant, retour à la grille | Une carte par catégorie, ses éléments en lignes compactes, plusieurs cartes par rangée ; modification signalée et conservée |
| R06 | Mon profil, avec un mot de passe enregistré dans le navigateur : ouvrir Préférences puis quitter la page ; ensuite modifier le téléphone et quitter | Aucune confirmation sans modification ; confirmation après la modification |
| R05 | Mobile 390 px : Gestion « Par profil », Qualifications compact, Fonctions « Appliquer » sans agent | Une carte par rangée ; dates utilisables ; « Sélectionnez au moins un agent. » visible |

### Recette humaine finale et validation

Recette menée par le responsable sur l’instance 127.0.0.1:18104, données
fictives, PC à 100 % et mode adaptatif de Firefox. Elle a fait apparaître, au fil
des passages, les observations O02 à O08 et la correction d’O07, toutes
traitées ci-dessus. **C6.3b-6 est validée définitivement par le responsable le
17 décembre 2026**, avec les corrections suivantes :

| Point | Correction validée |
|---|---|
| C6.3b-5-O01 | Message « Sélectionnez au moins un agent. » visible hors lot |
| C6.3b-6-O01 | Compactage tactile de Qualifications sans perte de lignes |
| C6.3b-6-O02 à O04 | `<colgroup>` vide masqué : en-tête, séparateurs et intitulés alignés |
| Échec de confirmation | Dû aux relances de l’instance de recette ; bancs sur une instance distincte |
| C6.3b-6-O05 | « Tout rétablir » : largeurs, compactage et visibilité par défaut |
| C6.3b-6-O06 | Dernier séparateur saisissable en butée de défilement |
| Arbitrage | Affichage compact par défaut des cinq matrices, PC et mobile |
| C6.3b-6-O07 | Vue par ligne : une carte par catégorie, éléments en lignes compactes |
| Demande | « Tout rétablir » en commande principale, focus initial sans action |
| C6.3b-6-O08 | Remplissage par le navigateur sans confirmation de départ (défaut antérieur) |

## C6.3b-7 · Consolidation et clôture

Réalisée le 18 décembre 2026 sur la base `e1a0c32`, après vérification du
point de reprise. Les travaux et recettes validés de C6.3b-1 à C6.3b-6 n’ont
pas été refaits.

### Image candidate

`dispo-local-web:mission-05-c6-3b-candidate`, identifiée par
`sha256:a53598a0d7f48ecbb3a9d87e6867d4826cc18cd48c219d6b91c5b08983d8b4aa`,
construite depuis l’arbre de travail final. Les tags existants, dont
`mission-05-c6-3a-final` et `mission-05-c6-3a-candidate`, sont conservés.
L’instance locale active et sa base n’ont pas été modifiées.

### Suites complètes

Conteneurs éphémères sans réseau, `/data` en mémoire, données fictives,
image candidate finale.

| Suite | Résultat |
|---|---|
| Django, configuration standard | 1 262 tests : 1 221 réussis, 41 ignorés (base SQLite sur disque requise), aucun échec |
| Django, `config.settings_concurrence` | 1 262 tests : 1 261 réussis, 1 ignoré, aucun échec. Les 41 tests ignorés en standard y sont exécutés et réussis |
| JavaScript, 20 fichiers de `tests_js` | 121 sur 121 |
| `makemigrations --check --dry-run`, `check`, `check --deploy` (niveau erreur), `collectstatic` | Aucun changement, aucun problème |
| `git diff --check` | Conforme |

Le test ignoré en concurrence, `test_indicateurs_visuels_ssuap_et_inc`, est
une suspension volontaire et antérieure : « Diagnostics historiques
suspendus pendant la refonte du planning et de la couverture opérationnelle
v0.2.0 ». Il ne relève pas de C6.3b.

### Anomalies relevées et corrigées

Les premières exécutions ont révélé deux anomalies, corrigées de façon
ciblée avant la construction de l’image finale :

| Anomalie | Cause | Correctif |
|---|---|---|
| `test_recette_disponibilites` échoue dans les deux configurations : « La sauvegarde doit être à la migration planning 0035, 0036 ou 0037. » | La commande `regenerer_disponibilites_fictives` contrôle la migration de la sauvegarde source et ignorait `0038`, ajoutée par C6.3b-4. Même situation que lors de l’ajout de `0037` (`48a6951`). | `0038_affichage_matrices` acceptée, message mis à jour. `0038` ne touche que les préférences des matrices, que la commande n’utilise pas. |
| `test_ecritures_simultanees_conservees` (C6.3b-4) échoue en concurrence dans la suite complète, mais réussit seul (trois fois sur trois) | Le nettoyage de `test_migration_journal_delegue.py` ramenait la base à `0033` au lieu de la dernière migration. Le test suivant sur la même base trouvait un schéma sans table de préférences : 503 « stockage indisponible ». Défaut antérieur à C6.3b (mission 04 quinquies, `853caa4`), révélé par le nouveau test sur disque. | Le nettoyage revient à la dernière migration, comme les dix autres tests de migration. Les contrôles du test ne changent pas. |

Aucun test n’a été retiré, ignoré ou assoupli.

### Migration 0038

Sur une base fictive vierge de l’image candidate :
- `migrate` applique `0038_affichage_matrices` ; `sqlmigrate` confirme
  l’ajout de `affichage` avec `DEFAULT '{}'` en base et un contrôle JSON ;
- une ligne créée avec ordre, révision et affichage traverse
  `0038 → 0037 → 0038` : ordre et révision intacts, seul `affichage` est
  perdu au retour arrière, comme prévu ;
- `PRAGMA integrity_check` « ok », `foreign_key_check` vide.

Les tests de migration de C6.3b-4 (aller-retour sur base peuplée,
compatibilité avec l’image C6.3a) sont inclus dans la suite de concurrence
réussie.

### Mutualisation, maintenabilité et arbitrages

- Aucun gabarit, script ou feuille ajouté n’est orphelin ; aucun reste de
  la première version d’O07.
- `matrices_affichage.js` (hauteur, en-tête figé, archives) et
  `matrices_colonnes.js` (colonnes, largeurs, commandes, vue par ligne) ont
  des rôles distincts. Les règles de grille sont dans `matrices.css` ; les
  feuilles de famille ne gardent que les états métier des cellules.
- La surcharge de 50 px du calendrier mobile est supprimée (A3).
- Valeurs arbitrées vérifiées dans les sources : en-tête de 64 px sur PC et
  de 56 px plus zone de sécurité sur mobile (G10), repli sous 1 100 px et
  fermeture à 350 ms (G15), 14 / 20 / 16 px et bordure de bouton discrète en
  administration seulement (G9, G12, A2), sélection neutre avec barre (G11).
- Aucune refactorisation hors du lot. Les arbitrages graphiques validés
  n’ont pas été rouverts.

**VER-08**, calcul sur les couleurs de `theme.css` et `composants.css`
(clair / sombre) :

| Paire | Rapport | Seuil |
|---|---|---|
| Texte secondaire sur fond de sélection (informations de fiche) | 5,34 / 6,20 | 4,5 |
| Texte secondaire sur modification en attente | 5,66 / 6,46 | 4,5 |
| Barre de sélection sur fond de sélection | 12,28 / 10,07 | 3 |
| Focus sur surface, fond de sélection, fond de page | 5,63 au moins / 6,75 au moins | 3 |
| Bordure de champ sur surface | 3,75 / 4,56 | 3 |
| Bordure discrète des boutons, cadre de carte | 1,31 et 1,20 / 1,61 et 1,93 | décoratifs (G12) |

### Recette humaine finale

Instance `c63b7-recette` sur 127.0.0.1:18104, lancée depuis l’image
candidate elle-même, données fictives, migration `0038` appliquée. Elle ne
porte que sur ce que C6.3b-7 a changé ou n’a pu vérifier par banc.

| N° | Parcours | Attendu |
|---|---|---|
| F01 | PC 100 % : se connecter, parcourir Annuaire, Mon profil, une matrice ; réduire la fenêtre sous 1 100 px | Image candidate conforme aux recettes validées ; repli automatique |
| F02 | Qualifications : « … », « Rétablir l’affichage » au clavier réel (Tab, Entrée) | Focus visible sur « Tout rétablir », action seulement à l’activation |
| F03 | Préparer une attribution, recharger la page, puis « Par agent » | Protection de départ, puis carte de catégorie avec la modification signalée |
| F04 | Mon profil, avec un mot de passe enregistré : Préférences, puis quitter | Aucune confirmation sans modification (O08) |

**Validation humaine du 18 décembre 2026** : le responsable valide la
recette finale de C6.3b-7 et autorise la clôture définitive de C6.3b.
L’image candidate validée reçoit le tag
`dispo-local-web:mission-05-c6-3b-final`, sans reconstruction.

## Décisions de pilotage du 17 décembre 2026

Décisions du responsable, prises à la validation de C6.3b-6 :
- **C6.6** reçoit la mutualisation des cartes par catégorie entre les
  matrices, Mon profil et les fiches agents (onglets Fonctions,
  Qualifications et Habilitations). Le travail restant est détaillé dans
  l’étude de C6.3b-6. Les présentations sont partagées, mais les traitements
  métier, les demandes et les contrôles d’habilitation restent distincts.
- **C6.6** reçoit aussi la simplification et le compactage du traitement des
  demandes administratives (**C6-O06**), avec ses quatre objectifs.
- Ces deux évolutions sont **obligatoires avant la clôture de C6**. Elles
  seront **vérifiées lors de C6.7**.
- **C6.4a** conserve C6.3a-O01 : perte du focus clavier des glissières de
  l’éditeur hebdomadaire PC.
- **Stratégie mobile à long terme** : la PWA est la solution mobile pérenne
  de diSPo ; PWA et notifications push obligatoires pour la v0.2 ; aucune
  application native Android ou iOS planifiée, aucune publication sur les
  stores ; une solution hybride ou native ne sera étudiée que pour un besoin
  métier concret dépassant les capacités de la PWA ; ergonomie mobile
  intégrée dès la conception de tout futur module ; aide à l’installation
  de la PWA depuis la page de connexion, adaptée au système, dans la v0.2 ;
  générateur de QR code d’accès à l’instance facultatif pour la v0.2. Ces
  décisions sont documentaires : aucun développement engagé.
- Leur report dans les documents de référence (registre `ARBITRAGES.md`,
  `ROADMAP.md`, `PASSATION_CODEX.md`) est prévu **lors de C6.3b-7**.

## Vérifications ouvertes

| Point | Lot d’affectation |
|---|---|
| C6.3a-O01, focus clavier des glissières de l’éditeur hebdomadaire PC | C6.4a |
| Cartes par catégorie mutualisées (matrices, Mon profil, fiches agents) | C6.6, vérifiées en C6.7 |
| C6-O06, traitement compact des demandes administratives | C6.6, vérifié en C6.7 |
| VER-21, recette physique des matrices (tactile réel, zoom 200 %, lecteurs d’écran) | C6.6, C6.7 |
| Activation clavier réelle et focus visible de « Tout rétablir » | Validés en recette finale F02 |
| VER-06 iPhone, VER-07 contraste forcé sous Windows réel | Suivi physique, C6.7 |
| VER-08, recette transversale | C6.7 (composants C6.3b vérifiés) |
| VER-12, suites complètes à la clôture de C6 | C6.7 (réussies pour C6.3b) |

## Observations

- Les adresses e-mail longues se replient encore sur plusieurs lignes dans
  l’annuaire sous 1 440 px. Comportement antérieur, conservé pour éviter un
  défilement horizontal.
- **C6.3b-5-O01** : dans Fonctions et Qualifications, les messages
  « Sélectionnez au moins un agent. » et « Modifications annulées. » sont
  écrits dans la barre du lot, masquée quand le lot est vide. Ils sont donc
  invisibles. Défaut antérieur à C6.3b. **Corrigé en C6.3b-6**, contrôlé dans
  Firefox à 1 280 et 390 px. Recette humaine à faire.
- **C6.3b-6-O01, résolue** : Qualifications compactée au doigt perdait des
  lignes (voir C6.3b-6).
- **C6.3b-6-O02, résolue** : en-tête démesuré après masquage d’un groupe ou
  d’une colonne seule dans son groupe (voir C6.3b-6). Relevée en recette R01.
- **C6.3b-6-O03 et O04, résolues** : séparateurs et intitulés décalés, même
  cause que O02.
- **C6.3b-6-O05, résolue** : « Tout rétablir ».
- **C6.3b-6-O06, résolue** : dernier séparateur sous la barre de défilement
  superposée.
- **C6.3b-6-O07, résolue** : vue par ligne en cartes par catégorie, une
  carte par catégorie après correction du responsable.
- **C6.3b-6-O08, résolue** : confirmation de départ sans modification depuis
  Mon profil, due au remplissage par le gestionnaire de mots de passe. Défaut
  antérieur à C6.3b.
- **Demande** : « Tout rétablir » en commande principale, focus initial.
- **Arbitrage** : affichage compact par défaut des cinq matrices.

- **C6-O06**, constat complémentaire du responsable lors de C6.3b-2 : le
  traitement des demandes administratives reste trop volumineux. Objectifs :
  - traitement des demandes plus compact ;
  - suppression des informations et commandes redondantes ;
  - présentation individuelle par modification métier ;
  - simplification des parcours de soumission et de décision,
    particulièrement sur mobile.

  Cette étude est **obligatoire avant la v0.2**. La refonte n’est pas
  réalisée dans C6.3b. **Affectée à C6.6** par décision de pilotage du
  17 décembre 2026, obligatoire avant la clôture de C6, vérifiée en C6.7.

## Report dans les documents de référence

Fait en C6.3b-7 :
- registre `docs/audits/mission-05-c6/ARBITRAGES.md` : livraison C6.3b,
  décisions A1 à A5 et arbitrages de recette, décisions de pilotage du
  17 décembre 2026 (C6.4a, C6.6, stratégie mobile), C6-O06 complété et
  affecté, VER-08, VER-14, VER-15 et VER-21 actualisées ;
- `docs/ARCHITECTURE.md` : navigation, portée administrative, matrices,
  préférences et protection des saisies ;
- `docs/PASSATION_CODEX.md` : état de C6.3b, lots suivants, stratégie PWA ;
- `ROADMAP.md` : état de C6.3b, contenu de C6.6, stratégie PWA.

## Point de reprise

**C6.3b est clôturé** : C6.3b-1 à C6.3b-7 sont validées, la dernière le
18 décembre 2026. La livraison fait l’objet d’un commit de clôture unique
sur `fonctionnalite/profils-agents`, sans push. Image finale :
`dispo-local-web:mission-05-c6-3b-final`
(`sha256:a53598a0d7f48ecbb3a9d87e6867d4826cc18cd48c219d6b91c5b08983d8b4aa`).
L’instance de recette `c63b7-recette` est arrêtée. Le prochain lot est
C6.4a, à ne pas commencer sans autorisation du pilotage.

La base et l’instance locales actives n’ont pas été modifiées. Les sept
fichiers non suivis antérieurs sont conservés, hors commit.

Captures représentatives : `docs/captures/mission-05-c6-3b/`.
