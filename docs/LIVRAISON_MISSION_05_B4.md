# Mission 05 · B4 · Jeux fictifs et mesures du moteur

Livraison techniquement validée par ChatGPT après revue du rapport et
de l’inventaire Git. Clôture documentaire prête, en attente d’autorisation
de commit. Le point de départ est le commit
`da30a949aa25d9bbb8aba23f967afe8e99bd98ba`, branche
`fonctionnalite/profils-agents`. Le lot utilise le moteur B1/B2/B3,
la migration 0035 et la politique O02 dans leur état commité.

## Générer et réutiliser un jeu

`generer_disponibilites_fictives` est une commande Django de recette.
Django ouvre une base neuve dans le dossier demandé et applique les
migrations à cette base. La commande exige `DISPO_B4_ISOLE=1` et
un dossier inexistant dont le parent est accessible. Elle refuse une
connexion Django déjà ouverte. Le fichier configuré normalement
pour diSPo ne sert ni de source ni de cible. L’option `--apercu` calcule
les volumes sans écrire de fichiers ni ouvrir une base.

| Option | Défaut | Usage |
| --- | --- | --- |
| `--agents` | 15 | 3 à 200 profils. Les scénarios de référence sont 15 et 100. |
| `--graine` | 502026 | Même graine et mêmes paramètres pour reproduire le motif. |
| `--debut` et `--fin` | 2024-01-01 et 2027-07-01 | Période civile, début inclus et fin exclue. Jusqu’à 2 000 jours pour cette commande de recette. |
| `--reference` | 2025-01-01 | Date incluse dans la période, dont le début civil fixe l’horloge des mesures. |
| `--fuseau` | Europe/Paris | Fuseau IANA. Une date civile inexistante est refusée par le calculateur temporel. |
| `--dossier` ou `--apercu` | Choix obligatoire | Écriture dans un dossier neuf ou aperçu des volumes. |

Chaque jeu comprend `db.sqlite3` et `jeu-b4.json`. Le manifeste donne
les paramètres, les volumes, les statuts utilisés, les dates de changement
d’heure, une empreinte logique reproductible et le SHA256 du fichier
pour le transport et le banc. L’empreinte logique couvre les identités
fictives, les attributions, le catalogue de statuts et les déclarations.
Les UUID techniques et les métadonnées des migrations peuvent changer
l’empreinte du fichier SQLite entre deux générations.

Les comptes sont identifiés par `b4-agent-0001` et suivants. Leurs
adresses utilisent `example.test` et leurs mots de passe sont
inutilisables. Les grades, fonctions et qualifications de recette sont
fictifs. Les deux statuts actifs viennent du catalogue d’une installation
neuve, choisis selon le caractère mobilisable. Le chargement initial
insère des intervalles UTC calculés avec les frontières civiles de B1.
C’est un peuplement de recette qui initialise aussi le passé. Les
contraintes et déclencheurs SQLite s’appliquent aux insertions. Le statut
fictif est archivé après sa première utilisation enregistrée en base.

Pour une recette de calendrier, conserver le jeu maître intact et placer
une **copie** de `db.sqlite3` dans le stockage d’un conteneur de recette
distinct. Sur cette copie, définir un mot de passe de test avec
`python manage.py changepassword b4-agent-0001`, avec une adresse de
recette et sans SMTP réel. Le jeu reste utilisable par un service qui
contrôle lui-même l’identité de l’auteur. Pour une recette visuelle à
l’horloge réelle, choisir une date de référence proche de la recette et
une période qui conserve de l’historique et du futur. Pour les captures
comparables et les mesures, garder les paramètres fixes du manifeste.

- **C et D.** Tester les jours vides, complets, contigus, les créneaux
  de cinq minutes, les nuits, les multijours et les transitions sur le
  calendrier d’un agent.
- **E et F.** Utiliser les sélections clairsemées, les jours vides, les
  archives et les longues copies. Les jeux fictifs servent à compléter
  la recette temporelle, indépendamment des éventuels exports de référence.
- **06, 08 et 09.** Reprendre les cohortes de 15 et 100, les agents
  désactivés et les attributions de fonctions et qualifications, dont
  certaines expirées. Choisir les règles et seuils propres à la recette
  de chaque mission.

## Reproduire les mesures

Depuis la racine du dépôt, l’exemple ci-dessous utilise l’image locale
validée O02. Les espaces `/data` et `/validation` sont temporaires.
Les jeux et les résultats JSON peuvent être conservés à partir de la sortie
ou exportés depuis un conteneur de recette dédié.

```bash
set -o pipefail
tar -C app --exclude=staticfiles --exclude=__pycache__ -cf - \
    manage.py superviser_web.py config planning |
docker run --pull never --rm -i --network none \
    --tmpfs /data:rw,mode=1777 --tmpfs /validation:rw,mode=1777 \
    -e DJANGO_SECRET_KEY=cle-fictive-b4-recette -e DISPO_DOMAIN=localhost \
    -e DISPO_B4_ISOLE=1 --entrypoint sh dispo-local-web:mission-05-b2b3-o02 -ec '
    tar --no-same-owner -xf - -C /validation
    cd /validation
    for agents in 15 100
    do
        python manage.py generer_disponibilites_fictives --agents "$agents" --dossier "/data/jeu-$agents"
        python manage.py mesurer_disponibilites --jeu "/data/jeu-$agents" --repetitions 3
    done
'
```

Pour afficher seulement les volumes dans le conteneur de recette, utiliser
`python manage.py generer_disponibilites_fictives --agents 100 --apercu`.
Pour exporter un jeu, remplacer la boucle de la commande de conteneur par
la génération de `/data/jeu-15` avec sa sortie d’aperçu vers stderr,
puis `tar -C /data -czf - jeu-15` et rediriger la sortie du conteneur
vers un nouveau fichier d’archive.

Le banc vérifie l’empreinte de la base maître, puis copie le fichier
pour chaque scénario d’écriture et chaque répétition. Il utilise
les services de lecture, aperçu signé et confirmation. Le scénario
annuel suit un agent pilote, sélectionne les 366 jours de 2024 et les
copie à partir du 2 février 2025 et du 7 février 2026, avec substitution
de l’archive.
« Collectif » désigne plusieurs agents pour les lectures et plusieurs
jours d’un agent pour les écritures. L’horloge métier est fixée au
1er janvier 2025 à 00:00 en Europe/Paris. Le banc complet exige 366 jours
avant la référence et 768 après son début.

## Conditions et résultats

Image O02 `sha256:8ddb7e882e41d664b20861113c0fb22525604a537234b4a16846c8ca04f0d8e4`.
Python 3.14.11, Django 5.2.19, SQLite 3.46.1. Machine de recette Linux
x86-64, AMD Ryzen 7 9800X3D. Le fichier maître est sur tmpfs
(`/data`) et les copies mesurées sur le système de fichiers overlay du
conteneur (`/tmp`). SQLite garde `BEGIN IMMEDIATE`, le journal
`delete` et un délai d’attente configuré de 20 s.

Trois répétitions séquentielles par taille et par scénario. Le JSON donne
minimum, médiane et maximum. La connexion SQLite est ouverte avant la
mesure. Les instructions capturées par Django, y compris `BEGIN`, sont
comptées. Le `commit()` est inclus dans la durée et ne figure pas dans
ce compteur. Le temps de transaction court du retour de `BEGIN IMMEDIATE`
à la fin du commit. Le temps total comprend aussi l’attente SQLite et
le travail hors transaction. La mesure mémoire supplémentaire utilise
`tracemalloc` et mesure les allocations Python pendant la phase, hors
mémoire native de SQLite. Les durées excluent HTTP, rendu de page et
JavaScript. Le système de fichiers influe notamment sur les confirmations,
qui incluent le commit.

### Jeux produits

Graine 502026, période civile de 1 277 jours du 1er janvier 2024 au
1er juillet 2027 exclu. Référence au 1er janvier 2025, fuseau
Europe/Paris. Les deux jeux comportent trois grades, quatre fonctions,
trois familles et huit qualifications fictives. Les statuts sélectionnés
dans le catalogue initial sont `A1` et `INDISPO`. Le jeu ajoute
`B4-ARCHIVE`, dont l’usage antérieur est attesté par SQLite.

| Caractéristique | 15 agents | 100 agents |
| --- | --- | --- |
| Actifs | 14 | 94 |
| Désactivés | 1 | 6 |
| Pilote | 1 | 1 |
| Très disponibles | 8 | 59 |
| Peu disponibles | 4 | 30 |
| Sans déclaration | 2 | 10 |
| Créneaux | 10 117 | 65 816 |
| Créneaux entièrement avant la référence | 2 863 | 18 838 |
| Créneaux avec une portion future | 7 254 | 46 978 |
| Journées couvertes par un seul créneau | 754 | 4 508 |
| Créneaux de cinq minutes | 1 077 | 7 236 |
| Créneaux partiels ordinaires | 3 575 | 22 812 |
| Créneaux contigus de même statut | 1 420 | 8 868 |
| Créneaux contigus de statuts différents | 1 420 | 9 012 |
| Nuits | 610 | 4 382 |
| Créneaux multijours | 589 | 4 467 |
| Créneaux avec statut archivé | 672 | 4 531 |
| Attributions de fonctions | 24 | 150 |
| Attributions de qualifications | 36 | 250 |
| Taille SQLite en octets | 1 974 272 | 10 280 960 |

Le pilote couvre chacun des 31 mars 2024, 30 mars 2025,
29 mars 2026 et 28 mars 2027 sur 23 heures, et les 27 octobre 2024,
26 octobre 2025 et 25 octobre 2026 sur 25 heures. Le manifeste permet
de comparer les empreintes logiques d’une génération à l’autre.

- 15 agents · `e85ac03a5d73447909e422756eeea17c925a3e83033c4ea7724038aaedc30a8d`.

- 100 agents · `0b45e73cb6899e7a636dd07fb05bae8a2034b5d53e72cac307ef83bff4402500`.

### Lectures du service

| Lecture | Lignes 15 | ms 15 | SQL 15 | Lignes 100 | ms 100 | SQL 100 |
| --- | --- | --- | --- | --- | --- | --- |
| Personnel · jour | 3 | 2,585 | 4 | 3 | 2,083 | 4 |
| Personnel · jour vide | 0 | 2,348 | 4 | 0 | 1,888 | 4 |
| Personnel · semaine | 5 | 2,340 | 4 | 5 | 2,159 | 4 |
| Personnel · mois | 25 | 2,848 | 4 | 25 | 2,721 | 4 |
| Collectif · semaine | 52 | 4,170 | 5 | 343 | 12,362 | 5 |
| Collectif · mois | 187 | 6,677 | 5 | 1 356 | 32,242 | 5 |

### Aperçus et confirmations

Les cellules donnent les médianes de temps total et de temps dans la
transaction en millisecondes, puis le nombre d’instructions SQL. Les
colonnes de delta indiquent les créations, modifications et suppressions
de créneaux, identiques dans les deux jeux.

| Opération | Delta | Aperçu 15 | Confirmation 15 | Aperçu 100 | Confirmation 100 |
| --- | --- | --- | --- | --- | --- |
| Déclaration simple | 1 / 0 / 0 | 3,627 / 3,600 / 10 | 32,910 / 32,852 / 16 | 4,168 / 4,140 / 10 | 31,615 / 31,550 / 16 |
| Modification et recouvrement | 0 / 2 / 1 | 4,119 / 4,091 / 10 | 34,472 / 34,410 / 18 | 3,879 / 3,850 / 10 | 31,327 / 31,267 / 18 |
| Suppression de 28 jours | 0 / 0 / 30 | 4,737 / 4,709 / 10 | 34,819 / 34,759 / 16 | 4,988 / 4,960 / 10 | 36,605 / 36,545 / 16 |
| Copie 7 jours × 2 | 5 / 0 / 7 | 5,414 / 5,386 / 10 | 36,430 / 36,370 / 17 | 5,430 / 5,402 / 10 | 36,783 / 36,717 / 17 |
| Copie 21 jours × 2 | 19 / 0 / 34 | 7,202 / 7,174 / 10 | 41,023 / 40,963 / 17 | 7,522 / 7,489 / 10 | 45,887 / 45,814 / 17 |
| Copie 90 jours × 2 | 124 / 0 / 139 | 16,294 / 16,267 / 10 | 60,678 / 60,613 / 17 | 17,190 / 17,160 / 10 | 75,284 / 75,218 / 17 |
| Copie 366 jours × 2 | 588 / 0 / 597 | 53,078 / 53,048 / 10 | 189,308 / 189,222 / 20 | 53,000 / 52,967 / 10 | 202,740 / 202,640 / 20 |
| Suppression de 2 jours proches | 0 / 0 / 2 | 3,753 / 3,725 / 10 | 26,213 / 26,152 / 16 | 3,947 / 3,918 / 10 | 31,577 / 31,517 / 16 |
| Suppression de 2 jours éloignés | 0 / 0 / 2 | 9,521 / 9,492 / 10 | 47,802 / 47,741 / 16 | 10,094 / 10,063 / 10 | 47,580 / 47,514 / 16 |
| Suppression de 1 500 jours | 0 / 0 / 903 | 43,095 / 43,066 / 10 | 124,233 / 124,082 / 16 | 43,525 / 43,494 / 10 | 129,074 / 128,910 / 16 |

Sur les 732 jours cibles de la copie annuelle, le maximum observé en
confirmation est de 193,460 ms à 15 agents et 205,896 ms à 100 agents.
Les pics Python de l’aperçu et de la confirmation, mesurés lors d’un
passage séparé, sont respectivement de 3 120 799 / 4 517 551 octets à 15 agents et 3 123 499 / 4 518 701 octets à 100 agents.

### Rejeu, journal et reçu

| Agents | Rejeu total / transaction / SQL | INSERT journal annuel (ms) | INSERT reçu annuel (ms) | Contrôle journal 0 mutation (ms) | Contrôle journal 100 mutations (ms) |
| --- | --- | --- | --- | --- | --- |
| 15 | 1,948 / 1,897 / 6 | 0,180 | 0,047 | 0,267 | 0,719 |
| 100 | 2,020 / 1,966 / 6 | 0,196 | 0,050 | 0,312 | 0,736 |

Le rejeu rend le résultat initial sans ajouter de reçu ni d’entrée de
journal. La copie annuelle représente 179 840 octets de JSON pour le
journal et 9 553 pour le résultat du reçu dans la sérialisation utilisée
par le banc. Les temps d’INSERT isolent les instructions SQL. Ils
n’incluent ni la construction des documents ni le commit. Le contrôle
du journal ci-dessus inclut la lecture et la comparaison de la portée.
Les 100 mutations du scénario sont disjointes et concernent le même agent.

### Contention SQLite

La seconde connexion démarre alors que la première conserve le verrou
d’écriture pendant au moins 100 ms. Le banc observe l’issue et mesure
uniquement la seconde confirmation, en millisecondes. SQLite décide
du moment où il retente la prise du verrou.

| Scénario | Attente / transaction / total 15 | Attente / transaction / total 100 |
| --- | --- | --- |
| Verrou seul, confirmation réussie | 103,491 / 41,512 / 145,071 | 103,495 / 47,113 / 150,705 |
| Écriture disjointe, confirmation réussie | 178,637 / 33,506 / 212,210 | 178,599 / 40,008 / 218,672 |
| Écriture incompatible, nouvel aperçu | 178,596 / 5,366 / 184,026 | 178,622 / 5,278 / 183,969 |

### Points de vigilance B2/B3

- **Plafond de 1 500 jours.** La suppression à la limite est confirmée.
  L’aperçu de copie à la limite contient ses 1 500 cibles. Les deux
  commandes sont refusées à 1 501 jours. Conserver le plafond
  provisoire et revoir son usage au lot E.

- **Dates éloignées.** Deux jours proches chargent 3 créneaux, dont 2
  utiles. Deux jours éloignés chargent 714 créneaux pour 2 utiles.
  Le surcoût mesuré reste de quelques millisecondes à la préparation.
  Suivre ce rapport entre volume lu et volume utile si les sélections
  dispersées deviennent fréquentes.

- **Index.** Le plan temporel par profil utilise `dispo_profil_debut_idx`
  sur `profil_id` et la borne supérieure de `debut`. Le filtrage
  de `fin` reste appliqué. Le plan étudié pour la lecture collective
  parcourt les disponibilités et utilise un tri temporaire. Le journal
  utilise `journal_objet_idx` avec la cible et le curseur. Les lectures
  collectives croissent avec les lignes restituées et le volume stocké.

- **Preuves.** Le banc vérifie l’acceptation à 1 199 s et le retour
  d’un nouvel aperçu à 1 201 s sans reçu de la preuve expirée. La durée
  de 20 minutes laisse une marge par rapport aux durées serveur mesurées.
  Il reste à observer le temps humain nécessaire pour relire les grands
  aperçus au lot E.

## Validation et décision

La suite ciblée a réussi **66 tests sur fichier SQLite**, sans échec ni
test ignoré, en **9,905 s**. Elle regroupe les trois tests B4, les 42
tests du calculateur B1 et les tests du service B2/B3. Les contrôles
couvrent deux générations à empreinte logique identique, la période
et ses changements d’heure, la validation SQLite, les clés étrangères,
les chevauchements, les garde-fous et le rejet d’une copie modifiée.
`check`, `makemigrations --check --dry-run` et les contrôles de diff
sont conformes. La campagne de performance a exécuté les confirmations
réelles sur les deux volumes, avec une base jetable par scénario
d’écriture. Les suites exhaustives ne sont pas reprises pour ce lot de
commandes isolées.

La validation technique retient les 66 tests ciblés réussis, les mesures
reproductibles et les contrôles d’intégrité. Elle est acquise sur cette base,
sans recette humaine supplémentaire ni activation d’image. Elle ne demande
aucune modification du moteur, de SQLite ou de ses protections. Les
sélections éloignées, les lectures collectives, le plafond de 1 500 jours
et la durée de validité des preuves restent des points de suivi.

Les résultats constituent une référence locale pour les lots suivants.
Les performances du futur serveur de production restent à mesurer.
Les mesures de rendu et de transmission d’aperçus volumineux relèvent des
calendriers et du lot E, qui traitera aussi la limite transitoire de 100
dates. Le calendrier personnel ancien charge toujours son historique,
sujet prévu au lot C.

La réintégration de la mission 07 dans la v0.2 et le rappel du sélecteur
d’agent du lot C sont consignés dans la [passation](PASSATION_CODEX.md#mission-07-réintégrée-à-la-v02)
et la [feuille de route](../ROADMAP.md).

## Fichiers

- Commandes Django · `app/planning/management/commands/generer_disponibilites_fictives.py`
  et `app/planning/management/commands/mesurer_disponibilites.py`.
- Module de recette · `app/planning/recette/__init__.py`,
  `isolation.py`, `jeu_disponibilites.py` et `mesures_disponibilites.py`.
- Tests ciblés · `app/planning/test_recette_disponibilites.py`.
- Documentation · ce rapport, `docs/PASSATION_CODEX.md` et `ROADMAP.md`.

Ce lot n’applique aucune migration à l’instance active. Le moteur, les
protections B2/B3/O02, les dépendances et le Dockerfile sont inchangés.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
