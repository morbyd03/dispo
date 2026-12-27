# C6.2-G · Identité visuelle de diSPo et du centre

L’espace **06 · Identité visuelle** de la galerie compare l’application
actuelle, B08 et la proposition C6. Il couvre la navigation PC (menu
développé et réduit), l’en-tête mobile, la connexion, le favicon, les
icônes PWA et un aperçu d’écran d’accueil, dans les deux thèmes. Il
a servi aux arbitrages **G13** (emblème, variantes, usages) et **G14**
(graphie et `DISPO_NAME`). Il applique G10 et G15, déjà validés.
L’emblème B08 sert de base. La graphie officielle est « diSPo » (ORI-05).
Aucune nouvelle recherche de logo n’a été menée.
[Registre des arbitrages](../../audits/mission-05-c6/ARBITRAGES.md) ·
[Emblème B08 d’origine](../mission-04-sexies-b/ressources/embleme.svg)

Périmètre : galerie et documentation uniquement. L’application, son
manifeste et son service worker ne sont pas modifiés, pas plus que B08.
Les noms et logos de centre sont **fictifs**.

## Décision du 14 décembre 2026

Le responsable valide définitivement la proposition C6 avec les réglages
ci-dessous. **G13 et G14 sont clos ; C6.2-G et C6.2 sont clôturés.** Les
valeurs retenues sont les valeurs de référence de l’espace 06. Les autres
options restent consultables pour mémoire.

- **G13 b : logo du centre à la place de l’emblème principal.**
  - Le logo s’accompagne de la mention « diSPo » et de son repère
    graphique : l’emblème de 16 px devant le nom, comme dans la maquette.
  - Sans logo personnalisé, l’emblème B08 s’affiche.
  - Gamme d’emblèmes : bouclier plein à 16 px, traits épaissis de 24 à
    32 px, emblème B08 d’origine à partir de 40 px.
  - Le favicon et les icônes PWA restent toujours ceux de diSPo, jamais
    le logo du centre.
  - Les logos personnalisés restent lisibles dans les deux thèmes (la
    maquette emploie une pastille claire en thème sombre).
  - Le nom complet du centre reste accessible lorsqu’il est tronqué.
- **G14 b : graphie officielle « diSPo » fixe.** `DISPO_NAME` n’intervient
  plus dans l’identité affichée. Le paramètre n’est ni supprimé ni
  modifié dans l’application à ce stade.
- **Dimensions de référence** pour C6.3 et C6.5 : en-tête PC de 64 px,
  en-tête mobile de 56 px.
- **Page Menu mobile** : l’affichage facultatif du logo du centre est à
  prévoir lors de l’intégration, sans nouvelle phase de maquettage.
- **Préférences de B08** : la consultation de B08 depuis le comparateur
  ne modifie plus durablement les préférences locales de la galerie B08
  originale (`b08-apercu.mjs`).

[Synthèse des décisions C6.2](SYNTHESE_C6_2.md)

**Intégration C6.5 (20 décembre 2026).** G13 b et G14 b sont intégrés
dans l'application. La gamme des trois emblèmes est validée
définitivement (D2). L'objet des courriels est « diSPo · Nom du centre »
(D1), la forme du logo est déduite de ses proportions (D3) et les
favicons SVG et ICO sont conservés (D4).
[Livraison C6.5](../../LIVRAISON_MISSION_05_C6_5.md)

## Fonctionnement actuel (lecture des sources, sans modification)

| Réglage | Comportement à `ff849b7` |
|---|---|
| `DISPO_NAME` | Vaut « Dispo » par défaut (`app/config/settings.py` l.284). Il est affiché dans la marque (`_marque.html`), en titre de connexion (`registration/login.html`), dans le `<title>` et dans les objets et corps des courriels d’activation et de réinitialisation (`activation_agents.py`). |
| `DISPO_CENTRE` | Vaut « Centre de secours » par défaut. Il est affiché sous le nom, sans limite de lignes (`overflow-wrap: anywhere`). |
| `DISPO_LOGO` | Fichier PNG, JPEG ou WebP de `/branding`. Le nom, l’extension et l’absence de lien symbolique sont contrôlés (l.288-318). Le fichier est copié à l’entrée et servi en `branding/<fichier>`. Il **remplace** le calendrier `logo_dispo.svg` dans la marque et sur la connexion. |
| Favicon, icônes | Aucun `rel="icon"`, aucun manifeste sur cette branche : le navigateur réclame `/favicon.ico` en vain (404). |

Conséquences visibles dans l’espace 06 :
- un logo horizontal est réduit dans le carré de 40 × 40 px, soit environ
  40 × 11 px utiles ; à la connexion, dans un carré de 80 à 128 px ;
- dès qu’un logo est défini, plus rien n’identifie diSPo ;
- un nom de centre long occupe cinq lignes dans le menu. À 320 px, il
  porte l’en-tête mobile à 69 px ;
- le calendrier `#b91c1c` est hors palette P2. `--primary` vaut `#c52e3e`,
  la couleur de l’emblème B08.

## Rendus, scénarios et réglages

- **Rendus** :
  - *Application actuelle* : reproduction statique de `_marque.html`, de
    la coquille de `base.html` et de `registration/base_compte.html`,
    avec les feuilles réelles ;
  - *Proposition C6* : maquette avec les feuilles réelles, plus
    `identite.css` ;
  - *B08* : galerie B08 originale pour la navigation PC et mobile, avec
    son emblème. Ailleurs, l’emblème brut ou un constat d’absence (B08
    n’a ni connexion, ni favicon, ni icône).
- **Scénarios** : menu développé, menu réduit, en-tête mobile, connexion,
  planche des icônes, écran d’accueil. Formats : 1 440, 1 280 et 1 024 px,
  et 390, 360 et 320 px.
- **Configuration de l’instance**, appliquée à tous les rendus :
  - logo du centre : aucun, carré ou horizontal (15:4) ;
  - nom du centre : court ou très long ;
  - `DISPO_NAME` : non défini, « Dispo » ou « Dispo CIS Démo ».
- **G13** : placement du logo du centre (a, b ou c), gamme d’emblèmes aux
  petites tailles. **G14** : graphie. Chaque arbitrage accepte un avis
  provisoire, repris dans l’export Markdown.

## Variantes proposées

### Emblème et petites tailles (G13)

| Taille | Gamme adaptée (retenue) | Variante « B08 seul » |
|---|---|---|
| 40 px et plus | Emblème B08 inchangé (`#c52e3e`, coins de 12/48) | Identique |
| 24 à 32 px | `identite/embleme-petit.svg` : motif agrandi de 12 %, traits de 2 à 3,4 unités, pouls simplifié | Emblème B08 réduit |
| 16 px | `identite/embleme-16.svg` : bouclier **plein** blanc, pouls en creux à un seul pic | Emblème B08 réduit |

La planche montre la rastérisation réelle, agrandie sans lissage. À 16 px,
l’emblème B08 n’est plus qu’un carré rouge tramé. Le bouclier plein reste
identifiable. À 32 px, les traits épaissis gagnent en contraste.

**Variante sombre inutile.** L’emblème est un aplat rouge plein, lisible
sur les barres d’onglets claires et sombres comme sur les surfaces des
deux thèmes. Le motif blanc sur `#c52e3e` atteint 5,5:1. Sur la surface
sombre, le bord du carré n’est qu’à 2,6:1, mais il ne porte aucune
information.

### Place du logo du centre (G13)

| Contexte | a) Emblème diSPo en tête | b) Logo du centre à la place (retenue) | c) Logo seulement à la connexion |
|---|---|---|---|
| Menu développé | Emblème, « diSPo », centre sur 2 lignes au plus ; logo en pied de menu | Logo carré à la place de l’emblème. Le logo horizontal occupe une rangée entière, suivi de la mention « diSPo » avec son emblème de 16 px | Comme a, sans logo |
| Menu réduit | Emblème | Logo carré, ou emblème si le logo est horizontal | Emblème |
| En-tête mobile | Emblème de 32 px, « diSPo », centre tronqué sur une ligne | Logo (carré 32 px, horizontal ≤ 40 % de la largeur), mention « diSPo » | Comme a |
| Connexion | Logotype diSPo de 56 px, puis logo et nom du centre | Logo du centre en tête, nom, puis logotype diSPo de 28 px | Comme a |
| Favicon, icônes PWA | Toujours diSPo | Toujours diSPo | Toujours diSPo |

Les logos ne sont jamais déformés (`object-fit: contain`).

**Arbitrage C6.7 (27 décembre 2026)** : la pastille claire en thème
sombre, retenue en C6.5, est supprimée. La recette physique avec le logo
réel d’un centre a montré un fond blanc ajouté autour d’un PNG
transparent. Les logos de centre gardent désormais leur transparence
d’origine dans les deux thèmes, à tous les emplacements (connexion,
récupération de compte, navigation PC, en-tête mobile, page Menu). Les
dimensions et proportions de C6.5 sont conservées ; l’emblème diSPo
n’est pas concerné. La lisibilité sur fond sombre relève du logo fourni
par le centre.

### Graphie (G14)

- **b) « diSPo » fixe dans l’identité (retenue).** `DISPO_NAME` ne
  pilote plus la marque. L’instance se distingue par `DISPO_CENTRE` et
  `DISPO_LOGO`.
- **a) `DISPO_NAME` conservé, valeur par défaut « diSPo ».** Une instance
  existante qui définit « Dispo » ou un nom personnalisé perd la graphie
  officielle, ce qu’illustre le réglage « Dispo CIS Démo ». Ce nom
  serait aussi tronqué sur l’écran d’accueil d’un smartphone.

### Favicon et icônes PWA

- favicon SVG à 16 px, et la version de 24 à 32 px pour les écrans denses ;
- icône standard (*purpose « any »*) : l’emblème B08, coins arrondis et
  fond transparent ;
- icône masquable : `identite/icone-masquable.svg`, en plein cadre sans
  coins arrondis. Le motif est réduit à 80 % et tient dans le cercle de
  sécurité (40 % du côté depuis le centre), comme le vérifient les
  masques cercle, carré arrondi et goutte. Elle sert aussi de source à
  `apple-touch-icon` ;
- badge de notification : `identite/badge-monochrome.svg`, silhouette
  seule, pour les notifications push de la v0.2.

## Recommandations initiales (pour mémoire)

Avant la décision, la galerie proposait G13 a (emblème diSPo en tête, logo
du centre en complément), la gamme adaptée et G14 b. Le responsable a
retenu G13 b, qui reste proche du comportement actuel de `DISPO_LOGO`
tout en rétablissant la présence de diSPo.

## Devenir de `DISPO_NAME` et compatibilité pour C6.5

Orientation à mettre en œuvre en C6.5, et non avant :
- **Identité affichée** : la marque, la connexion, le `<title>` des pages
  et les gabarits d’erreur et de récupération affichent « diSPo ».
  L’instance se distingue par `DISPO_CENTRE` et `DISPO_LOGO`.
- **Courriels** : `DISPO_NAME` apparaît aujourd’hui dans les objets et
  corps des courriels d’activation et de réinitialisation. Leur passage à
  « diSPo », complété au besoin du nom du centre, est à confirmer en C6.5.
- **Compatibilité** :
  - une configuration qui définit déjà `DISPO_NAME` doit continuer à
    démarrer sans erreur ;
  - la variable devient sans effet sur l’identité et sera documentée
    comme obsolète ;
  - son retrait éventuel du code se décidera plus tard, après
    information des installations.
- **`DISPO_LOGO`** :
  - avec G13 b, un logo existant garde sa place à la place de l’emblème,
    sans changement de configuration ;
  - seules s’ajoutent la mention « diSPo » et la limitation du nom du
    centre à deux lignes ;
  - le mécanisme sécurisé (formats PNG, JPEG et WebP, absence de lien
    symbolique, copie à l’entrée) est conservé ;
  - format conseillé à documenter : fond transparent, au moins 256 px
    sur le petit côté, proportions de 1:1 à 4:1.
- **Lisibilité en thème sombre** : la pastille claire, moyen de
  référence en C6.5, est supprimée par l’arbitrage C6.7 (transparence
  d’origine respectée). Une variante sombre fournie par le centre reste
  une évolution possible, non décidée.

## Points à reprendre à l’intégration

| Sujet | Attendu |
|---|---|
| Nom complet du centre | Dans la maquette, il est tronqué à deux lignes (menu) ou à une ligne (en-tête mobile), mais conservé en entier dans le nom accessible du lien et dans son infobulle. Sur écran tactile, sans survol, la page Menu mobile l’affiche en entier. |
| Page Menu mobile | Affichage facultatif du logo du centre, avec le nom complet. |
| Menu réduit (PC) | Un logo carré s’affiche ; un logo horizontal cède la place à l’emblème B08. |
| En-têtes | 64 px sur PC, 56 px sur mobile. Les propositions des espaces 04 et 05 de la galerie appliquent 64 px aux deux formats : l’intégration suit la référence. |

## Ressources graphiques nécessaires

| Ressource | Format et taille | Source | Usage |
|---|---|---|---|
| Emblème | SVG 48 × 48 | B08 `ressources/embleme.svg` | Marque à 40 px et plus, connexion, icône standard |
| Emblème petites tailles | SVG | `identite/embleme-petit.svg` | 24 à 32 px, en-tête mobile |
| Favicon | SVG et ICO (16, 32, 48) | `identite/embleme-16.svg` et `embleme-petit.svg` | Onglets, favoris, `/favicon.ico` |
| Icônes standard | PNG 192 et 512 | Emblème B08 | Manifeste, *purpose « any »* |
| Icône masquable | PNG 512 (et 192) | `identite/icone-masquable.svg` | Manifeste, *purpose « maskable »* |
| `apple-touch-icon` | PNG 180, sans transparence | `identite/icone-masquable.svg` | iOS |
| Badge | PNG 96 monochrome | `identite/badge-monochrome.svg` | Notifications push |
| Logotype | Composition CSS (emblème et texte Inter) | — | Aucun fichier figé nécessaire |

Les PNG seront produits au jalon PWA à partir des SVG. La gamme
d’emblèmes (`embleme-16.svg`, `embleme-petit.svg` et l’emblème B08) est
validée. L’icône masquable et le badge sont des sources de travail, à
finaliser au jalon PWA dans le respect de G13. Les logos de centre de ce
dossier sont fictifs et ne doivent pas être intégrés.

## Implications pour C6.5 et l’intégration PWA

- **C6.5** (G13 b et G14 b) :
  - déposer les SVG validés dans un dossier d’identité de l’application,
    par exemple `static/planning/identite/` ;
  - adapter `_marque.html`, `registration/base_compte.html` et
    `login.html` selon G13 b et G14 b ;
  - ajouter `<link rel="icon">` dans `_theme_head.html`. Le favicon
    supprime les 404 ;
  - limiter le nom du centre à deux lignes ;
  - vérifier les gabarits d’erreur et de récupération, qui utilisent
    aussi `dispo_name` ;
  - ajouter des tests de gabarits : présence de l’emblème diSPo avec et
    sans `DISPO_LOGO`, `alt`, `aria-label`.
- **Jalon PWA** :
  - manifeste avec `name` et `short_name` « diSPo » (G14) ;
  - icônes listées ci-dessus, `theme_color` aligné sur `--primary`
    (`#c52e3e`) ;
  - badge pour les notifications ;
  - service worker hors de ce lot. La branche `fonctionnalite/pwa` reste
    une référence technique, non fusionnée, et son
    `DISPO_LOGO_VARIANT` lié à l’environnement reste déconseillé.

## Vérifications réalisées (Firefox headless, DPR 1)

- **368 combinaisons** (actuel et proposition) :
  - 6 scénarios × 2 thèmes × formats pertinents ;
  - 3 logos × 2 noms de centre × placements a, b et c.

  Résultat : **aucun débordement horizontal** de page, de marque ou de
  carte de connexion, et aucune erreur JavaScript.
- **Hauteurs** :
  - en-tête PC de la proposition : 64 px ;
  - marque latérale avec un nom long : 120 px dans l’application actuelle
    (cinq lignes), 82 px dans la proposition (deux lignes au plus) ;
  - marque latérale de l’option b avec un logo horizontal : 120 à 134 px ;
  - en-tête mobile de l’application actuelle : 56 px à 390 px, 69 px à
    320 px avec le nom long ;
  - G15 : à 1 024 px, la proposition replie le menu, contrairement à
    l’application actuelle.
- **Galerie** :
  - trois rendus proposés et six scénarios ;
  - les réglages parviennent à tous les cadres ;
  - les avis G13 et G14 et la configuration figurent dans l’export
    Markdown ;
  - le rendu B08 s’ouvre sur la galerie originale ;
  - les espaces 01 à 05 s’ouvrent et chargent leurs cadres sans erreur.

  Les campagnes complètes des espaces 01 à 05 n’ont pas été relancées.

## Procédure de recette humaine

1. Lancer `python3 docs/design/mission-05-c6/servir.py`, puis ouvrir
   l’espace 06 et recharger de force une fois.
2. **Menu développé**, 1 280 × 800 : comparer l’application actuelle et
   la proposition avec chaque logo, puis avec le nom long. Vérifier que
   diSPo reste identifiable et que rien n’est rogné.
3. **Menu réduit**, puis **1 024 × 768** sur le menu développé
   (repli G15) : emblème centré et logo horizontal remplacé par
   l’emblème (option b).
4. **En-tête mobile** à 390 et 320 px : une ligne pour diSPo, un centre
   tronqué, aucun chevauchement avec le menu personnel.
5. **Connexion** à 1 280 et 320 px, options a, b et c, avec chaque logo.
6. **Icônes** : juger la lisibilité à 16 et 32 px (planche agrandie et
   tailles réelles) et la zone de sécurité de l’icône masquable.
7. **Écran d’accueil** à 390 px, avec les deux options G14 et le
   `DISPO_NAME` personnalisé.
8. Refaire les étapes 2, 4 et 5 en **thème sombre** (pastille des logos).
9. Consigner les avis G13 et G14, puis exporter la synthèse Markdown.

Encore à vérifier sur appareil réel (VER-22) : rendu des favicons dans
plusieurs navigateurs, masques réels d’Android et d’iOS à l’installation
(jalon PWA), DPR 2 et 3.

## Limites

- Les masques des systèmes sont approchés par des coins arrondis CSS.
  L’écran d’accueil de l’application actuelle est une approximation, car
  le système y génère lui-même la vignette.
- Les logos fictifs sont en SVG, alors que `DISPO_LOGO` n’accepte que PNG,
  JPEG et WebP. Le rendu est identique pour la mise en page.
- Pour s’ouvrir, le rendu B08 impose trois préférences locales de la
  galerie B08 : le thème, le menu replié et le logo fictif. La galerie C6
  les rétablit dès que B08 les a lues, puis à chaque changement de cadre
  et à sa fermeture. Seule une manipulation faite dans le cadre B08,
  suivie d’une fermeture brutale du navigateur, survit jusqu’à la
  prochaine ouverture de la galerie C6, qui la corrige.
- La place du logo du centre dans la page Menu mobile n’est pas maquettée
  (décision : intégration sans nouvelle maquette).
- Vérifications restant à faire sur appareil réel : VER-22 au registre.

Travaux réalisés avec Claude Code (Anthropic), dans la galerie C6 conçue
avec ChatGPT (OpenAI) et Codex.
