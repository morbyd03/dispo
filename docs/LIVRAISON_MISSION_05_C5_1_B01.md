# Mission 05 C5.1-B01 · Statut système IND

B01 est prêt pour la recette humaine. Le départ est
`e4c1e4019b0e256b34251ad6c5e3da041b2fce33` sur
`fonctionnalite/profils-agents`, avec un index vide et les références
locales préexistantes. Les trois références C5 ont gardé leurs empreintes.
Le bilan couvre exclusivement le statut système.

## Décisions et garanties

- La migration planning `0036_statut_systeme_ind` ajoute une ligne
  `IND` — Indisponible, active et non mobilisable. Sa couleur initiale est
  `#808080`. La clé primaire de la ligne est attribuée à l’installation
  et ensuite verrouillée. Le code protégé suffit à matérialiser son
  identité et l’unicité insensible à la casse existante reste en place.
- Le catalogue expose uniquement la modification de la couleur, selon
  les mêmes habilitations que les autres changements de statut. Le
  formulaire utilise le service versionné et journalisé existant.
  Si le statut est utilisé, le formulaire exige la confirmation que
  la nouvelle couleur s’applique aux déclarations existantes. Les URL
  directes d’archivage, de réactivation et de suppression sont refusées.
  Django Admin garde sa consultation en lecture seule.
- Trois déclencheurs SQLite protègent la création réservée, le PK et
  les attributs métier fixes, ainsi que la suppression. Les protections
  couvrent les mises à jour groupées et interceptent `INSERT OR REPLACE`
  et `UPDATE OR REPLACE` avant la résolution du conflit d’unicité, que
  le conflit porte sur le code ou le PK. Une modification SQL de couleur
  exige un RGB valide et une nouvelle version. Le chemin applicatif est
  celui qui produit l’entrée du journal.
- La migration 0036 conserve les deux déclencheurs de disponibilités
  de la migration 0035. L’éditeur de schéma sait réinstaller les deux
  jeux lors d’une reconstruction de la table des statuts. La remise
  à zéro Django conserve la ligne native sans retirer ses déclencheurs.
  Les tests qui changent sa couleur ou la référencent peuvent s’appuyer
  sur le rollback de `TestCase` pour retrouver leur état de départ.
- Le formulaire classique conserve son choix vide et IND apparaît
  parmi ses statuts actifs. Une plage IND et une journée non renseignée
  restent distinctes. Les jeux B4 et la régénération C0 donnent la
  préférence au statut non mobilisable configurable déjà disponible,
  avec IND en repli. C0 accepte une copie à 0035 ou 0036 et vérifie
  la présence de la ligne protégée et de ses déclencheurs pour 0036.

## Reprise et collision

La migration est atomique. Si le code est libre, elle ajoute IND et
installe ses protections sans réaffecter de déclaration. Les statuts
historiques, dont `INDISPO` et `INDISP`, gardent leurs PK, références et
métadonnées.

Si un statut utilise `IND`, `ind` ou toute autre variante de casse,
la migration s’arrête avec le code et le PK concernés. Le responsable a
signalé un code IND déjà utilisé dans son environnement fictif et a
retenu la libération manuelle du code avant migration.

1. Préparer une sauvegarde et vérifier sur une copie isolée quel statut
   emploie le code réservé. Le contrôle `SELECT id, code, libelle, actif,
   mobilisable FROM planning_statutdisponibilite WHERE lower(code) = 'ind';`
   identifie cette ligne à partir d’une sauvegarde SQLite.
2. Choisir et valider un code libre. Sur la version antérieure à 0036, le
   responsable modifie le **code** de cette même ligne via le catalogue
   et confirme l’impact d’affichage si elle est utilisée. Comparer les
   références avant et après. Le renommage conserve le PK et les
   déclarations tout en créant une trace de modification du référentiel.
3. Vérifier que le code est libre sur la copie retenue et y exécuter
   `python manage.py migrate planning 0036`. Vérifier ensuite que la
   ligne IND possède un nouveau PK et que l’ancien statut conserve ses
   références. Une éventuelle activation locale reste une opération
   séparée soumise à autorisation.

La migration de retour refuse la suppression d’IND s’il a été utilisé ou
si sa couleur courante a été personnalisée. Après usage, conserver le
schéma et préparer tout retour sur une copie de sauvegarde vérifiée.

## Vérifications techniques

Les suites ont utilisé des bases jetables. Le conteneur temporaire était
isolé du réseau et des volumes actifs. Il exécutait Python 3.14.11,
Django 5.2.19 et SQLite 3.46.1.

| Vérification | Résultat |
| --- | --- |
| Django ciblé en mémoire sur AsthePC | 46 recensés, 43 réussis, trois ignorés prévus pour SQLite fichier, zéro échec. |
| Django ciblé sur fichier, `config.settings_concurrence` | 46 réussis, aucun ignoré, aucun échec. |
| Django global standard | 1 128 recensés, 1 091 réussis, 37 ignorés, zéro échec. Durée de 93,631 s. |
| Collecte statique, `manage.py check`, `makemigrations --check --dry-run` | 188 fichiers collectés, 564 post-traités, aucun problème signalé ni migration à créer. |
| Firefox 162.0 | Catalogue filtré sur IND, unique commande **Modifier la couleur**, formulaire de couleur et refus d’une URL directe. Revue à 1440 × 900 en clair et 390 × 844 en sombre avec un compte fictif. |
| Git et références locales | `git diff --check` et `git diff --cached --check` conformes. Empreintes des trois références C5 inchangées. |

Suites ciblées Django, en mémoire puis avec
`--settings=config.settings_concurrence` pour le fichier.

```sh
python manage.py test planning.test_statut_systeme_ind planning.test_statuts_disponibilite \
    planning.test_ecritures_disponibilites planning.test_recette_disponibilites --verbosity 1
```

Suite globale standard exécutée avec `python manage.py test planning --verbosity 1`.
La recette vérifie l’installation neuve, la reprise 0035 avec code libre
ou collision, la conservation de statuts utilisés ou archivés, la remise
à zéro Django, les écritures SQL de remplacement, la journalisation de
la couleur, le choix initial du formulaire et les parcours B4 et C0.

## Recette humaine ciblée

1. Sur une copie isolée, tester une migration 0036 lorsque le code est
   libre. Vérifier les lignes `IND`, `INDISPO` et `INDISP` présentes dans le
   jeu, les PK des référentiels historiques et leurs déclarations.
2. Avec un administrateur du catalogue, ouvrir IND sur PC et smartphone.
   Vérifier son libellé et son état, la commande de couleur, la confirmation
   lorsqu’il est utilisé et l’entrée du journal. Vérifier avec un compte
   sans habilitation que l’accès au catalogue de gestion est refusé.
3. Ouvrir le formulaire classique, vérifier le choix initial vide puis
   déclarer une plage IND sur un jour de recette. Comparer cette plage
   avec un intervalle sans déclaration dans les calendriers.
4. Sur une autre copie 0035, utiliser un statut fictif `iNd` déjà référencé.
   Vérifier que la migration est refusée et que les références sont
   conservées. Libérer le code par le catalogue 0035 avant de réessayer.

Aucune base active n’a été migrée. La validation humaine et le commit
restent à autoriser. Le brouillon hebdomadaire, sa confirmation et
l’éditeur graphique relèvent des phases suivantes.

## Fichiers modifiés ou créés

- `app/config/sqlite/base.py`
- `app/planning/models.py`
- `app/planning/migrations/0036_statut_systeme_ind.py`
- `app/planning/migrations/_protection_ind_0036.py`
- `app/planning/services/statuts_disponibilite.py`
- `app/planning/referentiels.py`
- `app/planning/templates/planning/formulaire_statut_disponibilite.html`
- `app/planning/templates/planning/statuts_disponibilite.html`
- `app/planning/management/commands/regenerer_disponibilites_fictives.py`
- `app/planning/recette/jeu_disponibilites.py`
- `app/planning/test_statut_systeme_ind.py`
- `app/planning/test_statuts_disponibilite.py`
- `app/planning/test_recette_disponibilites.py`
- `ROADMAP.md`
- `docs/PASSATION_CODEX.md`
- `docs/STATUTS_DISPONIBILITE.md`
- `docs/design/mission-04-sexies-b/CONVENTIONS.md`
- `docs/LIVRAISON_MISSION_05_C5_1_B01.md`

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Validation humaine finale — 11 décembre 2026

Recette humaine sur PC et smartphone physique : 12/12 réussie.

- Catalogue et protections : 4/4.
- Personnalisation et journalisation : 3/3.
- Déclaration classique : 3/3.
- Mobile : 2/2.

### Adaptation du générateur C0

Le générateur de disponibilités fictives privilégie désormais
le statut système IND et répartit les créneaux mobilisables
entre les statuts actifs de manière déterministe.

Le générateur technique B4 reste inchangé depuis la livraison B01.

Tests ciblés du générateur C0 : 4/4 réussis sur SQLite fichier.

### Renouvellement du jeu fictif local

- 15 agents actifs.
- 4 261 disponibilités.
- A1 : 1 175.
- CONV : 1 095.
- D1 : 1 114.
- IND : 877.
- Ancien statut INDispo archivé.
- Période du 11 juin 2026 au 11 décembre 2027 exclu.
- Intégrité SQLite et clés étrangères vérifiées.

Recette complémentaire : 4/4 réussie.

Le planning collectif utilise encore son ancienne présentation
graphique. Cette observation ne constitue pas une anomalie B01.

Image locale finale :
dispo-local-web:mission-05-c5-1-b01-recette

SHA256 :
4991216dee7a64aaa86fdee0ac856cd9933868de20d30afeb8a4d9d5098f3c2f

B01 validé techniquement et humainement.
