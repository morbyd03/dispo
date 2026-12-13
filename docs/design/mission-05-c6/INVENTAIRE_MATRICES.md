# C6.2-A · Inventaire des matrices

Lecture des sources au commit `3bcfb684983fcc8a235449a3d38ae582ee3ad714`,
sur `fonctionnalite/profils-agents`. Le responsable a confirmé que C6-O01
et C6-O02 concernent les cinq matrices éditables. À 1 280 × 600, une
seule ligne complète a été signalée sur la matrice des habilitations.
Le défilement du menu latéral fonctionne correctement. Il relève d'une
région indépendante de la grille.
[Registre des observations](../../audits/mission-05-c6/ARBITRAGES.md#retours-de-la-présentation-du-13-décembre-2026)

## Écrans et sources

| Matrice | Route | Lignes | Colonnes métier et particularités |
|---|---|---|---|
| Fonctions | `/agents/fonctions/` | Agents | Fonctions, en-tête sur une ligne, attribution et retrait. Une fonction peut conduire à proposer l'attribution d'un profil. |
| Qualifications | `/agents/qualifications/` | Agents | Qualifications groupées par catégories, en-tête sur deux lignes en présence de groupes, dates de validité et qualifications archivées à part. |
| Profils attribués | `/habilitation/matrice/profils/` | Agents | Profils, y compris le rôle administrateur réservé et les protections relatives aux profils archivés ou protégés. |
| Habilitations individuelles | `/habilitation/matrice/individuelles/` | Agents | Droits groupés par domaine, droits directs et sources héritées consultables dans la cellule. |
| Gestion des profils | `/habilitation/matrice/gestion/` | Profils d'habilitations | Droits du profil, création en ligne, panneau de profil, profils réservés, protégés ou archivés. |

Les deux premières partagent le contrôleur `qualifications_collectives.py`,
la page, le fragment de résultats et le script `qualifications_collectives.js`.
Les trois autres partagent `matrices_habilitations.py`, la page
`liste_habilitations.html`, le fragment `_table_habilitations.html` et
le script `matrices_habilitations.js`. Les cinq utilisent le socle
`base.html` et chargent `gestion_agents.css`, `annuaire.css` et
`qualifications_collectives.css`. Les trois matrices d'habilitations
ajoutent `habilitations.css`. Le tri et la recherche dynamiques passent
par `recherche_dynamique.js`. `ordre_matrices.js` est commun aux cinq.
[Routes](../../../app/planning/urls.py) ·
[Gabarit fonctions et qualifications](../../../app/planning/templates/planning/qualifications_collectives.html) ·
[Fragment fonctions et qualifications](../../../app/planning/templates/planning/_resultats_matrice.html) ·
[Gabarit habilitations](../../../app/planning/templates/planning/liste_habilitations.html) ·
[Fragment habilitations](../../../app/planning/templates/planning/_table_habilitations.html)

L'aperçu des modifications des fonctions et qualifications utilise
aussi `.conteneur-matrice`, hors `.zone-matrice`. C'est un tableau de
relecture **Agent / Fonction ou compétence / Changement / Avant / Après**,
avec les confirmations sous le tableau. La confirmation des habilitations
présente le bilan en listes. Ces écrans appartiennent aux parcours des
cinq matrices et doivent être pris en compte si le style commun évolue.
[Aperçu fonctions et qualifications](../../../app/planning/templates/planning/previsualisation_qualifications.html#L40) ·
[Confirmation des habilitations](../../../app/planning/templates/planning/confirmation_habilitations.html)

## Hauteur et défilement · C6-O01

- `theme.css` applique `overflow: auto` à `.conteneur-tableau-agents`.
  Les deux axes défilent donc à l'intérieur de cette région. La page
  peut défiler pour atteindre la grille, dont le plafond dépend de la
  taille de la fenêtre. La navigation latérale a sa propre région
  défilante et ne calcule pas la hauteur de la grille.
  [Socle des conteneurs](../../../app/planning/static/planning/css/theme.css#L233) ·
  [Navigation](../../../app/planning/static/planning/css/navigation.css#L14)
- Le conteneur des cinq matrices est dans `.zone-matrice`. Par défaut,
  son maximum vaut `60dvh` et son minimum `6rem`. À partir de 801 px
  de largeur, le maximum devient
  `min(60dvh, max(15rem, calc(100dvh - 29rem)))`.
  À 600 px de haut et avec une racine à 16 px, le calcul donne
  `min(360, max(240, 136))`, soit **240 px en tout**. La soustraction de
  `29rem` est forfaitaire. Elle ne suit pas la hauteur effectivement
  occupée par les commandes, les filtres ou la légende. L'aperçu de
  confirmation des qualifications reste au maximum de `60dvh`.
  [Règles de hauteur](../../../app/planning/static/planning/css/qualifications_collectives.css#L85)
- Le `thead` reste collé en haut de la région. Toutes les matrices
  d'habilitations ont deux rangées d'en-têtes. Les noms de groupes et
  de colonnes peuvent prendre plusieurs lignes et les poignées de
  réorganisation ont une largeur minimale. Les en-têtes, les cellules
  détaillées et les dates consomment une partie de la hauteur utile.
  `qualifications_collectives.js` mesure le `thead` pour régler le
  décalage d'ancrage et de défilement, sans agrandir le conteneur.
  [En-têtes fixes](../../../app/planning/static/planning/css/qualifications_collectives.css#L113) ·
  [Mesure de l'en-tête](../../../app/planning/static/planning/js/qualifications_collectives.js#L197)
- La barre de préparation est une sœur du fragment de qualifications et
  fonctions dans `.zone-matrice`. Elle est hors de ce conteneur dans la
  page des habilitations. Le style commun la colle en bas au-dessus de
  la réserve de navigation mobile. Son contenu peut se replier sur
  plusieurs lignes ou inclure des opérations masquées. Les scripts
  l'affichent lorsque le lot contient des opérations, sans retrancher
  sa hauteur du plafond de la grille. Le gabarit d'habilitations garde
  la commande de prévisualisation accessible sans JavaScript. Suivant
  la position de défilement, la barre peut occuper ou recouvrir une
  partie de la surface visible.
  [Barre des fonctions et qualifications](../../../app/planning/templates/planning/qualifications_collectives.html#L47) ·
  [Barre des habilitations](../../../app/planning/templates/planning/liste_habilitations.html#L71) ·
  [Style de la barre](../../../app/planning/static/planning/css/qualifications_collectives.css#L313)

| Fenêtre PC à 100 % | Maximum CSS de la matrice, en-têtes inclus |
|---|---:|
| 1 366 × 768 | 304 px |
| 1 280 × 800 | 336 px |
| 1 280 × 720 | 256 px |
| 1 280 × 600 | 240 px |
| 1 024 × 768 | 304 px |

Ces plafonds ont été vérifiés à DPR 1 dans Firefox avec les feuilles
réelles sur un fragment fictif. Le plafond commun explique pourquoi le
défilement de la page ne rend pas plus de lignes visibles dans la
grille. Pour expliquer précisément
la ligne unique signalée, il reste à mesurer la hauteur du `thead`,
des cellules et de la barre sur le rendu réel de l'onglet concerné.
Ces valeurs dépendent des catalogues affichés et de l'état du lot.

## Colonnes et identification · C6-O02

| Écrans | Colonnes avant les données métier | Particularités |
|---|---|---|
| Fonctions et qualifications | Sélection, Nom, Prénom, Matricule, Grade, Statut | Nom et prénom peuvent donner accès à la fiche. Le grade utilise le galon, si présent, et le libellé. Statut peut aussi signaler une ligne en lecture seule. |
| Profils attribués et habilitations individuelles | Sélection, Nom, Prénom, Matricule, Grade, Statut | Le nom retombe sur le matricule si le nom de famille est vide. Le grade est textuel. Le lien vers la fiche conserve le contexte. |
| Gestion des profils | Sélection, Nom, Titulaires | Nom signifie nom du profil, inclut l'indication d'archivage et peut ouvrir le panneau de profil. Titulaires est un compte triable. |

La colonne Sélection porte une commande. Les trois colonnes figées des
matrices d'agents sont Sélection, Nom et Prénom. À 1 280 px et avec une
racine à 16 px, elles réservent ensemble environ 323 px selon les
largeurs CSS, avant Matricule, Grade et Statut. Dans les matrices de
fonctions et qualifications, le grade réserve au moins 152 px, et les
colonnes métier ordonnables au moins 128 px chacune. L'en-tête
Matricule de ce gabarit n'a pas la classe `.matricule-matrice`.
Il hérite des règles générales de retour à la ligne et du bouton de
tri. Les habilitations imposent à cet en-tête un minimum de `6.6rem`
et gardent ses liens de tri sur une ligne. Pour la gestion des profils,
la largeur réservée au Nom peut atteindre `14rem`.
[Largeurs et repères figés](../../../app/planning/static/planning/css/qualifications_collectives.css#L133) ·
[Largeurs des colonnes métier](../../../app/planning/static/planning/css/qualifications_collectives.css#L209) ·
[Ajustements des habilitations](../../../app/planning/static/planning/css/habilitations.css#L128)

À arbitrer en maquette, le nom et le prénom visibles peuvent être
regroupés si les deux informations restent lisibles et si leurs tris
restent disponibles. Les homonymes et noms incomplets exigent un repère
distinctif accessible, en préservant notamment les zéros initiaux du
matricule quand il sert à l'identification. Le grade, le statut et les
titulaires demandent une vérification d'usage avant de les proposer
comme colonnes masquables. Les états de lecture seule, d'archivage et
les sources héritées doivent rester accessibles. La liste des colonnes
masquables reste à valider.

## Référence B08 et mutualisation à examiner

B08 regroupe le nom et le prénom dans une colonne figée, avec le
matricule en dessous. Sa région défile également sur les deux axes. Sur
PC, son plafond est `max(220px, 100dvh - var(--top) - 100px)`, soit
436 px à 600 px de haut pour un en-tête global de 64 px. À faible
largeur, une règle dédiée réserve aussi la navigation du bas. Ces
écarts donnent des variantes de comparaison pour C6.2. Les tris, les
états de cellule et les confirmations de l'application doivent rester
accessibles dans les maquettes.
[Rendu des matrices B08](../mission-04-sexies-b/matrices.mjs#L118) ·
[Styles de hauteur B08](../mission-04-sexies-b/galerie.css#L576)

- **Socle existant.** Conteneur défilant, en-tête fixe, identification
  collante, composants d'ordre et de poignée, recherche dynamique,
  en-têtes triables, styles de la barre et composants de cellule.
  Le modèle `PreferenceOrdreMatrice` enregistre uniquement l'ordre par
  compte et par matrice. Les identifiants de déplacement concernent
  les colonnes métier et leurs groupes. Les décalages collants et
  certaines règles positionnelles, comme `td:nth-child(5)` pour le grade,
  devront être pris en compte si les colonnes d'identification changent.
  [Préférences d'ordre](../../../app/planning/preferences_matrices.py) ·
  [Ordre des matrices](../../../app/planning/static/planning/js/ordre_matrices.js) ·
  [Composant d'ordre](../../../app/planning/templates/planning/composants/ordre_matrice.html)
- **Pistes pour C6.2.** Comparer le défilement vertical de la page à une
  région de hauteur réellement disponible, avec en-têtes et actions
  accessibles dans les deux cas. Comparer les filtres regroupés et
  repliables, la légende repliable, l'aide à la demande, le grade compact,
  les options d'identification et la place des en-têtes à l'ouverture
  de la barre. Prévoir des cas avec et sans lot, libellés longs,
  homonymes, groupes et actions masquées, au clavier et sur smartphone.
- **États distincts.** Les fonctions et qualifications et les
  habilitations ont leurs propres scripts de lot, formats de brouillon
  de session et validations serveur. Les mises à jour de la recherche
  remplacent le fragment de résultats. L'affichage, les tris, les
  filtres, les sélections et les modifications préparées doivent rester
  cohérents. Les dates, les droits hérités, les protections de comptes
  et de profils ainsi que la création de profils restent propres à leurs
  parcours. La mutualisation proposée porte sur la présentation.
  [Lots fonctions et qualifications](../../../app/planning/static/planning/js/qualifications_collectives.js) ·
  [Lots d'habilitations](../../../app/planning/static/planning/js/matrices_habilitations.js) ·
  [Recherche dynamique](../../../app/planning/static/planning/js/recherche_dynamique.js)

Les futurs arbitrages propres aux matrices pourront recevoir des
références supplémentaires. L’état de G1 à G17 est suivi dans le
[registre](../../audits/mission-05-c6/ARBITRAGES.md#arbitrages-graphiques-g1-à-g17).
