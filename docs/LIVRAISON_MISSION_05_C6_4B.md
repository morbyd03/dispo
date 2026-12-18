# Mission 05 · C6.4b — Commandes et navigation PC

Base `1d9f0c9` sur `developpement`, synchronisée avec GitHub (CI
C6.4a réussie sur `developpement` et `fonctionnalite/c6-4a`). Travaux sur
`fonctionnalite/c6-4b`, avec la collaboration de ChatGPT (OpenAI), de
Codex et de Claude Code.

| Étape | Objet | État |
|---|---|---|
| C6.4b | Barre de commandes PC (G6), légende (G8), 1 024 px (D3, VER-01), gestion d’autrui (VER-16) | Recette humaine validée, contre-recette O01 comprise. Consolidé techniquement |

## Périmètre

Arbitrages affectés à C6.4b par le
[registre](audits/mission-05-c6/ARBITRAGES.md#livraison-c64a) et
[T04, section C6.4b](audits/mission-05-c6/T04_SYNTHESE_DECOUPAGE.md) :

- **G6** : barre intégrée à la carte du calendrier, en Semaine (lecture
  et édition) et en Mois. De gauche à droite : `‹`, bouton de période
  avec icône, `›`, « Aujourd’hui », contexte d’autrui, `Semaine | Mois`,
  puis « Copie dates » et « + Déclarer » à droite, selon les droits.
- **G8** : suppression de la légende permanente et du bouton Légende
  dans les vues PC, sans substitut. Les libellés des créneaux et leur
  détail au survol ou au focus sont conservés.
- **D3 · VER-01** : à 1 024 × 800, la frise reste visible lors d’une
  sélection, panneau de l’éditeur ouvert.
- **VER-16** : retours à la ligne de la barre en gestion d’autrui.

G10 et G15 sont intégrés depuis C6.3b. La « légende repliable » prévue
par T04 est remplacée par la décision G8, postérieure. Le mobile, sa
légende, son menu « … » et son `+` flottant relèvent de C6.4c et ne
changent pas.

## Réalisation

| Élément | Changement |
|---|---|
| `_commandes_calendrier_personnel.html` | Barre unique : navigation temporelle, contexte d’autrui, vues, actions. Plus de légende, plus de groupe secondaire séparé, plus de `+` carré propre à l’éditeur. |
| `_periode_calendrier.html` (nouveau) | Libellé de période commun au bouton du mini-calendrier et à son repli sans JavaScript : plage de dates et « Semaine N · AAAA », ou mois. Nom accessible préfixé par « Aller à une date ». |
| `_bouton_declarer_calendrier.html` | Variante `libelle` : bouton principal « + Déclarer » de la barre. Le `+` rond reste celui du mobile. |
| `mes_disponibilites.html` | Retrait du `+` flottant de la semaine PC. Le `+` du Mois n’est plus affiché sur PC, mais reste en place sur mobile. |
| `_legende_semaine_personnelle.html` | Supprimé, il n’avait pas d’autre consommateur. |
| `_editeur_hebdomadaire.html` | « Copier une journée » quitte le panneau : « Copie dates » figure désormais dans la barre, édition comprise. |
| `calendrier_personnel.css` | Barre collante solidaire du haut de la carte. Coins supérieurs de la carte droits. Retour à la ligne sans chevauchement. Hauteur commune du groupe temporel. Retrait des règles de légende, de période, du `+` de semaine et du bouton de panneau. La réserve de hauteur du `+` du Mois devient propre au mobile. |
| `editeur_hebdomadaire.css` · `editeur_hebdomadaire.mjs` | En édition, la barre suit les bords de la carte défilante, gouttière de défilement comprise : la largeur est mesurée par un `ResizeObserver` (`--gouttiere-editeur`). Retrait des règles `editeur-declaration` et `editeur-vues-declaration`. |
| `mini_calendrier.js` | Le bouton de période est l’unique commande du mini-calendrier. Retrait du bouton de panneau séparé. |
| `calendrier_personnel.js` | La position de défilement est aussi mémorisée au clic sur « Déclarer » libellé. |

### Décisions de réalisation

- **R-01 · Panneau du mini-calendrier conservé.** C2-R06 et R09 ont
  validé un panneau latéral permanent dans la semaine PC en lecture,
  à partir d’une zone de 65 rem. Pour respecter G6, le bouton de période
  en devient la commande unique : il replie ou rouvre le panneau en grand
  format, avec l’état `aria-expanded` et la préférence mémorisée. Il ouvre
  le menu ancré dans les autres cas : Mois, éditeur, formats plus
  étroits. Le bouton icône séparé de R09 disparaît. La barre couvre alors
  aussi le panneau. **Validée par le responsable.**
- **R-02 · Copie dates.** Seul le libellé de la commande change. La page
  de destination garde son titre « Copier une journée ».
- **R-03 · Gouttière en édition.** La carte de l’éditeur défile dans sa
  zone, avec une gouttière stable. La barre en reprend les marges
  et la gouttière mesurée, pour rester alignée au pixel près en
  Chromium. Avec des barres de défilement superposées (Firefox
  sous Linux), la gouttière vaut 0.

## Vérifications ciblées

Instance isolée par image : `dispo-local-web:c6-4b-reference` (construite
depuis `1d9f0c9`) et `dispo-local-web:mission-05-c6-4b-candidate` (arbre de
travail). Base SQLite en mémoire, ports locaux dédiés. Données fictives :
trois agents, créneaux de décembre 2026. Mesures prises dans Chromium
sans interface, DPR 1. L’instance locale active n’est pas modifiée.

| Vérification | Résultat |
|---|---|
| Quatre scénarios × quatre formats (1440 × 900, 1280 × 800, 1024 × 800, 1024 × 768) : édition, Mois, gestion et consultation d’autrui | Aucun débordement. Aucune légende. Barre alignée sur la carte, carte collée à la barre. « Déclarer » est présent selon les droits et absent en consultation d’autrui. Sans sélecteur, il garde la même position verticale en édition et en Mois à 1440 px. |
| Hauteur de barre | Une ligne (59 px) sans sélecteur d’agent à 1440 et 1280 px. Avec le sélecteur « Mon calendrier » des gestionnaires, ou avec un nom long en consultation à 1024 px, les actions passent sur une seconde ligne alignée à droite (103 à 105 px), sans chevauchement (VER-16). La référence utilisait 68 px avec la légende. |
| **D3 · VER-01**, 1024 × 800 et 1024 × 768, sélection d’un créneau le samedi | Les sept jours restent visibles, panneau ouvert, axe à 180 px et ligne sélectionnée entre 461 et 513 px, sans défilement. Le bas des champs reste accessible par le défilement de l’éditeur. Mêmes constats que la référence. Le menu est réduit à 72 px (G15). |
| Modale D depuis l’édition (1024), le Mois (1440) et la gestion d’autrui (1280) | Ouverture, fermeture par Échap, focus rendu à « Déclarer ». |
| Bouton de période | Le menu ancré s’ouvre sous le bouton, le focus est sur un jour. Échap ferme et rend le focus au bouton. En consultation à 1440 px, le panneau est ouvert par défaut, se replie, reste replié après actualisation, puis se rouvre. |
| Protection du brouillon | Avec une suppression en brouillon, « Déclarer », « Copie dates » et « Période suivante » ouvrent la demande de départ. La modale ne s’ouvre pas et l’URL est conservée. |
| Mobile 390 × 844, avant et après | Mois identique à l’octet près. Semaine : seules deux lignes de pixels diffèrent, au niveau du repère de l’heure actuelle. |
| Django, tests ciblés | 53 réussis, aucun ignoré : `test_calendrier_personnel`, `test_semaine_personnelle`, `test_declaration_disponibilite` et `test_navigation`. |
| JavaScript, tests ciblés | 59 réussis, aucun ignoré : calendrier PC, sélecteur d’agent, brouillon, confirmation, éditeur, composition, synchronisation, navigation. |

Les suites complètes sont réservées à la clôture du lot et ne sont
**pas exécutées** à ce stade. Firefox, le contraste forcé et un lecteur
d’écran réel n’ont pas été utilisés pour cette campagne.

## Captures sur les mêmes données fictives

| Scénario | Avant · `1d9f0c9` | Après · candidate C6.4b |
|---|---|---|
| Consultation d’autrui, clair, 1440 × 900, panneau ouvert | [Avant](captures/mission-05-c6-4b/consultation-1440-clair-avant.png) | [Après](captures/mission-05-c6-4b/consultation-1440-clair-apres.png) |
| D3 · édition, 1024 × 800, créneau sélectionné | [Avant](captures/mission-05-c6-4b/d3-edition-1024x800-avant.png) | [Après](captures/mission-05-c6-4b/d3-edition-1024x800-apres.png) |
| Mois, sombre, 1280 × 800 | [Avant](captures/mission-05-c6-4b/mois-1280-sombre-avant.png) | [Après](captures/mission-05-c6-4b/mois-1280-sombre-apres.png) |

## Recette humaine · environ 4 minutes

Firefox à 100 %, données fictives, semaine du 14 au 20 décembre 2026.

1. **Lecture et panneau, 1440 × 900, 1 min.** Ouvrir la semaine d’un
   autre agent en consultation. Vérifier l’absence de légende, la barre
   solidaire de la carte et l’absence de « Déclarer » et de « Copie
   dates ». Replier le panneau par le bouton de période, actualiser,
   puis le rouvrir (R-01).
2. **Édition, 1280 × 800, 1 min.** Sur sa propre semaine, vérifier
   « Copie dates » et « + Déclarer » à droite. Ouvrir « Déclarer »,
   fermer par Échap : le focus revient sur le bouton. Supprimer un
   créneau futur, puis cliquer « Copie dates » : la demande de départ
   apparaît. Abandonner le brouillon.
3. **Mois, 1 min.** Passer en Mois, en clair puis en sombre. « Déclarer »
   reste à la même place, sans `+` dans la grille. Ouvrir le
   mini-calendrier par le bouton de période et choisir un jour.
4. **1024 × 800, 1 min.** Le menu est réduit. Sélectionner un créneau du
   samedi : la semaine reste visible avec le panneau ouvert (D3). En
   gestion d’autrui, juger le retour à la ligne des actions (VER-16).

## Recette humaine et C6.4b-O01

Le responsable a d’abord jugé la recette humaine satisfaisante, à une
anomalie graphique près (O01), et validé R-01, R-02 et R-03. Il a ensuite
validé définitivement la recette de C6.4b, y compris la contre-recette du
correctif O01. **C6.4b-O01 est résolue.** Le rendu de VER-16 est accepté.

### C6.4b-O01 · Sélecteur d’agents masqué dans le Mois

**Constat.** Dans le Mois PC, en gestion d’autrui, l’en-tête des jours
passe devant le menu déroulant du sélecteur d’agents et masque une partie
des options.

**Cause.** Il s’agit d’un conflit d’empilement. La barre `.calendrier-outils`
est collante, avec `z-index: 3`. Elle forme donc son propre contexte
d’empilement, et le niveau 4 du menu (`.calendrier-menu`) n’agit qu’à
l’intérieur de la barre. L’en-tête collant `.calendrier-mois-entete`, aussi
au niveau 3, appartient au même contexte parent, car la carte du Mois n’en
crée pas. À niveau égal, il est peint après la barre et recouvre
donc tout son contenu, menu compris. Le défaut existe déjà dans `1d9f0c9`.
C6.4b le rend plus visible en collant la barre à la carte. Le mini-calendrier
était déjà protégé par une règle qui élève la barre au niveau 4 quand
il est ouvert.

**Correctif.** Une seule règle dans `calendrier_personnel.css`, limitée au
format PC : `.calendrier-avec-mois .calendrier-mois { isolation: isolate; }`.
L’en-tête reste collant dans la grille, mais son niveau ne vaut plus qu’à
l’intérieur de la carte. Aucun composant commun n’est modifié.

| Vérification · Chromium sans interface, gestion d’autrui | Résultat |
|---|---|
| Menu du sélecteur ouvert, points de la zone du menu recouverts par un autre élément | Avant : 153 points masqués par l’en-tête du Mois, dans la référence comme dans la première candidate. Après : 0 en Mois et en Semaine, à 1440 × 900, 1280 × 800, 1024 × 800 et 1024 × 768. |
| Semaine en édition, journée sélectionnée (cadre G11 au niveau 4) sous le menu | Aucun masquage, avant comme après. |
| En-tête du Mois en défilement, 1280 × 600 | La grille défile de 18 px et l’en-tête reste collé à 182 px. |
| Mini-calendrier ouvert dans le Mois (1024 × 768 en gestion d’autrui, 1440 × 900) | Aucun point masqué. |
| Mobile 390 × 844 | Mois identique à l’octet près. Semaine : seuls changent les pixels du repère de l’heure actuelle, qui avance. La règle ne s’applique pas au mobile. |

La lecture seule de la Semaine (consultation d’autrui) n’a pas de
sélecteur. Les tests Django et JavaScript n’ont pas été rejoués pour ce
correctif limité à une feuille de style. Les suites globales ne sont pas
exécutées.

### Contre-recette ciblée · 1 minute

Sur l’instance candidate, en gestion d’autrui, ouvrir le Mois à
1280 × 800 puis à 1024 × 768. Cliquer dans le sélecteur d’agents : toutes
les options sont visibles au-dessus de l’en-tête des jours. Refaire
l’essai en Semaine, puis ouvrir le mini-calendrier depuis le bouton de
période.

## Validation technique finale

Suites exécutées sur l’image candidate, dans un conteneur éphémère sans
réseau, avec une base de test et un espace `/data` en mémoire. La suite
JavaScript couvre les 20 fichiers de `tests_js`.

| Vérification | Réussis | Ignorés | Échecs |
|---|---:|---:|---:|
| Django standard (1 263 tests) | 1 222 | 41 | 0 |
| Django avec `config.settings_concurrence` (1 263 tests) | 1 262 | 1 | 0 |
| JavaScript (122 tests) | 122 | 0 | 0 |

Les ignorés sont ceux de C6.4a. 40 tests requièrent une base SQLite sur
disque et s’exécutent dans la configuration concurrence. Le test
`test_indicateurs_visuels_ssuap_et_inc` reste suspendu.

Aucune régression n’a été constatée et aucune correction n’a été
nécessaire. `makemigrations --check --dry-run --noinput` ne détecte aucun
changement et `check` est conforme. `collectstatic --clear` produit le
manifeste (204 fichiers copiés, 612 post-traités). `git diff --check` et
`git diff --cached --check` sont conformes.

## Image candidate et état Git

| Élément | Valeur |
|---|---|
| Image Docker | `dispo-local-web:mission-05-c6-4b-candidate` |
| Identifiant retourné par `docker image inspect` | `sha256:75bf5222b1d6a89f1b9d56104e384f6d8b10f95054bb82f13ef9355d145f9fe9` |
| SHA-256 du manifeste des sources | `f2c6b13e0ce1b6b246e067e16b550480def21551f2135f493008f50a49988451` |
| Branche et base | `fonctionnalite/c6-4b`, sur `1d9f0c9` |

L’image est construite depuis l’arbre de travail de `app/`. Les empreintes
des 499 fichiers suivis ou ajoutés correspondent entre l’arbre de travail
et le contenu du conteneur. `_legende_semaine_personnelle.html` est
absent de l’image.

Les deux instances de recette temporaires sont arrêtées et supprimées.
L’image de référence `dispo-local-web:c6-4b-reference` est conservée
localement. Le conteneur actif de Dispo garde le même identifiant et sa
base n’a pas été touchée. Les sept fichiers non suivis préexistants sont
inchangés.

**Commit de clôture proposé** ·
`Mission 05 C6.4b : commandes et navigation PC`.
Le commit, sa publication et l’intégration dans `developpement` restent
soumis à validation.

## Limites et suivis

- **VER-01** : vérifié en C6.4b. La revue transversale reste en C6.7.
- La légende, « Copier une journée » et le `+` flottant du mobile restent
  inchangés jusqu’à C6.4c.
- Lecteur d’écran réel et contraste forcé sous Windows réel : non
  vérifiés (VER-07).

- Les observations et vérifications des lots suivants gardent leurs
  affectations : VER-02 et VER-17 à VER-20 en C6.4c, VER-12 à la clôture
  de C6. Le registre fait foi.
  [Registre des arbitrages](audits/mission-05-c6/ARBITRAGES.md#vérifications-restant-à-réaliser)
