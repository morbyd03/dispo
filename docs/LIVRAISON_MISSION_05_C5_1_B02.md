# Mission 05 C5.1-B02 · Composition en mémoire du brouillon hebdomadaire

B02 livre un calcul déterministe du brouillon sur une semaine ISO et un
delta global au format B1. Le départ est le commit
`c6dad7fb73f92772d4e2eaabbdffbcaead058b0f` sur
`fonctionnalite/profils-agents`. B01 est validé et commité.
Le schéma de référence est celui de `0036_statut_systeme_ind`.
La feuille de route et la passation consignent la livraison technique
de B02, en attente de validation humaine.

## Architecture et garanties

`composer_brouillon(calculateur, lundi, intentions)` reçoit un
`CalculateurDisponibilites` B1 préparé pour un seul profil. L’appelant
fournit les lignes **entières** intersectant la semaine, y compris les
déclarations qui dépassent ses bornes, le catalogue `{PK du statut: actif}`,
le fuseau de l’instance et un instant serveur de référence. Le calculateur
vérifie l’instantané, puis le brouillon rejoue les intentions dans l’ordre
sur les projections civiles. Le plafond technique est de **128 intentions**
et **2 048 lignes** dans l’instantané. Le chargement borné et la validation
de la représentation transportée appartiendront au service appelant.

Le moteur conserve les portions sous chaque insertion provisoire. Retirer
la couche d’une insertion restitue les portions aux bornes exactes, avec
les modifications de brouillon qui subsistent en dessous. Le déplacement
et le redimensionnement retirent la portion sélectionnée de son ancienne
position avant de poser sa nouvelle version. Une autre intention peut
recouvrir tout ou partie de cette version. Modifier une portion visible
vise précisément cette portion et conserve celles qui sont masquées.
Cette édition explicite peut conserver une frontière entre les deux
portions. Retirer une insertion qui a seulement recouvert une déclaration
restitue au contraire sa continuité.

Comme en B1, une modification d’horaires à statut identique d’un
créneau enregistré retire la portion future d’origine et remplace la
destination. Une modification de statut recouvre seulement la plage
demandée. Elle forme une insertion réversible dans le brouillon. Une
portion archivée peut être réduite dans son emprise, supprimée, recouverte
par un statut actif ou restaurée après retrait de l’insertion. Le moteur
refuse toute nouvelle déclaration ou extension en statut archivé.

La projection utilise des intervalles UTC semi-ouverts et les minuits
civils B1. Les nouvelles bornes saisies sont à la minute. Une borne omise
reprend l’instant exact, y compris ses fractions et son occurrence. La
durée d’un déplacement se mesure en temps réel sur la portion future
sélectionnée. `24:00` est une fin civile. Les journées de 23 h et 25 h
sont supportées. Une heure répétée exige l’occurrence 1 ou 2, une heure
inexistante est refusée et une date entièrement sautée conserve sa place
dans la projection avec une fenêtre absente. La composition refuse une
nouvelle plage dont le début est écoulé. Sur un créneau entamé, l’édition
porte sur la queue à partir de la référence exacte. Le formulaire
classique continue d’employer sa politique B1.

Les écritures potentielles sont limitées aux changements calculés.
Les jours hors portée, les portions extérieures à la semaine et le
passé conservent leurs horaires et statuts. Les découpes de projection
sont réassemblées quand elles appartiennent à la même ligne. Des
déclarations contiguës distinctes conservent leur frontière éditable.
La journée sans déclaration est représentée par zéro fragment, et
IND par un fragment qui porte le PK du statut natif.

## Contrat des intentions

| Type | Champs et effet |
| --- | --- |
| `Ajouter` | UUID de l’intention, jour cible, deux `BorneCivile` et PK de statut. Pose une insertion réversible sur une seule journée. |
| `Modifier` | UUID, référence du fragment, début, fin et statut facultatifs. Les valeurs omises reprennent celles de la portion éditable. Le jour vient de la référence. |
| `Deplacer` | UUID, référence, jour cible et nouvelle borne de début. Conserve le statut et la durée réelle. La nouvelle plage tient dans la journée cible, éventuellement différente de celle d’origine. |
| `Supprimer` | UUID et référence. Retire la portion future et révèle le contenu sous-jacent si la portion relève d’une insertion réversible. |

Une `ReferenceFragment` contient une source typée, le jour, l’intervalle
UTC exact et le PK du statut observé. La source est le **PK entier**
d’une ligne enregistrée ou l’**UUID** de l’intention qui a posé la portion.
Deux fragments issus d’une même action sont distingués par leurs
intervalles et leur jour. L’appelant réutilise les références retournées
par la projection et fournit des UUID uniques et immuables pour les
intentions. Un geste sans effet conserve la référence en cours.

Rejouer les mêmes intentions dans le même ordre sur le même instantané,
au même instant de référence, redonne les mêmes références et le même
plan. Retirer puis remettre une intention avec le même UUID permet
de représenter l’annulation et le rétablissement. Une référence qui
a disparu ou dont les bornes ou le statut ont changé est refusée.
`ErreurBrouillon` contient le code et, selon le cas, l’index de
l’intention à partir de zéro, son UUID, le jour, la cible et les
statuts concernés. Le premier refus interrompt le rejeu sans résultat
partiel et laisse les intentions de l’appelant intactes.

## Contrat du résultat

- `jours` contient sept `ProjectionJour` ordonnées du lundi au dimanche,
  chacune avec sa fenêtre exacte et ses références visibles triées.
- `jours_modifies` contient les jours dont la présence, les statuts ou
  les frontières éditables diffèrent de l’instantané. La portée d’écriture
  B1 reprend leurs fenêtres civiles entières, réunies quand elles se
  touchent. Les étapes provisoires annulées disparaissent de cette portée.
- `plan` est un `PlanDisponibilites` B1 avec instantanés physiques,
  suppressions, couples avant/après, créations, aperçus quotidiens,
  changements d’intervalles et de bornes, et identifiants de statuts
  consultés. Il conserve d’abord les lignes strictement identiques,
  puis réserve les PK aux portions survivantes et enfin aux déplacements
  de même statut lorsque le PK reste libre. Une scission peut nécessiter
  une création physique sur une portion fonctionnellement intacte.
- `plan.sans_effet` signifie que les trois listes de mutations sont vides
  et que l’instantané physique est conservé. Une insertion identique à
  l’existant peut encore avoir un UUID dans la projection, ce qui
  permet de l’éditer avant la confirmation. Le résultat physique final
  conserve alors le PK enregistré. Les références du brouillon servent
  au rejeu et ne préjugent pas des PK attribués aux créations.

## Échanges et reprise pour B03

Le rejeu est séquentiel. Déplacer A directement sur B puis cibler B
échoue si B a été masqué ou si le fragment observé a changé.
Déplacer A dans un espace libre, déplacer B à l’ancienne position d’A,
puis y faire succéder le déplacement d’A vers l’ancienne position de B
compose un échange. Le plan de test conserve les deux PK.

La reproduction sur une base SQLite isolée à 0036 a essayé ce delta avec
`_appliquer_delta` sous transaction. Le déclencheur a refusé la première
mise à jour avec « Chevauchement de disponibilites ». Le rollback a
conservé exactement les deux lignes, et les vérifications d’intégrité
et de clés étrangères ont réussi. L’ordre B2/B3 traite les réductions
simples, mais un déplacement peut dépendre de la libération de plusieurs
autres lignes. L’application future devra ordonner les dépendances
acycliques et prévoir le traitement des cycles. L’arbitrage à valider
porte sur le mécanisme de libération des cycles et la conservation des
PK et de `cree_le` au regard des déclencheurs, des références et de la
journalisation. Le plan expose les paires avant/après nécessaires à
ce travail. Pour une scission, les métadonnées des nouvelles lignes
relèvent également de l’application du delta par B03.

Pour B03, reconstruire le contexte depuis la cible autorisée, la
semaine, le fuseau, la référence serveur, les lignes complètes
intersectantes et les versions de catalogue. Relire le brouillon avec
le contexte initial signé et comparer la projection utile et les jours
effectivement modifiés, y compris la détection ABA par le journal.
Une modification distante d’un jour intact peut scinder une ligne
multijour et changer le PK d’un fragment resté identique. Un
rapprochement fondé sur la projection du jour, les bornes et le statut
doit alors être étudié côté serveur, avec contrôle du contexte initial.
Il faut également vérifier que le rejeu sur les données courantes
n’étend pas l’effet à une journée dont le plan initial ne demandait
aucune mutation. La confirmation devra contrôler à nouveau droits,
versions, époque et heure serveur, puis utiliser le même service
d’écriture, son journal et ses reçus en une transaction.

Le lot livré s’arrête à la composition. Les autorisations de
confirmation, la sérialisation des intentions, l’historique graphique
et la synchronisation sont des raccordements ultérieurs.

## Vérifications

Les essais ont utilisé Python 3.14.10, Django 5.2.19 et SQLite 3.51.2
sur AsthePC, avec les dépendances applicatives verrouillées déjà
disponibles. Le réglage temporaire conserve le backend SQLite du
projet et redirige SQLite, les photos et les fichiers statiques vers
des emplacements jetables sous `/tmp/dispo-b02`. La suite standard utilise
SQLite en mémoire. La suite ciblée sur fichier et la reproduction
des échanges utilisent des bases distinctes. Le volume actif et le
planning local ont été préservés.

| Vérification | Résultat |
| --- | --- |
| B02 et B1 sur SQLite mémoire | 61 réussis, dont 19 B02 et 42 B1, aucun ignoré, 0,124 s. |
| Ciblée sur SQLite fichier | 120 recensés, 119 réussis, 1 ignoré, aucun échec, 7,219 s. Inclut les deux tests transactionnels de concurrence de `test_ecritures_disponibilites` et les quatre tests du générateur C0. |
| Suite Django globale `planning --failfast` | 1 147 recensés, 1 110 réussis, 37 ignorés, aucun échec, 75,176 s. |
| Échange sur base SQLite 0036 jetable | Delta à deux PK calculé, refus SQL intermédiaire reproduit, rollback et intégrité vérifiés. |
| `collectstatic`, `check`, `makemigrations --check --dry-run` | Conformes. Aucune migration à générer. |
| Git et références locales | `git diff --check` et `git diff --cached --check` conformes. Les empreintes des trois éléments préexistants hors suivi sont conservées. |

La commande ciblée sur fichier sélectionne `planning.test_brouillon_disponibilites`,
`planning.test_calcul_disponibilites`, `planning.test_ecritures_disponibilites`,
`planning.test_statuts_disponibilite`, `planning.test_statut_systeme_ind`,
`planning.test_securite_sessions` et `planning.test_recette_disponibilites`.
L’unique test ignoré sur fichier, `ConcurrenceStatutsTests.test_deux_modifications_du_meme_etat_initial`,
attend le chemin exact `/data/test_concurrence.sqlite3` de la configuration
Docker. La suite globale conserve ses exclusions existantes de
configuration et de diagnostics. Les vérifications d’interface et la
construction d’une image Docker restent hors de cette recette du moteur.

Les tests B02 couvrent les sept jours, les actions simples et composées,
les ajouts contigus, la restauration de portions enregistrées et
provisoires, le rejeu avec dépendance invalidée, le sans-effet, les
échanges, les extérieurs, les statuts archivés, la protection du passé,
les limites de taille, les transitions DST et l’absence de toute
requête SQL lors de la composition.

## Fichiers et validation

- `app/planning/services/brouillon_disponibilites.py`
- `app/planning/services/disponibilites.py`
- `app/planning/services/temps_disponibilites.py`
- `app/planning/test_brouillon_disponibilites.py`
- `ROADMAP.md`
- `docs/PASSATION_CODEX.md`
- `docs/LIVRAISON_MISSION_05_C5_1_B02.md`

La validation humaine de B02 et l’autorisation d’ouvrir B03 restent
attendues. La livraison est dans l’arbre de travail, avec un index
vide et sans commit, push ni déploiement.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Validation humaine — 11 décembre 2026

Rapport de livraison, modifications B1 et moteur B02
examinés par ChatGPT dans le cadre du pilotage du projet.

Architecture par couches, restauration des portions,
identifiants provisoires, projection civile et delta B1
jugés conformes aux exigences de conception.

B02 validé après revue du code et des résultats des tests.
Aucune anomalie bloquante identifiée.

Points à reprendre en B03 :

- Application ordonnée des dépendances acycliques.
- Étude de la suppression et réinsertion transactionnelles
  des lignes impliquées dans les cycles.
- Conservation des PK et de cree_le si cette stratégie
  est compatible avec les contraintes existantes.
- Maintien de toutes les protections SQLite.
- Journalisation du changement métier, indépendamment
  de la stratégie physique d'écriture.
- Rapprochement sécurisé des fragments après modification
  concurrente d'une journée intacte.
- Validation des données transportées.
- Rejouer le test de concurrence des statuts nécessitant
  le chemin SQLite de recette Docker.

Aucune recette graphique nécessaire pour ce sous-lot.
Les vérifications d'intégration restent prévues en B03
et dans les sous-lots suivants.
