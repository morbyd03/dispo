# Livraison de la mission 04 quinquies C1 ter

Branche `fonctionnalite/profils-agents`, référence
`5a6e3b8fa5bf10a819386e1dedafd879a2910f5e`. La livraison repose sur
l’arbre de travail C1 et C1 bis et conserve la migration 0029.

| Élément | Livraison |
| --- | --- |
| Image Docker locale | `dispo-local-web:mission-04-quinquies-c1-ter` |
| Identifiant retourné par `docker image inspect` | `sha256:5c68338b8b182a2fb46846a11920bf1cc70f253cab4e9b3c12c4148bd8ec0e28` |
| Image C1 bis inspectée | `sha256:a0c0f81c3d45e0a7a1c45bf1e9a3c1a6cacca61456f0de10c58ebf914425c8fc` |

Construction avec le contexte `app/`. Les tests Docker utilisent un conteneur
hors réseau et un stockage temporaire dans `/data`. Aucun déploiement,
commit, push, merge ni accès à Morbox. La recette active et son volume
ont été préservés.

## Modifications

- **Identité.** Un seul bloc de lecture en colonnes lorsque l’écran le
  permet. Un crayon à côté du titre ouvre les champs autorisés dans la
  fiche. Le matricule et le grade restent accessibles à l’édition
  administrative, avec aperçu, confirmation, contrôle de concurrence et
  journal. Le téléphone personnel garde son enregistrement direct même
  sur la fiche d’un administrateur. Les autres informations restent en
  lecture seule et le crayon de l’avatar est conservé.
- **Compte et sécurité.** Les lignes Adresse e-mail et Mot de passe
  ouvrent leurs formulaires dans la rubrique. Ouvrir une ligne replie
  l’autre et garde ses saisies en mémoire dans la page. La protection
  existante avertit avant un envoi ou un départ qui ferait perdre ce
  brouillon. Les routes de vérification et de renvoi servent la même
  rubrique. Après vérification, la confirmation autonome accompagne
  la déconnexion. Le changement de mot de passe obligatoire garde sa
  page dédiée.
- **Services réutilisés.** Les gabarits de fiche, `profil.py` et
  `demandes_profil.py` se chargent du rendu et des retours. Les
  formulaires, mutations, transactions, limites, révocations et
  journaux existants assurent les contrôles côté serveur. Les
  mots de passe et les codes saisis n’utilisent aucun stockage
  persistant côté navigateur.

## Validation automatisée

| Contrôle | Résultat |
| --- | --- |
| Django standard sur l’image finale | 918 réussis, 32 ignorés, 0 échec ni erreur, sur 950 tests en 57,747 s |
| Django sur fichier SQLite, `config.settings_concurrence` | 949 réussis, 1 ignoré, 0 échec ni erreur, sur 950 tests en 80,454 s |
| JavaScript, quatre suites | 14 réussis sur 14 |
| Sauvegarde et restauration, `scripts/test_sauvegarde_import.py` | 2 réussis sur 2 |
| Collecte statique et migration sur base neuve | Réussies |
| `check --database default` | Aucune anomalie |
| `makemigrations --check --dry-run` | Aucun changement détecté |
| `git diff --check` | Réussi |

L’image fournit Python 3.13.18 et Django 5.2.19. Les 31 tests de
concurrence nécessitant un fichier SQLite s’exécutent dans la deuxième
suite. Le diagnostic historique de couverture reste ignoré.

## Requêtes SQL

Mesures après connexion sur 15 et 100 agents fictifs, avec
`CaptureQueriesContext`. Chaque total est identique aux deux tailles.
Les budgets C1 bis de l’annuaire et des fiches de lecture sont
également retrouvés.

| Parcours GET | Requêtes |
| --- | ---: |
| Mon profil, agent ordinaire / agent délégué | 10 / 11 |
| Compte et sécurité fermé, agent ordinaire / administrateur | 10 / 14 |
| Édition du téléphone personnel, agent ordinaire | 10 |
| Édition de sa propre identité, administrateur | 16 |
| Ouverture directe du formulaire e-mail / mot de passe / vérification, agent ordinaire | 12 / 11 / 11 |
| Fiche d’un collègue en lecture ordinaire / administrative | 10 / 12 |
| Annuaire complet / fragment agent ordinaire / fragment administratif | 11 / 8 / 7 |

## Recette Firefox

Firefox 160.0, serveur sur loopback, base et courriels fictifs. L’agent
ordinaire et l’administrateur ont été contrôlés en thèmes clair et
sombre, à 1 440 × 900 et 390 × 844, ainsi qu’à 320 × 740 pour les
formulaires de sécurité. Aucun défilement horizontal. Les vérifications
incluent la conservation d’une saisie en basculant de ligne, l’avertissement
avant l’envoi de l’autre formulaire, le refus d’un code erroné, l’accès
par lien direct, la confirmation du changement d’adresse, le
changement obligatoire de mot de passe et la confirmation administrative.

À 390 × 844 avec JavaScript désactivé, Firefox a enregistré le téléphone
et le nouveau mot de passe, conservé une saisie lors du passage d’une
ligne à l’autre et affiché l’erreur e-mail dans la rubrique.

Huit captures sont disponibles dans `/tmp/dispo-c1ter-validation/captures/`.

| Écran | Capture |
| --- | --- |
| Identité, agent, ordinateur | `01-identite-agent-clair-1440.png` |
| Compte et sécurité fermé, ordinateur | `02-compte-ferme-agent-sombre-1440.png` |
| Édition administrative, ordinateur | `03-identite-administrateur-edition-sombre-1440.png` |
| Confirmation administrative, mobile | `04-identite-administrateur-apercu-clair-390.png` |
| Changement d’adresse, petit écran | `05-email-agent-clair-320.png` |
| Changement de mot de passe, petit écran | `06-mot-de-passe-agent-sombre-320.png` |
| Vérification d’adresse, mobile | `07-verification-email-agent-clair-390.png` |
| Édition du téléphone, mobile | `08-telephone-agent-sombre-390.png` |

## Limites et validation humaine

La recette C1 ter utilise Firefox en mode headless, avec commandes
tactiles simulées et messagerie de test. La validation sur smartphone
physique de ces écrans reste à faire. Les 404 sur le favicon observées
avec le serveur de développement relèvent des ressources communes de la
fiche et sont hors du contrôle HTTP des parcours. Sans JavaScript, les
formulaires restent utilisables. L’avertissement avant de quitter
une saisie dépend de JavaScript.

Les évolutions C2, C3, C4 et sexies sont consignées dans la passation.
[Passation](PASSATION_CODEX.md#mission-codex-04-quinquies-c1-ter)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
