# Livraison de la mission 04 quinquies C1 bis

| Élément | Livraison |
| --- | --- |
| Branche | `fonctionnalite/profils-agents` |
| Référence Git | `5a6e3b8fa5bf10a819386e1dedafd879a2910f5e`, avec les modifications C1 présentes dans l’arbre de travail |
| Image proposée pour la recette | `dispo-local-web:mission-04-quinquies-c1-bis` |
| Identifiant retourné par Docker | `sha256:a0c0f81c3d45e0a7a1c45bf1e9a3c1a6cacca61456f0de10c58ebf914425c8fc` |
| Versions de l’image | Python 3.13.18, Django 5.2.19, Gunicorn 23.0.0 |
| Schéma SQLite | Migration 0029, neuf déclencheurs et index unique d’e-mail vérifiés |

Travail effectué sur AsthePC. La recette active continue d’utiliser
l’image C1. Les essais Docker ont utilisé des conteneurs hors réseau
et des stockages temporaires. La recette Firefox a utilisé une copie
fictive avec serveur loopback et profil de navigateur dédiés. L’image
C1, le volume `dispo-local_dispo_data` et les configurations locales ont
été préservés. Aucun commit, push, merge, déploiement ou accès à Morbox.
Le rapport C1 reste disponible. [Livraison C1](LIVRAISON_MISSION_04_QUINQUIES_C1.md)

## Interfaces et composants

- **Annuaire.** Saisie directe, attente de 300 ms, filtres et tris appliqués
  dès leur changement, compteur et réinitialisation. La mise à jour par
  fragment conserve le focus et le curseur. L’URL et l’historique
  restaurent les recherches. Une erreur de transport affiche un message
  et conserve les derniers résultats autorisés. Une redirection de
  session ou un refus vide le fragment avant la navigation. Le
  formulaire GET et les en-têtes de tri restent utilisables sans
  JavaScript. Le tri de grade utilise son ordre configuré. La recherche
  accepte les deux ordres du nom et du prénom, les différences de casse
  et d’accents et les espaces répétés entre les mots.
- **Tableau et cartes.** Nom et prénom ouvrent la même fiche depuis
  leurs colonnes distinctes. Sur mobile, une seule entrée de fiche
  réunit les deux noms et les coordonnées réelles restent cliquables
  séparément. Les filtres secondaires et le tri mobile sont repliés
  initialement. Le résumé indique les filtres actifs et le sens du tri.
  L’annuaire affiche uniquement l’action de création, selon les droits.
  Les accès à l’import, l’export et aux deux matrices passent par la
  navigation existante.
- **Fiche.** L’identité domine l’en-tête. Les onglets occupent une
  seule ligne dans la recette à 1 440 px et les accordéons reprennent
  les mêmes rubriques sur smartphone. Les crayons donnent accès aux
  formulaires autorisés. Le téléphone et la photo s’ouvrent dans leur
  bloc. Les qualifications détenues gardent leurs catégories, états
  textuels et dates. Les états et les dates manquantes sont lisibles
  sans se fier à la couleur. Les habilitations affichent l’attribution
  individuelle et la provenance des droits effectifs. Les responsabilités
  et la sécurité réutilisent les lignes d’action. Les parcours sécurisés
  de mot de passe, de changement d’adresse et d’assistance gardent
  leurs étapes de validation.
- **Demandes.** Le bouton **Nouvelle demande** mène au choix d’un des six
  types, puis au formulaire existant avec la valeur officielle lorsqu’elle
  est disponible. Les fonctions et qualifications conservent leurs
  opérations et référentiels. Le changement d’adresse e-mail reste
  dans **Compte et sécurité** avec vérification de la nouvelle adresse.
- **Menu mobile.** Le hamburger bascule entre ouverture et fermeture.
  Le toucher extérieur, la sélection d’un lien et Échap ferment le menu.
  Le focus rejoint le menu à l’ouverture et revient à la commande à
  la fermeture. Le clavier reste dans la navigation lorsqu’elle est
  ouverte. La protection de saisie continue de s’appliquer aux départs
  depuis le menu.

`recherche_dynamique.js` utilise le formulaire GET, la cible de résultats
et leurs attributs de données. Le composant pourra servir aux matrices.
`fiche_agent.html` et ses composants réutilisent l’avatar, les retours,
les lignes d’action et la liste des qualifications. L’avatar est
circulaire, conserve les proportions de la photo et réagit au thème.
Les images restent différées. Les contrôles de lecture, d’écriture
et de suppression des photos utilisent les services C1.

## Fiche personnelle et sécurité

La destination canonique est `/profil/`. Les liens Nom et Prénom
l’utilisent directement pour l’auteur. Les anciennes routes redirigent
les lectures de sa propre fiche et conservent les POST et leurs contrôles.
Les éditions des qualifications et des habilitations s’ouvrent aussi
depuis la destination canonique. Les ancres permettent d’accéder
directement aux rubriques puis de revenir au contexte d’annuaire quand
il est présent. Les contrôles se fondent sur la cible et les droits relus.

Le téléphone personnel a un seul parcours. La confirmation administrative
reste explicite pour les mutations d’identité, de fonctions et de
qualifications. La désactivation de son propre compte utilise les mêmes
contrôles que la route antérieure et son entrée est masquée lorsqu’elle
supprimerait le dernier administrateur actif. Les protections des comptes
sensibles et les contrôles de révocation restent appliqués par les services.

En C1, une ancienne signature d’identité pouvait redevenir valide si les
valeurs officielles revenaient à l’état initial pendant la période de
validité. L’empreinte couvre désormais aussi la dernière révision
journalisée d’identité, de téléphone ou de statut. Le test modifie
l’identité, rétablit les valeurs initiales par un deuxième aperçu
confirmé, puis vérifie que le rejeu de la première signature est refusé
et que le journal contient exactement les deux écritures. La lecture
de cette révision et la mutation restent dans la même transaction pour
les POST. L’édition d’identité ajoute une lecture de journal à
l’empreinte. Une prévisualisation peut aussi devenir obsolète après une
opération de gestion qui crée une entrée `agent.modifier` sur la cible.

Le filtrage SQL et les contrôles de session s’appliquent aux fragments
comme à la page complète. Les coordonnées désactivées sont masquées
en base pour une lecture limitée aux qualifications. Les réponses et
les fichiers privés sont en `no-store`. Les confirmations, le CSRF, la
révocation et la journalisation transactionnelle ont été contrôlés par
les suites Django et la recette HTTP. L’accès aux comptes techniques
et le changement obligatoire de mot de passe continuent d’être contrôlés.

## Reproduction du blocage HTTP

L’image C1 de comparaison a été vérifiée sous l’identifiant
`sha256:6b061598b188dc4c6d1d6ffd07e8fe30df3990b9793f55cb11ec0e4b7fba55bf`.
Les deux configurations ont d’abord été exécutées sur cette même image.
La configuration gthread a ensuite été rejouée sur l’image finale C1 bis.
Le test utilise `scripts/test_gunicorn_dispo.py`, un lancement par
l’entrypoint et des clients HTTP sur loopback à l’intérieur du conteneur.
Il ferme toutes les connexions à la fin de chaque cas.

| Mesure locale | C1 sync, 1 worker | C1 gthread, 1 worker et 4 threads | Image C1 bis |
| --- | ---: | ---: | ---: |
| Premier GET, démarrage inclus après apparition du worker dans le journal | 220 ms | 252 ms | 244 ms |
| GET concurrent pendant une connexion TCP sans octet transmis | Expiration du client à 1 501 ms | 200 en 2 ms | 200 en 2 ms |
| GET concurrent pendant la transmission incomplète des en-têtes | Expiration du client à 1 502 ms | 200 en 1 ms | 200 en 2 ms |
| Fermeture avant requête complète, puis 16 GET avec 8 clients | 16 × 200, 1–7 ms | 16 × 200, 3–10 ms | 16 × 200, 2–10 ms |
| GET avec les quatre threads occupés par des en-têtes incomplets | — | Expiration du client à 1 000 ms | Expiration du client à 1 001 ms |
| RSS du seul worker après les essais | 54 396 Kio | 56 196 Kio | 55 576 Kio |
| Attente de l’arrêt du superviseur après SIGTERM | 264 ms | 1 165 ms | 1 165 ms |

Le cas TCP sans transmission a déclenché `WORKER TIMEOUT`, puis
`Error handling request (no URI read)` et le remplacement du worker
synchrone. La requête du deuxième client attendait alors que le premier
socket devienne lisible. Le blocage se produit avant l’entrée dans Django
et l’ouverture d’une transaction SQLite pour cette requête. Le
superviseur est resté actif. L’origine exacte des connexions incomplètes
du téléphone et l’association entre la page blanche et l’un des cinq
incidents signalés restent indéterminées.

Gunicorn gthread attend la lisibilité de la connexion avant de lui
attribuer un thread. Une connexion déjà partiellement lue peut mobiliser
un thread. Deux GET successifs sur le même socket ont confirmé le
keep-alive en gthread. Les échanges reprennent après la fermeture des
connexions de charge. La configuration retenue garde un worker, quatre
threads, le timeout à 30 secondes et le keep-alive par défaut de deux
secondes. Le timeout contrôle l’activité du worker. Les sockets sans
données peuvent toujours occuper des places dans son quota de connexions,
et plusieurs lectures incomplètes peuvent saturer le pool. Le reverse
proxy reste obligatoire pour l’exposition publique.
[Configuration](CONFIGURATION.md#serveur-http)

## Concurrence et intégrité SQLite

Les tests HTTP ont soumis des lectures simultanées depuis deux sessions,
avec données autorisées différentes, ainsi qu’une lecture pendant qu’un
verrou d’écriture détenait une modification non validée. La lecture a
répondu pendant l’attente de l’écriture HTTP, puis cette dernière a
abouti après libération du verrou. Les deux écritures de téléphone sur
des profils différents ont été conservées. Deux confirmations d’identité
sur la même cible ont produit une écriture et un refus d’obsolescence.
Une écriture de fonction et une écriture de qualification simultanées
ont toutes deux abouti. Les essais ont aussi vérifié le remplacement
d’une photo pendant sa consultation, le fichier final, le retrait
concurrent d’habilitations, l’invalidation d’une autre session et deux
tentatives de désactivation qui laissent un administrateur actif.
Le journal et la base ont fait l’objet de vérifications après les essais.

Les temps mesurés sur l’image finale étaient de 8 à 13 ms pour les
fragments demandés par deux agents distincts. Les écritures concurrentes
de téléphone ont pris 35 et 77 ms. La paire de confirmations d’identité
a répondu en 47 et 76 ms. Les fonctions et qualifications concurrentes
ont répondu en 43 et 77 ms. Il s’agit de temps client ponctuels, sur un jeu fictif
local, avec des mots de passe hachés rapidement dans le scénario de
cycle de vie. Le RSS correspond au worker seul. Ces observations
couplent l’attente réseau locale, les verrous, Django et le rendu. Le
test du verrou distingue l’attente d’écriture du blocage de lecture
HTTP reproduit sur C1.

Les écritures restent sérialisées par SQLite et le délai d’attente
existant reste de 20 secondes. Django gère ses connexions par thread et
les ferme avec la requête selon la configuration existante. Les
opérations longues peuvent donc utiliser un thread pendant l’attente
du verrou. Le test de consultation pendant le remplacement d’une
photo accepte aussi le repli C1 vers la silhouette si l’ancien fichier
disparaît entre sa lecture en base et son ouverture.

## Mesures SQL

Mesures à 15 et à 100 agents fictifs avec le client Django et
`CaptureQueriesContext`, après connexion. Les mesures sont identiques
entre les deux tailles.

| Parcours | 15 agents | 100 agents | Référence C1 |
| --- | ---: | ---: | ---: |
| Annuaire ordinaire ou administratif | 11 | 11 | 11 |
| Recherche, page complète | 11 | 11 | — |
| Recherche, fragment ordinaire | 8 | 8 | — |
| Recherche, fragment administratif | 7 | 7 | — |
| Fiche ordinaire d’un collègue | 10 | 10 | 10 |
| Fiche administrative d’un collègue | 12 | 12 | 12 |
| Mon profil ordinaire | 10 | 10 | 10 |
| Mon profil délégué | 11 | 11 | 11 |
| Édition individuelle des qualifications d’un collègue | 16 | 16 | 16 |
| Matrice des qualifications | 14 | 14 | 14 |

Le fragment évite le chargement des options de formulaire et le calcul
du contexte de navigation. Un agent ordinaire nécessite la vérification
de l’existence de son profil opérationnel. L’annuaire ne charge pas
les attributions de qualifications. Le contrôle des anciens budgets
SQL fait partie des tests Django.

## Validation automatisée

| Contrôle | Résultat |
| --- | --- |
| Suite Django standard | 915 réussis, 32 ignorés, aucun échec ni erreur sur 947 tests en 57,072 s |
| Suite Django complète sur fichier, `config.settings_concurrence` | 946 réussis, 1 ignoré, aucun échec ni erreur sur 947 tests en 79,658 s |
| JavaScript | 14 réussis sur 14, dont 3 sur la temporisation, le rejeu de réponse, les erreurs, les redirections de session et l’historique |
| Scripts de sauvegarde et restauration | 2 réussis sur 2 |
| Recette HTTP comparative | Blocage sync reproduit et gthread validé avec un client silencieux, un en-tête incomplet, une rafale, une connexion persistante et le scénario de saturation |
| Recette HTTP d’import | 8 contrôles réussis, dont CSRF, transfert chunked, tailles limites, confirmation et rejet d’une seconde confirmation |
| Recette HTTP des fiches | Permissions cloisonnées, lectures et écritures concurrentes, six types de demandes déposés et retrouvés en base |
| Cycle d’import et de messagerie | Démarrage, purge initiale et purge périodique sans trafic sur la configuration gthread, délai SMTP de 10 s, contrôle HTTP en parallèle et journal filtré |
| Arrêt | SIGTERM sous verrou SQLite, absence de processus orphelins, démarrage avec la commande Docker par défaut, réponse HTTP 200 et code de sortie 0 après `docker stop` |
| Schéma et intégrité | Collecte statique, migration sur base neuve, `check --database default`, `makemigrations --check --dry-run`, neuf déclencheurs, index `dispo_unique_email`, `integrity_check` et clés étrangères |
| Diff | `git diff --check` réussi |

Les 31 tests réservés à SQLite sur fichier réussissent avec le module de
configuration de concurrence du dépôt. Un premier essai sur un autre
chemin SQLite sur fichier en laissait 27 de côté, car ces tests vérifient
explicitement le chemin `/data/test_concurrence.sqlite3`. La suite finale
utilise le module prévu. Le diagnostic historique
`TestsAffichageDiagnostics.test_indicateurs_visuels_ssuap_et_inc`
reste ignoré dans les deux configurations.

Pour rejouer le diagnostic sur AsthePC, utiliser les tags de cette
livraison avec un conteneur sans réseau et un stockage jetable.

```bash
cat scripts/test_gunicorn_dispo.py |
  docker run --rm -i --network none --tmpfs /data:rw,mode=1777 \
    -e DJANGO_SECRET_KEY=cle-fictive-c1bis-http \
    -e DISPO_DOMAIN=localhost -e DJANGO_HTTPS=False \
    --entrypoint python dispo-local-web:mission-04-quinquies-c1 - sync

tar -C scripts -cf - test_cycle_import.py test_http_import.py \
  test_http_fiches.py test_gunicorn_dispo.py _sqlite_maintenance.py |
  docker run --rm -i --network none --tmpfs /data:rw,mode=1777 \
    -e DJANGO_SECRET_KEY=cle-fictive-c1bis-http \
    -e DISPO_DOMAIN=localhost -e DJANGO_HTTPS=False \
    --entrypoint sh dispo-local-web:mission-04-quinquies-c1-bis \
    -c 'mkdir /tmp/essais && tar -C /tmp/essais -xf - &&
        python /tmp/essais/test_gunicorn_dispo.py gthread &&
        python /tmp/essais/test_cycle_import.py'
```

Le scénario complet avec deux purges en l’absence de trafic a réussi
sur l’image candidate avant les dernières retouches HTML, CSS et
JavaScript. Le rejeu final a utilisé `--sans-attente-cycle` et exécuté
en plus la confirmation CSV, son rejeu et les six créations de demande.
Le dernier script sans option attend la deuxième purge au bout d’environ
cinq minutes.

## Recette visuelle

Firefox 160.0, aux tailles 1 440 × 900 et 390 × 844 avec les trois profils,
puis 320 × 740 pour les écrans sensibles. Les deux thèmes ont été
vérifiés. Les 76 captures se trouvent sous
`/tmp/dispo-c1bis-validation/captures/`. Le scénario Firefox et son journal
se trouvent dans le dossier parent. Le tableau indique plusieurs captures
représentatives.

| Écran | Fichier |
| --- | --- |
| Annuaire, agent ordinaire, mobile sombre | `01002-annuaire-dark-390.png` |
| Annuaire sans JavaScript, adresse longue à 320 px | `01002-annuaire-sans-js-adresse-longue-320.png` |
| Téléphone intégré, agent ordinaire, mobile clair | `01002-identite-light-390.png` |
| Gestion de la photo, agent ordinaire, mobile sombre | `01002-photo-dark-390.png` |
| Création d’une demande de qualification à 320 px | `01002-demande-qualification-dark-320.png` |
| Responsabilités, délégué, sombre sur ordinateur | `01005-responsabilites-dark-1440.png` |
| Filtres d’un délégué incluant les désactivés | `01005-annuaire-light-390.png` |
| Édition des qualifications, délégué, mobile clair | `01005-edition-qualification-light-390.png` |
| Identité administrative et onglets sur une ligne | `01001-edition-identite-light-1440.png` |
| Compte et sécurité à 320 px | `01001-securite-dark-320.png` |

La revue a porté sur la densité, les liens de contact, les silhouettes,
la hiérarchie des titres, l’édition de l’identité et le contraste des
états. Elle a révélé un bouton de filtrage visible malgré l’activation
de la recherche dynamique et un crayon photo trop près du galon. Les
deux points ont été corrigés et les captures rejouées. Le scénario
vérifie aussi le curseur de recherche, le tri inversé, retour et
avance dans l’historique, une réponse périmée, une erreur réseau,
la sortie de session, les ancres de l’ancienne route, les flèches et Tab
dans la fiche, le toucher simulé, la fermeture du menu et la
conservation d’un téléphone modifié après annulation du départ. Le
formulaire GET sans JavaScript a été utilisé à 320 px. L’adresse de
125 caractères se replie dans sa carte, sans débordement horizontal.
Firefox charge immédiatement les images quand JavaScript est désactivé,
bien que le balisage conserve `loading="lazy"`.

## Recette humaine ciblée

1. Sur une instance fictive séparée, ouvrir l’annuaire dans les deux
   thèmes. Rechercher un nom complet accentué, essayer le grade et la
   fonction, puis inverser un tri. Ouvrir la fiche et vérifier le retour
   à la recherche. Essayer les coordonnées et une adresse longue.
2. En agent ordinaire, ouvrir sa fiche par les deux liens et par
   **Mon profil**. Modifier puis effacer le téléphone. Ajouter,
   remplacer et supprimer une photo. Déposer les demandes depuis
   **Nouvelle demande** et retrouver leur historique. Utiliser une
   boîte fictive pour vérifier le changement sécurisé d’adresse.
3. En délégué, inclure les agents désactivés et vérifier le périmètre des
   coordonnées. Ouvrir **Mes responsabilités**, modifier une qualification
   et vérifier les dates et confirmations. Tester le retrait depuis
   un second compte lorsque l’aperçu est déjà ouvert.
4. En administrateur, vérifier l’édition de sa propre identité, des
   fonctions, des qualifications et des habilitations. Essayer une
   confirmation concurrente et la protection du dernier administrateur.
5. Sur smartphone physique, utiliser le hamburger, le toucher extérieur,
   le retour navigateur, les appels et la messagerie. Vérifier la
   protection des saisies lors d’un départ et surveiller les journaux
   pendant plusieurs navigations successives. La recette sur téléphone
   physique appartient au chef de centre. La décision de remplacer la
   recette active lui revient.

C2 couvre l’harmonisation des matrices de fonctions et qualifications.
C3 couvre les matrices d’habilitations et les associations fonction–profil.
C4 couvre la présentation des demandes, leurs tuiles et compteurs, le
traitement de ses propres demandes et l’harmonisation des confirmations.
La mission 04 sexies couvre la navigation mobile générale.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
