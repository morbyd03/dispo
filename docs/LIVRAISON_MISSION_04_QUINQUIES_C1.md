# Livraison de la mission 04 quinquies C1

Branche `fonctionnalite/profils-agents`, référence
`5a6e3b8fa5bf10a819386e1dedafd879a2910f5e`. Travail réalisé sur AsthePC.

| Élément | Livraison |
| --- | --- |
| Image Docker locale | `dispo-local-web:mission-04-quinquies-c1` |
| Identifiant retourné par Docker | `sha256:6b061598b188dc4c6d1d6ffd07e8fe30df3990b9793f55cb11ec0e4b7fba55bf` |
| Versions de validation Docker | Python 3.13.18, Django 5.2.19 |
| Schéma SQLite | Migration 0029, sans nouvelle migration |

L’image a été construite directement à partir de `app/`. Les essais
Docker utilisent un conteneur hors réseau et `/data` en mémoire.
Les essais locaux utilisent des bases et photos fictives sous
`/tmp/dispo-c1-validation`. L’image de recette active, son volume et les
fichiers locaux ignorés ont été préservés. Aucun commit, push, merge
ni intervention sur Morbox.

## Résultat et composants mutualisés

- **Annuaire.** Tableau avec galons, contacts cliquables et état du compte
  sous habilitation. Les cartes de smartphone reprennent les mêmes résultats,
  avec **Appeler** et **Écrire** lorsque les coordonnées existent. Le champ
  de recherche, les filtres par grade et fonction, le compteur et le tri
  utilisent la sélection visible. Les agents actifs sont affichés par défaut.
  Les actions collectives, la création et les parcours CSV restent accessibles
  selon leurs habilitations. Le lien de retour restaure les paramètres de
  recherche, filtre et tri, et pointe vers la ligne du collègue.
- **Fiche et Mon profil.** `fiches_agents.py`, `fiche_agent.html` et ses
  composants partagent l’en-tête, les contacts, les fonctions, les qualifications
  et la présentation des habilitations. Le navigateur réutilise le même HTML
  pour les onglets et les accordéons. Les ancres `#fonctions`,
  `#qualifications` et `#habilitations` donnent accès aux rubriques visibles.
- **Qualifications.** La consultation ordinaire affiche les attributions
  détenues avec dates, état textuel et symbole. Les qualifications expirées,
  futures et archivées restent visibles. Les catégories suivent l’ordre du
  lot B, sont repliées et `Sans catégorie` est en dernier. La fiche de gestion
  ouvre le référentiel d’édition, conserve les dates non transmises et
  distingue une catégorie archivée d’une qualification archivée.
- **Formulaires et sécurité.** `edition_fiches.py` pilote les aperçus et
  confirmations. Les changements individuels de fonctions et qualifications
  utilisent les brouillons, les journaux et les services des lots précédents.
  Les fonctions archivées détenues restent visibles et peuvent être retirées
  avec le droit adéquat. La préparation d’une identité signe l’état initial et
  la proposition à confirmer, puis le service `agents.modifier_agent` relit
  les droits et journalise les différences. La modification du matricule
  réutilise la vérification d’unicité numérique et révoque les accès existants.
  Les formulaires du lot A et ses confirmations restent applicables aux
  habilitations et à l’assistance aux comptes.
- **Parcours personnels.** Le téléphone et la photo gardent leurs formulaires.
  **Mes demandes** regroupe la création et l’historique, y compris les anciens
  états des demandes d’adresse. **Compte et sécurité** regroupe la vérification
  de la nouvelle adresse et les actions personnelles de sécurité.
  **Mes responsabilités** affiche les droits effectifs et les liens utilisables.
  **Préférences** utilise le mécanisme de thème du navigateur et garde la
  bascule rapide. La fiche avertit lors d’un départ avec des changements
  en cours et conserve les champs quand on change de rubrique.

## Autorisations et effets de bord

Les agents opérationnels actifs authentifiés consultent les actifs.
Les comptes techniques sont écartés des cibles. Les comptes habilités
sans profil opérationnel gardent leurs accès administratifs. Le contrôle
de changement de mot de passe obligatoire s’applique à l’annuaire, aux
fiches et aux images.

La requête limite les cibles avant recherche et comptage. Le délégué
à la consultation des qualifications garde son ancien accès au contexte
opérationnel des agents désactivés et peut les inclure explicitement.
La sélection masque leurs coordonnées et la présence de leur photo dès
la lecture SQL. La lecture administrative conserve ses accès aux
désactivés, à leurs coordonnées, à leurs photos et à l’état du compte.
Pour un agent ordinaire, une cible exclue ou inconnue donne la même
réponse en accès direct, y compris aux photos.

Le lot A et l’ancien guide réservaient les photos des collègues à la
consultation administrative et prévoyaient l’affichage des droits communs
dans Mon profil. C1 ouvre la lecture des photos pour les agents actifs et
rend les responsabilités conditionnelles aux habilitations effectives.
La lecture administrative et la lecture opérationnelle continuent de
contrôler leurs anciens parcours et prérequis. Les 25 codes du catalogue,
les droits d’attribution et d’administration des référentiels, les droits
CSV et les privilèges Django gardent leur portée.

L’édition personnelle administrative exige les mêmes droits que l’édition
d’un collègue et une confirmation explicite. Les validations de données,
les protections des comptes sensibles et du dernier administrateur,
les révocations et la journalisation restent exécutées côté serveur.
Le fichier JPEG reste protégé et servi par Django en `no-store`.
La silhouette s’affiche aussi si le fichier manque. Les règles du moteur
de couverture et la validité opérationnelle restent celles du lot B.

La passation du lot A prévoyait aussi le traitement de ses propres
demandes dans le lot C. Le découpage de la mission C1 affecte explicitement
cette évolution à C4. Le traitement continue donc à exclure les demandes
du décideur.

## Mesures SQL

Mesures AsthePC avec le client Django et `CaptureQueriesContext`.
Les deux jeux contiennent 15 et 100 agents fictifs, avec fonctions,
qualifications et photos référencées. Le nombre comprend l’authentification,
la navigation et le rendu complet. Les budgets du lot A et la vérification
de stabilité du lot B restent couverts par leurs tests.

| Parcours | 15 agents | 100 agents | Requêtes d’habilitations sur 100 | Référence disponible |
| --- | ---: | ---: | ---: | --- |
| Annuaire ordinaire | 11 | 11 | 2 | Nouveau |
| Annuaire administratif | 11 | 11 | 2 | Liste des agents A/B 12 |
| Fiche ordinaire d’un collègue | 10 | 10 | 2 | Nouveau |
| Fiche administrative, administrateur | 12 | 12 | 4 | Fiche A 13 |
| Fiche administrative, délégué | 12 | 12 | 4 | Fiche A 13 |
| Mon profil ordinaire | 10 | 10 | 2 | A 10 |
| Mon profil délégué | 11 | 11 | 2 | A/B 11 |
| Édition individuelle des qualifications | 16 | 16 | 4 | B 15 sur un jeu distinct |
| Matrice des qualifications | 14 | 14 | 2 | A/B 14 |

L’annuaire charge les agents, les grades et les fonctions en bloc. Il
ne lit pas la table des attributions de qualifications. La fiche charge
les qualifications détenues, leurs dates et leurs catégories en une
lecture groupée. La hausse d’une requête par rapport à la fiche
d’édition des qualifications du lot B accompagne le rendu de la
fiche intégrée et reste indépendante du nombre d’attributions et
d’agents. Le lot A continue de partager la lecture des droits de
l’auteur sur les requêtes GET et de relire les droits avant écriture.

Une requête de photo autorisée effectue 7 requêtes SQL sur le jeu
fictif. Le test Firefox à 390 px avec 100 photos a observé 7 requêtes
HTTP d’images au chargement, puis 16 au total après un saut au bas
de la liste. Une seule image est rendue par ligne et son chargement
est différé par le navigateur.

## Vérification visuelle

Firefox 160.0, sur l’instance locale fictive. Trente-quatre captures
couvrent l’annuaire ordinaire et administratif, la fiche d’un collègue,
Mon profil, le compte administratif et les éditions de fonctions,
qualifications et habilitations. Les écrans principaux ont été vérifiés
à 1 440 × 900 et 390 × 844 dans les deux thèmes. L’annuaire sombre et
les préférences claires ont aussi été contrôlés à 320 × 740.
Aucun défilement horizontal de page n’a été observé pour ces parcours.

Au clavier, les flèches changent la rubrique active et Tab rejoint le
panneau. Les gestes tactiles simulés ouvrent une fiche depuis une carte,
ses qualifications et une catégorie, puis reviennent à la liste filtrée.
Le choix de thème agit immédiatement et le retour à Système supprime
la préférence locale. Firefox affiche son avertissement natif lors
d’un départ après une modification du téléphone, et l’annulation du
départ conserve le formulaire.

## Validation automatisée

| Contrôle | Résultat |
| --- | --- |
| Suite Django standard | 912 réussis, 32 ignorés, 0 échec ni erreur sur 944 tests, en 55,947 s |
| Suite Django complète sur fichier SQLite | 943 réussis, 1 ignoré, 0 échec ni erreur sur 944 tests, en 78,283 s |
| JavaScript | 11 réussis sur 11, dont 2 pour la protection des saisies |
| Sauvegarde et restauration | 2 réussis sur 2 avec les scripts existants |
| Collecte statique, migration sur base neuve et contrôle Django avec la base | Réussis, aucune anomalie signalée |
| Intégrité SQLite de la base fictive | Neuf déclencheurs, index `dispo_unique_email`, `integrity_check` réussi et aucune violation de clé étrangère |
| `makemigrations --check --dry-run` | Réussi, aucune migration détectée |
| `git diff --check` | Réussi |

Les 31 tests nécessitant SQLite sur fichier réussissent dans cette
configuration. Le seul test ignoré sur fichier est le diagnostic
historique de couverture.
Les premiers essais ont révélé un chargement différé du lien de profil
pour chaque attribution dans la fiche d’édition. Le lien est désormais
chargé avec l’attribution et le test du lot B contrôle cette stabilité.
Sur SQLite fichier, la fermeture manuelle d’une réponse photo dans le
nouveau test fermait la connexion du client Django de test. Le test lit
désormais le flux HTTP et vérifie aussi la signature JPEG et le corps vide
de HEAD. Les dix tests C1 ciblés réussissent sur fichier.

## Recette humaine ciblée

Utiliser l’image C1 sur une instance isolée, avec stockage jetable,
courriels simulés et données fictives. Prévoir un agent ordinaire,
un agent désactivé, un compte technique, un délégué aux qualifications
et un administrateur Dispo.

1. Comme agent ordinaire, rechercher un collègue par nom accentué,
   matricule et adresse. Trier par en-tête puis inverser. Sur smartphone,
   essayer les sélecteurs de tri, **Appeler**, **Écrire** et le retour à
   la ligne filtrée. Tester l’accès aux URL de fiche et photo du compte
   désactivé, du compte technique et d’un identifiant inconnu.
2. Ouvrir les qualifications du collègue. Examiner une qualification
   future, une expirée, une catégorie archivée et une qualification sans
   catégorie. Vérifier la silhouette du compte sans image, puis simuler
   un fichier manquant sur la seule instance fictive.
3. Dans **Mon profil**, modifier téléphone et photo. Ouvrir **Mes demandes**
   pour préparer une fonction même si la rubrique Fonctions est absente.
   Vérifier l’historique, le parcours autonome de changement d’e-mail et
   les trois thèmes sur le téléphone. Essayer de quitter une saisie.
4. Comme délégué aux qualifications, vérifier l’édition sous les seuls
   droits détenus, le dépliage des catégories, les dates conservées et la
   confirmation d’un retrait. Inclure les désactivés et vérifier que
   l’état du compte, les coordonnées et la photo restent réservés.
5. Comme administrateur, modifier sa propre identité puis préparer
   plusieurs changements de fonctions et de qualifications. Corriger
   l’aperçu, confirmer et contrôler les journaux. Préparer un autre
   aperçu, modifier la même donnée depuis un second compte et vérifier
   le refus de la confirmation devenue obsolète. Vérifier l’aide à la
   connexion, les habilitations et la règle du dernier administrateur.
6. Sur smartphone physique, refaire les points prioritaires dans les
   deux thèmes, contrôler le toucher, le bouton de retour, les liens
   téléphoniques et les applications de messagerie disponibles.

## Limites et suites

- La recette Firefox utilise un tactile simulé. La vérification sur
  téléphone physique appartient au chef de centre. Les liens de contact
  ont été vérifiés dans le navigateur, avec des coordonnées fictives.
- Les aperçus de fonctions et de qualifications réutilisent le brouillon
  existant par auteur et par type. Une nouvelle prévisualisation du
  même type, depuis une autre fiche ou la matrice, remplace l’ancienne.
  Une confirmation remplacée est refusée.
- C2 harmonisera les matrices de qualifications et de fonctions et leurs
  parcours collectifs. C3 couvre les matrices d’habilitations, les
  associations fonction–profil et l’administration avancée. C4 couvre
  la présentation et le traitement des demandes, leurs tuiles et
  compteurs, le traitement de ses propres demandes, la navigation et
  les finitions. La mission 04 sexies traitera la navigation et
  l’ergonomie mobile générales.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
