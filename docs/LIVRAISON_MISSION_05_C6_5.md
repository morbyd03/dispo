# Livraison Mission 05 · C6.5 · Identité visuelle

État : **clôturé**. Recette graphique validée par le responsable le
20 décembre 2026, suites complètes réussies, lot intégré dans
`developpement`.

- Branche : `fonctionnalite/c6-5`, créée depuis `developpement` (`e2f8630`).
- Image de recette : `dispo-local-web:mission-05-c6-5`, distincte de
  l’instance active, qui n’a pas été touchée.
- Références : [décisions C6.2-G](design/mission-05-c6/IDENTITE_VISUELLE.md),
  [registre](audits/mission-05-c6/ARBITRAGES.md#décisions-sur-lidentité-visuelle),
  [ressources de référence](ARCHITECTURE.md#évolution-mission-05--c65).

## Décisions appliquées

| Réf. | Décision | Origine |
|---|---|---|
| G13 b | Le logo du centre remplace l’emblème principal, avec la mention « diSPo » et son emblème de 16 px. Sans logo : emblème B08. Gamme 16 / 24-32 / 40 px et plus. Favicon toujours diSPo. Pastille claire en sombre. Nom complet accessible. | C6.2-G, 14/12/2026 |
| G14 b | Graphie « diSPo » fixe. `DISPO_NAME` reste accepté, mais il n’a plus d’effet. | C6.2-G |
| D1 | Objet des courriels : « diSPo · Nom du centre », ou « diSPo » sans nom de centre. | Responsable, 20/12/2026 |
| D2 | Gamme des trois emblèmes G13 validée définitivement sur la planche comparative. | Responsable, 20/12/2026 |
| D3 | Forme du logo déduite de ses proportions, sans nouveau réglage ni migration. Proportions d’origine préservées. | Responsable, 20/12/2026 |
| D4 | Favicons SVG et ICO (16, 32, 48) conservés. | Responsable, 20/12/2026 |

## Réalisations

- **Ressources** : `static/planning/identite/` contient `embleme.svg`
  (B08, avec le libellé « Emblème diSPo » à la place de « fictif »),
  `embleme-petit.svg`, `embleme-16.svg` et `favicon.ico`. Ces fichiers
  sont copiés depuis la galerie validée, sans retouche graphique.
- **Marque** (`_marque.html`, `navigation.css`) :
  - sans logo : emblème B08 à 40 px sur PC et version épaissie à 32 px
    sur mobile (`<picture>`) ;
  - logo carré : il prend la place de l’emblème ;
  - logo horizontal : il occupe une rangée entière du menu, et l’emblème
    le remplace dans le menu réduit ;
  - « diSPo » en 20 px, graisse 780. Le nom du centre tient sur deux
    lignes au plus sur PC et sur une ligne sur mobile. Il reste complet
    dans l’`aria-label` et dans l’infobulle.
- **Connexion et pages de compte** (`registration/_identite_compte.html`,
  `base_compte.html`) : sans logo, logotype diSPo de 56 px puis le nom
  du centre. Avec un logo : logo, nom du centre, puis logotype de 28 px.
  Le logotype est le `<h1>` de la connexion. Les autres pages de compte
  gardent leur propre titre.
- **Page Menu** : le nom complet du centre et, s’il existe, son logo.
- **Favicon** : `<link rel="icon">` (ICO et SVG) dans `_theme_head.html`,
  donc aussi sur les pages d’erreur. `/favicon.ico` redirige vers la
  ressource statique, ce qui supprime le 404 historique.
- **Configuration** :
  - `DISPO_MARQUE = "diSPo"` ;
  - `DISPO_LOGO_FORME` est calculé par `config/identite.py` à partir de
    l’en-tête de l’image. Une image illisible est traitée comme carrée
    et n’empêche pas le démarrage ;
  - le contrôle de sécurité de `DISPO_LOGO` (formats, absence de lien
    symbolique, copie à l’entrée) est inchangé.
- **Courriels** : D1 appliqué aux objets d’activation et de
  réinitialisation, avec « diSPo » dans les corps des messages. L’objet
  de récupération n’est plus échappé : une apostrophe ou une esperluette
  dans le nom du centre ne devient plus une entité HTML.
- **Titres de page et erreurs** : « diSPo », grâce à la variable
  `dispo_name` déjà partagée, sans modifier un à un les gabarits.

`logo_dispo.svg` (calendrier `#b91c1c`) n’est plus employé par
l’application. Il est conservé, car les rendus « actuel » de la galerie
C6 le chargent. Son retrait reste à décider.

## Fichiers principaux

`config/identite.py` (nouveau), `config/settings.py`, `config/urls.py`,
`planning/context_processors.py`, `activation_agents.py`,
`recuperation_compte.py`, `erreurs.py`, gabarits `_marque.html`,
`_theme_head.html`, `menu_mobile.html`, `registration/base_compte.html`,
`login.html`, `_identite_compte.html` (nouveau),
`password_reset_subject.txt`, feuilles `navigation.css` et `theme.css`,
`static/planning/identite/` (nouveau), `test_identite_visuelle.py`
(nouveau). Documentation : `ARCHITECTURE.md`, `CONFIGURATION.md`,
`.env.example`.

## Tests

Tests ciblés, dans l’image `mission-05-c6-5`, réseau coupé :
`test_identite_visuelle`, `test_activation_agents`, `test_navigation`,
`test_authentification` et `test_preproduction`. **65 tests réussis,
0 échec, 0 ignoré.** Le premier passage avait relevé un échec, dû au
test lui-même (classe recherchée aussi présente dans le CSS en ligne) ;
l’assertion a été corrigée.

`test_identite_visuelle` (12 tests) couvre :
- la forme déduite des proportions et les images illisibles ;
- l’objet D1, avec ou sans centre, sans échappement ;
- la marque sans logo, avec logo carré et avec logo horizontal ;
- l’absence d’effet de `DISPO_NAME`, l’`aria-label` et le `title` ;
- la page Menu, la connexion et les autres pages de compte ;
- le favicon, la redirection de `/favicon.ico` et la page d’erreur sans
  contexte.

La suite globale n’a pas été exécutée. Elle est réservée à la
consolidation.

## Recette isolée et mesures

Instance dédiée `dispo-recette-c6-5`, sur le port local 18565 :
- base en mémoire (`tmpfs`), logos fictifs montés en lecture seule ;
- `DISPO_NAME="Dispo CIS Démo"` défini volontairement, pour vérifier
  qu’il n’a plus d’effet ;
- comptes fictifs : MARTIN Léa (administratrice) et BERNARD Hugo.

Mesures sous Firefox sans interface (WebDriver BiDi, DPR 1) :
- 8 configurations × 16 cas, soit 128 mesures ;
- formats 1 440, 1 280 (menu normal et réduit) et 1 024 px (repli G15),
  puis 390 et 320 px ; connexion à 1 280, 390 et 320 px ; clair et
  sombre ;
- configurations « après » : aucun logo, logo carré et logo horizontal
  avec un nom court ; aucun logo et logo horizontal avec un nom long ;
- configurations « avant » (image `mission-05-c6-4c-final`) : aucun
  logo avec un nom court ou long, logo horizontal avec un nom court.

| Contrôle | Résultat |
|---|---|
| Débordement horizontal | Aucun, dans tous les cas |
| Erreurs JavaScript | Aucune |
| En-tête | 64 px sur PC, 56 px sur mobile, nom long compris |
| Marque du menu latéral | 72 px (nom court), 82 px (nom long), 120 à 134 px (logo horizontal) ; avant : 136 px avec le nom long |
| Marque de l’en-tête mobile | 32 px de haut. Avant : 54 px à 320 px avec le nom long |
| Proportions des logos | Conservées partout (logo horizontal 3,75:1 : 149 × 44 dans le menu, 101 × 32 dans l’en-tête mobile, 262 × 80 à la connexion). Avant : logo horizontal réduit dans un carré de 40 px |
| Menu réduit, logo horizontal | Remplacé par l’emblème B08 de 40 px |
| Nom du centre tronqué | Oui avec le nom long (menu et en-tête mobile) ; complet sur la page Menu |

Pour relancer l’instance : script `lancer.sh <image> <aucun|carre|horizontal> <court|long>`
dans le dossier de travail de la séance ; captures : `captures.mjs`.

## Captures comparatives

Dossier [`captures/mission-05-c6-5/`](captures/mission-05-c6-5/). Les
fichiers sont nommés `<avant|apres>-<logo>-<nom>-<scénario>-<format>-<thème>.png`.
- `planche-emblemes-clair-sombre.png` (D2) : l’emblème B08 seul et la
  gamme G13, à 16, 24, 32, 40 et 56 px, agrandis sans lissage et en
  taille réelle, sur les surfaces claire et sombre.
- Menu PC normal et réduit, repli à 1 024 px, en-tête mobile à 390 et
  320 px, page Menu, connexion à 390 et 1 280 px.
- Sans logo, logo carré, logo horizontal et nom de centre long.

## Validation technique finale

Suites exécutées sur l’image candidate, dans des conteneurs éphémères
sans réseau, avec une base de test et un espace `/data` en mémoire.

| Vérification | Réussis | Ignorés | Échecs |
|---|---:|---:|---:|
| Django standard (1 290 tests) | 1 249 | 41 | 0 |
| Django avec `config.settings_concurrence` (1 290 tests) | 1 289 | 1 | 0 |
| JavaScript (`node --test`, 21 fichiers, 128 tests) | 128 | 0 | 0 |

Les ignorés sont ceux des lots précédents : 40 tests requièrent une base
SQLite sur disque et s’exécutent dans la configuration concurrence. Le
test `test_indicateurs_visuels_ssuap_et_inc` reste suspendu. Les 12
nouveaux tests portent le total de 1 278 à 1 290.

`check` est conforme. `makemigrations --check --dry-run --noinput` ne
détecte aucun changement (aucune migration dans ce lot).
`collectstatic --clear` copie 210 fichiers et en post-traite 630.
`git diff --check` et `git diff --cached --check` sont conformes. Aucune
correction applicative n’a été nécessaire après la recette.

## Image candidate

| Élément | Valeur |
|---|---|
| Image Docker | `dispo-local-web:mission-05-c6-5-candidate`, étiquetée `mission-05-c6-5-final` sans reconstruction |
| Identifiant retourné par `docker image inspect` | `sha256:45366bac1a27007f31429d7eb28398fd8c833c0fc8ac08d276e8912768d88a4c` |
| SHA-256 du manifeste des sources | `11a0ea1d5be5fece88f1cd6f6d947b45bdf1ec690cdc37fafd66a717975d33e5` |
| Branche et base | `fonctionnalite/c6-5`, sur `e2f8630` |

L’image est construite depuis l’arbre de travail de `app/`. Les empreintes
des 518 fichiers suivis ou ajoutés correspondent entre l’arbre de travail
et le contenu du conteneur. Les instances temporaires de recette sont
arrêtées ; l’instance active n’a pas été touchée.

## Limites et points ouverts

- VER-22 reste ouvert pour C6.7 : favicons dans plusieurs navigateurs réels,
  DPR 2 et 3, logos de centre réels. Les masques Android et iOS
  relèvent du jalon PWA.
- La mise en page mobile en paysage n’a pas été capturée.
- Les rendus « application actuelle » de l’espace 06 de la galerie
  chargent les feuilles réelles. Leur marque mobile y apparaît désormais
  à 40 px au lieu de 32 px. Cette reproduction est historique et n’est
  pas corrigée.
- Retrait de `logo_dispo.svg` et suppression du code de `DISPO_NAME` :
  hors de ce lot.
- Hors périmètre : manifeste, icônes PWA, icône masquable, badge
  (jalon PWA) ; C6.6 et C6.7.

## Validations humaines

1. Recette graphique, D1 à D4 : validées le 20 décembre 2026.
2. Consolidation, commit, push et intégration dans `developpement` par
   avance rapide : autorisés le 20 décembre 2026.

Travaux réalisés avec Claude Code (Anthropic), à partir des décisions
de la galerie C6 conçue avec ChatGPT (OpenAI) et Codex.
