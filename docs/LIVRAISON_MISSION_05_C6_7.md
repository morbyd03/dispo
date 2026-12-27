# Livraison mission 05 · C6.7 — Consolidation et recette globale

Branche `fonctionnalite/c6-7`, sur `f9f21db` (`developpement` à la
clôture de C6.6). Recette humaine validée le 27 décembre 2026.
**C6 est clôturé.** Le lot suivant n'est pas commencé.

| Étape | Objet | État |
|---|---|---|
| C6.7-0 | Recensement des vérifications ouvertes, plan et arbitrages | Validé le 27 décembre 2026 |
| C6.7-1 | Instance de recette isolée sur le réseau local, données fictives | Faite, puis arrêtée et supprimée |
| C6.7-2 | Revue transversale automatisée | Faite, une anomalie (O01) corrigée |
| C6.7-3 | Recette physique sur OnePlus 15, logo réel d'un centre | Validée, arbitrage A01 |
| Clôture | Suites complètes, documentation, image finale | Faite |

## Périmètre et précisions du responsable

- Pas d'anticipation du jalon PWA : les contrôles qui exigent son
  implémentation (installation, masques d'icônes, zones système en PWA
  installée) sont reportés.
- Suites globales réservées à la consolidation finale.
- Logo réel d'un centre utilisé uniquement dans l'instance temporaire,
  hors Git, puis supprimé.
- Exposition réseau limitée à la recette, retirée après les essais.
- Quatre statuts : validée, non conforme, non réalisée, reportée.
- Les arbitrages validés et les évolutions ergonomiques reportées ne sont
  pas rouverts.

## Instance de recette

- Image candidate construite depuis l'arbre de travail, sous un nom
  distinct de celui de l'instance active.
- Conteneur et volume dédiés, port dédié publié sur l'interface locale
  du poste et sur le réseau local pour la durée des essais, HTTP.
- Jeu fictif du générateur B4 (15 agents, de 2024 à mi-2027, les deux
  changements d'heure compris), complété par quatre comptes fictifs :
  une administratrice, un gestionnaire au profil « Gestion des
  qualifications fictive », un agent au nom long avec deux demandes en
  attente, et une agente dont la demande peut devenir sans objet.
- L'instance active, sa base et les sept fichiers non suivis préexistants
  n'ont pas été touchés.

## Revue transversale automatisée

Chromium sans interface (CDP), 35 pages en administratrice et en agent,
9 formats : 1 440 × 900 clair et sombre, 1 366 × 768, 1 024 × 800,
1 280 × 600 sombre, contraste forcé, 390 × 844, 320 × 568 sombre et
paysage 844 × 390, ces trois derniers en tactile (DPR 3). Soit 315
mesures.

| Contrôle | Résultat |
|---|---|
| Réponses HTTP et erreurs JavaScript | Aucune erreur |
| Débordement horizontal, éléments hors écran | Aucun |
| Contraste du texte (4,5:1, 3:1 en grand corps), clair et sombre | Aucun écart |
| Favicons ICO et SVG, `/favicon.ico` | Servis |
| Cibles tactiles | Un écart avéré : C6.7-O01 |

Signalements écartés après examen : lien d'évitement et choix du thème
masqués, contenus de `<details>` fermés, liens dans le texte, puis une
erreur de l'outil de mesure sur les couleurs `color(srgb …)`, corrigée
avant la seconde passe. Les liens de semaine du planning collectif
(23 px sur mobile) relèvent de la mission 06. La colonne des numéros de
semaine du mois mobile (21 px de large) découle du dessin validé en
C6.4c ; elle a été jugée en recette physique (P4).

## Corrections et arbitrage

- **C6.7-O01** : dans les matrices d'habilitations, la commande « Hérité »
  des sources du droit restait à 25 px de haut en tactile au lieu de
  44 px. La règle `[data-matrice-droits] .cellule-qualification details
  summary` (1,55 rem) l'emportait par sa spécificité sur la règle tactile.
  La règle tactile de `habilitations.css` reprend cette forme longue. Après
  correction, 37 commandes sur 37 font 44 px en tactile, et le rendu PC
  est inchangé.
- **C6.7-A01** : la recette physique avec le logo réel a révélé un fond
  blanc ajouté en thème sombre. Le PNG transparent fourni était bien
  utilisé (empreinte identique, 25 % de pixels entièrement transparents) :
  le fond venait de la pastille claire commune de `theme.css` (C6.5).
  Sur arbitrage du responsable, elle est supprimée. Les logos de centre
  gardent leur transparence d'origine dans les deux thèmes. La marge
  intérieure de 3 px est conservée, et avec elle les dimensions de C6.5.
  L'emblème diSPo n'est pas concerné. Le test
  `test_logo_de_centre_sans_fond_impose` protège la règle.

| Emplacement | Taille | Fond, clair et sombre |
|---|---|---|
| Connexion | 96 × 96 | transparent |
| Récupération de compte | 96 × 96 | transparent |
| Navigation PC | 40 × 40 | transparent |
| En-tête mobile | 32 × 32 | transparent |
| Page Menu | 48 × 48 | transparent |

## Recette physique

OnePlus 15, Chrome Android, par le réseau local. PC pour P13 (Chromium
et Firefox). Validée par le responsable le 27 décembre 2026.

| N° | Parcours | Résultat |
|---|---|---|
| P0 | Connexion, favicon, thèmes | Satisfaisant |
| P1 | Calendriers mobiles G7 et G17 : gestes, inertie, précision, sans clavier virtuel | Satisfaisant |
| P2 | D, scénarios 1 et 2 : ouverture, roues, minuit, fermeture après mouvement | Satisfaisant |
| P3 | D, scénarios 3 et 4 : `653`, plages, bornes, recouvrements, fragments | Satisfaisant |
| P4 | Changements d'heure (28 mars 2027, 25 octobre 2026), numéros de semaine | Satisfaisant |
| P5 | Protections de fermeture (retour Android, menu) | Satisfaisant |
| P6 | Mon profil, Mes demandes, dépôt avec justification | Satisfaisant |
| P7 | Gestion d'autrui, D scénario 5 | Satisfaisant |
| P8 | Demandes à traiter (C6-O06), classement sans suite | Satisfaisant |
| P9 | Matrices au doigt, vue par agent, « Hérité » | Satisfaisant |
| P10 | Fiches agents, cartes par catégorie (C6.6) | Satisfaisant |
| P11 | Zoom à 200 % | Retiré des critères |
| P12 | TalkBack | Retiré des critères |
| P13 | Logo réel, clair et sombre, PC et mobile | Satisfaisant après A01 |
| P14 | Paysage | Satisfaisant |

## Vérifications

| Réf. | Statut C6.7 |
|---|---|
| VER-01, VER-03, VER-08, VER-11, VER-12, VER-14 | Validées |
| VER-10 | Validée sur Android |
| VER-17 | Validée sur Android ; zones système en PWA reportées au jalon PWA ; iPhone non réalisé (lot F) ; TalkBack retiré |
| VER-21 | Tactile validé ; zoom à 200 % et lecteurs d'écran retirés ; clavier physique non rejoué (lot F) |
| VER-22 | Favicons et logo réel validés ; installation reportée au jalon PWA ; iOS non réalisé |
| VER-06, VER-07 | Non réalisées faute d'iPhone et de PC Windows ; reprises au lot F |
| VER-20 | Reportée : suivi, arbitrage à venir |
| VER-09 | Facultative, non réalisée |
| VER-13 | Lot F, inchangée |
| C52C-O02 | Classée avec le retrait des lecteurs d'écran des critères |

Détail : [registre, vérifications](audits/mission-05-c6/ARBITRAGES.md#vérifications-restant-à-réaliser).

## Évolutions inscrites, non réalisées

- Catégories repliables dans les matrices en vue par agent, toutes
  repliées par défaut sur mobile et ouvertes sur PC.
- Composant commun de gestion des images (logos et photos de profil),
  après la v0.2 : redimensionnement, recadrage et prévisualisation ; sur
  mobile, prise de photo directe ou sélection dans la galerie ; caméra
  frontale privilégiée pour les photos de profil.

[Feuille de route](../ROADMAP.md#c6--consolidation-graphique-ergonomique-et-fonctionnelle)

## Validation technique finale

Image candidate construite depuis l'arbre de travail. Suites lancées dans
des conteneurs éphémères, sans réseau, avec `/data` en mémoire.

| Vérification | Réussis | Ignorés | Échecs |
|---|---:|---:|---:|
| Django standard (1 300 tests) | 1 258 | 42 | 0 |
| Django avec `config.settings_concurrence` (1 300 tests) | 1 299 | 1 | 0 |
| JavaScript (`node --test`, 128 tests) | 128 | 0 | 0 |

Les ignorés sont ceux des lots précédents. Un test est ajouté en C6.7
(1 299 → 1 300).

`check` est conforme. `makemigrations --check --dry-run --noinput` ne
détecte aucun changement. `collectstatic --clear` copie 210 fichiers et en
post-traite 630. `git diff --check` et `git diff --cached --check` sont
conformes.

## Fichiers principaux modifiés

- `app/planning/static/planning/css/habilitations.css` (O01).
- `app/planning/static/planning/css/theme.css` (A01).
- `app/planning/test_identite_visuelle.py` (test de non-régression).
- Documentation : ce rapport, `ROADMAP.md`, `docs/PASSATION_CODEX.md`,
  `docs/audits/mission-05-c6/ARBITRAGES.md`, `docs/CONFIGURATION.md`,
  `docs/ARCHITECTURE.md`, `docs/design/mission-05-c6/IDENTITE_VISUELLE.md`.

Aucune migration.

## Limites

- Aucune recette sur iPhone ni sous Windows : reprises au lot F.
- Recette en HTTP sur le réseau local, sans préproduction HTTPS.
- Le texte fin d'un logo détaillé reste illisible aux petites tailles
  (32 à 48 px) : c'est une propriété du fichier fourni.

## Validations humaines

1. Plan C6.7 et précisions : validés le 27 décembre 2026.
2. Utilisation du logo réel dans l'instance temporaire, hors Git : autorisée
   le 27 décembre 2026.
3. Arbitrage A01 (transparence des logos) : décidé, puis validé en recette
   le 27 décembre 2026.
4. Recette humaine : validée le 27 décembre 2026 ; zoom à 200 % et
   TalkBack retirés des critères.
5. Consolidation, clôture de C6, commit, push, intégration en avance
   rapide dans `developpement` et vérification de la CI : autorisés le
   27 décembre 2026.

## Point de reprise

C6 est clôturé. Le prochain lot prévu par la feuille de route est E, à ne
commencer que sur demande explicite du responsable.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI), de Codex et
de Claude Code (Anthropic).
