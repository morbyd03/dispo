# Mission 05 · C6.3a — Fondations graphiques et accessibilité

Le pilotage et le responsable ont validé techniquement C6.3a.
Le lot prend pour base `4772d41` sur `fonctionnalite/profils-agents`.
Les responsabilités des feuilles, les primitives de focus, la taille des
champs mobiles et les repères en contraste forcé sont documentés dans
l’[architecture](ARCHITECTURE.md#évolution-mission-05--c63a). L’application
de G10 et G15 à la navigation générale relève de C6.3b.

## Image et sauvegarde de référence

La recette humaine porte sur l’image locale
`dispo-local-web:mission-05-c6-3a-candidate`, identifiée par
`sha256:a7220d534a7e932426a2aff84a2171730c7708e4a299a1e8ff3dfd95a1a48ec4`.
L’archive de la sauvegarde avant basculement `20261217-145655` et
l’intégrité SQLite ont été vérifiées avant la consolidation documentaire.

## Résultats de recette

| Périmètre | Résultat consigné |
|---|---|
| PC · Firefox et Chromium | H01 à H08 validés. L’observation C6.3a-O01 a été reproduite sur les deux glissières de l’éditeur dans les deux navigateurs. |
| OnePlus 15 physique | Connexion et navigation validées. Lisibilité des champs, comportement du clavier virtuel et non-régression du formulaire commun D validés dans les parcours essayés. |
| Recette physique restante | Rotation non confirmée. Recette mobile détaillée reportée aux lots concernés. Le zoom au focus sur iPhone et le contraste forcé sous Windows réel restent à vérifier. |

Les vérifications techniques de l’implémentation ont porté sur huit
parcours en clair et sombre sous Firefox et Chromium, soit 32 paires de
captures. Chromium a aussi fourni 14 captures en contraste forcé émulé.
Sur les contrôles mesurés, les minima étaient de 3,43:1 pour les bordures
de champ sur leur environnement, 5,86:1 pour le focus et 5,06:1 pour les
traits de sélection. Les champs mobiles mesurés atteignaient 16 px.

Les tests ciblés Django ont donné 255 réussites et cinq cas ignorés en
configuration standard. Les cinq ont réussi sous `config.settings_concurrence`.
Les douze fichiers de tests JavaScript ciblés ont réussi. Ces résultats
datent de l’implémentation. La consolidation documentaire reprend les
résultats disponibles.

| Vérification | Acquis dans C6.3a | Suivi ouvert |
|---|---|---|
| VER-06 | Plancher de 16 px vérifié sur les champs mesurés. Lisibilité et clavier virtuel validés sur OnePlus 15. | Zoom au focus sur iPhone physique. |
| VER-07 | Contraste forcé vérifié en émulation Chromium sur les écrans échantillonnés. | Contraste forcé sous Windows réel et revue transversale C6.7. |
| VER-08 | Contrastes mesurés en clair et sombre sur les champs et repères échantillonnés. H01 à H08 validés sur PC. | Reprendre les mesures sur les composants modifiés en C6.3b, puis lors de la recette transversale C6.7. |

## C6.3a-O01 · Glissières de l’éditeur hebdomadaire

Le pilotage et le responsable affectent le traitement à **C6.4a**.
L’observation a été reproduite sur les glissières **Début** et **Fin**
sous Firefox et Chromium sur l’image candidate. L’antériorité est établie
par analyse statique. La reproduction sur l’ancienne image n’a pas été
effectuée. Le correctif est à instruire lors du cadrage C6.4a.

### Diagnostic accepté

La contre-expertise de Claude Code, acceptée par le pilotage, établit la
séquence suivante. Les deux champs `input[type="range"]` sont statiques
et restent dans le DOM. Leur gestionnaire `change` déclenche la projection.
Quand `historique.attente` passe à vrai, `afficherBorne()` désactive
temporairement la glissière, ce qui lui fait perdre le focus. La réactivation
après projection laisse le focus ailleurs. Le mécanisme de restauration
existant cible les fragments de la frise. Le champ texte passe en `readOnly`
et conserve son focus.

Les lignes concernées remontent au commit `d3009d1` (C5.2-C). Cette
antériorité est établie par analyse statique uniquement.

### Piste à étudier en C6.4a

Distinguer l’éditabilité réelle de l’attente de projection. Pour une
glissière normalement éditable, étudier le maintien du focus pendant
l’attente avec `aria-disabled`, la neutralisation effective des commandes
de modification et le maintien des protections existantes. Examiner aussi
le sélecteur d’occurrence. La mise en œuvre reste soumise à une autorisation
explicite.

Vérifications à prévoir en C6.4a

- Ajustements successifs au clavier sur les deux glissières, y compris les
  appuis rapides et maintenus.
- Conservation du focus pendant et après une projection lente, et
  neutralisation des interactions de modification à la souris pendant l’attente.
- Traitement des bornes réellement non éditables.
- Choix d’occurrence lors des heures répétées.
- Conservation du focus avec les lecteurs d’écran.

Les sources de reprise sont le
[gabarit des deux glissières](../app/planning/templates/planning/_editeur_hebdomadaire.html#L25),
les [styles de piste et de poignée](../app/planning/static/planning/css/editeur_hebdomadaire.css#L158)
et les [gestionnaires de saisie et de projection](../app/planning/static/planning/js/editeur_hebdomadaire.mjs#L1289).
Le [rapport C5.4](LIVRAISON_MISSION_05_C5_4.md#observations-historiques)
conserve également le suivi de C52C-O02 sur la valeur annoncée par le curseur.

## Reprise en C6.3b

Reprendre les composants communs et administratifs selon G9, G11 et G12,
ainsi que les cinq matrices, dont C6-O01 et C6-O02. Intégrer G10 et G15
dans la navigation générale avec les en-têtes de 64 px sur PC et de
56 px plus la zone de sécurité sur mobile. Les commandes des calendriers
PC et le contrôle D3 restent en C6.4b. Garder les vérifications ouvertes
dans le [registre des arbitrages](audits/mission-05-c6/ARBITRAGES.md#vérifications-restant-à-réaliser).

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
