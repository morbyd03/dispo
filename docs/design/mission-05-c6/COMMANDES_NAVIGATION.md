# C6.2-C · Comparaison des commandes et de la navigation PC

L’espace **02 · Commandes et navigation** compare, dans un écran complet,
l’application actuelle, B08 et la proposition C6 : menu latéral, en-tête,
commandes du calendrier et accès à « Déclarer ». Il prépare les arbitrages
**G6**, **G10** et **G15** et applique la décision **G8**. Les valeurs
de départ de la proposition sont des points de comparaison. Aucun de ces
trois arbitrages n’est tranché par la galerie.
[Registre des arbitrages](../../audits/mission-05-c6/ARBITRAGES.md) ·
[Décision G8](../../audits/mission-05-c6/ARBITRAGES.md#décision-g8-pour-c62-c)

## Rendus et fidélité

Les trois rendus utilisent la page `frises.html?espace=commandes`. La
frise, le panneau C5 et leurs interactions sont ceux de l’espace 01. La
proposition C6 y applique les réglages G1 à G5 et G11 validés, qui ne
sont pas modifiables ici. L’habillage vient de `commandes.mjs` et les
règles propres à la proposition de `commandes.css`.

| Rendu | Référence chargée | Adaptations de la maquette |
|---|---|---|
| Application actuelle | Feuilles du thème, de la navigation, des composants, du calendrier et de l’éditeur. Balisage de `base.html`, `_marque.html`, `_navigation.html`, `_entete_navigation.html`, `_commandes_calendrier_personnel.html`, `_legende_semaine_personnelle.html` et `_mois_personnel.html`. Icônes Lucide et logo locaux. | Destinations fictives reprises des familles de `navigation.py`. Mini-calendrier figuré par son repli « Aller à une date ». Le menu personnel et les liens sont inertes. Le repli du menu reproduit `navigation.js` sans son stockage : voir l’isolation ci-dessous. |
| B08 | Feuille `galerie.css` et ressources de B08. Coquille `.sidebar`, `.topbar`, titre de page et carte `.cal-card` reprises de `galerie.mjs` et `calendriers.mjs`. | B08 ne connaît ni l’éditeur C5 ni la vue Mois sur ordinateur. L’édition montre donc la semaine, et le Mois une mention dans la carte. La gestion d’autrui reprend le sélecteur et le message de B08. |
| Proposition C6 | Même balisage de navigation que l’application, commandes recomposées avec ses classes, puis `commandes.css`. | G6 selon les réglages, G10 et G15 appliqués en direct. **Aucune légende, aucun bouton Légende, aucun accès de substitution (G8).** Les libellés des créneaux et le détail des créneaux courts au survol ou au focus sont conservés. |

## Scénarios fictifs

| Scénario | Droits et commandes représentés |
|---|---|
| Semaine · lecture | Calendrier personnel. Proposition : Déclarer et Copie dates. Application : Déclarer et Copier une journée. |
| Semaine · édition C5 | Panneau et barre d’actions C5. Proposition : Déclarer et Copie dates. Application : Déclarer seul dans la barre, comme aujourd’hui. |
| Mois · barre réelle, grille figurée | Barre de commandes du Mois. Grille de décembre 2026 en lecture seule, chaque jour reprenant la frise du même jour de la semaine fictive. |
| Gestion d’autrui · édition | Contexte « Gestion d’autrui » et sélecteur d’agent fictif (MARTIN Léa · 00042), Déclarer et éditeur. |
| Consultation d’autrui · lecture seule | Contexte « Consultation d’autrui ». Ni Déclarer, ni copie, ni éditeur. |

La semaine est celle du 14 au 20 décembre 2026, avec une horloge fictive
au mercredi 16. Les centres, agents et créneaux sont fictifs.

## Réglages de la proposition

Ouvrir **Réglages et avis par arbitrage** avec **Proposition C6** dans un
des cadres. Les réglages G6 modifient la structure du rendu et le
rechargent. Ceux de G10 et G15 s’appliquent immédiatement.

| Arbitrage | Commandes disponibles | Départ de la proposition |
|---|---|---|
| G6 · Commandes et Déclarer | Disposition : barre dans la carte avec « + Déclarer » à droite, « + » carré après Semaine/Mois (C52C-O04 étendu aux trois vues), ou « Déclarer » dans le titre de page comme B08. Accès à une date : bouton de période avec icône, ou bouton calendrier séparé. « Aujourd’hui » avant les flèches ou après la période. Libellé de semaine avec ou sans numéro. | Barre dans la carte, bouton de période, « Aujourd’hui » après la période, numéro de semaine |
| G10 · Navigation et en-têtes | Liens à 13 px en gris secondaire (B08), 14 px ou 15 px (actuel). Titres de groupe en capitales espacées de 10 px, casse normale de 12 px ou de 13 px. Repère actif : barre arrondie de 3 px ou filet sur toute la hauteur. En-tête de 64 ou 56 px. | Réglages de B08 |
| G15 · Menu latéral réduit | Repli manuel seul et mémorisé (existant), repli automatique sous le seuil, automatique par défaut avec priorité du choix manuel, ou automatique avec déploiement superposé au survol (ajout après la recette humaine). Seuil de 1 000 à 1 600 px. Délai de repli après le survol de 100 à 1 000 ms. | Repli manuel, seuil de 1 100 px, délai de 350 ms |

La taille du texte courant (G9) et l’identité visuelle (G13, G14)
relèvent d’autres espaces. La marque et le texte courant restent donc
ceux de l’application.

Dans la proposition, la barre est solidaire de la carte du calendrier et
reste collante comme dans l’application. Aux largeurs réduites, elle
passe à la ligne plutôt que de chevaucher. Le groupe temporel garde une
hauteur commune, pour que « Déclarer » occupe la même place en lecture,
en édition et en mois.

**Copie dates.** Après la recette humaine, la proposition remplace
« Copier une journée » par **« Copie dates »**. « Déclarer » et « Copie
dates » figurent dans toutes les vues du calendrier, édition comprise,
lorsque le scénario donne le droit de modifier. Seule la consultation
d’autrui en est privée. La disposition et le rendu de la barre sont
inchangés. Les références Application actuelle et B08 gardent leurs
commandes d’origine. La décision vaudra aussi pour les vues mobiles,
lors du lot correspondant.

**Rétablir la proposition de départ** remet les réglages de l’espace et
déploie les menus. **Réinitialiser la galerie** efface aussi les avis, les
scénarios et les menus mémorisés.

## Menu latéral et isolation des rendus

Le bouton « Réduire le menu » fonctionne dans les trois rendus. Chaque
rendu signale son choix à la galerie, qui le mémorise **par variante**
dans son propre état (`commandes.menus`) et le lui retransmet à
l’ouverture. Un rendu ne peut modifier que l’état de sa variante.
Les deux cadres affichent toujours des variantes différentes, si bien
qu’un repli dans A n’a jamais d’effet sur B.

En mode automatique, le seuil s’évalue sur la largeur du cadre, qui
correspond au format choisi. Un choix manuel y vaut pour la session du
rendu et n’est pas mémorisé. Il est oublié quand la largeur franchit le
seuil. En mode mixte, le choix manuel mémorisé l’emporte sur le seuil.

**Déploiement superposé au survol.** Ce quatrième comportement a été
ajouté après la recette humaine. Sous le seuil, le menu est réduit à
72 px et garde cette place dans la mise en page.
- **Souris** : au survol, il se déploie à 234 px par-dessus le contenu,
  au-dessus de l’en-tête, sans déplacer ni redimensionner le calendrier.
  Il se replie après la sortie de la souris, avec un délai réglable de
  350 ms par défaut.
- **Clavier** : le focus dans le menu le déploie de la même façon. Échap
  ou la sortie du focus le replie. Un focus clavier visible empêche le
  repli quand la souris sort.
- **Appareils tactiles** : le survol n’est pris en compte que pour un
  pointeur souris ou stylet, sur un appareil qui annonce survol et
  pointeur fin (`any-hover: hover` et `any-pointer: fine`). Un appareil
  exclusivement tactile ne le déclenche pas.
- **Au-dessus du seuil** : sans choix mémorisé, le menu est déployé
  normalement. Il se replie de lui-même quand la largeur passe sous le
  seuil, et réciproquement.
- **Choix manuel** : la commande existante maintient le menu ouvert ou
  réduit. Sous le seuil, elle s’intitule « Maintenir le menu ouvert » et
  épingle le menu dans la mise en page. Au-dessus du seuil, « Réduire le
  menu » le garde réduit, toujours déployable au survol. Le choix est
  mémorisé pour le seul rendu concerné. Il l’emporte sur le seuil lors
  des franchissements et après actualisation, jusqu’au choix inverse ou
  à la restauration.

**Franchir le seuil.** Changer le format (1 280 × 800 ↔ 1 024 × 768)
redimensionne le cadre sans le recharger. Dans l’espace 02, le format
**Largeur libre · 800 px de haut** donne au cadre toute la largeur
disponible. Il suffit alors de redimensionner la fenêtre du navigateur
pour franchir le seuil en continu. Les deux cadres ne sont juxtaposés
que s’ils disposent chacun d’au moins 1 024 px. Le seuil peut aussi
être déplacé de part et d’autre de la largeur courante.

**Limites de fidélité.** L’application conserve son choix sous la clé
`dispo-navigation-compacte`, commune à toute l’origine. Les rendus
de la galerie partagent cette origine. Le script `navigation.js` n’est
donc pas chargé et la maquette ne lit ni n’écrit jamais cette clé.
Elle en reproduit l’attribut `data-navigation-compacte`, les libellés
et l’état `aria-expanded`. B08 mémorisait son repli dans ses propres
préférences : il est traité comme l’application. Le choix d’un rendu
est conservé quand il change de côté.

## Mesures comparatives

Sous le titre de chaque rendu, la galerie affiche discrètement, hors du
rendu simulé :
- la largeur effective du cadre ;
- la largeur du menu réservée dans la mise en page, avec sa largeur
  superposée en mode survol ;
- la largeur de la piste, ou d’une cellule en Mois ;
- la position verticale de la première journée ;
- la présence de « Déclarer » dans la fenêtre, ou son absence.

Les valeurs suivent les réglages, les repliements et les formats.

## Procédure de recette humaine

1. Lancer la galerie selon le guide et ouvrir **02 · Commandes et
   navigation**. Garder Firefox à 100 %, DPR 1, et sélectionner tour à
   tour **1440 × 900**, **1280 × 800**, **1280 × 600** et **1024 × 768**,
   puis 1024 × 800. Alterner A et B quand les cadres ne tiennent pas
   côte à côte.
2. Comparer les trois rendus en clair et sombre dans les cinq scénarios.
   Vérifier :
   - l’absence de légende dans la proposition et la lisibilité des
     créneaux sans elle ;
   - le détail des créneaux courts au survol ou au focus ;
   - les commandes propres à la gestion et à la consultation d’autrui.
3. G6 : essayer les trois dispositions avec les deux accès à une date.
   Passer de la lecture à l’édition puis au Mois et vérifier que
   « Déclarer » garde sa place. À 1024 px, juger le passage à la ligne et
   la hauteur perdue au-dessus de la frise grâce aux mesures.
4. G10 : comparer les combinaisons de typographie du menu et la hauteur
   d’en-tête avec les références, en clair et sombre. Évaluer la
   lisibilité des capitales espacées et des liens en gris secondaire.
5. G15 : réduire le menu dans un cadre et vérifier que l’autre ne change
   pas. Actualiser la page, puis inverser A et B. Essayer les modes
   automatique et mixte à 1024 × 768 et 1280 × 800, avec plusieurs seuils.
   En mode survol, vérifier le déploiement superposé et le délai de
   repli, le parcours au clavier (Tab, Échap) et le maintien ouvert ou
   réduit. Franchir le seuil en changeant de format ou, en largeur libre,
   en redimensionnant la fenêtre. Actualiser pour vérifier la priorité
   du choix manuel. Vérifier
   aussi que le calendrier ne bouge pas et, si possible, l’absence de
   déploiement au toucher sur un appareil tactile.
6. Consigner une préférence provisoire par arbitrage, actualiser, puis
   télécharger la synthèse et comparer son contenu aux réglages affichés.
   Terminer par les deux restaurations.

## Vérifications réalisées

Recette automatisée locale dans Firefox headless (WebDriver BiDi), sur le
serveur `servir.py`.

- **Non-régression de l’espace 01.** Instantané du DOM et des mesures
  avant et après les changements : 3 rendus × 6 scénarios × 2 thèmes ×
  4 formats, soit 144 rendus.
  - Application actuelle et B08 : les 96 rendus sont identiques.
  - Proposition : les 48 rendus ne diffèrent que par la légende retirée
    (G8). L’axe reste à 21 px, la carte garde sa hauteur et remonte de
    32 px. Aucun débordement.
- **Espace 02, rendus.**
  - Cinq scénarios × cinq formats PC pour l’application actuelle et la
    proposition, soit 50 rendus en clair. Échantillon en sombre avec B08
    et la proposition, à 1280 × 800 et 1024 × 768.
  - Dimensions réelles des cadres, aucun débordement ni chevauchement des
    commandes.
  - Légende présente dans l’application et B08 seulement.
  - « Déclarer » présent selon les droits et aligné à droite de la barre.
- **G6.** Trois dispositions × deux combinaisons d’accès à 1440 et
  1024 px. Même conteneur et même hauteur de « Déclarer » en lecture,
  en édition et en Mois. Cet essai a conduit à fixer une hauteur commune
  au groupe temporel : sans numéro de semaine, la barre du Mois
  remontait le bouton de 3 px.
- **G10.** Tailles calculées de 13, 14 et 15 px, titres de groupe,
  repère actif et en-tête de 64 ou 56 px. Application en direct sans
  recharger le rendu, rendu actuel inchangé.
- **G15.**
  - Isolation des menus des trois variantes, relecture après
    actualisation. La clé de l’application n’est jamais écrite.
  - Repli automatique au seuil réglable, sans mémorisation. Priorité du
    choix manuel en mode mixte. Restauration des menus.
- **G15 · survol**, contrôlé dans Firefox avec de vrais déplacements de
  souris à 1024 × 768 :
  - déploiement superposé à 234 px, avec une colonne réservée de 72 px
    et une piste de position et de largeur identiques ;
  - menu au premier plan, et repli seulement après le délai ;
  - focus clavier et Échap ;
  - pointeur tactile sans effet ;
  - maintien ouvert mémorisé pour ce seul rendu, relu après
    actualisation, et sans effet sur le rendu A ;
  - menu déployé au-dessus du seuil, synthèse Markdown, mesures ;
  - franchissement du seuil en direct, sans recharger le cadre, en
    changeant de format (1 280 ↔ 1 024) ou en largeur libre
    (1 212 → 952 px) ;
  - choix réduit au-dessus du seuil et choix ouvert au-dessous,
    maintenus aux franchissements et relus après actualisation ;
    rendu A indépendant ;
  - délai réglé à 800 ms, et superposition opaque avec ombre en thème
    sombre.
- **Copie dates.** Libellé et place dans les actions des cinq vues de la
  proposition selon les droits. Commandes inchangées dans l’application
  actuelle et B08.

  La recette précédente a été rejouée sans écart. Le comportement d’un
  appareil réellement tactile n’a pas pu être émulé et relève de la
  contre-recette humaine.
- **Galerie.**
  - Relecture sans perte d’un état mémorisé avant C6.2-C.
  - Avis et préférence relus après actualisation.
  - Synthèse Markdown avec G8, réglages, avis et menus par rendu.
  - Réinitialisation.
  - Aucun débordement global à 1440 × 900, 1280 × 800, 1280 × 600 et
    1024 × 768.
  - Aucune erreur JavaScript ni requête externe.

**Constats de mesure.** À 1024 px avec le menu déployé, la barre de la
proposition passe sur deux lignes en lecture, et « Déclarer » descend
d’environ 47 px. Avec le menu réduit, « Copie dates » plus court laisse
la barre sur une ligne. La gestion d’autrui comporte désormais Copie
dates en édition. Le sélecteur d’agent fait alors passer les actions à
la ligne, dès 1 440 px, et sur trois lignes à 1 024 px, sans
chevauchement. Ces constats sont à apprécier avec G6 et G15.

L’appréciation visuelle, le confort de lecture et la manipulation réelle
restent à la recette humaine.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI), de Codex et
de Claude Code.

## Clôture de la recette

Le responsable a validé la recette humaine finale de C6.2-C, notamment
le repli automatique et le déploiement au survol. G6, G8, G10 et G15
sont consignés au registre et deviennent les valeurs de référence de la
proposition C6 : repli automatique avec déploiement superposé au survol,
seuil de 1 100 px, délai de 350 ms.
[Décisions sur les commandes et la navigation PC](../../audits/mission-05-c6/ARBITRAGES.md#décisions-sur-les-commandes-et-la-navigation-pc)

Limites suivies, non bloquantes pour la maquette : vérification sur
appareil réellement tactile (VER-15) et ergonomie des retours à la ligne
en gestion d'autrui (VER-16), lors de l'intégration applicative.
