# Livraison — Mission 04 quinquies C2

## Réalisations

- Harmonisation des matrices Fonctions et Qualifications avec l’annuaire :
  recherche composée, filtres dynamiques, tri par en-tête, sélection des
  agents affichés et accès contextuel aux fiches. Le filtrage et les réponses
  réseau obsolètes ne présentent pas de résultats périmés comme actuels.
- En-têtes et colonnes d’identification figés, avec fonds opaques aux
  intersections. Les deux lignes de la matrice Qualifications restent fixes.
  La barre du lot reste accessible et le défilement horizontal demeure dans
  la matrice sur petits écrans.
- États enregistrés et opérations en préparation partagent des symboles et
  libellés lisibles en clair et en sombre. Les dates restent une action
  distincte des attributions et retraits.
- Les lots préparés restent dans l’onglet pendant les changements de filtre,
  de tri, de matrice et l’ouverture d’une fiche. Les changements masquant des
  opérations sont signalés et le lot doit être réaffiché avant sa prévisualisation.
- Pour les utilisateurs habilités, la rubrique Qualifications de la fiche
  permet la préparation directe, avec catégories repliables, qualifications
  détenues ou non détenues, dates et états. Les personnes en lecture seule ne
  voient que leurs qualifications détenues. Les règles serveur, permissions,
  contrôles de concurrence, transactions, confirmations et restrictions
  d’archives restent en vigueur.

Les interfaces réutilisent notamment les filtres et tris d’agents, les
résultats de matrice partagés, le mécanisme de recherche dynamique, le
formulaire et les services existants de qualifications, ainsi que les
conventions d’état déjà calculées. Aucune migration n’a été créée. Le bloc
**Identité** et la présentation de **Compte et sécurité** de C1 ter restent
inchangés.

## Validation

- Image C2 : suite Django standard, **953 tests**, **921 réussis** et
  **32 ignorés**. Suite sur fichier SQLite, **953 tests**, **952 réussis**
  et **1 ignoré**.
- `collectstatic`, migrations, `manage.py check --database default` et
  `makemigrations --check --dry-run` réussis dans l’image.
- JavaScript : **17 cas** dans les quatre suites, tous réussis. Sauvegarde et
  restauration : **2 tests réussis**. `git diff --check` ne signale rien.
- Firefox 160, sur données fictives : matrices, actions et lot repris après
  navigation contrôlés à 1440 × 900, 390 × 844 et 320 × 740 selon le cas,
  en thèmes clair et sombre. Le parcours de recherche, sélection, aperçu et
  fiche sans JavaScript est également passé.
- Avec 15 puis 100 agents, les comptes de requêtes sont identiques pour
  chacun des parcours mesurés :

| Parcours | 15 agents | 100 agents |
| --- | ---: | ---: |
| Matrice Qualifications | 14 | 14 |
| Fragment Qualifications | 12 | 12 |
| Matrice Qualifications déléguée | 14 | 14 |
| Matrice Fonctions | 13 | 13 |
| Fragment Fonctions | 11 | 11 |
| Fiche ordinaire | 10 | 10 |
| Fiche d’administration directe | 13 | 13 |
| Fiche d’administration déléguée | 13 | 13 |
| Route historique des qualifications | 13 | 13 |

La recette sur smartphone physique reste à effectuer par le responsable
après déploiement local, conformément à la mission. Les six captures Firefox
représentatives sont fournies ici :

| Écran | Capture |
| --- | --- |
| Matrice Qualifications, bureau clair, 1440 × 900 | [01-qualifications-figees-1440-clair.png](captures/mission-04-quinquies-c2/01-qualifications-figees-1440-clair.png) |
| Matrice Fonctions, mobile sombre, 390 × 844 | [02-fonctions-figees-390-sombre.png](captures/mission-04-quinquies-c2/02-fonctions-figees-390-sombre.png) |
| Matrice Qualifications, mobile étroit sombre, 320 × 740 | [03-qualifications-figees-320-sombre.png](captures/mission-04-quinquies-c2/03-qualifications-figees-320-sombre.png) |
| Fiche, gestion directe, 390 × 844 | [04-fiche-gestion-390-clair.png](captures/mission-04-quinquies-c2/04-fiche-gestion-390-clair.png) |
| Prévisualisation, thème sombre, 1440 × 900 | [05-apercu-1440-sombre.png](captures/mission-04-quinquies-c2/05-apercu-1440-sombre.png) |
| Fiche en lecture seule, thème sombre, 390 × 844 | [06-fiche-lecture-390-sombre.png](captures/mission-04-quinquies-c2/06-fiche-lecture-390-sombre.png) |

## Image et périmètre

- Tag : `dispo-local-web:mission-04-quinquies-c2`
- Identifiant : `sha256:98d2af6f10322cc7e6e4f6e0f7f3ccfe82517ecf1d10b96072a9a03d1d0317b3`
- L’image C1 ter conserve son tag et son identifiant d’origine.
- Aucun commit, push, merge, déploiement, accès à Morbox ni travail C3, C4
  ou sexies n’a été effectué.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Recette humaine du 3 décembre 2026

- Déploiement local de l'image C2 validé.
- Recette fonctionnelle et visuelle : 32 contrôles sur 32 validés.
- Recette sur smartphone physique validée.
- Aucun incident HTTP ni redémarrage du worker Gunicorn constaté.
- Sauvegarde préalable SQLite et photos vérifiée.
- Aucun défaut bloquant.

Écart ergonomique non bloquant : le symbole de l'état enregistré
reste affiché à côté du symbole de l'opération préparée.
Son remplacement visuel par le seul symbole de l'opération
préparée sera intégré à l'harmonisation des matrices en C3.
