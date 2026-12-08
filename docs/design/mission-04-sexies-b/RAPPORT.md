# Mission 04 sexies B — État d’avancement

## Jalon 0 · Références confirmées

- Terminé : lecture intégrale de mission4sexiesB.txt, consultation de la passation historique, des décisions 05/06, de la passation Codex, des autorisations, des conclusions A et des rapports quinquies concernés.
- Vérifié : branche `fonctionnalite/profils-agents`, HEAD `853caa4003834c450c316a937e4e7cbaa3e32209`, 1 157 lignes, 35 253 octets, SHA256 `b674c173d36dfc6fdc34b6e82d199ba3482ac5a05f8a9edc5bcf19a2f77fb232`. Seuls l’audit et la passation historique étaient non suivis. Leurs empreintes ont été relevées.
- En cours : socle autonome, ressources locales et navigation.
- Reste : composants communs, calendriers, matrices, pages représentatives, simulations collectives, documentation et vérifications.
- Difficultés : aucune bloquante à ce stade. Les arbitrages récents ont priorité sur les références historiques.
- Reprise : créer le point d’entrée, les styles et le module commun, puis implémenter les parcours personnels et le planning.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Jalon 1 · Socle et parcours temporels en cours d’intégration

- Terminé côté code : palette claire/sombre/système, primitives d’interface, ressources Inter et Lucide locales, données fictives, filtres et tris réutilisables, algèbre des plages, formulaire de saisie et roues, vues de calendrier et parcours collectifs.
- Vérifié : téléchargement ponctuel autorisé des ressources et licences, feuilles de style et modules confinés au dossier B08. Contrôle syntaxique du parcours collectif.
- En cours : matrices, intégration de la navigation et des pages complètes.
- Reste : vérifications Firefox, revue visuelle, recette humaine documentée, bilan Git et livrables Markdown.
- Difficultés : aucun outil externe requis à l’exécution. Firefox sera piloté par WebDriver BiDi, sans geckodriver.
- Reprise : terminer les matrices et les pages représentatives, relier les modules à `galerie.mjs`, puis tester les interactions de bout en bout.

## Jalon 2 · Pages assemblées et première recette automatisée

- Terminé côté code : navigation PC et mobile, bibliothèque, accueil et couverture illustrative, pages de gestion, recherche, menus et habilitations, calendriers, lot des matrices et personnalisation.
- Vérifié dans Firefox 161.0 : les premiers parcours PC ont réussi, y compris les trois vues du planning, le glisser sur le calendrier, le recouvrement, la saisie à la minute, les habilitations et le déplacement de colonnes et catégories.
- En cours : recette à 390 et 320, revue de la roue tactile avec un geste WebDriver BiDi, corrections d’accessibilité et de conservation de contexte.
- Reste : vérifications finales de la copie et de la suppression, captures et inspection visuelle, intégrité de Git et de l’audit A, fiche de recette.
- Difficultés : les sockets locaux du serveur et de Firefox nécessitent une autorisation d’exécution dans cet environnement. Le premier essai tactile n’a pas déplacé la sélection de la roue. Le geste a été rendu explicite sur la roue et doit être rejoué.
- Reprise : rejouer `verification/firefox.mjs`, puis contrôler les captures et les sections restant à documenter.

## Jalon 3 · Reprise après interruption et consolidation

- Terminé avant l’interruption : quatre livrables Markdown de référence et de recette, modules assemblés, recette automatisée Firefox via serveur éphémère, cinq captures représentatives.
- Vérifié avant l’interruption : six cas JavaScript sur les plages et une recette Firefox 161.0 réussie. 126 contrôles de largeur (21 routes × trois formats × deux thèmes), zéro erreur JavaScript et zéro appel HTTP externe. Roue et poignée effectivement déplacées au toucher synthétique.
- Vérifié à la reprise : lecture intégrale du cahier des charges, branche et HEAD attendus, index et code suivi sans diff, audit A et passation historique intacts d’après les empreintes. Fichiers du jalon 2 et captures cohérents avec la passe réussie.
- En cours : derniers écarts de l’interface et contrôles ciblés du figement, des contrastes, du thème système et des horaires courts.
- Difficultés : la revue visuelle à 390 montrait une première portion de journée sans créneau à l’ouverture sur un jour futur. Le défilement proche de l’heure courante concerne volontairement Aujourd’hui.
- Reprise : finaliser les ajustements ciblés, livrer les captures retenues et fermer le rapport avec l’inventaire et l’état Git.

## Jalon 4 · Livraison B08

- Terminé : bibliothèque, pages représentatives, simulations des missions 05 et 06, matrices, cinq captures et documentation de lancement et de recette.
- Vérifié : six cas JavaScript et recette Firefox aux formats demandés, complétée par un contrôle ciblé sur le paysage et les derniers ajustements du formulaire et des profils. Intégrité de l’index, de l’audit A et de la passation contrôlée.
- En cours : aucun travail technique en attente.
- Reste : recette humaine après livraison, détaillée dans [RECETTE.md](RECETTE.md).
- Difficultés résolues : accès au serveur local et à WebDriver BiDi avec autorisations ponctuelles, geste tactile sur les roues, empilement des messages temporaires et cible du geste de déplacement sur écran étroit.
- Prochaine action : parcourir la galerie avec la grille de recette sur PC et smartphone physique.

### Réalisations

| Ensemble | Composants et parcours |
| --- | --- |
| Socle commun | Palette P2, Inter, Lucide, thèmes clair/sombre/système, emblème local et remplacement générique, navigation latérale rétractable, menu mobile dédié, fil d’Ariane et menu personnel. |
| Bibliothèque | Six familles d’actions, formats F1–F4, confirmations, listes, matrices, états, messages, recherche, filtres, sélecteurs et scénarios opérationnels reproductibles. |
| Mission 05 | Frises personnelles en semaine et en jour, déclaration et édition à la minute, roues tactiles avec alternative clavier, recouvrement, découpage aux bornes exactes, copie et suppression avec comparaison, gestion d’autrui. |
| Mission 06 | Jour, semaine et mois sur la même représentation des données, zoom, lignes et en-têtes figés, filtres et tris, accès aux fiches et créneaux, actualisation et perte de connexion simulées. |
| Matrices | Qualifications, fonctions, profils attribués, droits directs et hérités et composition des profils. Déplacement de colonnes et catégories au pointeur ou au clavier, ordre personnel, dates de validité et lot conservé pendant les réorganisations. |
| Autres pages | Accueil, couverture illustrative, annuaire, fiches et profil, gestion des agents, référentiels dont statuts configurables, demandes et journal. Trois ensembles d’habilitations simulés et réinitialisation de la galerie. |

### Vérifications automatisées

- **JavaScript** · 6 cas réussis, 0 échec, 0 ignoré. Frontières ISO, précision à la minute, 24:00 exact, découpage de nuit, recouvrement, immuabilité du passé et conservation des écarts en copie. Syntaxe de tous les modules vérifiée.
- **Firefox 161.0 via WebDriver BiDi** · 144 contrôles de largeur réussis sur 24 routes aux formats 1440 × 900, 390 × 844 et 320 × 740 en clair et sombre. Aucun débordement global, aucune erreur JavaScript, aucun appel vers une origine HTTP externe. Contrôle du thème système par comparaison entre le style calculé et la préférence du navigateur. Les quatre cibles de navigation mobile font au moins 44 px dans les deux dimensions.
- **Interactions Firefox** · menus, habilitations, création d’agent, filtres et tri, saisie et garde d’abandon, sélection graphique à la souris, recouvrement et absence de message sur minuit, conflit, zoom 24/12/6, consultation d’un créneau de 7 minutes et vue mensuelle, défilements et positions figées mesurés. Copie et suppression confirmées sur mobile. Déplacement direct à la souris des colonnes et des catégories, déplacement tactile et par flèche clavier d’une colonne, rétablissement de l’ordre officiel avec conservation du lot. Secteur de couverture illustratif vérifié indépendamment du catalogue des statuts.
- **Passe ciblée après la passe principale** · paysage 740 × 390, navigation masquée en modal, saisie horaire compacte, validation du panneau intégré de profil, ajout en fin de catégorie de la matrice d’attribution et réinitialisation.
- **Contrastes** · mesures Firefox sur le texte secondaire, le bouton primaire et le texte des quatre familles de messages. Rapports de 5,48:1 à 6,90:1 en clair et de 5,48:1 à 9,39:1 en sombre, sur les échantillons retenus. Les deux gestes tactiles automatisés portent sur une roue horaire et une poignée de matrice.
- **Django** · suites non exécutées. Le diff suivi et le diff indexé sont vides, et l’ensemble des ajouts est confiné au dossier B08. Aucun conteneur ni volume utilisé.

```bash
node docs/design/mission-04-sexies-b/verification/plages.test.mjs
python3 docs/design/mission-04-sexies-b/verification/recette_locale.py
python3 docs/design/mission-04-sexies-b/verification/recette_locale.py --cible
```

La commande de recette utilise Firefox, Node.js 22 et Python 3. Elle démarre un serveur HTTP éphémère limité à la boucle locale et crée un profil Firefox temporaire.

### Revue visuelle

Les captures ont été lues pour contrôler la densité, les repères de navigation, la lisibilité des frises, la différenciation des statuts et la place des commandes mobiles. La roue testée montre une valeur sélectionnée, les valeurs voisines et les champs à la minute. La matrice montre un lot préparé avec navigation mobile visible. [Accueil PC](captures/01-accueil-1440-clair.png) · [Planning PC](captures/02-planning-1440-clair.png) · [Disponibilités à 390](captures/03-disponibilites-390-sombre.png) · [Roues horaires à 390](captures/04-roues-390-sombre.png) · [Matrice à 320](captures/05-matrice-320-clair.png)

### Décisions de réalisation et limites de la simulation

- Valmont et ses agents sont fictifs. L’horloge de référence est prise à l’ouverture pour rendre les cas reproductibles. Les périodes multijours de démonstration sont bornées à 366 jours. Les dates, fuseaux et conflits réels relèvent des futures missions.
- Les modifications fictives sont conservées en mémoire. Thème, menu, choix du logo de démonstration et ordre personnel par ensemble d’habilitations restent dans le stockage local du navigateur. La synchronisation entre appareils, le contrôle transactionnel des droits et la résolution de conflits serveur sont hors B08.
- Les référentiels et demandes administratives présentent des scénarios représentatifs. Le catalogue des statuts agit sur les frises et sélecteurs existants. L’import CSV charge un exemple prédéfini. Les autres écritures administratives et les règles de protection sont illustrées sur les cas fictifs, sans reproduire l’ensemble des règles Django.
- Les niveaux de couverture sont des exemples fixés, indépendants du nombre d’agents et sans moteur d’évaluation. La future actualisation du planning est représentée par un déclenchement immédiat et une simulation de réseau perdu.
- Le comportement du clavier virtuel, les safe areas, les lecteurs d’écran, la réception du réseau local sur téléphone et le confort de glissement prolongé au bord d’une matrice restent à éprouver humainement. La mesure de contraste est un contrôle d’échantillons.

### Périmètre Git

Avant la mission, la branche `fonctionnalite/profils-agents` pointait sur `853caa4003834c450c316a937e4e7cbaa3e32209`, cinq commits devant la référence locale `origin/fonctionnalite/profils-agents`. Le code suivi et l’index étaient propres. L’audit A et la passation historique étaient non suivis.

Après la mission, la branche, le HEAD et l’index sont identiques. Les seules nouvelles entrées sont dans `docs/design/mission-04-sexies-b/`. L’audit A et la passation historique conservent leurs empreintes. L’application, ses données, ses tests et son environnement de recette sont préservés. Aucun commit, push, merge, déploiement ou accès à Morbox.

Fichiers créés, tous sous le dossier de la galerie :

- Entrée et modules · `index.html`, `galerie.css`, `galerie.mjs`, `interface.mjs`, `donnees.mjs`, `filtres.mjs`, `calendriers.mjs`, `declaration.mjs`, `plages.mjs`, `collectif.mjs`, `matrices.mjs`, `pages.mjs`, `bibliotheque.mjs`.
- Documentation · `README.md`, `CONVENTIONS.md`, `REFERENCES_OPERATIONNELLES.md`, `RAPPORT.md`, `RECETTE.md`.
- Ressources · `ressources/Inter.ttf`, `ressources/Inter-OFL.txt`, `ressources/lucide.svg`, `ressources/Lucide-LICENSE.txt`, `ressources/embleme.svg`.
- Vérification · `verification/firefox.mjs`, `verification/plages.test.mjs`, `verification/recette_locale.py`.
- Captures · `captures/01-accueil-1440-clair.png`, `captures/02-planning-1440-clair.png`, `captures/03-disponibilites-390-sombre.png`, `captures/04-roues-390-sombre.png`, `captures/05-matrice-320-clair.png`.

## Correctif ergonomique · Jalon 0

- Terminé : lecture intégrale des deux cahiers des charges, de la passation historique et de la documentation B08. Consultation des règles existantes de visibilité des coordonnées et examen des composants et tests de la galerie.
- Vérifié : branche et HEAD attendus, dépôt suivi et index propres, empreintes de l’audit A et de la passation historique conformes aux relevés B08. Relevé des fichiers de la galerie effectué avant modification.
- En cours : disposition opérationnelle mobile, accès aux commandes secondaires, navigation à cinq onglets et vue personnelle Semaine.
- Reste : densité PC, matrice, coordonnées, statut graphique, vérifications Firefox, captures et documentation.
- Difficultés : aucune bloquante. Les contrôles de surface mesureront la partie visible du calendrier entre l’en-tête et la barre inférieure.
- Reprise : réutiliser les frises et les filtres dans la disposition mobile, puis contrôler la place effective des lignes et créneaux.

## Correctif ergonomique · Jalon 1

- Terminé côté code : B-R01 à B-R09 raccordés à la galerie existante. Les deux calendriers mobiles utilisent la hauteur restante, avec commandes secondaires à la demande, navigation à cinq onglets et semaine personnelle verticale. Sélecteur de statuts graphique, contacts d’annuaire et densité des grilles en place.
- Vérifié : syntaxe des modules principaux, provenance des coordonnées et visibilité issue des règles de l’annuaire. Seuls des fichiers de la galerie ont été touchés.
- En cours : contrôles de surface visible, interactions Firefox et inspection des captures.
- Reste : traiter les anomalies révélées par la recette et actualiser les documents de référence.
- Difficultés : les mesures de figement doivent distinguer un défilement nécessaire d’une grille entièrement visible.
- Reprise : lancer la recette Firefox du correctif avec les dimensions imposées, puis vérifier les gestes et l’absence de régression des composants conservés.

## Correctif ergonomique · Jalon 2

- Terminé : mise à jour des conventions, des références opérationnelles et de la recette. Revue des cinq captures du correctif.
- Vérifié : première passe ciblée Firefox réussie. À 320 × 740, 425 px de planning et 474 px de calendrier personnel sont visibles sans défilement. En paysage 740 × 390, les deux fenêtres restent accessibles avec 123 et 170 px. La sélection des statuts a été effectuée au toucher puis au clavier dans le scénario de modification.
- En cours : dernières vérifications du rendu à 320 et passe de non-régression des parcours repris de B08.
- Reste : joindre les captures finales, vérifier le périmètre et clôturer le rapport.
- Difficultés résolues : le premier contrôle a détecté une hauteur de 388 px pour le planning à 320. Le compteur a rejoint la barre de recherche et la date est passée au format court.
- Reprise : rejouer la passe ciblée et la suite B08 sur la galerie, puis comparer les empreintes des fichiers protégés.

## Correctif ergonomique · Jalon 3 · Livraison technique

- Terminé : B-R01 à B-R09, documentation actualisée et cinq captures finales. Le correctif prolonge la direction P2/C2 validée lors de la première recette humaine.
- Vérifié : deux passes Firefox 161.0 réussies, 6 tests de plages réussis, différences et empreintes des références contrôlées.
- En cours : aucun travail technique en attente.
- Reste : recette physique finale par le responsable selon [RECETTE.md](RECETTE.md#recette-du-correctif-b-r01-à-b-r09).
- Difficultés résolues : réduction des commandes à 320 px, y compris un débordement d’un pixel décelé après avoir empêché le retour à la ligne des onglets. L’accès BiDi utilise un serveur éphémère en boucle locale autorisé pour les contrôles.
- Prochaine action : ouvrir les deux calendriers sur Android physique, barres du navigateur visibles, puis dérouler les neuf parcours du correctif.

### Traçabilité

| Correction | Réalisation |
| --- | --- |
| B-R01 | Fond de ligne et colonne figée différenciés pour Moi dans Jour, Semaine et Mois. Ordre, critères et couleurs des créneaux conservés. |
| B-R02 | Téléphone et e-mail fictifs visibles dans l’annuaire sous forme de liens distincts de la fiche. Visibilité des agents désactivés et de leurs coordonnées limitée à la lecture administrative simulée. |
| B-R03 | Calendriers, matrices et grands tableaux exploitent la largeur utile sur PC. Les limites de hauteur suivent la fenêtre et les repères restent figés. |
| B-R04 | Colonnes et espacements ajustés, date et commande Dates regroupées. Libellés, symboles, protections, provenances et poignées restent visibles. |
| B-R05 | Zone de calendrier visible dès l’ouverture sur téléphone. Recherche, filtres et tri à la demande dans le planning. Déclarer dans l’en-tête et actions collectives dans le menu du calendrier. Matricule visible pour distinguer les homonymes. |
| B-R06 | Rectangles de statuts configurables avec une seule sélection, bordure, coche et libellé complet. Formulaire commun, roues et précision à la minute conservés. |
| B-R07 | Commandes resserrées, fond non déclaré neutre et jour courant repéré principalement dans les en-têtes. Accueil et couverture allégés, administratifs maintenus. |
| B-R08 | Couverture dans Quotidien et en quatrième position dans la barre mobile. Compteurs et détails de périodes illustratifs. |
| B-R09 | Semaine personnelle verticale, sept colonnes, axe commun et en-têtes figés. Toucher une journée ouvre Jour en conservant la date choisie. |

### Vérifications du correctif

Dans Firefox, la hauteur du calendrier a été mesurée à l’ouverture, avant défilement de la page, entre le haut de la grille et la barre de navigation. Résultats identiques en clair et sombre sur chaque format.

| Fenêtre | Planning Jour | Mes dispos Jour |
| --- | ---: | ---: |
| 320 × 740 | 427 px | 474 px |
| 390 × 844 | 531 px | 578 px |
| 740 × 390 (paysage) | 123 px | 170 px |

- Passe ciblée **B-R01 à B-R09** à 1440 × 900, 1920 × 1080, 390 × 844, 320 × 740 et 740 × 390, en clair et sombre. Contrôles de la ligne personnelle dans les trois vues, des coordonnées selon les droits, de la largeur PC avec menu réduit, des cinq onglets, des filtres, du zoom et des données anciennes. Semaine verticale proportionnelle, en-têtes et accès aux bornes vérifiés. Création et modification par sélection graphique au geste tactile simulé et au clavier. Contraste minimal mesuré à 6,07:1 sur les six couleurs fictives de départ.
- Passe de non-régression B08. 144 contrôles de rendu sur 24 routes aux trois tailles de référence et deux thèmes. Parcours des menus et habilitations, formulaires, frise PC, roues, recouvrement, copie et suppression, statuts configurables, déplacements des matrices au clavier, à la souris et au toucher synthétique. Aucun débordement de page, aucune erreur JavaScript et aucun appel HTTP externe dans les deux passes.
- Tests de plages : 6 réussis, 0 échec, 0 ignoré. Syntaxe des modules et contrôles d’espaces conformes. Suites Django non exécutées, le diff applicatif et le diff indexé étant vides.
- Revue des cinq captures du correctif. [Planning à 320](captures/correctif-planning-320-clair.png) · [Semaine personnelle à 390](captures/correctif-semaine-390-sombre.png) · [Sélection des statuts à 390](captures/correctif-statuts-390-sombre.png) · [Annuaire à 390](captures/correctif-annuaire-390-sombre.png) · [Matrice à 1920](captures/correctif-matrice-1920-clair.png)

```bash
node docs/design/mission-04-sexies-b/verification/plages.test.mjs
python3 docs/design/mission-04-sexies-b/verification/recette_locale.py --correctif
python3 docs/design/mission-04-sexies-b/verification/recette_locale.py
```

La couverture reste une illustration sans moteur ni notifications réelles. Le clavier virtuel, les barres et zones sûres du navigateur ainsi que le confort tactile prolongé restent à éprouver sur Android physique. Les mesures Firefox sont faites en fenêtre émulée. La validation humaine du correctif relève du responsable.

### Fichiers et intégrité

- Composants et styles modifiés : `galerie.css`, `galerie.mjs`, `interface.mjs`, `calendriers.mjs`, `filtres.mjs`, `declaration.mjs`, `donnees.mjs`, `pages.mjs` et `matrices.mjs`.
- Documents modifiés : `CONVENTIONS.md`, `REFERENCES_OPERATIONNELLES.md`, `RAPPORT.md`, `RECETTE.md` et `README.md`. Vérification modifiée : `verification/firefox.mjs`. Cinq nouvelles captures suffixées par leur écran, taille et thème sous `captures/`.
- Avant et après : branche `fonctionnalite/profils-agents`, HEAD `853caa4003834c450c316a937e4e7cbaa3e32209`, cinq commits devant la référence locale `origin/fonctionnalite/profils-agents`. Le code suivi et l’index sont intacts. Les fichiers de la galerie restent non suivis. Les empreintes de l’audit A et de la passation historique concordent avec les relevés initiaux.
- Application, données, conteneurs, images et volumes préservés. Aucun commit, push, merge, déploiement ou accès à Morbox. Les commandes de consultation PC et smartphone figurent dans le [README](README.md).

Correctif réalisé avec la collaboration de ChatGPT (OpenAI) et Codex.

## B-R10 · Largeur adaptative sur ordinateur

La recette visuelle de B-R01 à B-R09 est jugée satisfaisante par le responsable. B-R10 étend à l’ensemble des pages le principe de largeur appliqué aux grilles par B-R03. Sur ordinateur, la largeur disponible hors navigation latérale est le comportement de référence pour sexies C et D.

La galerie utilise des colonnes pour les blocs d’accueil, de couverture, d’annuaire, de demandes et de réglages quand la largeur le permet. Les tableaux conservent leur structure. Les champs de recherche et les blocs de lecture restent dimensionnés à leur contenu. Les fiches, saisies individuelles et dialogues gardent leur largeur adaptée. L’accueil et la couverture restent des illustrations provisoires.

La vérification ciblée Firefox a confirmé l’usage de toute la largeur utile sur 14 routes à 1920 × 1080 avec le menu latéral déployé puis réduit. À 1440 × 900, la couverture, l’annuaire et les demandes ont été vérifiés en deux colonnes. Les largeurs du panneau de référentiel et de la fenêtre d’ajout d’un agent ont été contrôlées. La revue des captures temporaires a porté sur l’accueil, la couverture, l’annuaire et les demandes. À 320 × 740, les cartes restent en une colonne et les calendriers montrent toujours 427 px de planning et 474 px de disponibilités, sans défilement initial. Aucun débordement horizontal global, aucune erreur JavaScript et aucun appel HTTP externe dans la passe ciblée. Les campagnes B08 et Django n’ont pas été relancées pour cet ajustement.

```bash
python3 docs/design/mission-04-sexies-b/verification/recette_locale.py --largeurs
```

Six fichiers actualisés dans la galerie : `galerie.css`, `pages.mjs`, `verification/firefox.mjs`, `CONVENTIONS.md`, `RECETTE.md` et ce rapport. La branche `fonctionnalite/profils-agents` reste sur `853caa4003834c450c316a937e4e7cbaa3e32209`. Le code suivi, l’index, l’audit A et la passation historique sont intacts. La recette humaine de B-R10 reste à effectuer selon la [grille ciblée](RECETTE.md#vérification-ciblée-b-r10).

Ajustement réalisé avec la collaboration de ChatGPT (OpenAI) et Codex.
