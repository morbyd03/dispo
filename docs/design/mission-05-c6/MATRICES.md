# C6.2-F · Comparaison des matrices

L’espace [05 · Matrices](index.html#matrices) présente les cinq matrices en
deux rendus à taille réelle. **Application actuelle** reproduit les gabarits
du commit `74c72d0` avec leurs feuilles locales. **Proposition C6** permet
d’essayer les réglages de présentation sur le même catalogue et les mêmes
lignes fictives. Les deux rendus ont chacun leur état de travail.

Réalisation avec Codex et ChatGPT (OpenAI). Le responsable retient la
proposition C6 comme référence définitive des matrices. C6.2-F est clôturé.
[Inventaire de référence](INVENTAIRE_MATRICES.md) ·
[Registre C6](../../audits/mission-05-c6/ARBITRAGES.md#décisions-sur-les-matrices)

## Décision du 14 décembre 2026

Le responsable retient la **proposition C6** de Codex (commit `884b43f`),
avec les corrections O01 à O03. Elle devient la référence définitive des
cinq matrices.

Sont validés :
- le style général et le mode étendu ;
- les colonnes d’identification fixes ;
- le masquage individuel et par groupe ;
- le redimensionnement adaptatif et le compactage global ;
- le panneau simplifié **Colonnes visibles** ;
- les menus secondaires ;
- les archives compactes avec détail consultable ;
- les commandes adaptatives ;
- les présentations mobiles de la proposition ;
- les préférences indépendantes par matrice ;
- l’extensibilité des catalogues et des domaines d’habilitations.

Les **intitulés horizontaux** sont la présentation de référence. Les
essais inclinés et verticaux restent consultables dans le comparateur,
sans être retenus.

**Contre-proposition non retenue.** Claude Code (Anthropic) a réalisé une
révision ergonomique expérimentale :
- cellules sur une ligne ;
- rangée unique de commandes ;
- menus par colonne ;
- barre de sélection.

Elle a été comparée dans la galerie, puis retirée. Le responsable ne la
retient pas. Son ergonomie n’apporte pas assez au regard de celle, déjà
satisfaisante, de la proposition, de la fréquence d’utilisation des
matrices et du temps de conception. Aucune nouvelle recherche ergonomique
n’est engagée.

Cette validation porte sur la direction graphique et ergonomique des
maquettes. Les vérifications suivantes restent à faire :
- vérifications physiques et applicatives :
  [VER-14](../../audits/mission-05-c6/ARBITRAGES.md#vérifications-restant-à-réaliser)
  (formats et zoom) et VER-21 (tactile réel, zoom à 200 %, lecteurs
  d’écran, activation réelle au clavier) ;
- contrôles serveur, transactions et droits effectifs, lors de
  l’intégration C6.3b.

Apports techniques conservés lors de la consolidation :
- **Cache du serveur** : `servir.py` envoie `Cache-Control: no-cache`.
  Sans cette directive, Firefox pouvait réutiliser un module ES périmé
  même après rechargement.
- **Banc Firefox** : l’activation clavier fonctionne sans focus système
  (voir [Vérifications techniques](#vérifications-techniques)). Le mode
  `--mesures` mesure la proposition de façon ciblée.
- **Défaut corrigé dans la maquette.** Le dialogue collectif nommait le
  champ de fin `fin-collective`, alors que le contrôleur lit
  `fin-collectif`. La fin de validité collective était donc ignorée dans
  les deux rendus. L’application n’est pas concernée : son formulaire
  collectif lit le champ `date_expiration` par son nom
  (`qualifications_collectives.html`, `qualifications_collectives.js`).

## Point de sauvegarde intermédiaire

Ce point consigne l’implémentation initiale de l’espace 05 et les
corrections de recette O01, O02 et O03. Il conserve les cinq comparaisons,
les réglages par matrice, les jeux de charge de 30, 60 et 100 colonnes,
l’export Markdown et les simulations des parcours de modification.
Les corrections portent sur le compteur d’archives en lecture seule,
le panneau consacré à la visibilité et le regroupement des restaurations.

Les **11 tests JavaScript** ont réussi lors de la vérification des
corrections. Les vérifications Firefox restent à exécuter. Elles comprennent
les mesures de surface utile et de lignes entièrement visibles, notamment
avant et après O01 à 1 280 × 600, en mode normal et en mode étendu.

La recette humaine reste ouverte et les variantes graphiques en cours
d’étude restent à arbitrer. La prochaine étape est une réévaluation
ergonomique des matrices avec Claude Code, en conservant les acquis
techniques de la galerie.
[Corrections](#premières-corrections-de-recette-humaine) ·
[Vérifications et recette humaine](#vérifications-et-recette-humaine)

## Parcours représentés

| Matrice | Particularités |
|---|---|
| Fonctions | Agents, fonctions sans groupe d’en-têtes visible, attribution et retrait. Les archives conservent leur état. Un exemple administratif d’association facultative de profil apparaît à la relecture d’une fonction de formation. |
| Qualifications | Agents, groupes par catégorie, archives en lecture seule, états datés et filtres supplémentaires. La proposition affiche un compteur d’archives qui ouvre le détail. Le calendrier reste indépendant de l’attribution. Le collectif permet de préparer des dates et d’effacer explicitement les champs vides. |
| Profils attribués | Agents, groupe unique, colonne Administrateurs diSPo, profils protégés et archivés. Le jeu fictif illustre le blocage du retrait du dernier administrateur actif. |
| Habilitations individuelles | Agents et domaines. La commande de cellule porte sur le droit direct. Le bouclier donne accès aux sources héritées, y compris si un droit direct coexiste. |
| Gestion des profils | Profils, nombre de titulaires, domaines, filtre des archivés et création en ligne. Le panneau de profil illustre à part ses états, métadonnées et aperçus. |

Les matrices d’agents gardent les tris par nom, prénom, matricule, grade ou
statut. La gestion des profils garde les tris par nom et nombre de titulaires.
La sélection globale porte sur les lignes affichées et sélectionnables. Une
ligne sélectionnée sortie des résultats reste sélectionnée en arrière-plan.
Seules les lignes affichées et les cellules autorisées alimentent le collectif.
L’aperçu, la correction, l’annulation du lot et les confirmations restent
visibles dans les scénarios qui les concernent.

## Organisation et réglages

### Principes acquis

L’identité principale et la sélection restent figées. Les réglages d’affichage
préservent les sélections et les opérations préparées. Les rangées C6 ont une
hauteur de référence minimale de 40 px sur PC et des cibles principales de
44 px en tactile. Les champs mobiles sont à 16 px. Le texte administratif est
à 14 px et les titres à 20 et 16 px. La sélection, le focus, les états enregistrés,
les avertissements et les opérations préparées disposent de repères propres.
Les couleurs et icônes de base proviennent de diSPo. B08 sert de référence
pour la densité, les repères figés et la présentation de l’identité.
[Conventions B05 et B07](../mission-04-sexies-b/CONVENTIONS.md#b05--listes-tableaux-et-matrices) ·
[Composants administratifs retenus](COMPOSANTS_ADMINISTRATIFS.md#direction-retenue-par-le-responsable)

### Points de départ et variantes à arbitrer

| Sujet | Proposition et essai |
|---|---|
| Hauteur et défilement | Grille sur les deux axes entre les commandes et la barre du lot. Essai **Dans la page** avec grille horizontale, en-têtes maintenus et barre du lot collante. En mode étendu, le défilement revient à la région de travail. Comparer à 1 280 × 600 avec et sans avertissement. |
| Commandes | Développé, Compact, Automatique. Le point de départ automatique développe à partir de **1 100 px de large et 740 px de haut** ensemble. Le mode étendu privilégie la barre compacte. Ces seuils sont réglables dans le comparateur et distincts du repli de la navigation latérale. |
| Identification | Nom et prénom regroupés, matricule distinctif sur les homonymes et les noms incomplets. À 320 px, comparer les noms sur deux lignes à l’identité courte avec matricule. Le nom complet s’ouvre par la commande d’identité. Les profils fictifs ont aussi un repère court stable lorsque leur nom déborde. |
| Visibilité | Matricule, Grade, Statut et Titulaires sont masqués par défaut dans la proposition. Les tris restent disponibles. **Colonnes visibles** propose la recherche, le masquage immédiat par colonne ou groupe et la réinitialisation de la visibilité. Le lot conserve et signale les opérations concernées. La vue par entité donne accès à l’ensemble du catalogue filtré de la ligne. |
| Largeurs | Glisser sur la séparation d’en-tête. Double-cliquer ou appuyer sur Entrée pour ajuster au contenu. Flèches par pas de 8 px, Maj par pas de 24 px, Début et Fin pour les bornes. Le titre d’une colonne métier et les titres tactiles ouvrent aussi **Réduire**, **Élargir** et **Ajuster au contenu**. Le menu regroupe les trois restaurations sous **Rétablir l’affichage**. |
| Minima proposés | Sélection 40–44 px. Identité au moins 142 px sur PC et 92 px en tactile. Colonnes métier à commande simple au moins 52 px sur PC et 56 px en tactile. Qualifications et habilitations individuelles au moins 80 px sur PC et 96 px en tactile pour préserver les commandes indépendantes. Les minima sont des valeurs d’essai. |
| Contenu | Libellé complet, libellé court, puis icône si le sens est distinct. En largeur minimale, comparer le **triangle avec texte distinct** au **cercle d’alerte pour Expirée**, avec le triangle pour **Expire bientôt**. Les modifications gardent un mot court. Le calendrier et les sources ont leurs propres commandes. Les détails complets sont disponibles par l’en-tête, l’identité et la vue par entité. |
| En-têtes | Horizontal adaptatif par défaut, horizontal sur deux lignes, incliné ou vertical. Les essais inclinés et verticaux réservent 112 px à la rangée métier. Évaluer ce coût en lignes visibles, avec les intitulés les plus longs. |
| Réorganisation | En C6, les poignées spécifiques apparaissent après **Réorganiser → Afficher les poignées dans la grille**. Le panneau permet aussi de déplacer un groupe ou une colonne par boutons. Le déplacement dans une catégorie, les flèches sur poignée et le retour à l’ordre officiel conservent le lot. |
| Mobile | Grille tactile par défaut. La vue **Par agent** ou **Par profil** permet la recherche et la consultation par catégorie. La sélection, le collectif et le lot restent accessibles. Le choix initial mobile est réglable. |
| Mode étendu | La même zone de travail occupe le cadre diSPo. Le menu latéral est neutralisé, y compris au survol. Le titre et la sortie restent accessibles. Échap respecte la priorité des dialogues, menus, saisies et gestes. Le focus, les coordonnées de défilement et les repères de ligne et de colonne aident à reprendre le travail. |

Le mode étendu pourra être réemployé pour une zone de travail dotée d’un
titre, d’une région défilante et d’actions persistantes. Son branchement devra
respecter le cycle de focus, le contexte de navigation et les dialogues de
l’écran qui l’héberge. Cette généralisation reste à l’étape de documentation.

### Préférences et évolution du catalogue

La galerie mémorise par matrice les identifiants des colonnes et groupes,
la visibilité, les largeurs, l’ordre, le mode de commandes et la présentation.
Ces réglages partagent le stockage éprouvé du comparateur sous la clé de
l’espace 05. Les filtres, tris, sélections et lots fictifs appartiennent au
travail de la session et du rendu. Le thème est transmis aux cadres de
l’espace 05 pendant le travail. La préférence provisoire globale de
comparaison et les avis par arbitrage suivent le mécanisme de la galerie.
Les relevés pris avec **Relever les deux rendus** restent disponibles dans
l’export pendant la session. Les cinq matrices disposent de sections
distinctes dans la synthèse Markdown.

Le réglage **Catalogue** propose les jeux de référence, 30, 60 et 100
colonnes métier. Les fonctions et profils attribués gardent leur groupe
unique. Les qualifications et les deux matrices de droits peuvent recevoir
des groupes supplémentaires, avec des intitulés de tailles variées. Le
réglage **État du catalogue** simule un renommage, une disparition, un ajout
et, selon le type de matrice, un archivage ou un nouveau groupe. Dans un
catalogue de charge, les trois premiers éléments d’essai sont concernés.
En Qualifications, l’archivage sort la colonne active et alimente la zone
d’archives. L’apparition d’un élément conserve les identifiants et les
préférences déjà enregistrés. Une préférence dont l’identifiant a disparu
reste mémorisée et peut s’appliquer lors de son retour. Les nouvelles
colonnes prennent leur place selon l’ordre officiel, après celles dont
l’ordre est déjà mémorisé dans le groupe. La recherche du panneau
**Colonnes visibles** porte sur les intitulés et les groupes.

Le logiciel conserve actuellement l’ordre par compte et matrice.
La future intégration pourra étendre ce principe à la visibilité, aux
largeurs et au mode de commandes, en conciliant les préférences avec les
droits effectifs et les catalogues disponibles. Les nouveaux domaines
d’essai sont des données de la galerie.

## Premières corrections de recette humaine

**O01 · Qualifications archivées.** La rangée C6 contient une icône
d’archive et un nombre. La commande ouvre un dialogue en lecture seule
par clic, toucher ou clavier. Le dialogue et la vue par agent présentent
le nom, la catégorie et les deux bornes de validité. Le jeu de référence
contient cinq archives sur la ligne 00042 pour éprouver une colonne étroite.
La hauteur de leur détail est indépendante de la grille.

La revue des autres cellules C6 a couvert les dates, les héritages, les
identités, les profils et le nombre de titulaires. Les dates ont un
résumé court et une commande séparée. Les sources héritées et le panneau
de profil s’ouvrent déjà hors des rangées. L’identité limite l’affichage
du nom et garde ses repères nécessaires. Les fonctions, les profils
attribués et les droits affichent des états et commandes bornés. Cette
revue des gabarits a identifié une seule liste détaillée de longueur
variable dans la grille C6, celle des qualifications archivées.

**O02 · Colonnes visibles.** Les groupes s’ouvrent à la demande. Chaque
compteur porte sur tout son groupe, y compris pendant une recherche.
La case du groupe suit ses trois états de visibilité. L’identité et
la sélection sont absentes du panneau. Les actions sur la visibilité
sont immédiates, mémorisées et indépendantes du lot. Le panneau peut
réinitialiser la visibilité. Le titre d’une colonne métier et les titres
tactiles donnent accès aux paliers de largeur. Sur les en-têtes
d’identification et d’information secondaire en tactile, le même
dialogue donne accès aux tris de la colonne.

**O03 · Menu « … ».** Les filtres, le tri, la réorganisation, la légende,
le mode de commandes et le compactage restent accessibles. **Rétablir
l’affichage** ouvre trois choix distincts. La commande directement
visible en mode développé emploie le même libellé **Colonnes visibles**.

## Mesures comparatives

### Valeurs établies par lecture du CSS et calcul des réglages

Le tableau donne le plafond de la région actuelle avant découpe par la
fenêtre ou par la barre collante. Le plafond commun de 240 px à 1 280 × 600
a déjà été vérifié en C6.2-A à DPR 1 avec les feuilles réelles et un fragment
fictif. Le constat historique d’une ligne complète sur une matrice
d’habilitations à cette hauteur dépend aussi du contenu et de l’état du lot.
[Mesures historiques et limites](INVENTAIRE_MATRICES.md#hauteur-et-défilement--c6-o01)

| Cadre CSS | Plafond actuel avec les en-têtes |
|---|---:|
| 1 440 × 900 | 436 px |
| 1 366 × 768 | 304 px |
| 1 280 × 800 | 336 px |
| 1 280 × 720 | 256 px |
| **1 280 × 600** | **240 px** |
| 1 024 × 768 | 304 px |
| 320 × 568 | 340,8 px |
| 360 × 780 | 468 px |
| 390 × 844 | 506,4 px |
| 430 × 932 | 559,2 px |

À 1 280 × 600, la proposition dispose d’une enveloppe normale de 536 px
après l’en-tête général de 64 px. Son titre, ses commandes, la barre du lot,
les marges et l’en-tête de tableau se déduisent de cette enveloppe selon leur
hauteur réelle. En mode étendu l’enveloppe remonte à 600 px avant ces
déductions. Ces enveloppes ne constituent pas des hauteurs utiles mesurées.

| Colonnes fixes, valeurs CSS nominales | Actuel à 1 280 px | C6 à 1 280 px | Actuel à 320 px | C6 à 320 px |
|---|---:|---:|---:|---:|
| Fonctions et Qualifications | 312 px | 259 px | 147,2 px | 152 px |
| Profils attribués et Habilitations individuelles | 312 px | 259 px | 225,6 px | 152 px |
| Gestion des profils | 260,8 px | 268 px | 169,6 px | 152 px |
| C6 après compactage global | — | 202 px | — | 140 px |

Le calcul PC applique les bornes `clamp()` à la largeur de chaque cadre.
La valeur historique d’environ 323 px correspond à la somme lorsque les
bornes maximales de Nom et Prénom sont atteintes. À 320 px, la proposition
gagne surtout de la place dans les deux matrices d’habilitations d’agents.
Pour Fonctions et Qualifications, elle réserve 4,8 px de plus par défaut pour
combiner identité et cible de sélection. Le masquage initial des colonnes
secondaires et le compactage augmentent la largeur restante pour le métier.
[CSS de référence](../../../app/planning/static/planning/css/qualifications_collectives.css#L51) ·
[Largeurs des habilitations](../../../app/planning/static/planning/css/habilitations.css#L146)

### Relevés instrumentés à effectuer en navigateur

Sous chaque cadre, la galerie affiche la hauteur de la grille, la hauteur
utile visible du corps, le nombre de lignes entières, la largeur
d’identification et de sélection, le nombre de colonnes métier entièrement
visibles et la hauteur des en-têtes. La hauteur utile tient compte de la
découpe par le cadre, de la navigation du bas et d’une barre qui recouvre
la grille. Pour la vue par entité, les mesures portent sur les éléments de
la fiche. Le relevé Markdown ajoute le thème, la taille, le mode effectif,
le lot, le tri, les filtres et le défilement.

Pour comparer les gains à 1 280 × 600, partir du même jeu, conserver les
filtres et le tri, remettre les défilements à l’origine et consigner
successivement chaque ligne du tableau suivant. Quand la grille actuelle
est sous la fenêtre, relever l’ouverture puis le cadrage de travail après
défilement de la page. Reporter les deux positions avec le résultat.

| Relevé | Ce qu’il isole |
|---|---|
| Actuel / C6 développé, sans lot | Part liée à la réorganisation de la page |
| C6 développé / C6 compact, avec le même lot | Gain du menu compact |
| C6 compact normal / C6 compact étendu | Gain du mode étendu |
| C6 largeurs par défaut / C6 compactage global | Gain de colonnes métier visibles |
| C6 avec opération masquée puis réaffichée / C6 avec opération hors filtre | Place laissée aux lignes avec un avertissement et accessibilité de la validation |
| C6 grille à 320 × 568 / C6 vue par entité | Identité, lignes ou éléments accessibles et maintien des actions |

**État des chiffres après réalisation.** Les mesures comparatives de
géométrie en navigateur, les gains de lignes et de colonnes visibles, et
les contrôles de chevauchement restent en attente. L’environnement
d’exécution a refusé la création du socket d’écoute sur `127.0.0.1` avec
`PermissionError: [Errno 1] Operation not permitted`. L’hôte de navigation
intégré était indisponible. Les plafonds et largeurs ci-dessus sont les
comparaisons nominales vérifiables dans les sources, avec le repère
historique de C6.2-A.

**Mesures de la proposition retenue (14 décembre 2026).** Relevées avec
Firefox headless (DPR 1), le catalogue de référence, le thème clair et
les préférences par défaut. Le stockage est effacé avant chaque mesure.
Commande : `verifier-matrices.mjs --mesures`.

| 1 280 × 600 | Lignes entières | Hauteur des lignes | Colonnes métier entières | Lignes en mode étendu | Après compactage : lignes · colonnes |
|---|---|---|---|---|---|
| Fonctions | 7 | 40–72 px | 5 | 9 | 7 · 9 |
| Qualifications | 3 | 77–101 px | 4 | 4 | 6 · 8 |
| Profils attribués | 8 | 40–54 px | 5 | 9 | 8 · 10 |
| Habilitations individuelles | 5 | 41–81 px | 4 | 6 | 8 · 8 |
| Gestion des profils | 6 | 40–56 px | 5 | 8 | 6 · 11 |

| Lignes entières | 1 366 × 768 | 1 024 × 768 | 320 × 568 | 390 × 844 |
|---|---|---|---|---|
| Fonctions | 11 | 11 | 3 | 8 |
| Qualifications | 5 | 5 | 2 | 7 |
| Profils attribués | 12 | 12 | 2 | 7 |
| Habilitations individuelles | 8 | 8 | 2 | 6 |
| Gestion des profils | 9 | 9 | 1 | 6 |

- Sur PC, la grille commence à 164 px, et à 98 px en mode étendu.
- Sur smartphone, elle commence à 249 px, et à 299 px en Gestion des
  profils. Une colonne métier est visible en largeur par défaut.
- Les catalogues de 100 colonnes donnent les mêmes lignes.
- Aucun débordement horizontal de page, aucune erreur JavaScript et aucune
  requête externe, dans les deux thèmes.

### Comparaison avant/après O01

Le banc ciblé utilise la même matrice de qualifications à **1 280 × 600**
avec la colonne Archives ramenée à sa largeur minimale de 108 px.
Il restaure temporairement le contenu détaillé dans les cellules de la
proposition pour reproduire le rendu avant O01. Puis il compare ce rendu
à celui avec icône et compteur dans la même grille, au même format et
avec les mêmes lignes. Il relève la hauteur de la ligne aux cinq archives,
la hauteur utile du corps et les lignes entièrement visibles en mode
normal puis en mode étendu. Le bouton d’archives utilise la hauteur de
référence de la rangée, 40 px sur PC et 44 px en tactile.

Mesuré le 14 décembre 2026 avec la commande `--corrections` (valeurs
dans `archives1280x600`) :

| Mode | Ligne aux cinq archives, avant → après | Lignes entières, avant → après | Hauteur utile |
|---|---|---|---|
| Normal | 1 065 px → 101 px | 1 → 3 | 355 px |
| Étendu | 1 065 px → 101 px | 1 → 4 | 424 px |

Après O01, la ligne garde 101 px : c’est la hauteur des cellules de
qualification sur plusieurs lignes, les archives ne l’allongent plus.

### Charge du catalogue

Avant les corrections de recette, la génération isolée du HTML des qualifications, avec 25 lignes actives
et les colonnes d’identification, a été échantillonnée dans Node 22. Une
génération d’amorçage précède la médiane de 20 générations sur le même jeu.

| Colonnes métier | Cellules métier | HTML généré | Médiane dans Node |
|---|---:|---:|---:|
| 30 | 750 | 1 139 Kio | 1,8 ms |
| 60 | 1 500 | 2 287 Kio | 3,6 ms |
| 100 | 2 500 | 3 817 Kio | 6,3 ms |

Ces chiffres portent sur la production de chaînes HTML. La création du DOM,
la mise en page, les temps de réaction et la fluidité du défilement
nécessitent les essais navigateur. Le banc relève les intervalles entre
images pendant un défilement programmé. La manipulation tactile et les
réglages de groupes à 100 colonnes relèvent aussi de la recette physique.
Le lot conserve un tableau natif complet afin de permettre les tests
de lecture, d’ancrage, de navigation et de géométrie sur les colonnes réelles
du jeu fictif.

## Vérifications et recette humaine

### Vérifications techniques

Depuis la racine du dépôt, avec Node 22 ou plus récent et Firefox pour
les deux commandes de recette navigateur.

```bash
node docs/design/mission-05-c6/matrices.test.mjs
node docs/design/mission-05-c6/verifier-matrices.mjs --corrections > /tmp/dispo-c62f-corrections.json
node docs/design/mission-05-c6/verifier-matrices.mjs --mesures > /tmp/dispo-c62f-proposition.json
node docs/design/mission-05-c6/verifier-matrices.mjs > /tmp/dispo-c62f-mesures.json
```

**Clôture du 14 décembre 2026.**
- **Tests JavaScript** : 12 réussis. Le dernier vérifie que l’action
  collective lit les champs de dates qu’affiche son dialogue.
- **`--corrections`** : réussi.
- **`--mesures`** : réussi. Il couvre :
  - cinq formats, les cinq matrices et deux catalogues ;
  - les deux thèmes à 1 280 × 600 et 390 × 844 ;
  - une action collective dont la fin de validité est reprise dans le
    lot.
- **Campagne complète** (sans option) : non relancée.
- **Limite de l’émulation clavier.** Firefox headless sans affichage ne
  donne jamais le focus système au document. La touche Entrée atteint
  alors le bouton sans déclencher son activation native ;
  `browsingContext.activate` et `focusmanager.testmode` n’y changent rien.
  Le banc envoie toujours la touche réelle. Il n’émule l’activation, par
  un clic sur l’élément focalisé, qu’en l’absence de focus, et consigne
  chaque émulation dans `activationsEmulees`. Tab, Échap et les flèches
  restent réels. L’activation réelle au clavier relève de VER-21.

Le paragraphe ci-dessous conserve l’état antérieur.

- **Exécuté et réussi.** Onze tests JavaScript de données, préférences et
  génération des gabarits. Ils couvrent les cinq matrices, les 30, 60 et
  100 colonnes, l’évolution des catalogues, les identifiants fixes, les
  minima, les commandes Dates et Sources, les protections simulées et le
  masquage de groupes. La correction ajoute une vérification du détail des
  archives, des états de groupe et de la restauration indépendante des
  préférences. La syntaxe des modules, les feuilles CSS et le diff sont
  contrôlés.
- **Tenté, bloqué au lancement du serveur.** Le banc Firefox parcourt les
  cinq matrices, dix formats et deux thèmes, les mesures de 1 280 × 600,
  le lot et les colonnes masquées, la bascule mobile, le mode étendu,
  la charge et l’export Markdown. Il ouvre aussi les espaces 01 à 04.
  Le banc ciblé ajoute la mesure avant/après O01, l’ouverture des archives
  au clavier, le réglage de largeur à 320 px, un état intermédiaire de
  groupe, une opération masquée, la restauration et la persistance avec
  100 colonnes. Les résultats en navigateur restent à établir.
- **Recette physique à effectuer.** Gestes de redimensionnement à la
  souris et au toucher, repositionnement au clavier avec les lecteurs
  d’écran, lisibilité, contrastes perçus, absence de chevauchement en cours
  de geste, clavier virtuel, stabilité de la validation et confort avec les
  catalogues étendus.
- **Périmètre.** Les tests Django et la suite Docker relèvent de la recette
  applicative. Le présent lot concerne les fichiers statiques de la galerie.

### Recette manuelle

1. Lancer `python3 docs/design/mission-05-c6/servir.py` et ouvrir
   [l’espace 05](http://127.0.0.1:18481/docs/design/mission-05-c6/#matrices).
   Garder le navigateur à 100 %. Pour la référence PC, utiliser DPR 1.
2. En **1 280 × 600**, faire les relevés ci-dessus sur les cinq matrices.
   Refaire les points sensibles en 1 024 × 768, puis vérifier les quatre
   autres formats PC. Juger les en-têtes comparés sur les qualifications et
   les habilitations, où les noms les plus longs occupent deux rangées.
3. Préparer au moins deux opérations. En Qualifications, ouvrir Dates,
   modifier les bornes et préparer un retrait sur une autre cellule.
   Masquer une colonne concernée, puis la retrouver depuis la barre du lot.
   Appliquer un filtre qui fait disparaître une ligne sélectionnée, puis
   la réafficher. Comparer les messages de masquage et de filtrage.
4. Redimensionner plusieurs colonnes, essayer l’ajustement au contenu,
   compacter, puis restaurer les largeurs et la visibilité séparément.
   Activer les poignées, déplacer une colonne et un groupe, puis rétablir
   l’ordre officiel. Changer de thème, de tri et de matrice et vérifier au
   retour que les préférences, la sélection et le lot ont été conservés.
5. Avec des colonnes déjà défilées, ouvrir le mode étendu. Ouvrir un
   dialogue puis utiliser Échap. Vérifier la priorité du dialogue et la
   sortie du mode au second Échap. Refaire le parcours avec le navigateur
   lui-même en plein écran. Vérifier le retour du focus, des repères de
   défilement et de la navigation latérale.
6. Sur téléphone, commencer à 320 × 568. Comparer l’identité sur deux
   lignes et l’identité courte. Identifier les deux homonymes, ouvrir un
   nom complet, utiliser Dates et les sources héritées en largeur minimale.
   Essayer la grille et la vue par entité avec un lot et un collectif.
   Refaire à 360 × 780, 390 × 844 et 430 × 932 dans les deux thèmes.
7. Faire l’essai sur les catalogues de 30, 60 et 100 colonnes. Rechercher
   « Appui aux équipes » dans le panneau, masquer un groupe entier, utiliser
   les commandes de largeur depuis un en-tête, puis passer à **Après évolution du catalogue**.
   Examiner les colonnes ajoutées, renommées ou absentes et revenir au
   catalogue initial. Terminer en téléchargeant la synthèse Markdown et
   vérifier la présence des cinq réglages et des relevés.
8. Reprendre les trois corrections en mode développé puis compact.
   À 1 280 × 600, réduire la colonne Archives et ouvrir le compteur de la
   ligne 00042 au clavier. Vérifier la lisibilité du détail, le retour du
   focus et l’accès en mode étendu. À 320 px, toucher un intitulé métier
   et un intitulé d’identification pour contrôler les paliers de largeur.
   Déplier un groupe dans **Colonnes visibles**, masquer une seule colonne,
   contrôler le compteur et la case intermédiaire, masquer ou réafficher
   tout le groupe, puis vérifier les trois restaurations dans « … ».

## Limites de fidélité et protections d’intégration

Le rendu de référence garde la hiérarchie et les styles de l’application.
Les fragments Django, les formulaires sans JavaScript, la navigation vers
les fiches, le bandeau de préproduction et les écrans de retour serveur sont
représentés par des contenus locaux, simplifiés ou absents selon le parcours.
L’aperçu de la galerie utilise un dialogue. L’application ouvre un écran de
relecture distinct. L’archivage et les métadonnées du panneau de profil
illustrent la relecture. Le passage par ce panneau ne persiste pas ces
changements dans le jeu fictif. La confirmation d’un lot peut faire évoluer
l’état fictif de sa matrice. Une simulation de changement de profil ne
recalcule pas tous les droits dans les autres matrices.

Les conséquences sur les titulaires et les protections sensibles sont
illustrées par des cas choisis. Le contrôle serveur, les transactions,
les droits effectifs, la révocation de session, les conflits réels, la
journalisation et les protections CSRF relèvent du logiciel. Les
modifications préparées dans une colonne uniquement masquée peuvent être
vérifiées dans la galerie, avec mention explicite de la colonne. Les
opérations écartées par un filtre, devenues obsolètes ou dont la colonne
a disparu bloquent l’aperçu jusqu’à résolution. La recette humaine doit
confirmer l’ergonomie de cette distinction avant toute intégration.

Les données sont fictives. Les modules complémentaires sont représentés
par la variation des catalogues. Les comparaisons n’introduisent aucun
droit ni aucune opération métier dans diSPo.
