# Mission 05 · C6.4a — Frises PC communes, lecture et éditeur

Base validée `07caa80` sur `developpement`, synchronisée avec GitHub.
Travaux sur `fonctionnalite/c6-4a`, avec la collaboration de ChatGPT
(OpenAI) et Codex.

| Étape | Objet | État |
|---|---|---|
| C6.4a-1 | Glissières et accessibilité de l’éditeur hebdomadaire | Clôturée après validation humaine |
| C6.4a-2 | Rendu PC commun et repères | Recette humaine validée |
| C6.4a-3 | Libellés et intégration de l’éditeur | Recette humaine validée |

## C6.4a-1 · Glissières et accessibilité

Le rapport C6.3a établit que le rendu désactive les deux glissières
pendant la projection. Le navigateur retire alors leur focus.
Le correctif doit distinguer cette attente des cas de lecture seule
et conserver la précision des bornes et des occurrences. Le décalage
d’annonce entre les champs exacts et les glissières au quart d’heure
est suivi sous C52C-O02.
[Rapport C6.3a](LIVRAISON_MISSION_05_C6_3A.md#c63a-o01--glissières-de-léditeur-hebdomadaire)

### Correctif

L’attente de projection conserve le focus des glissières et des
sélecteurs d’occurrence éditables. Leur état temporaire
`aria-disabled` est accompagné d’un verrou au clavier et au pointeur.
Les gestionnaires gardent le contrôle d’éditabilité et rétablissent
la valeur affichée si le navigateur émet un événement pendant
l’attente. Tab et Maj+Tab restent disponibles. Les bornes en lecture
seule conservent leur désactivation native. Le brouillon continue de
traiter une seule projection à la fois et d’ignorer les réponses
arrivées après annulation.

Pour C52C-O02, l’annonce distingue la position au quart d’heure et
l’heure exacte quand elles diffèrent. Par exemple, « Curseur 11:15 ·
Borne de début 11:17 ». Pour une heure répétée, elle précise l’occurrence
de la borne. Les contrôles sont reliés au message d’état et aux erreurs
de saisie. La piste reprend la bordure de contrôle et le contour de
focus de C6.3a. En contraste forcé, elle utilise les couleurs système.

Fichiers concernés : `editeur_hebdomadaire.mjs`,
`editeur_hebdomadaire.css`, `_editeur_hebdomadaire.html` et
`editeur_hebdomadaire.test.mjs`.

### Vérifications ciblées

| Vérification | Résultat |
|---|---|
| Chromium, référence `07caa80` | Défaut reproduit sur Début et Fin. Pendant la réponse retardée, chaque glissière devient désactivée et perd le focus. La valeur native de 11:15 est la seule annoncée pour une borne à 11:17. |
| Chromium, correction | Focus conservé sur Début et Fin pendant la projection. Appuis répétés, Fin et clic neutralisés. Tab quitte la glissière et la réponse ne reprend pas le focus. Une seule requête est envoyée pour chaque ajustement accepté. Saisie et focus conservés après erreur réseau et refus. Réponse tardive ignorée après abandon de la saisie. |
| Chromium, bornes et contraste | Début d’un créneau entamé désactivé nativement, fin à 24:00 acceptée. Passage de la première à la seconde occurrence de 02:17 sans perte de précision ni du focus du sélecteur. Les événements reçus pendant l’attente ne modifient ni la borne ni son occurrence. Contour de focus contrôlé en contraste forcé émulé. |
| Firefox sans interface, correction | Les deux glissières restent focalisées pendant la réponse retardée et leur valeur reste stable sous les appuis répétés. Le banc déclenche `change` après l’événement clavier natif `input`, car la fenêtre ne possède pas le focus système. La tabulation et la perte de focus native de référence sont établies dans Chromium pour cette campagne. |
| JavaScript | 22 tests réussis, aucun ignoré, dans les fichiers de l’éditeur et de composition. Un nouveau cas couvre l’annonce hors quart d’heure, l’occurrence et 24:00. |
| Django | 4 tests réussis, aucun ignoré. Rendu de l’éditeur et statuts configurés, bornes exactes de l’heure répétée, projection sur les deux occurrences et rejet du saut, protection du passé quand l’horloge avance. Le premier lancement avait repris l’horloge figée du navigateur de recette. Les quatre cas ont été rejoués avec le réglage de test sans cette horloge. |

Les contrôles ont utilisé un serveur et une base SQLite fictive dédiés.
Les suites complètes sont réservées à la clôture du lot.
La restitution effective de l’annonce et du verrou temporaire avec un
lecteur d’écran réel reste **ouverte**. Le contraste forcé sous Windows
réel reste suivi au registre.

### Recette humaine · 2 à 3 minutes

Le responsable valide la recette humaine et clôture C6.4a-1.
**C6.3a-O01 est résolue**. Les deux glissières gardent le focus pendant
une projection et la tabulation reste disponible.
La restitution avec un lecteur d’écran réel reste à vérifier.

Utiliser la semaine fictive du 19 au 25 octobre 2026, avec l’horloge
de recette placée le lundi 19 à midi, heure du centre.

1. **Mardi 20, environ 1 min.** Sélectionner le créneau 11:17–14:00.
   Cliquer dans le champ Début, passer à sa glissière par Tab et appuyer
   deux fois sur la flèche droite en laissant chaque ajustement se
   calculer. Le contour reste sur la glissière. Faire de même depuis
   le champ Fin, puis quitter la glissière avec Tab.
2. **Lundi 19, environ 30 s.** Sélectionner le créneau 11:00–15:00.
   Cliquer dans le champ Fin, puis appuyer sur Maj+Tab. Le focus rejoint
   le champ Début en sautant sa glissière désactivée. Fin reste utilisable.
3. **Dimanche 25, environ 30 s.** Sélectionner le créneau qui commence à
   02:17. Passer de la première à la seconde occurrence du début.
   Le champ affiche toujours 02:17 et le sélecteur reste focalisé.
   Abandonner le brouillon pour rétablir les valeurs de départ.

## C6.4a-2 · Rendu PC commun et repères

Le commit intermédiaire `36990c8` a été poussé sur la branche du lot après
validation de C6.4a-1. Il sert de référence aux captures avant/après.

La feuille `frise_civile.css` regroupe les primitives déjà partagées avec
le mobile et les aperçus et porte la variante `.frise-horizontale`.
L’axe, les pistes, les dates et les créneaux ont une définition commune aux
deux modes PC. Le gabarit hebdomadaire garde ses points d’entrée de
lecture et d’édition. Le panneau, les poignées, le clic horaire et la
barre d’actions restent liés à l’éditeur.

L’heure courante est placée à l’ouverture sur l’axe civil côté serveur.
Dans l’éditeur, l’horloge déjà synchronisée continue de mettre à jour le
même repère. La ligne à deux occurrences réserve 104 px pour conserver
deux créneaux de 42 px et les marges de 5 px dans les deux moitiés de
piste. La bordure graphique des créneaux se dessine via une couche
indépendante afin de garder la largeur réelle d’une minute.

## C6.4a-3 · Libellés et intégration de l’éditeur

Le rendu initial et les segments recalculés adoptent le même placement
des codes, horaires et frontières contiguës. Les horaires visibles
suivent les bornes civiles du segment dessiné. Le détail accessible
garde les bornes de la portion et identifie l’occurrence du segment
lors des transitions. La position et la largeur continuent de
provenir de la projection civile à la minute et aux bornes exactes.
Les libellés s’adaptent à l’espace réel, et l’infobulle reste
accessible au clavier et à la souris.

### Vérifications ciblées C6.4a-2 et C6.4a-3

| Vérification | Résultat |
|---|---|
| Firefox et Chromium, lecture et édition | Axe de 21 px, colonne de 100 px, lignes ordinaires de 52 px, créneaux de 42 px avec arrondi de 4 px. Carte ajustée au contenu. Formats contrôlés 1440 × 900 et 1024 × 768 en lecture, 1280 × 800 et 1280 × 600 en édition. La barre d’actions reste accessible à 600 px de haut. |
| Sélection et repères | Cadre de 2 px superposé à la ligne, barre du jour courant de 3 px et trait de l’heure courante. Fond courant mesuré identique au fond ordinaire. Les captures montrent la coexistence des repères lorsque le jour courant est sélectionné. |
| Contraste forcé émulé, Chromium | Cadre, deux repères de l’heure actuelle, contour pointillé du saut et séparation en tirets de l’heure répétée contrôlés. |
| Libellés et transitions | Les deux niveaux d’automne mesurent 42 px. À la reprojection en mars, les libellés suivent les segments de part et d’autre du saut. Un clic dans l’heure inexistante ne place aucun repère. La largeur d’une minute reste proportionnelle à la piste. Le détail des créneaux courts reste disponible au focus. Firefox sans interface a nécessité l’émulation de l’événement de focus pour contrôler l’infobulle. |
| Édition, Chromium | Insertion à la minute cliquée, déplacement de la poignée de fin, suppression, annulation et rétablissement vérifiés. Une modification saisie à 14:17 reprojette le créneau avec ses horaires exacts et préserve la séparation des créneaux contigus. |
| Conflit, Chromium | L’enregistrement dans un second onglet fait apparaître le conflit sur la ligne du premier. Son enregistrement est bloqué et la reprise proposée. La donnée fictive a été rétablie après l’essai. |
| Mobile, Firefox et Chromium | Bascule à 390 px, frise mobile visible, frise PC masquée et absence de débordement horizontal. Les tests de navigation et de rendu des aperçus complètent le contrôle. |
| JavaScript | 44 tests ciblés réussis dans les modules de frise, de calendrier PC et mobile, d’édition, de composition et de synchronisation. |
| Django | 21 tests ciblés réussis. Projection civile, lecture et habilitations, repère courant des deux occurrences, navigation, aperçu de déclaration, recouvrement et conflit. |

### Captures sur les mêmes données fictives

Les trois paires ci-dessous sont retenues pour la livraison.

| Scénario | Avant · `36990c8` | Après · candidat C6.4a |
|---|---|---|
| Lecture claire à 1440 × 900 | [Avant](captures/mission-05-c6-4a/lecture-1440-clair-avant.png) | [Après](captures/mission-05-c6-4a/lecture-1440-clair-apres.png) |
| Édition sombre à 1280 × 800, jour courant sélectionné | [Avant](captures/mission-05-c6-4a/editeur-1280-sombre-avant.png) | [Après](captures/mission-05-c6-4a/editeur-1280-sombre-apres.png) |
| Heure répétée en lecture sombre à 1440 × 900 | [Avant](captures/mission-05-c6-4a/automne-1440-sombre-avant.png) | [Après](captures/mission-05-c6-4a/automne-1440-sombre-apres.png) |

### Recette humaine · environ 5 minutes

Le responsable a validé C6.4a-2 et C6.4a-3 en lecture et en édition.
Le contrôle complémentaire dans des profils Chromium neufs a confirmé
le chargement de `frise_civile.css`, les six lignes ordinaires de 52 px
et la ligne de 104 px pour l’heure répétée. Les créneaux mesurent 42 px
avec 4 px d’arrondi. Le cadre G11 garde la couleur de fond du dimanche
et coexiste avec les deux repères de G4 sur le jour courant.

1. **Lecture PC, 1 min.** Ouvrir la semaine fictive du 19 au 25 octobre
   2026 en consultation. Vérifier la carte compacte, le lundi sélectionné
   et les deux repères de l’heure actuelle. Comparer un jour vide au
   créneau IND du mercredi. Donner le focus aux petits créneaux du mardi
   vers 07:52 pour lire leurs horaires.
2. **Édition PC, 1 min 30.** Sur le créneau du mardi à 11:17, saisir une fin
   à 14:17. Vérifier le libellé et le contour provisoire. Ajuster avec
   une poignée, annuler puis rétablir. Sur une zone future libre du
   mercredi, cliquer un horaire et essayer **Insérer à l’heure cliquée**.
   Abandonner le brouillon.
3. **Changements d’heure, 1 min 30.** Le dimanche 25 octobre, observer les
   deux niveaux et sélectionner la première puis la seconde occurrence.
   Le dimanche 28 mars 2027, cliquer dans le saut entre 02:00 et 03:00,
   puis observer les morceaux du créneau de part et d’autre. Le clic
   dans le saut ne place aucun repère.
4. **Fenêtre basse et mobile, 1 min.** À 1280 × 600, faire défiler
   l’éditeur jusqu’aux champs et vérifier l’accès à la barre d’actions.
   Passer à une largeur de 390 px et vérifier l’accès à Jour ou Semaine
   et le détail tactile d’un créneau.

### Suivis ouverts

- **C52C-O02**. L’annonce rend distinctes la position de la glissière et
  l’heure exacte de la borne, avec l’occurrence lorsqu’elle s’applique.
  La restitution de ces valeurs et du verrou temporaire reste à
  vérifier avec un lecteur d’écran réel.
- **VER-07**. Le contraste forcé est vérifié en émulation Chromium.
  L’essai sous Windows réel et la revue transversale C6.7 restent ouverts.
- Les commandes PC et D3 restent affectés à C6.4b. Les adaptations
  mobiles et la recette physique restent dans les lots prévus au
  registre.
  [Registre des arbitrages](audits/mission-05-c6/ARBITRAGES.md#vérifications-restant-à-réaliser)

## Validation technique finale

Les suites Django ont été exécutées sur l’image candidate, dans un
conteneur éphémère sans réseau, avec une base de test et un espace
`/data` en mémoire. La suite JavaScript couvre les 20 fichiers
applicatifs de `tests_js`.

| Vérification | Réussis | Ignorés | Échecs |
|---|---:|---:|---:|
| Django standard (1 263 tests) | 1 222 | 41 | 0 |
| Django avec `config.settings_concurrence` (1 263 tests) | 1 262 | 1 | 0 |
| JavaScript (122 tests) | 122 | 0 | 0 |

La configuration concurrence exécute les 40 tests qui requièrent une
base SQLite sur disque. Le test `test_indicateurs_visuels_ssuap_et_inc`
reste ignoré dans les deux configurations, conformément à la suspension
antérieure des diagnostics historiques.

`makemigrations --check --dry-run --noinput` ne détecte aucun changement.
`check` est conforme. `collectstatic` a produit le manifeste des
ressources statiques. `git diff --check` et `git diff --cached --check`
sont conformes. L’image contient les sources de la recette humaine
validée.

## Image candidate et état Git

| Élément | Valeur |
|---|---|
| Image Docker | `dispo-local-web:mission-05-c6-4a-candidate` |
| Identifiant retourné par `docker image inspect` | `sha256:e3d6c4fb9db3ba3d485183bd9c61e4a699e236e64bd635420dfc9f3d225f9241` |
| SHA-256 du manifeste des sources | `df9cb258e3a3ea9cf9bede4ee5da4b27e8882fe623a27f6c814fedc89eba3f7c` |
| Branche et dernier commit publié | `fonctionnalite/c6-4a`, `36990c8` |

L’image a été construite depuis une copie des fichiers suivis de
`app/` et de la nouvelle feuille `frise_civile.css`. Les empreintes des
499 fichiers correspondent entre l’arbre de travail, le contexte de
construction et le contenu du conteneur. Le tag identifie le candidat
local.

Les deux serveurs Django de recette ont été arrêtés. Le conteneur actif
de Dispo conserve le même identifiant et sa base a été préservée. Les
empreintes des sept fichiers non suivis préexistants sont inchangées.

**Commit de clôture proposé** ·
`Mission 05 C6.4a : frise horizontale commune et consolidation`.
Le commit, sa publication et l’intégration dans `developpement` restent
soumis à validation.
