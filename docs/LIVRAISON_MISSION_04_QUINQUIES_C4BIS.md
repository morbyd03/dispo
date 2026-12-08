# Livraison de la mission 04 quinquies C4-bis

## Clôture de la livraison initiale

La recette humaine initiale des étapes 1713 à 1722 a validé
**151 contrôles sur 151**, sur ordinateur et smartphone physique.
Le responsable a validé la migration 0032 sur une copie de la véritable
base de recette puis l’a appliquée avec succès sur l’instance locale.

La clôture de la mission, correctif compris, atteint **197 contrôles
sur 197**. Les réserves ergonomiques R01 et R02 sont levées et
l’habilitation indépendante du journal R04 est validée.
[Clôture du correctif et état actif](LIVRAISON_MISSION_04_QUINQUIES_C4BIS_CORRECTIF.md)

### Socle et audit initial

- Branche `fonctionnalite/profils-agents`, HEAD
  `6e61ccc21786012e82485fbcd163e0faf403e19c`, arbre initial propre,
  quatre commits devant la référence locale `origin`.
- Cahier des charges contrôlé intégralement, ignoré via
  `.git/info/exclude`, 180 lignes et 30 060 octets, SHA256
  `7ff72526a85396f9c754d3abd02120f30f08208310bce09b88416f7b6e7c43bd`.
- Migration de recette `0031_journal_date_idx`, contrôlée en lecture
  SQLite immuable sur la seule table des migrations, sans WAL actif.
- Conteneur `dispo-local-web-1` en service avec
  `dispo-local_dispo_data`. Son image, C4-final et `latest` ont pour ID
  `sha256:a8cb018f6405faa77e0cfabb5164b034a385a40aa9f8099b4e3526ece4c4b123`.
  Références C4 initiale et C3-final retrouvées avec les empreintes attendues.

### Choix issus de l’audit

- Conserver les lignes de demande et le parcours sécurisé de vérification
  d’e-mail. Associer des lignes d’éléments aux demandes administratives.
  Garder les anciennes données scalaires comme source historique, en
  particulier pour l’identité et les anciennes demandes d’e-mail.
- Convertir les historiques des trois natures actives en demandes à
  un élément. Garder les anciennes clôtures « Obsolète » et « Déjà
  satisfaite » à leur sens d’origine. Les données de traitement absentes
  dans C4 resteront indisponibles.
- Réutiliser les transactions SQLite `IMMEDIATE` et les services métier du
  grade, des fonctions et des qualifications. Les comparaisons de valeurs
  et les empreintes des matrices existantes ne suffisent pas pour un
  aperçu C4-bis. Les mutations officielles proviennent notamment de la
  fiche, des lots et des imports. Une révision SQLite ciblée doit survivre
  au retrait d’une attribution et capter aussi les mises à jour en bloc.
- Retirer exclusivement `planning.traiter_demande_identite`. Réserver
  la consultation administrative des anciens dossiers d’identité à
  l’administration Dispo, avec le suivi personnel conservé.

### Jalons réalisés

- Modèle, migration 0032 et précontrôle `verifier_transition_c4bis`.
  Le retour SQL refuse la présence de nouveaux dossiers C4-bis. Un
  retour en service passe par la restauration coordonnée de la base
  et des photos de C4.
- Services de dépôt, réservation, annulation et décision atomique.
  Les événements d’application identifient l’élément et l’événement de
  décision globale contient le bilan des éléments. Les valeurs au
  traitement et les motifs restent dans le dossier protégé.
- Interfaces personnelles et administratives, filtres, compteurs,
  correction après aperçu, secours HTML et documentation. Les
  confirmations sont signées pour une demande, un auteur et une
  session, limitées à 30 minutes. La clôture empêche le rejeu. La
  génération de sécurité, renouvelée par la restauration, invalide
  les confirmations précédemment émises.
- Ciblés sur l’image intermédiaire `dispo-local-web:mission-04-quinquies-c4bis-migration`.
  Django standard 61 recensés, 60 réussis, 1 ignoré, aucun échec,
  5,298 s. SQLite fichier 6 réussis, 0 ignoré, aucun échec, 0,114 s.
  Collectstatic et `makemigrations --check --dry-run` conformes sur
  cette image. Les cinq fichiers JavaScript ont réussi sur les sources.
  Les deux tests historiques de sauvegarde ont réussi sur l’hôte.
- Les tests C4 et antérieurs rendus obsolètes par la suppression des
  demandes d’identité ont été adaptés au grade et à la voie
  administrative d’identité. Les scénarios de confidentialité utilisent
  un véritable dossier historique. Les tests e-mail utilisent la route
  personnelle dédiée et conservent leurs assertions de sécurité.

### Reprise après réinitialisation du quota

La première image testée a exposé une incompatibilité dans le nettoyage
d’un test historique de la migration 0029. Ce test prouve toujours
qu’une demande en attente survit à 0029. Son dossier fictif est ensuite
annulé avant de rétablir 0032. Le test dédié à 0032 vérifie qu’une attente
bloque la migration sans effet. Une première revue Firefox a permis
d’ajouter la situation officielle au récapitulatif préparé et d’améliorer
le positionnement des cartes sous le menu mobile. Les contrôles finaux
portent sur l’image reconstruite après ces changements.

## Candidat

`dispo-local-web:mission-04-quinquies-c4bis`

`sha256:b2775f0786c8fa9ee59f242a54c0f37f5eb10c80d3e0dbe45a01df2e5f334b7c`

Construction avec `docker build --quiet --tag dispo-local-web:mission-04-quinquies-c4bis ./app`.

## Bilan P01 à P12

| Point | Réalisation et vérification |
| --- | --- |
| P01 · Types | Création limitée au grade, aux fonctions et aux qualifications. Les GET et POST des anciennes natures sont refusés. Le parcours e-mail personnel a sa propre route et conserve mot de passe, preuve de possession, échéance et révocation. Téléphone, photo et modifications administratives d’identité conservent leurs parcours. |
| P02 · Lots | Un dossier a une nature et un ou plusieurs éléments, avec un seul élément pour le grade. Les opérations mixtes de la même nature, les dates, les valeurs inutiles et les doublons sont contrôlés au serveur. La clôture est acceptée, partiellement acceptée, refusée ou annulée. Les états historiques C4 restent consultables. |
| P03 · Traitement | Cartes comparatives, choix explicites, motifs par refus, compteurs, actions collectives, commentaire général et aperçu. Le test Firefox a modifié un choix collectif, corrigé l’aperçu au clavier et confirmé un lot mixte. Les tests Django couvrent aussi les éléments étrangers, absents ou répétés. |
| P04 · Dépôt | Type dynamique, référentiels avec situation officielle, dates propres à chaque qualification, recherche, catégories, récapitulatif complet et retrait d’une ligne préparée. Les réservations par cible sont visibles et opposables côté serveur. Les références archivées déjà attribuées peuvent faire l’objet d’un retrait. |
| P05 · Suivi | Historique personnel replié par défaut et annulation confirmée du dossier entier. Les réservations sont libérées à la clôture. Les tests vérifient le redépôt après annulation, l’isolation entre agents et la concurrence entre annulation et décision. |
| P06 · Concurrence | Comparaison au dépôt, actuelle et demandée. Une proposition satisfaite exige une décision et une acceptation ne réécrit pas l’attribution. Les tests couvrent les conflits avant préparation et après aperçu, l’archivage, ABA, deux responsables et le retour arrière intégral en cas d’échec sur le second élément. |
| P07 · Habilitations | Les droits directs et hérités existants déterminent la portée des dossiers consultables et traitables. Les tests vérifient la délégation restreinte, la perte d’un droit, l’auto-traitement confirmé et l’absence d’attribution d’un profil proposé par une fonction acceptée. Retrait de l’habilitation exclusivement liée aux anciennes demandes d’identité. |
| P08 · Historique et journal | Historique personnel et administratif avec états textuels et couleurs, valeurs connues, motifs, commentaires, auteur de la décision et bilan individuel. Les traces métier renvoient à leur demande depuis le journal autorisé. Les photos, preuves et commentaires ne sont pas projetés dans le journal. |
| P09 · Transition | Le précontrôle et la migration 0032 bloquent sur les demandes administratives en attente. Les fixtures depuis 0031 vérifient la conservation des historiques, droits utiles, attributions, journal et protections SQLite. |
| P10 · Filtres et indicateurs | Filtrage administratif par agent, matricule, contenu des éléments, nature et état. Historiques des anciennes natures accessibles selon le périmètre. Comptage distinct des dossiers et éléments filtrés, avec navigation C4 et pastille pour les attentes traitables. Les mesures SQL figurent ci-dessous. |
| P11 · Saisie | Conservation des valeurs lors des filtres côté agent et protection des cartes lors de requêtes tardives côté responsable. Le parcours via l’aperçu reprend la saisie lors d’une correction. La revue a vérifié la barre mobile fixe, le toucher, le clavier et la validation sans JavaScript. Le relais couvre les deux coupures réseau et le rejeu volontaire. |
| P12 · Validation | Suites finales Django dans les deux configurations, JavaScript depuis le candidat, migration, contrôles d’intégrité, restauration effective et revue Firefox. La recette humaine sur ordinateur et smartphone réels est décrite plus bas. |

## Données, concurrence et journal

`DemandeProfil` garde la clé du dossier, le profil au dépôt, les
auteurs, dates, état et commentaires. Les anciennes valeurs scalaires
restent disponibles. `ElementDemandeProfil` porte une cible, les
libellés connus, les valeurs initiale et demandée, la décision, son
motif et les images avant/après. La clé de réservation est le triplet
demandeur, nature et référence. L’index partiel garantit l’unicité
entre dossiers ouverts. Une seconde contrainte garantit l’unicité de
la cible dans son dossier. L’index partiel du dossier continue
de protéger la vérification d’adresse et le grade en attente.

SQLite ouvre les écritures avec `BEGIN IMMEDIATE`. Le service relit
le dossier, la situation et les droits en transaction. Il enregistre
les décisions, les mutations, les événements et la libération des
réservations ensemble. En cas d’erreur sur une opération, tout est
annulé. Deux validations concurrentes ou une validation contre une
annulation ne peuvent clôturer le même dossier avec deux résultats
différents.

`RevisionSituationDemande` garde une révision du grade par profil et
des attributions par couple profil–référence. Sept déclencheurs SQLite
couvrent les mises à jour du grade et les insertions, mises à jour et
retraits de fonctions et qualifications, y compris les écritures en bloc
et un retour ABA. Le contrôle de décision vérifie leurs définitions
dans SQLite. Cette protection devra être conservée si une migration
ultérieure reconstruit ces tables. Les versions des référentiels et
les situations utiles font partie de l’empreinte de comparaison. Les
versions de référentiels sont avancées par les services de modification
existants. Des écritures SQL manuelles qui contournent ces services
restent hors des parcours pris en charge.

Un état modifié avant la préparation apparaît dans la carte et peut
être examiné. Une modification depuis l’ouverture ou après l’aperçu
impose une nouvelle préparation. La preuve signée est liée au dossier,
à l’auteur et à sa session, expire après 30 minutes et s’appuie aussi
sur la génération de sécurité. Le statut fermé rend les confirmations
consommées inutilisables. Le service métier contrôle les droits
d’attribution, tandis que le filtre administratif conserve la portée de
C4 pour les opérations de chaque élément avant de présenter un lot entier.
Un lot partiellement hors périmètre du délégué reste invisible à sa session.

Le journal global conserve les identifiants des éléments et leurs
résultats. Les traces métier associées conservent l’identifiant de
l’élément. Le dossier garde les images avant/après, la révision et les
informations d’écriture qui seront utiles à une éventuelle étude R10.
Une évolution R10 pourrait ajouter des décisions successives liées au
dossier et à leurs effets, avec des révisions vérifiées au moment du
retour. C4-bis ne fournit aucun parcours d’inversion.

### Migration et retour arrière

1. Dans C4, le responsable traite les demandes en attente ou fait
   confirmer leur annulation. Il vérifie l’absence d’attentes avant
   d’autoriser la transition.
2. Sur une copie isolée de la sauvegarde, exécuter
   `python manage.py verifier_transition_c4bis` avec le code candidat.
   Le précontrôle compte les demandes administratives en attente.
   Prévoir la sauvegarde coordonnée de SQLite et des photos de recette
   après la vidange. Conserver cette sauvegarde avant toute migration
   de la recette.
3. Appliquer la migration uniquement après autorisation. La vérification
   transactionnelle de 0032 s’arrête si une attente a été déposée
   depuis le précontrôle. Les vérifications d’adresse e-mail en cours
   restent dans leur parcours personnel.
4. Si un retour est nécessaire, préserver d’abord la base et les photos
   C4-bis à part. Remettre ensemble la sauvegarde prémigration et l’image
   C4-final. Les nouveaux dossiers demeurent dans la sauvegarde C4-bis.
   Le retour de schéma direct bloque quand de nouveaux dossiers existent
   et ne constitue pas un mode de restauration des droits supprimés.

La transition copie les anciennes demandes de grade, de fonction et
de qualification vers un élément en conservant la ligne d’origine.
Pour les refus C4, le commentaire de la décision fournit le motif
connu. Les états **Obsolète** et **Déjà satisfaite** historiques
conservent leur sens sans produire de nouvelles décisions individuelles.
La situation officielle au traitement, les images des écritures et
certains libellés de catégorie manquent pour ces dossiers et restent
indiqués comme indisponibles lorsqu’ils sont nécessaires à la lecture.

La migration retire uniquement `traiter_demande_identite` du
ContentType `planning.profilhabilitation`. Django retire ses
associations de droits directs et de groupes. Les déclencheurs existants
appliquent leurs effets habituels sur les vérifications d’import
concernées. Le droit `modifier_agent`, les droits de traitement des
trois natures, les autres modules et le groupe réservé sont préservés.
L’administration Dispo garde la lecture des anciennes demandes
d’identité et chaque agent garde la lecture de ses propres dossiers,
y compris d’adresse e-mail. Les données officielles des agents et les
événements historiques ne sont pas réécrits.

## Validations techniques du candidat

| Validation | Recensés | Réussis | Ignorés | Échecs | Erreurs | Durée |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Django standard | 1 000 | 965 | 35 | 0 | 0 | 65,032 s |
| Django sur fichier SQLite | 1 000 | 999 | 1 | 0 | 0 | 88,053 s |
| JavaScript, 5 fichiers copiés du candidat | 24 | 24 | 0 | 0 | 0 | 0,082 s |
| Sauvegarde/restauration historiques | 2 | 2 | 0 | 0 | 0 | 0,870 s |
| Restauration effective d’un dossier C4-bis | 1 | 1 | 0 | 0 | 0 | |

Les 34 cas exigeant un fichier SQLite passent avec
`config.settings_concurrence`. Le test
`TestsAffichageDiagnostics.test_indicateurs_visuels_ssuap_et_inc`
reste ignoré par la suite historique pendant la refonte du planning
et de la couverture opérationnelle. Son exclusion est antérieure à C4-bis.

Les deux conteneurs Django ont utilisé `--network none` et un
`tmpfs /data` distinct. Après `collectstatic --noinput --verbosity 0`,
les commandes étaient `python manage.py test planning --verbosity 1`
et `python manage.py test planning --settings=config.settings_concurrence --verbosity 1`.
Les tests JavaScript ont utilisé
`node --experimental-test-isolation=none --test planning/tests_js/*.test.js`
avec les sources et tests extraits de cette image.

Sur une troisième base jetable, `migrate --noinput --verbosity 0`,
`verifier_transition_c4bis`, `showmigrations planning`,
`check --database default` et `makemigrations --check --dry-run`
sont conformes. `showmigrations` marque 0032 appliquée.
`PRAGMA integrity_check` renvoie `ok` et
`PRAGMA foreign_key_check` renvoie zéro anomalie. Les sept nouveaux
déclencheurs de révision correspondent à leurs définitions et les
neuf déclencheurs antérieurs de sécurité et de matricule restent
conformes. Les tests de migration vérifient l’index d’unicité
d’e-mail, l’intégrité des relations, les lignes historiques, les
identifiants et la conservation des traces.

Sur une quatrième instance isolée,
`scripts/test_sauvegarde_import.py` et
`scripts/test_sauvegarde_c4bis.py` ont exercé les fonctions de
maintenance. La restauration effective utilise deux fichiers
temporaires distincts. Elle retrouve les deux éléments du lot,
leur décision, le refus motivé, les informations de traitement,
l’attribution acceptée, le journal et les déclencheurs. Les contrôles
n’ont utilisé aucun volume ni aucune sauvegarde de la recette.

## Mesures SQL

Mesures HTTP en session authentifiée, sur une même configuration
SQLite candidate. La recherche par « element » retrouve le libellé
accentué « Élément », sans modifier les compteurs d’attente hors des
filtres de la page.

| Parcours | 2 demandes en attente, 2 éléments et 2 dossiers historiques | 18 demandes en attente, 82 éléments et 18 dossiers historiques |
| --- | ---: | ---: |
| Cartes et historique administratif | 16 | 16 |
| Résultats de recherche dynamique | 16 | 16 |
| Historique personnel | 11 | 11 |
| Annuaire et indicateur du menu | 11 | 11 |

Les éléments et les responsables sont chargés en bloc. Les tests C3/C4
gardent leurs plafonds de requêtes et vérifient leur stabilité. Des
jeux de mesures reproduisent les lectures pour plusieurs tailles de lot.
Le coût d’une décision dépend du nombre d’éléments appliqués.

## Revue Firefox et réseau

Firefox 161.0 en mode headless piloté par WebDriver BiDi, avec
`DEBUG=False`, des données fictives et un conteneur temporaire sur la
boucle locale. Les neuf vues de revue ont été mesurées à 1440 × 900,
390 × 844 et 320 × 740, en clair et sombre, sans débordement horizontal
du document. La revue a vérifié les interactions de filtrage, le retrait
par toucher, la conservation de la saisie, la barre fixe et la
correction puis la confirmation au clavier. Un second profil Firefox
avait JavaScript désactivé pour vérifier le dépôt, le filtrage, la
correction et la confirmation.

| Parcours | Captures |
| --- | --- |
| Préparation personnelle | [Fonctions sur mobile](captures/mission-04-quinquies-c4bis/formulaire-fonctions-390-light.png) · [Fonctions sur ordinateur](captures/mission-04-quinquies-c4bis/formulaire-fonctions-1440-dark.png) · [Qualifications sur mobile](captures/mission-04-quinquies-c4bis/formulaire-qualifications-320-dark.png) · [Qualifications sur ordinateur](captures/mission-04-quinquies-c4bis/formulaire-qualifications-1440-light.png) |
| Décision administrative | [Préparation](captures/mission-04-quinquies-c4bis/preparation-admin-1440-light.png) · [Préparation mobile](captures/mission-04-quinquies-c4bis/preparation-admin-390-dark.png) · [Confirmation](captures/mission-04-quinquies-c4bis/confirmation-1440-light.png) · [Confirmation mobile](captures/mission-04-quinquies-c4bis/confirmation-320-dark.png) |
| Résultat et conflits | [Acceptation partielle](captures/mission-04-quinquies-c4bis/acceptation-partielle-390-light.png) · [Conflit](captures/mission-04-quinquies-c4bis/conflit-1440-dark.png) · [Historique personnel](captures/mission-04-quinquies-c4bis/historique-personnel-390-dark.png) |
| Secours et coupure | [Formulaire sans JS](captures/mission-04-quinquies-c4bis/secours-formulaire-320-light.png) · [Confirmation sans JS](captures/mission-04-quinquies-c4bis/secours-confirmation-320-dark.png) · [Coupure après écriture](captures/mission-04-quinquies-c4bis/coupure-apres-ecriture.png) |

| Coupure | Requêtes de confirmation | État vérifié après réouverture |
| --- | --- | --- |
| Avant transmission | Une reçue par le relais, zéro transmise | Demande en attente, zéro décision, zéro attribution et aucune nouvelle trace de traitement. |
| Après écriture | Une transmise, réponse HTTP 302 supprimée par le relais | Demande partiellement acceptée, deux décisions, une attribution, une trace de clôture et une trace métier. |
| Rejeu volontaire | HTTP 409 | Même état métier et même journal après rejet. |

Les compteurs du relais confirment l’absence de rejeu automatique.
Lors d’une coupure, Firefox peut perdre la saisie non enregistrée.
Rouvrir le dossier permet de vérifier son état effectif.

## Application de la migration 0032 sur la recette

Le contrôle sur une copie de la véritable base de recette a confirmé
la conservation des dix demandes historiques et des 167 événements
du journal. Sept éléments ont été convertis à partir des demandes
existantes. Les neuf déclencheurs antérieurs ont été préservés et
sept déclencheurs de révision ont été ajoutés. Le seul changement de
données de sécurité a porté sur `generation_import`, sur deux lignes,
conformément aux protections existantes.

La sauvegarde prémigration C4-bis se trouve dans
`<sauvegardes-locales>/avant-quinquies-c4bis-<horodatage>`.
Elle contient SQLite, l’archive des photos et les empreintes SHA256.
Son intégrité a été vérifiée. La migration a été répétée sur une copie
de la base. La sauvegarde n’a pas été restaurée sur l’instance active.

Après application de 0032, l’image initiale C4-bis a été mise en service
sur le volume `dispo-local_dispo_data`. Le correctif lui a succédé à
l’étape 1735. [Image et migration actives](LIVRAISON_MISSION_04_QUINQUIES_C4BIS_CORRECTIF.md#contrôle-final)

## Parcours de la recette humaine initiale

1. Sur ordinateur et smartphone, vérifier l’identité en lecture seule
   pour l’agent ordinaire. Vérifier la modification administrative
   depuis la fiche, le téléphone, la photo, la vérification d’adresse
   et la révocation de session sur des comptes de recette.
2. Déposer un grade et un dossier avec deux éléments de fonctions ou
   de qualifications. Mélanger deux opérations, filtrer un élément
   préparé, vérifier le récapitulatif et les dates, puis retrouver une
   demande dans l’historique personnel. Tester une cible réservée et
   une demande complémentaire sur une cible distincte.
3. Avec un délégué restreint, vérifier la portée, les compteurs, les
   filtres et la pastille, y compris quand son groupe est replié. Avec
   un responsable qui voit le dossier, choisir un refus motivé et une
   acceptation, corriger depuis l’aperçu puis confirmer. Vérifier le
   résultat partiel et les liens depuis le journal.
4. Déposer une demande, changer la situation officielle avant sa
   préparation, puis modifier de nouveau depuis une autre session
   après l’aperçu. Vérifier les valeurs et le rejet de la confirmation
   ancienne. Accepter un élément déjà satisfait et vérifier le bilan.
5. Contrôler l’annulation de la demande entière, les réservations
   libérées, l’auto-traitement confirmé et la disparition de la pastille
   après la dernière attente traitable. Filtrer un ancien dossier
   d’identité et comparer sa lecture selon le rôle.
6. Refaire le dépôt et la confirmation sans JavaScript. En clair et
   sombre, vérifier à 320 et 390 pixels de large que la barre laisse
   les champs accessibles au toucher et que la navigation au clavier
   rejoint les actions.
7. Avant toute transition de recette, vérifier le précontrôle bloquant
   et conserver la sauvegarde C4. Prévoir toute restauration sur un
   environnement isolé pendant les tests techniques.

## Points reportés

Le responsable n’a pas constaté en recette le double surlignage du
menu relevé pendant la revue technique. Ce point R03 est reporté à
sexies. R10 de C4, l’annulation administrative d’une décision, reste
reportée après v0.2. Aucune anomalie ne reste dans le périmètre validé.

## Références de la livraison initiale

Le HEAD reste `6e61ccc21786012e82485fbcd163e0faf403e19c` sur
`fonctionnalite/profils-agents`, quatre commits devant la référence locale
`origin`. Les changements sont dans l’arbre de travail. Aucun commit,
push ou merge n’a été réalisé. `git diff --check` est conforme.

Lors de la livraison technique initiale, C4-final et 0031 étaient
encore actifs. Le tableau conserve les références de cette étape.
L’état de recette à la clôture est consigné dans le rapport du correctif.
Le conteneur de revue jetable et le tag intermédiaire de migration ont
été retirés après les validations techniques.

| Référence vérifiée | SHA256 |
| --- | --- |
| `dispo-local-web:mission-04-quinquies-c4bis` | `b2775f0786c8fa9ee59f242a54c0f37f5eb10c80d3e0dbe45a01df2e5f334b7c` |
| C4-final et C4-correctif, socle avant déploiement | `a8cb018f6405faa77e0cfabb5164b034a385a40aa9f8099b4e3526ece4c4b123` |
| C4 initiale | `aa89e0cd673bc073b5f55edc93bf2f60c4e9df5c37fe0dfd6792c5dae6416783` |
| C3-final | `922a54326328be14d9e2c1bc6ee1426bb17dee705d139275079280f7727a886c` |

Cahier des charges toujours ignoré par Git, 180 lignes et 30 060 octets,
SHA256 `7ff72526a85396f9c754d3abd02120f30f08208310bce09b88416f7b6e7c43bd`.

### Inventaire de la livraison initiale

<details>
<summary>39 fichiers modifiés et 25 nouveaux fichiers</summary>

```text
M CHANGELOG.md
M app/planning/catalogue_habilitations.py
M app/planning/demandes_profil.py
M app/planning/fiches_agents.py
M app/planning/formulaires_profil.py
M app/planning/journal_actions.py
M app/planning/models.py
M app/planning/services/agents.py
M app/planning/services/competences.py
M app/planning/services/demandes_profil.py
M app/planning/services/fonctions.py
M app/planning/services/journal.py
M app/planning/static/planning/css/profil.css
M app/planning/static/planning/js/nouvelle_demande.js
M app/planning/static/planning/js/recherche_dynamique.js
M app/planning/templates/planning/_decision_demande.html
M app/planning/templates/planning/_etat_demande.html
M app/planning/templates/planning/_fiche_compte.html
M app/planning/templates/planning/_fiche_demandes.html
M app/planning/templates/planning/_formulaire_demande.html
M app/planning/templates/planning/_resultats_demandes.html
M app/planning/templates/planning/_resultats_journal.html
M app/planning/templates/planning/_resume_demande.html
M app/planning/templates/planning/demandes_a_traiter.html
M app/planning/templates/planning/fiche_agent.html
M app/planning/test_annuaire_fiches.py
M app/planning/test_categories_qualifications.py
M app/planning/test_complement_quinquies_a.py
M app/planning/test_concurrence_profil.py
M app/planning/test_migration_categories_qualifications.py
M app/planning/test_mission_04_quater.py
M app/planning/test_mission_04_quinquies_a.py
M app/planning/test_mission_04_quinquies_c4.py
M app/planning/urls.py
M docs/AUTORISATIONS.md
M docs/MODELE_DONNEES.md
M docs/PASSATION_CODEX.md
M docs/PROFIL_PERSONNEL.md
M docs/SAUVEGARDES.md
+ app/planning/management/commands/verifier_transition_c4bis.py
+ app/planning/migrations/0032_demandes_groupees.py
+ app/planning/migrations/_declencheurs_demandes_0032.py
+ app/planning/static/planning/js/demandes_groupees.js
+ app/planning/templates/planning/_detail_demande.html
+ app/planning/templates/planning/_element_demande.html
+ app/planning/templates/planning/confirmation_demande.html
+ app/planning/test_demandes_groupees.py
+ app/planning/test_migration_demandes_groupees.py
+ docs/LIVRAISON_MISSION_04_QUINQUIES_C4BIS.md
+ docs/captures/mission-04-quinquies-c4bis/acceptation-partielle-390-light.png
+ docs/captures/mission-04-quinquies-c4bis/confirmation-1440-light.png
+ docs/captures/mission-04-quinquies-c4bis/confirmation-320-dark.png
+ docs/captures/mission-04-quinquies-c4bis/conflit-1440-dark.png
+ docs/captures/mission-04-quinquies-c4bis/coupure-apres-ecriture.png
+ docs/captures/mission-04-quinquies-c4bis/formulaire-fonctions-1440-dark.png
+ docs/captures/mission-04-quinquies-c4bis/formulaire-fonctions-390-light.png
+ docs/captures/mission-04-quinquies-c4bis/formulaire-qualifications-1440-light.png
+ docs/captures/mission-04-quinquies-c4bis/formulaire-qualifications-320-dark.png
+ docs/captures/mission-04-quinquies-c4bis/historique-personnel-390-dark.png
+ docs/captures/mission-04-quinquies-c4bis/preparation-admin-1440-light.png
+ docs/captures/mission-04-quinquies-c4bis/preparation-admin-390-dark.png
+ docs/captures/mission-04-quinquies-c4bis/secours-confirmation-320-dark.png
+ docs/captures/mission-04-quinquies-c4bis/secours-formulaire-320-light.png
+ scripts/test_sauvegarde_c4bis.py
```

</details>

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
