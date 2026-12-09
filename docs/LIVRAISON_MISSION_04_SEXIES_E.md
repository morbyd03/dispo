# Livraison 04 sexies E · Clôture définitive de la mission 04 sexies

## Clôture définitive

La mission **04 sexies est intégralement terminée et validée**,
toutes phases et tous correctifs inclus. Elle est prête à être
commitée sur la branche `fonctionnalite/profils-agents`, au HEAD de
référence `0fb2f91259fc4f940da1c626cbef9a4ac07621a4`. La recette
humaine E est conforme à **6/6 contrôles obligatoires** et **2/2
contrôles particuliers**. E-R01 est accepté à **4/4**, sans remarque.
OBS-028 est traitée. [Grille et résultats humains](RECETTE_MISSION_04_SEXIES_E.md)

### Image standard finale et recette locale

Le relevé Docker en lecture seule confirme que `dispo-local-web-1`
est en cours d’exécution sur `dispo-local-web:mission-04-sexies-e-final`.
L’image active et `dispo-local-web:latest` correspondent à
`sha256:df6499b3445c70e0b508ad05f04aa06b9edee0c17654c054218c6ee77ef3d2e2`.
Le volume `dispo-local_dispo_data` est monté sur `/data` en lecture
et écriture. Le répertoire local `branding` est monté sur
`/branding` en lecture seule.

La base active `/data/db.sqlite3` a été ouverte en mode lecture seule,
avec `query_only` et dans une même transaction de lecture.
`integrity_check` renvoie `ok` et `foreign_key_check` ne signale
aucune violation. Le schéma compte **34 tables**, dont 33 hors tables
internes de SQLite et une table interne, et **52 migrations**
enregistrées dans `django_migrations`.

| Validation | Résultat |
| --- | --- |
| Django standard sur l’image finale | 1 020 tests recensés, 985 réussis, 35 ignorés, aucun échec en 68,462 s. |
| JavaScript | 31/31. |
| Django `check`, `collectstatic` et contrôle des migrations | Conformes. Aucune nouvelle migration. |
| Django sur SQLite sur fichier, acquis sur D initiale | 1 019 réussites, un test ignoré sur 1 020. |

Le non-rejeu de SQLite sur fichier est justifié par le périmètre
exclusivement graphique d’E-R01. Les résultats standard finaux
sont consignés à partir du relevé du responsable.

### Reports et reprise

Les calendriers restent rattachés aux missions 05 et 06. Le favicon
E-A02 est reporté à la PWA. La limite historique de Django Admin à
320 px reste documentée. La perte d’une réponse après écriture
effective sur le serveur reste non testée spécifiquement. La
validation ergonomique ne constitue pas un audit WCAG global.

La prochaine mission est **05 · Disponibilités personnelles**.
Les documents à lire au démarrage et le périmètre validé figurent
dans la [passation Codex](PASSATION_CODEX.md#prochaine-mission--05-disponibilités-personnelles).

## Référence au démarrage d’E1

Branche `fonctionnalite/profils-agents`, HEAD
`0fb2f91259fc4f940da1c626cbef9a4ac07621a4`. Arbre et index propres au
départ. La recette D finale et `latest` correspondent à
`sha256:140b5a66b50adae126fbe52ff011bfe1846da69a6c13be32bee39e9c29351366`.
Le relevé initial a été réalisé en lecture seule.

**E1 est consolidée.** La [grille de recette](RECETTE_MISSION_04_SEXIES_E.md)
rattache individuellement les 38 observations aux constats, aux priorités,
aux preuves et aux contrôles complémentaires. Chaque preuve PNG d’origine
est liée. Les validations de famille sont identifiées comme telles.

## Preuves acquises

| Périmètre | Résultats repris |
| --- | --- |
| C1 et C2 | 15/15 et 19/19 en recette humaine, dont smartphone physique. [C1](LIVRAISON_MISSION_04_SEXIES_C1.md) · [C2](LIVRAISON_MISSION_04_SEXIES_C2.md) |
| C3 et C3-R01 | 52/52 pour C3, 15/15 essais humains effectués pour R01. Le mouvement réduit de R01 a été vérifié dans Firefox. [C3](LIVRAISON_MISSION_04_SEXIES_C3.md) |
| D et D-R01 | Retour humain initial qualitatif favorable, unique réserve levée à 18/18 sur D-R01. 400 rendus D, 94 rejoués sur D, 40 D-R01 et 30 de rejeu C3-R01 sur D-R01. [D](LIVRAISON_MISSION_04_SEXIES_D.md) |
| Image standard finale D | 985 tests Django réussis, 35 ignorés, aucun échec. 31/31 JavaScript, collecte statique et contrôle des migrations conformes, aucune migration nouvelle. SQLite sur fichier avant D-R01 avec 1 019 réussites et un ignoré. [Clôture D](LIVRAISON_MISSION_04_SEXIES_D.md#clôture-de-d-et-du-correctif-d-r01) |

Les suites globales et les 564 rendus existants sont capitalisés.
L’intervention E2 se concentre sur les parcours transversaux et les
cas encore à vérifier. Les preuves historiques d’A et de B08 restent
les références pour les constats et arbitrages.

## E2 · Contrôles automatisables

| Identifiant | Contrôle | Résultat |
| --- | --- | --- |
| E-T01 | Navigation par rôle, annuaire et retour filtré, demande groupée, décision et historique, journal, sessions et préférences. Django ciblé sur D finale en réseau désactivé. | 64 réussites sur 64, en 4,160 s. Première tentative écartée, car le manifeste statique manquait dans le conteneur temporaire. Rejeu ciblé après collecte statique. |
| E-T02 | Deux choix préparés puis masqués par le filtre à 320. | Les deux choix restent au récapitulatif. Barre dans le flux avec un choix, fixe à deux. Aucun débordement global. [Capture](captures/mission-04-sexies-e/selection-masquee-320-sombre.png) |
| E-T03 | Mesures de contraste sur les liens, petites étiquettes, actions et indicateurs dans les deux thèmes. | Texte échantillonné entre 5,48:1 et 14,25:1. Point d’attente à 1,71:1 en clair et 6,66:1 en sombre, voir E-A01. |
| E-T04 | Interruption simulée avant l’envoi d’une demande groupée, puis relecture de l’historique. | Le POST intercepté déclenche une erreur réseau, sans envoi au serveur. L’historique relu dans la même session est identique. Une perte de réponse après application côté serveur reste un scénario distinct. |

Firefox 161.0 vérifie en complément la fiche et le refus de matrice
pour le lecteur opérationnel, l’accès partiel du délégataire, le journal
indépendant et les accès de l’administrateur et de l’agent. Aucun appel
HTTP externe ni erreur JavaScript dans la campagne finale.

| Échantillon de contraste | Clair | Sombre |
| --- | ---: | ---: |
| Liens de fiche | 6,82:1 | 6,93:1 |
| Ajouter un agent | 5,48:1 | 5,48:1 |
| États de qualification et commande Dates | 6,19:1 | 7,82:1 |
| Héritage | 7,22:1 | 8,99:1 |
| Étiquettes du journal | 14,25:1 | 12,70:1 |
| Tout accepter | 6,65:1 | 7,62:1 |
| Tout refuser | 6,73:1 | 6,91:1 |
| Indicateur d’attente | 1,71:1 | 6,66:1 |

Le serveur Firefox utilise l’image finale D sur le seul port local
18469, avec le jeu fictif de l’audit A et des montages mémoire pour
la base et les ressources collectées. Le journal de peuplement est
`/tmp/dispo-sexies-e-serveur.log`.
[Scénario automatisé](verification/mission-04-sexies-e.mjs)

### Anomalies constatées

| ID | Classement et preuve | Impact et traitement proposé |
| --- | --- | --- |
| E-A01 · OBS-028 | Mineure. À 390 px en thème clair, le point d’attente rapporté à son fond immédiat atteint 1,71:1, sous le repère de 3:1 utilisé pour cet indicateur non textuel. Le libellé accessible est présent. | Corrigée et validée par E-R01. |
| E-A02 | Mineure. Le navigateur demande spontanément `/favicon.ico` sur l’instance D finale, qui répond 404. | L’onglet affiche son icône par défaut. Report à la mission PWA, avec les icônes d’installation. |

## Limites, reports et conditions de clôture

La grille distingue les essais obligatoires, les acquis et les moyens
particuliers. Sans appareil physique ni technologie d’assistance,
Firefox de bureau vérifie une géométrie simulée et des interactions
ciblées. Les mesures de contraste portent sur l’échantillon testé.
Les calendriers restent rattachés à 05 et 06, la PWA et le push à
leurs missions. Le site Django Admin conserve sa limite historique
à 320 px en dehors de l’interface quotidienne.

E1 et la partie automatisable de E2 sont livrées. Le résultat
d’E-T04 couvre l’interruption
avant envoi. L’essai sur une réponse perdue après écriture exige
un contrôle séparé en environnement fictif.

Le contrôle Docker en lecture seule après les essais correspond au
relevé initial pour le conteneur D finale, son démarrage, son image,
`latest` et ses montages, dont le volume
`dispo-local_dispo_data` sur `/data`. Les environnements temporaires
ont été retirés. Les 759 captures de l’audit A correspondent au
relevé SHA256 précédent et les documents A et B08 sont intacts.
Le HEAD et l’index sont inchangés.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## E3 · Dernier correctif et préparation de clôture

La recette humaine E est intégralement validée, avec **6/6 contrôles
obligatoires** et **2/2 contrôles particuliers**, sans remarque générale.
E-H05 a bien été effectué. Son statut initial « Non joué » provenait
d’une erreur de saisie. E-H07 a utilisé un lecteur d’écran Android
sur smartphone physique. Pour E-H08, la coupure effective du Wi-Fi
avant envoi a interrompu l’accès au réseau local. La perte de réponse
après une écriture effective sur le serveur reste un scénario
non testé spécifiquement.
[Grille et résultats humains](RECETTE_MISSION_04_SEXIES_E.md)

E-R01 traite le contraste du point d’attente en thème clair (E-A01).
E-A02, l’icône du navigateur, est reportée à la mission PWA avec les
icônes d’installation.

### Correctif et validation ciblée

Seul le jeton `--signal-attention` de `theme.css` change. Il utilise
l’orange `#a54f0a` en thème clair et conserve `#ffa65a` en thème
sombre, y compris quand le thème suit le système. Les règles de
signalement, libellés accessibles, compteurs, habilitations et
comportements de navigation restent ceux de D.

| Contexte Firefox 161.0 | Contraste clair | Contraste sombre |
| --- | ---: | ---: |
| Ordinateur, navigation et demande active | 4,99:1 | 6,66:1 |
| Ordinateur, menu réduit | 4,99:1 | 6,66:1 |
| Smartphone simulé, en-tête et barre inférieure | 4,99:1 | 6,66:1 |
| Smartphone simulé, page Menu | 4,99:1 | 6,66:1 |

Les minima se rapportent aux fonds adjacents dans chaque contexte.
Le signal porte son libellé accessible dans les deux thèmes. Il
disparaît pour l’administrateur quand les demandes fictives en
attente sont annulées et reste absent pour l’agent sans habilitation
de traitement. Les seize contrôles de rendu (quatre contextes, deux
thèmes, avec et sans attente) n’ont montré aucun débordement global,
aucune erreur JavaScript ni requête HTTP externe.

Django `check`, `collectstatic` et
`makemigrations --check --dry-run` sont conformes. Les huit tests
ciblés de navigation et de socle graphique ont réussi. Les résultats
de l’image standard finale figurent dans la clôture ci-dessus.

- [Ordinateur](captures/mission-04-sexies-e-r01/ordinateur-actif-clair.png) et [menu réduit](captures/mission-04-sexies-e-r01/ordinateur-reduit-clair.png).
- [Navigation mobile](captures/mission-04-sexies-e-r01/smartphone-navigation-clair.png) et [page Menu](captures/mission-04-sexies-e-r01/smartphone-menu-clair.png).

### État de reprise

Le [scénario Firefox](verification/mission-04-sexies-e-r01.mjs)
s’exécute sur `localhost:18470`, avec le jeu fictif de l’audit A et
le journal de peuplement `/tmp/dispo-sexies-e3-serveur.log`.
L’option `--sans-attente` vérifie la même série après annulation des
demandes en attente dans la seule base fictive. L’image isolée
`dispo-local-web:mission-04-sexies-e-r01-validation`, dérivée de D
finale, porte l’ID
`sha256:5b35acb776b1b36cba98f434658ccb75c1b94694acea32aa917feb30a20ccbb4`.

Les relevés avant et après concordent pour le conteneur D finale,
son démarrage, `latest` et les montages, dont le volume actif.
Les conteneurs temporaires sont retirés. Les sauvegardes, les images
de retour arrière, B08 et les 759 captures de l’audit A sont préservées.

La validation humaine d’E-R01 est conforme à 4/4. Le point est visible
sur ordinateur en clair, dans le menu réduit, dans la navigation et
la page Menu sur smartphone physique, et en sombre. Aucune remarque.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
