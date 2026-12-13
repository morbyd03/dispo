# C6.2-E · Comparaison des composants administratifs

L’espace **04 · Composants administratifs** compare l’application actuelle,
B08 et la proposition C6 sur quelques écrans de gestion représentatifs. Il
prépare les arbitrages **G9** (texte), **G12** (bordures et délimitation) et
l’adaptation de **G11** (sélection) aux composants administratifs. Il
applique **G10**, déjà validé, et représente **C6-O05**. Le but est de
définir une famille de composants réutilisable en C6.3b, sans modifier les
parcours ni redessiner chaque page.
[Registre des arbitrages](../../audits/mission-05-c6/ARBITRAGES.md)

## Direction retenue par le responsable

La proposition de départ est retenue :
- **G9** : texte courant administratif de 14 px, titres de page de
  20 px, titres de section de 16 px.
- **G11 adapté** : sélection par fond neutre et barre latérale foncée ;
  onglet actif et focus clavier traités à part. G11 reste inchangé pour
  les frises PC.
- **G12** : variante a, séparateurs fins avec une carte par bloc, lignes
  de tableau d'au moins 40 px.

G10 et les arbitrages précédents sont conservés. La recette humaine est
validée et les décisions sont consignées au registre.
[Décisions sur les composants administratifs](../../audits/mission-05-c6/ARBITRAGES.md#décisions-sur-les-composants-administratifs)

## Corrections de recette

### C6.2-E-O01 · Annuaire mobile densifié

La carte d'agent de la proposition (largeur ≤ 1 000 px, comme
l'application) présente :
- nom et prénom en lien de 44 px ;
- matricule et grade sur une même ligne, avec le libellé abrégé « Mat. »
  (« Matricule » reste lu par les lecteurs d'écran) ;
- fonctions compactes en texte secondaire ;
- téléphone et adresse e-mail avec leurs icônes, côte à côte quand la
  largeur le permet, chacun en cible de 44 px.

« Actif » n'est plus répété ; « À activer » et « Désactivé » restent
explicites. La taille du texte n'est pas réduite.

Hauteur maximale mesurée : 181 px à 390 px et 201 px à 320 px (agent à
deux fonctions et compte à activer), contre 250 px dans l'application
actuelle. Le rendu PC en tableau est inchangé.

### C6.2-E-O02 · Menu secondaire des listes administratives mobiles

Sous 800 px, l'annuaire de la proposition reprend le principe C6-O04.

**Restent visibles** : le titre, la recherche, le nombre de résultats et
l'indicateur discret des filtres actifs.

**Dans le menu « … »** (liste compacte ancrée au bouton, lignes de
44 px) :
- Ajouter un agent ;
- Exporter ;
- Filtres, avec le nombre de filtres actifs ;
- Tri, avec le critère courant ;
- Réinitialiser les filtres.

**Comportement**
- Filtres et Tri ouvrent une feuille reprenant les champs existants, avec
  « Appliquer » et « Annuler ».
- Le menu se ferme après une sélection, au toucher extérieur et par
  Échap ; le focus revient au bouton « … ».
- Les entrées suivent les droits : « Ajouter » et « Exporter » sont
  simulés ici pour un gestionnaire habilité.
- Sur PC, les commandes restent visibles.

**Convention** : à réutiliser pour les autres listes administratives
mobiles et les matrices (C6.2-F), sans anticipation dans ce lot.

### Correction de fidélité

Les coordonnées de l'annuaire reprennent les icônes du gabarit
`_contact_agent.html` dans les deux rendus. À 1 280 px, les adresses
e-mail passent alors sur deux lignes : la hauteur de 40 px reste une
hauteur minimale.

## Observation fonctionnelle C6-O06

Les demandes administratives à plusieurs éléments (scénario « Traitement
d'une demande ») seront présentées comme des demandes individuelles.
Avant la v0.2, cette évolution sera étudiée puis traitée ; elle n'est pas
implémentée ici. Le parcours actuel ne reçoit plus de perfectionnement
graphique. [C6-O06](../../audits/mission-05-c6/ARBITRAGES.md#c6-o06--demandes-administratives-individuelles)

## Intégration (C6.3)

`admin.css` reprend les règles G10 de `commandes.css` pour rester
autonome. Ces duplications propres aux maquettes ne seront pas
conservées : C6.3 mutualisera les styles communs de navigation dans les
feuilles de l'application.

## Rendus et fidélité

| Rendu | Nature |
|---|---|
| Application actuelle | Reproduction statique avec le balisage et les classes des gabarits réels (`gestion_agents`, `_resultats_annuaire`, `fiche_agent`, `_fiche_identite`, `_fiche_compte`, `_detail_demande`, `_decision_demande`, `composants/champ`, `composants/message`, `dispo-dialogue`) et les feuilles réelles (`theme`, `navigation`, `composants`, `gestion_agents`, `annuaire`, `fiche_agent`, `profil`). Aucun JavaScript applicatif. |
| B08 | Galerie B08 originale, ouverte sur la page la plus proche : `#agents` (gestion et formulaire), `#profil`, `#traitement` (demande et confirmation), `#bibliotheque` (planche d’états). Seul le thème est aligné. B08 garde ses données et son profil simulé : l’alignement par scénario est approximatif. |
| Proposition C6 | **Même balisage que l’actuel**, plus la couche `admin.css` pilotée par les réglages. La proposition se transpose donc en variables et règles du thème lors de C6.3b. |

Le même balisage sert au PC et au mobile, comme dans l’application. Les
données sont fictives : centre de Valmont, huit agents à matricules en
chaînes et adresses `@exemple.invalid`, une demande à deux éléments.

## Scénarios

| Scénario | Contenu | Mobile |
|---|---|---|
| Gestion des agents | Titre, actions, recherche, filtres et tri repliables, tableau trié, états de compte ; ligne de l’agent consulté mise en évidence (retour de fiche) | oui |
| Mon profil | En-tête, onglets (PC) ou accordéons (mobile), Identité, Qualifications avec pastilles d’état, Compte et sécurité, action destructive | oui |
| Ajout d’un agent | Récapitulatif d’erreurs avec liens, groupes de champs, obligatoires, aide, erreurs de champ, liste désactivée, boutons radio, case | oui |
| Traitement d’une demande | Information, état « En attente », comparaison des situations, avertissement métier, erreur de décision, décisions collectives, motif obligatoire | oui |
| Confirmation | Dialogue modal de suppression ouvert sur la fiche | oui |
| Planche d’états | Typographie, commandes (repos, survol et focus simulés, désactivé), champs, onglets, badges, messages, sélection individuelle et collective | principalement PC |

## Réglages

| Arbitrage | Réglage | Options (départ en gras) |
|---|---|---|
| G9 | Texte courant | **14 px (B08)** ; 15 px (actuel) |
| G9 | Échelle des titres | **page 20 px, section 16 px (B08)** ; 24 / 18 px (actuel) |
| G11 adapté | Ligne sélectionnée | **fond neutre et barre latérale foncée** ; cadre orange des frises PC |
| G12 | Bordures | **a) claires pour cartes et boutons secondaires, contrastées pour les champs** ; b) toutes claires ; c) statu quo |
| G12 | Délimitation | **séparateurs fins, une carte par bloc** ; cartes encadrées (actuel) |
| G12 | Hauteur des lignes de tableau | **40 px** ; 48 px (hauteur minimale ; une cellule sur deux lignes l’agrandit) |

**Règles fixes de la proposition**
- G10 appliqué : liens de 13 px, groupes en capitales de 10 px, barre
  active de 3 px, en-tête de 64 px.
- Sur mobile : champs à 16 px (VER-06), contrôles, résumés repliables et
  cases avec libellé d’au moins 44 px, crayon d’Identité de 44 px.
- États distincts :

| État | Proposition |
|---|---|
| Sélection d’une ligne | réglage G11 (fond neutre et barre foncée, ou cadre orange) |
| Onglet actif | soulignement de 3 px en couleur d’accent, comme le repère actif G10 |
| Survol | fond neutre `--surface-hover` |
| Focus clavier | contour bleu du thème, inchangé |
| Avertissement métier | message ambre avec le libellé « Avertissement » |
| Erreur | rouge avec le libellé « Erreur », `aria-invalid` et message lié au champ |
| Action destructive | bouton rouge souligné d’une icône de corbeille, confirmation modale |

Le cadre orange des frises n’est pas transposé par défaut : il est proposé
seulement comme variante de comparaison pour la sélection de lignes.

## Contrastes mesurés

Rapports calculés dans la page sur les couleurs du thème.

| Couple | Clair | Sombre | Seuil |
|---|---|---|---|
| Texte courant / fond | 13,06 | 15,24 | 4,5 |
| Texte secondaire / surface | 6,19 | 7,82 | 4,5 |
| Bordure de champ (a, c) / surface | 3,37 | 4,56 | 3 |
| **Bordure de champ (b) / surface** | **1,31** | **1,61** | **3 · insuffisant** |
| Focus / surface | 6,53 | 8,52 | 3 |
| Barre de sélection neutre / surface | 14,25 | 12,70 | 3 |
| Cadre de sélection orange / surface | 5,64 | 7,36 | 3 |
| **Orange de sélection / texte d’avertissement** | **1,34** | **1,38** | confusion possible |
| Onglet actif / surface | 5,48 | 5,28 | 3 |
| Erreur, avertissement (texte / fond) | 6,73 · 6,90 | 6,91 · 8,40 | 4,5 |

**Variantes signalées**
- **G12 b** rend les champs difficiles à identifier : bordure sous 3:1.
- **G12 a** donne aux boutons secondaires une bordure claire (1,31:1). Le
  libellé et le fond suffisent à les identifier, la bordure reste
  décorative. À apprécier en recette.
- **Sélection orange** : sa teinte est très proche de l’avertissement
  métier.

## Recette automatisée (Firefox headless)

- Galerie : références, formats (quatre PC, 390 et 320 px), six scénarios,
  avis G9 / G11 / G12.
- 51 rendus de la proposition sans débordement horizontal :
  - 6 scénarios × 4 formats PC en clair, et × 2 formats PC en sombre ;
  - 5 scénarios à 390 et 320 px, et à 390 px en sombre.
  - Sur mobile : cibles d’au moins 44 px et champs à 16 px.
- Références : application actuelle (PC et mobile, clair et sombre) et B08.
- Réglages appliqués en direct, contrastes ci-dessus.
- Clavier :
  - ordre de tabulation du formulaire et focus visible ;
  - crayon d’Identité (Entrée, Échap) et accès au formulaire d’adresse
    e-mail ;
  - dialogue : focus initial sur « Annuler », Échap, retour du focus,
    affichage entier à 320 px.
- Synthèse Markdown ; préférences des espaces 01 à 03 inchangées ; ces
  espaces se chargent avec leurs formats. Aucune erreur JavaScript ni
  requête externe.

## Limites

- Survol simulé par des classes dans la planche d’états ; vérification
  humaine nécessaire.
- Mobiles réels non testés (taille des polices système, lecteurs d’écran).
- G9 s’applique à toute l’application ; l’espace 04 n’en montre que l’effet
  administratif.
- C6-O05 est représenté sans logique métier : le crayon propose
  « Téléphone » et « Adresse e-mail ». Ce dernier ouvre le formulaire
  existant de Compte et sécurité, qui reste accessible directement.
  L’intégration relève de C6.3b ou d’un correctif dédié.
- Hors périmètre : matrices (C6.2-F, C6-O01 et C6-O02) et identité
  visuelle (C6.2-G, C6.5).

Travaux réalisés avec la collaboration de ChatGPT (OpenAI), de Codex et
de Claude Code (Anthropic).
