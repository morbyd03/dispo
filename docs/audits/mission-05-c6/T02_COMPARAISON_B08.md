# Rapport C6.1-T02 · Comparaison B08 et application réelle

## Identification

- **Auteur de l'analyse** : Claude Code, Opus 5.5.
- **Date de l'analyse** : nuit du 12 au 13 décembre 2026.
- **Commit de référence** : `a8ced73c12af4a1e19d2edb51e7ce933281eb736`.
- **Branche** : `fonctionnalite/profils-agents`.
- **Méthode** : analyse statique en lecture seule.
- **Statut** : rapport d'expertise, non contractuel.
- Les recommandations ne constituent pas des décisions métier ou techniques
  définitivement validées.

[Index de l'expertise](README.md) · [Registre des arbitrages](ARBITRAGES.md)

> **Note d'archivage.** Texte reproduit sans modification à partir du rapport
> remis pendant la session. Correction ultérieure, apportée en T04 : le repli
> manuel de la barre latérale existe déjà. La question évoquée en §6 (D3) et
> en §9 ne porte que sur un repli automatique. Les « 4 éléments non suivis »
> correspondent à sept fichiers. Voir le
> [registre des arbitrages](ARBITRAGES.md#corrections-et-errata).

---

Analyse statique des sources, sans aucune modification. Le dépôt est inchangé : HEAD `a8ced73`, aucun diff ni dans l'index ni dans l'arbre de travail, et seuls les 4 éléments non suivis déjà présents.

**[V]** signale un constat vérifié dans les sources. **[H]** signale une hypothèse ou une estimation, à confirmer en recette visuelle.

---

## 1. Pourquoi B08 est préférée : synthèse

1. **La palette n'est pas en cause [V].** Les couleurs de l'application reprennent exactement celles de B08, en clair comme en sombre (`theme.css` l.37-76 et `galerie.css` l.8-65 : `#f4f5f7`, `#c52e3e`, `#dce1e8`…). L'écart vient des proportions, des bordures, de la densité et de la mise en page.
2. **Les créneaux de la semaine PC sont nettement plus fins [V].** Dans B08, une ligne mesure 52 px et le créneau 42 px, soit 81 % de la ligne. Dans l'éditeur, qui est la vue PC ordinaire d'un agent habilité, le créneau est limité à 28 px pour une ligne d'environ 51 px, soit −33 % d'épaisseur. En lecture seule, les lignes s'étirent sur la hauteur de l'écran : le créneau fait 42 px au plus, pour environ 46 % de la ligne.
3. **La piste a perdu son contraste [V].** B08 pose les créneaux sur une piste teintée (`surface-2`) et hachurée, avec un trait à chaque heure. L'application utilise un fond blanc uni et un quadrillage à quatre niveaux presque invisibles. Le créneau ressort donc moins.
4. **B08 est plus compacte et plus fine [V].** Texte courant à 14 px contre 15 px. Navigation à 13 px en gris secondaire, contre 15 px en couleur de texte. Titres de groupes en petites capitales espacées. Bordures de boutons claires (`#dce1e8`) au lieu de `#818d9e`.
5. **Les commandes de B08 sont mieux regroupées [V].** B08 place la navigation temporelle dans la carte du calendrier, sur une seule ligne, et l'action « Déclarer » dans l'en-tête de page. L'application répartit ses commandes sur deux lignes hors de la carte, avec une légende toujours visible, et le `+` existe sous trois formes.
6. **Les repères sont plus discrets dans B08 [V].** Le jour courant n'y teinte que l'étiquette du jour. Dans l'application, toute la ligne est teintée à 10 % de rouge, avec une barre latérale en plus.

Plusieurs de ces écarts **viennent d'arbitrages déjà validés** qui s'étaient éloignés de B08 :
- C2-R01 : fond uni au lieu des hachures ;
- C2-R03 : texte agrandi ;
- C2-R04 : créneaux à 52 % puis 46 % de la ligne ;
- C2-01 : hauteur adaptative ;
- C3 : quadrillage hiérarchisé à quatre heures.

Revenir vers B08 suppose donc un **nouvel arbitrage explicite**, et non une simple correction.

---

## 2. Comparaison générale chiffrée

| Propriété | B08 (`galerie.css`) | Application | Nature de l'écart |
|---|---|---|---|
| Texte courant | 14 px / 1,53 (l.36) | 15 px (`.9375rem`) / 1,5 (`theme.css` l.12, 80, 92) | Graphique |
| h1 | 24 px, graisse 740, espacement −.035em, marge 0 (l.103-104) | 24 px, 740, −.025em, marge navigateur non remise à zéro (l.93-94) | Graphique |
| h2 | 18 px, −.02em (l.105) | 18 px, 680 (l.95) | Proche |
| En-tête haut | 64 px (l.34) | 56 px (`navigation.css` l.4) | Graphique |
| Barre latérale | 234 px, fond blanc (l.33, 114) | 234 px (`14.625rem`), fond blanc (l.5, 22) | Identique |
| Logo et nom | 42 px ; 22 px, −.06em (l.118-119) | 40 px ; 18 px (l.36-38) | Graphique |
| Titres de groupes du menu | 10 px, capitales, espacement .12em, 750 (l.122) | 13 px, casse normale (l.42-46) | Graphique |
| Liens du menu | 13 px, 560, gris secondaire, rayon 6, barre active de 3 px arrondie (l.123-126) | 15 px, couleur de texte, ombre intérieure sur toute la hauteur (l.48-65) | Graphique |
| Marges du contenu | 26 px en haut, 28 px sur les côtés (l.154) | `clamp(12px, 2vw, 24px)`, réduit à 12 px sur l'écran calendrier (`theme.css` l.23, 232) | Graphique |
| Hauteur des contrôles | 38 px ; 44 px sur mobile (l.162, 273) | 38 px (`2.375rem`) ; 44 px sur mobile ou écran tactile (l.27, 86-88) | Identique |
| Bordure des boutons secondaires | `#dce1e8` (l.166) | `#818d9e` (l.51, 149), sauf la barre du calendrier ramenée à `--border` (`calendrier_personnel.css` l.447) | Graphique, voir §5 |
| Bordure des champs | `#dce1e8` (l.192) | `#818d9e` | Choix d'accessibilité, à conserver [H] |
| Cartes | rayon 8, marge 18, ombre à deux couches (l.31, 179) | rayon 8, marge 16, ombre simple (l.56, 197) | Mineur |
| Titre de page | `.page-title` avec titre, sous-titre et actions à droite (l.157) | Aucun composant commun ; h1 masqué sur le calendrier (`mes_disponibilites.html` l.36) | Composant manquant |
| Points de rupture | 760 px en portrait, 650 px, 950 × 540 (l.254) | 800 px, 950 × 540 (`navigation.css` l.178) | Accumulation (voir T03) |
| Thème sombre | Jeux de variables `data-theme` | `light-dark()`, mêmes valeurs | Identique en valeurs |

---

## 3. Semaine personnelle PC : comparaison détaillée

Fichiers de B08 : `calendriers.mjs` l.245-251 pour le gabarit, `galerie.css` l.362-402 et 587-592 pour les styles.
Fichiers de l'application : `_semaine_personnelle.html`, `calendrier_personnel.css` (CP) et `editeur_hebdomadaire.css` (EH).

| Élément | B08 | Application en lecture seule | Application avec l'éditeur (cas courant) |
|---|---|---|---|
| Hauteur de ligne | 52 px fixes (l.365) | `repeat(7, minmax(min-content, 1fr))`, étirée sur `100dvh` (CP l.197-199, 236). Minimum 53,6 px. Environ 95-100 px à 1 440 × 900 [H] | `clamp(44,8 px ; 5,7dvh ; 56,8 px)`, soit environ 51 px à 900 px de haut (EH l.55). Mesure C5.2-B : 398 px pour sept lignes et l'axe |
| Épaisseur du créneau | 42 px, marges haute et basse de 5 px (l.374) | `min(46 % ; 42 px)`, centré (CP l.337-341) | **`min(28 px ; 66 %)`** (EH l.86-89) |
| Arrondi et bordure du créneau | 4 px, sans bordure (l.374) | aucun | 3 px, bordure à 24 % (EH l.81-85) |
| Texte du créneau | code 12 px/740, horaires 11 px, passage à la ligne permis (l.374-375) | code 14 px/700, horaires 12,8 px (CP l.370-371), ajusté par mesure en JS (`frise_civile.js` l.7-26) | Dans 28 px, deux lignes ne tiennent pas : affichage sur une seule ligne ou code seul [V par calcul] |
| Colonne des jours | 90 px ; « Lun 14 » à 13 px, puis mois ou « Aujourd'hui » à 11 px (l.395, 400-402) | 100 px (`6.25rem`) ; « Lundi » à 15 px, puis « 14 déc. » à 13 px, plus des mentions de 10,5 à 11 px (CP l.203, 255-269) | 104 px (`6.5rem`) (EH l.65) |
| Écart entre les jours | filet de 1 px (l.395) | filet de 1 px (CP l.239) | identique |
| Axe horaire | ligne de 21 px, libellés de 10 px toutes les 2 h, cellule « Jour » (mjs l.246 ; css l.386) | ligne de 30 px (`1.9rem`), libellés de 12 px toutes les 4 h, puis toutes les 2 h si la largeur atteint 39rem (CP l.216-235) | identique |
| Quadrillage | trait de 1 px à chaque heure, couleur `#d7dce4` pleine (l.367) | 4 niveaux (4 h à 82 %, 1 h à 34 %, 30 min à 8 %, 15 min à 3 % de `--border`) (CP l.284-289) | 2 niveaux (4 h à 72 %, 1 h à 43 %) (EH l.75-79) |
| Fond de piste | `surface-2` et hachures à 135° (25 %) qui signifient « non déclaré » (l.362-364, 590-592) | blanc uni ; texte « Non renseigné » sur une piste vide (CP l.149) | identique |
| Jour courant | étiquette en rose pâle et texte rouge ; piste neutre (l.398, 587-589) | ligne entière mélangée à 10 % de rouge, plus une barre intérieure de 3 px (CP l.247, 253) | plus un trait rouge de 2 px pour l'heure actuelle (EH l.8-15) |
| Jour sélectionné | aucun repère persistant sur PC | rose pâle et contour de 1 px (CP l.248-252) | mélange 93/7 et contour (EH l.67-71). **Fonctionnalité C5** |
| Week-end | `#eef0f4` sur l'étiquette et la piste (l.369, 397) | `surface-alt` mélangé à 5 % de gris (CP l.244-246) | identique |
| Passé | `surface-3`, plus un voile de 14 % sur la portion écoulée (l.371-372) | `surface-alt`, date grisée (CP l.242-243) | identique |
| Conteneur | carte avec marge de 14 px ; semaine bordée, rayon 7 (l.346, 394) | surface sans marge (CP l.208) | identique |
| Commandes | une ligne dans la carte : ‹ › puis le bouton période (icône calendrier, date et plage, 43 px de haut, fond `surface-2`), puis « Aujourd'hui » en compact (mjs l.42-49 ; css l.347-351) | deux lignes hors de la carte, fixées en haut : Aujourd'hui, ‹ période ›, bouton calendrier, agent, Semaine \| Mois, puis Copier et le panneau (`_commandes_calendrier_personnel.html` l.1-91 ; CP l.431-451) | idem, avec le `+` de 36 px après Mois (EH l.116-123, 285-290) |
| Déclarer | bouton principal avec libellé, dans le titre de page, à côté de Copier et de Suppression collective (mjs l.285-292) | `+` circulaire flottant de 44 px, en bas à droite (CP l.391-405) | `+` carré de 36 px après Mois (C52C-O04) |
| Légende | `<details>` replié sous le calendrier (`declaration.mjs` l.16-21 ; css l.353-356) | ligne toujours visible avec 4 statuts, « Non renseigné » et un bouton « Légende » de 24 px de haut (`_legende_semaine_personnelle.html` ; CP l.175-195) | identique |

**Hachures : incohérence de sens [V].** Dans les calendriers, les hachures signalent une heure inexistante (CP l.295-298, C2-R01). Dans les aperçus du lot D, elles signalent « non déclaré » (`declaration_disponibilite.css` l.145 et l.167, D-O04). Dans B08, elles signalent « non déclaré ». Le même motif a donc deux sens selon l'écran.

## 4. Vues mobiles

| Vue | B08 | Application | Lecture |
|---|---|---|---|
| Barre de navigation | en haut : grille 44 px \| date \| 44 \| 44, puis la commutation Jour/Semaine et un menu ⋯ (l.652-661) | en bas (décision V3 et C4) : ligne de période de 44 px **puis** ligne de trois indicateurs de 44 px, soit environ 89 px, au-dessus de la navigation de 64 px (mobile l.123-171 ; `_barre_calendrier_mobile.html`) | A5/A6 : deux lignes empilées [V] |
| Jour | hauteur de 1 000 à 1 080 px pour 24 h (environ 42-45 px par heure) ; créneau en retrait de 6 px de chaque côté, rayon 4 (l.379, 411, 670) | densité compacte à 100 % de la hauteur (environ 19 px par heure [H]), densité détaillée à 200 % ; créneau sur toute la largeur ; code à 16 px (mobile l.268-272, 319-323, 337) | Densités validées en C3 ; le retrait et l'arrondi sont purement graphiques |
| Semaine | 864 px de haut, axe de 42 px, retrait de 2 px, rayon 3 (l.675-680) | axe de 34,4 px (`2.15rem`), créneaux sans retrait ni arrondi | Graphique |
| Mois personnel | absent de B08 | ajout fonctionnel de C4 | À conserver tel quel |

---

## 5. Les écarts selon leur origine

**Purement graphiques** : taille du texte, typographie de la navigation et du logo, hauteur de l'en-tête, bordures des boutons, absence de carte autour du calendrier, piste blanche, traitement du jour courant, légende toujours visible, format des étiquettes de jour, retrait et arrondi des créneaux, taille de l'axe.

**Justifiés par des fonctionnalités ajoutées** :
- jour sélectionné, poignées, repère de clic et heure actuelle de l'éditeur C5 ;
- panneau d'édition et barre d'actions du brouillon ;
- marqueur de conflit sur un jour (C5.3) ;
- sélecteur d'agent et bandeau orange « autrui » ;
- vue Mois et mini-calendrier en panneau ;
- zones de changement d'heure, avec deux niveaux pour l'heure répétée (CP l.335-336) ;
- densités mobiles, barre temporelle en bas avec ses gestes (C4-R02) ;
- formulaire D en modale.

**Hérités de correctifs successifs** :
- trois règles différentes pour l'épaisseur des créneaux (46 %/42 px, 28 px/66 %, et 52 % documenté en C2-R04) ;
- deux largeurs de colonne des jours (`6.25rem` et `6.5rem`) ;
- quadrillage à 4 niveaux, puis surcharge à 2 niveaux par l'éditeur ;
- bordures de la barre du calendrier surchargées localement (CP l.447) ;
- trois variantes du `+` ;
- légende de 24 px.

L'analyse détaillée de ce dernier point relève de T03.

**Reprenables directement** :
- piste fixe de 52 px et créneau de 42 px dans les deux modes ;
- colonne de 90 px au format court « Lun 14 » ;
- trait à chaque heure et piste légèrement teintée ;
- jour courant teinté sur l'étiquette seulement ;
- légende repliable ;
- carte englobant les commandes ;
- typographie de la navigation et en-tête de 64 px ;
- bordures claires pour les boutons secondaires portant un libellé.

**À adapter** :
- **Heure répétée** : deux niveaux d'environ 20 px dans une ligne de 52 px. À vérifier avec les créneaux ajustés par l'éditeur [H].
- **Poignées de l'éditeur** : leur position relative (12 %) se conserve.
- **Ajustement des libellés** (`frise_civile.js`) : seuils à revalider avec des créneaux de 42 px.
- **Hachures** : une seule convention, « non déclaré » partout. Le changement d'heure garde son motif orangé dense déjà distinct. C'est un arbitrage, puisqu'il revient sur C2-R01.
- **Champs de saisie** : conserver `#818d9e` pour garder un contraste de 3:1 (WCAG 1.4.11) [H].
- **Texte à 14 px** : garder les champs à **16 px sur mobile**, comme B08 (l.276). Aucune règle équivalente n'existe dans l'application ; à 15 px, iOS zoome déjà au focus [H].

## 6. Points issus de T01

- **A5/A6 (barre mobile).** Fusionner en une ligne de 44 px : `[‹][période et calendrier][›][●●●]`. À 320 px, il reste environ 92 px au libellé, avec un format court type « Sem. 51 » ou « 14–20 déc. » [H]. Gain : environ 44 px. Tous les boutons restent à 44 px. La barre reste une seule zone de geste de vue, conformément à C4-R02 [H, à recetter sur Android].
- **A7 (légende).** Une seule légende repliable, composant partagé entre calendriers et aperçus D, accessible depuis la barre sur PC et depuis le menu sur mobile. Gain sur PC : environ 32 px de hauteur.
- **A8 (libellés horaires).** Le passage à 42 px rend à nouveau possible l'affichage sur deux lignes, code puis horaires. Ramener le code à 12-13 px. Les libellés tronqués du mode détaillé mobile sont à revoir en recette [H].
- **A11/A12 (B08 et composants communs).** Priorités : barre de commandes, titre de page avec actions, carte, bordures, typographie de la navigation, légende, créneau.
- **D1 (`+` sur PC), proposition.** Une barre unique, dans la carte, identique en Semaine (lecture ou éditeur) et en Mois :
  - à gauche : `‹ › [📅 période]` et `Aujourd'hui` ;
  - au centre : `Semaine | Mois` ;
  - à droite : `Copier une journée` et **`+ Déclarer`**, bouton principal avec libellé, 38 px.

  Le `+` circulaire flottant disparaît sur PC ; le `+` mobile flottant (R17) est conservé. Cette disposition reprend l'esprit de C52C-O04 (commande toujours visible, hors de la zone qui défile) et la règle B03 (« Ajouter à droite »). Elle change toutefois l'emplacement validé, juste après Mois : un arbitrage est nécessaire. Le point « superposition » de C6 devient alors sans objet.
- **D3 (largeur de 1 024 px), lecture statique.**
  - Largeur : 1 024 − 234 de barre latérale − environ 40 de marges laissent environ 750 px utiles. Le seuil de 65rem (1 040 px) n'est pas atteint, donc le mini-calendrier passe en menu (CP l.469-484).
  - Hauteur, à 800 px : en-tête 56, commandes environ 76, barre d'actions 52, d'où environ 600 px pour la semaine (environ 364 px) **et** le panneau (environ 250-300 px) [H]. Le contenu déborde donc, et le défilement sort le haut de la frise.
  - Leviers : barre de commandes sur une seule ligne avec légende repliée (environ 30-40 px gagnés) ; axe et jours fixés en haut dans la zone qui défile. Le repli automatique de la barre latérale sous environ 1 100 px serait à arbitrer.
  - Vérification visuelle **à réaliser**.

## 7. Écarts prioritaires à corriger

1. Créneau de 42 px et ligne fixe de 52 px dans les deux modes PC. Réviser C2-01 et C2-R04.
2. Barre de commandes PC unique dans une carte, avec « Déclarer » en bouton libellé (D1).
3. Piste teintée et convention des hachures unifiée (« non déclaré »).
4. Légende repliable commune (A7).
5. Jour courant teinté sur l'étiquette seulement ; colonne des jours de 90 px au format court.
6. Barre mobile sur une ligne (A5/A6), retrait de 2 à 6 px et arrondi des créneaux mobiles.
7. Socle transversal : typographie de la navigation, en-tête de 64 px, bordures claires des boutons secondaires, composant de titre de page. Le passage du texte à 14 px demande un arbitrage, car il touche toute l'application.

## 8. Risques de non-régression

- **Éditeur C5** : poignées, déplacement, repère de clic, heure actuelle, heure répétée sur deux niveaux, infobulle C52B-O08, sélection sans défilement (C52B-O02).
- **Ajustement des libellés** par mesure, et contraste noir ou blanc calculé.
- **Gestes C4-R02/H13**, densités mobiles, `+` mobile (R17), sélecteur d'agent avec clavier virtuel.
- **Modale D** : restitution du focus vers une commande déplacée (D1). Contrôle de départ du brouillon avant ouverture.
- **Accessibilité** : contraste des champs, cibles de 44 px, `aria-current`, focus visible.
- **Thème sombre** : nouvelle teinte de piste et hachures à mesurer.
- **Effet global** d'un passage à 14 px sur les matrices, les formulaires et l'administration.

## 9. Proposition de direction graphique pour C6

1. **B08 devient la référence des proportions**, pas seulement de la palette : piste de 52 px, créneau de 42 px, colonne de 90 px, axe de 21 px, carte englobant les commandes.
2. **Un seul langage par repère** : hachures = non déclaré ; motif orangé = changement d'heure ; rose = aujourd'hui (sur l'étiquette) ; contour = sélection.
3. **Une barre de commandes commune** sur PC (D1) et une barre temporelle sur une ligne sur mobile.
4. **Les composants partagés d'abord** : titre de page avec actions, légende, bouton « Déclarer », piste et créneau. Ils serviront ensuite au lot E et à la mission 06.
5. **Le socle transversal** (14 px, navigation, bordures) en sous-lot distinct, après arbitrage, pour isoler son effet sur les pages administratives.
6. **Garde-fous** : les fonctionnalités C5 et D sont toutes préservées ; seules les proportions et la présentation changent.

**Arbitrages nécessaires** :
- réviser C2-01, C2-R01, C2-R04 et le quadrillage C3 ;
- choisir l'emplacement de « Déclarer » sur PC (D1) ;
- décider du texte à 14 px ;
- valider la convention des hachures ;
- décider du repli de la barre latérale à 1 024 px.

**Restent à vérifier visuellement** :
- les hauteurs estimées marquées [H] ;
- le cas de 1 024 × 800 ;
- la barre mobile fusionnée à 320 px ;
- le rendu sombre de la piste ;
- les deux niveaux de l'heure répétée dans 52 px.

---

**Vérification de fin de tâche** : le dépôt est inchangé, comme indiqué en tête de rapport. J'attends vos instructions pour T03.
