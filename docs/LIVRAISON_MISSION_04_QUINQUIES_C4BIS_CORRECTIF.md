# Livraison du correctif de recette 04 quinquies C4-bis

## Clôture de la recette humaine

Le responsable a validé **197 contrôles sur 197** sur ordinateur et
smartphone physique. Aucune anomalie ne reste dans le périmètre.

| Étapes | Périmètre | Contrôles conformes |
| --- | --- | ---: |
| 1713 à 1722 | C4-bis initiale | 151/151 |
| 1737 | R01, liste compacte dépliable | 16/16 |
| 1738 | R02, actions collectives administratives | 14/14 |
| 1739 | R04, habilitation indépendante de consultation du journal complet | 16/16 |
| **Total** | **C4-bis initiale et correctif** | **197/197** |

Les réserves ergonomiques R01 et R02 sont levées. L’habilitation R04
est validée. Le double surlignage du menu R03 n’a pas été constaté par
le responsable et reste reporté à sexies. R10 de C4, l’annulation
administrative d’une décision, reste reportée après v0.2.

Le correctif est actif sur la recette locale depuis l’étape 1735.
Le tag final et le commit restent sous le contrôle du responsable.

### Socle de réalisation

Au début du correctif, la recette utilisait C4-bis initiale et la
migration 0032. Le travail a été réalisé sur
`fonctionnalite/profils-agents` au HEAD
`6e61ccc21786012e82485fbcd163e0faf403e19c`.

Cahier des charges contrôlé intégralement, ignoré par Git, 50 lignes,
13 529 octets. SHA256
`2f2a0dfdb7e5b1b0a8119e149b3e4117e78aba523e6d85deaa227b25226e7548`.

### Audit et suite de travail

- R01 réutilise les champs et le dépôt C4-bis, avec des lignes HTML
  dépliables et des filtres côté serveur en secours. Aucun brouillon
  persistant n’est nécessaire.
- R02 conserve les actions de préparation C4-bis et améliore leur
  distinction, leur libellé et leurs états visuels.
- R03 est reporté à sexies.
- R04 ajoute le droit indépendant au catalogue de `ProfilHabilitation`
  par une migration de données. Le journal conserve sa projection
  de lecture et les liens vers les demandes vérifient la portée de leur
  destination. Tester les sources directes, héritées et globales.
### Jalon de mise en œuvre

Les lignes de sélection utilisent les éléments natifs `details` et
`summary`. Une demande réservée reste dans la liste sans commande.
Le secours HTML applique les filtres par POST de présentation et
conserve les champs transmis. Le traitement métier reste réservé à
l’envoi du dossier. Les actions collectives administratives distinctes
gardent les contrôles du parcours de décision.

La migration 0033 ajoute la permission au ContentType
`planning.profilhabilitation`. Elle ne crée aucune association
individuelle ni de groupe. Le droit est sensible, comme les autres
habilitations d’accès aux données administratives. La projection
des événements du journal conserve la même portée fonctionnelle pour
toute session habilitée. La vue ne montre un lien vers un dossier que
si sa session y a accès. L’interface d’administration Django conserve
son accès technique existant.

La suite ciblée a recensé et réussi 32 tests en 2,741 s, sans échec ni
cas ignoré. Elle couvre notamment la transition depuis 0032, les
habilitations cumulées, les matrices, le filtrage HTML de secours et la
réouverture d’une ligne en erreur.

### Jalon de revue et de construction

La première revue a confirmé les parcours interactifs et le secours
HTML. Elle a révélé un décalage entre les colonnes des lignes réservées
et celles des autres lignes. La grille de bureau a été alignée avant la
construction finale. Les captures de livraison proviennent de cette
dernière image. Les 151 contrôles de la recette initiale ont précédé
la recette complémentaire du correctif.

## Image candidate

`dispo-local-web:mission-04-quinquies-c4bis-correctif`

`sha256:a6a337c33a5f5266a0461c1d01c42e3cb03049154671f14af3e13b769604156d`

Construction avec
`docker build --quiet --tag dispo-local-web:mission-04-quinquies-c4bis-correctif ./app`.

## Bilan du correctif

| Point | Réalisation |
| --- | --- |
| R01 | Liste compacte repliée par défaut pour les fonctions et qualifications. Les catégories existantes regroupent les qualifications, en conservant l’ordre du référentiel. La ligne affiche la situation officielle, les dates utiles, la réservation et la préparation éventuelle. Le dépliage conserve les opérations et les dates. Le récapitulatif garde les éléments masqués. Les erreurs font apparaître les lignes concernées et conservent les autres valeurs. Le secours HTML filtre, retire une préparation et dépose le lot, sans stockage de brouillon. |
| R02 | **Tout accepter** et **Tout refuser** sont regroupés sous **Décisions pour le dossier entier**. Les couleurs, les libellés, les états de survol et de focus et les dimensions tactiles rendent les commandes identifiables. Elles préparent les choix, qui restent modifiables. Les motifs de refus, les compteurs, l’aperçu et la confirmation finale suivent le parcours validé. |
| R03 | Le double surlignage du menu sur l’adresse directe d’une demande est reporté à sexies. |
| R04 | Droit indépendant `planning.consulter_journal_actions` attribuable directement ou via un profil actif. Le contrôle serveur commun couvre la page, les résultats dynamiques, les filtres et les détails. Le lecteur voit les événements normalement consultables de toutes natures et les seules données déjà prévues dans leur projection. Les liens ne donnent aucun droit supplémentaire. |

## Habilitation et migration

La migration de données `0033_consulter_journal_actions` peuple le
catalogue de `planning.profilhabilitation` sur les installations neuves
et migrées. Elle ne modifie aucun schéma de table, droit antérieur,
groupe, profil, événement ou donnée d’agent. L’initialisation habituelle
du groupe réservé reste inchangée. Aucun agent ni profil ordinaire
ne reçoit automatiquement le droit ajouté.

L’administrateur Dispo tire son accès de son statut global, porté par le
groupe réservé. Les superutilisateurs bénéficient des droits globaux
du catalogue applicatif, avec les règles distinctes du site technique
Django. Les comptes courants peuvent recevoir le seul droit de lecture
par les matrices existantes. La révocation suit les services existants.
Un droit effectif conservé par une autre source continue de permettre
la consultation. Une perte complète du droit bloque la page et son
fragment. Les droits requis par les dossiers liés sont calculés
indépendamment du droit d’accès au journal. Le journal reste en GET et
HEAD, avec refus des méthodes de mutation et sans exposition des données
brutes, commentaires ou motifs des demandes.

La migration n’associe pas la nouvelle ligne de permission aux
utilisateurs ou aux groupes. Elle ne révoque donc pas les générations
de sécurité par des écritures d’attribution. Les octrois et retraits
ultérieurs passent par les protections existantes. Les confirmations
de délégation continuent à vérifier l’état enregistré par l’application.
Les neuf déclencheurs antérieurs de sécurité et les sept déclencheurs
de révision C4-bis sont préservés.

## Validations finales

| Suite sur le candidat | Recensés | Réussis | Ignorés | Échecs | Erreurs | Durée |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Django standard | 1 008 | 973 | 35 | 0 | 0 | 65,951 s |
| Django sur fichier SQLite | 1 008 | 1 007 | 1 | 0 | 0 | 88,355 s |
| JavaScript, 5 fichiers copiés du candidat | 24 | 24 | 0 | 0 | 0 | 0,090 s |
| Sauvegarde et restauration | 4 | 4 | 0 | 0 | 0 | |

Les huit tests Django ajoutés couvrent la sélection et son secours HTML,
la portée des droits et les matrices, ainsi que l’application de 0033
sur 0032. Les exclusions sont les mêmes que dans C4-bis initiale.
Les 34 cas exigeant un fichier SQLite passent dans
`config.settings_concurrence`. Le diagnostic historique
`TestsAffichageDiagnostics.test_indicateurs_visuels_ssuap_et_inc`
reste suspendu pendant la refonte du planning et de la couverture.

Les suites Django ont exécuté `collectstatic --noinput --verbosity 0`,
puis `python manage.py test planning --verbosity 1` et
`python manage.py test planning --settings=config.settings_concurrence --verbosity 1`
dans des conteneurs `--network none` et un `tmpfs /data` distinct.
Les fichiers statiques et tests JavaScript ont été extraits de
l’image et exécutés avec
`node --experimental-test-isolation=none --test planning/tests_js/*.test.js`.

La migration sur une base neuve atteint 0033 selon `showmigrations planning`.
`check --database default` et `makemigrations --check --dry-run` sont
conformes. `PRAGMA integrity_check` renvoie `ok` et
`PRAGMA foreign_key_check` zéro anomalie. Les définitions des neuf
déclencheurs de sécurité et des sept déclencheurs de révision correspondent
aux migrations précédentes.

Les deux tests de `scripts/test_sauvegarde_import.py` et les deux
contrôles effectifs `scripts/test_sauvegarde_c4bis.py` et
`scripts/test_sauvegarde_c4bis_correctif.py` ont réussi. Le premier
contrôle effectif a restauré une décision groupée partielle et son
journal. Le second a restauré une sauvegarde fictive 0032 distincte,
retrouvé le lot et le journal puis réappliqué 0033 sans attribution
automatique. Ces fichiers temporaires ont été créés dans le conteneur
de validation.

## Revue Firefox

Firefox 161.0 piloté via WebDriver BiDi, avec données fictives,
`DEBUG=False` et un port local distinct. Les sept vues ont été
vérifiées à 1440 × 900, 390 × 844 et 320 × 740, en clair et sombre.
Le document n’a présenté aucun débordement horizontal. Les
interactions ont couvert le toucher, le clavier, la barre fixe,
la conservation d’éléments filtrés, l’avertissement d’abandon,
les deux actions collectives et la correction après aperçu.
La vérification de l’état du lot après aperçu a retrouvé zéro
écriture métier et zéro décision enregistrée. Un compte courant
doté du seul droit de journal a lu plusieurs natures d’événements,
et l’accès direct à une demande tierce est resté refusé en HTTP 403.

Les contrastes texte/fond des boutons en état normal sont de
4,57:1 et 5,30:1 en clair, et de 5,23:1 et 5,84:1 en sombre, pour
l’acceptation et le refus respectivement. Les zones des boutons
collectifs ont atteint 44 pixels au contrôle tactile. Un second
profil Firefox avait JavaScript désactivé. Il a servi au dépliage,
à la saisie des dates, au filtrage par code, au récapitulatif et
au dépôt groupé.

| Parcours | Captures |
| --- | --- |
| Liste compacte et préservation de la saisie | [Bureau clair](captures/mission-04-quinquies-c4bis-correctif/liste-compacte-1440-light.png) · [Liste fermée mobile](captures/mission-04-quinquies-c4bis-correctif/liste-compacte-320-dark.png) · [Liste préparée et barre fixe](captures/mission-04-quinquies-c4bis-correctif/liste-preparee-390-dark.png) |
| Situation et dates | [Élément réservé](captures/mission-04-quinquies-c4bis-correctif/element-reserve-390-light.png) · [Qualification dépliée](captures/mission-04-quinquies-c4bis-correctif/qualification-depliee-320-light.png) |
| Dossier administratif | [Actions collectives bureau](captures/mission-04-quinquies-c4bis-correctif/actions-collectives-1440-light.png) · [Actions collectives mobile](captures/mission-04-quinquies-c4bis-correctif/actions-collectives-390-dark.png) |
| Journal et secours | [Journal délégué bureau](captures/mission-04-quinquies-c4bis-correctif/journal-delegue-1440-dark.png) · [Journal délégué mobile](captures/mission-04-quinquies-c4bis-correctif/journal-delegue-320-light.png) · [Secours sans JavaScript](captures/mission-04-quinquies-c4bis-correctif/secours-sans-js-320-dark.png) |

## Migration 0033 et déploiement local

Le responsable a d’abord validé 0033 sur une copie de la véritable
base de recette. Seules `auth_permission` et `django_migrations` ont
changé, chacune avec une ligne supplémentaire. Les 125 permissions
antérieures ont été conservées. La nouvelle permission a été créée
sans attribution automatique. Les seize déclencheurs sont restés
strictement identiques. Les treize demandes, treize éléments et
184 événements du journal ont été intégralement conservés.

Le correctif a été déployé localement à l’étape 1735 sur le volume
`dispo-local_dispo_data`. L’image active et `latest` pointent sur
`dispo-local-web:mission-04-quinquies-c4bis-correctif`.
La migration active est `0033_consulter_journal_actions`.

| Sauvegarde prémigration | Emplacement |
| --- | --- |
| Avant C4-bis | `<sauvegardes-locales>/avant-quinquies-c4bis-<horodatage>` |
| Avant le correctif | `<sauvegardes-locales>/avant-quinquies-c4bis-correctif-<horodatage>` |

Chaque sauvegarde contient SQLite, l’archive des photos et les
empreintes SHA256 vérifiées. Les répétitions des migrations ont été
réalisées sur des copies des bases, sans restauration effective de
ces sauvegardes sur l’instance active.
[Bilan détaillé de la migration 0032](LIVRAISON_MISSION_04_QUINQUIES_C4BIS.md#application-de-la-migration-0032-sur-la-recette)

### Retour arrière

Sauvegarder d’abord l’état du correctif. Pendant un arrêt autorisé
des écritures, l’inverse de 0033 peut être appliqué avec le code du
correctif en visant 0032. Il retire le nouveau droit et ses
attributions tout en conservant les demandes et le journal. Remettre
ensuite l’image C4-bis initiale. La procédure de restauration complète
remet la sauvegarde prémigration et l’image correspondante.

## Parcours de la recette humaine complémentaire

1. Sur ordinateur puis smartphone physique, ouvrir **Mes demandes**.
   Examiner une ligne fermée, une qualification datée et une ligne
   réservée. Déplier, modifier et replier deux lignes du même lot.
   Vérifier leur état préparé, le filtrage, le retrait d’une ligne et
   l’accès aux champs derrière la barre fixe. Refaire en clair et sombre.
2. Désactiver JavaScript. Déplier plusieurs lignes, saisir des dates,
   appliquer un filtre, provoquer une erreur puis la corriger. Déposer
   et vérifier le dossier dans l’historique.
3. Sur un dossier groupé, essayer les deux actions collectives et
   corriger un choix. Vérifier les motifs obligatoires, les compteurs
   et l’absence d’écriture avant confirmation. Corriger depuis l’aperçu,
   puis confirmer et contrôler la clôture.
4. Comparer un compte sans droit, un compte avec le droit direct seul,
   un compte via profil et les comptes à accès global. Vérifier le menu,
   un lien direct au journal, filtres, pagination, détails et l’absence
   d’accès à un dossier tiers. Retirer chaque source à son tour et
   vérifier le blocage après disparition de la dernière source effective.

## Limites

La revue Firefox simulée précède la recette humaine sur smartphone
physique. Sans JavaScript, **Filtrer les éléments** actualise le
récapitulatif de la préparation. R03 reste reporté à sexies et R10 après
v0.2. Le tag final et le commit du correctif restent réservés au
responsable.

## Inventaire du correctif

- **Sélection et décisions**. `app/planning/formulaires_profil.py`,
  `demandes_profil.py`, les gabarits `_formulaire_demande.html`,
  `_situation_selection_demande.html` et `_decision_demande.html`,
  ainsi que `demandes_groupees.js` et `profil.css`.
- **Journal et habilitations**. `catalogue_habilitations.py`,
  `journal_actions.py`, `navigation.py`, `fiches_agents.py`, `admin.py`
  et la migration `0033_consulter_journal_actions.py`.
- **Vérifications**. `test_correctif_c4bis.py`,
  `test_migration_journal_delegue.py` et
  `scripts/test_sauvegarde_c4bis_correctif.py`. Les tests historiques
  de catégories et de migration 0032 tiennent compte de la permission
  supplémentaire et rétablissent le schéma courant après leurs contrôles.
- **Documentation**. `CHANGELOG.md`, `docs/PASSATION_CODEX.md`,
  `docs/AUTORISATIONS.md`, `docs/MODELE_DONNEES.md`,
  `docs/PROFIL_PERSONNEL.md`, `docs/SAUVEGARDES.md`, ce rapport
  et ses dix captures. Le rapport et les captures C4-bis initiaux sont
  conservés.

### Inventaire cumulé pour le futur commit

L’inventaire regroupe C4-bis initiale, son correctif et leur clôture documentaire.
`M` indique un fichier déjà suivi et modifié. `+` indique un fichier
nouveau à inclure. Les cahiers des charges locaux sont ignorés par Git.

<details>
<summary>41 fichiers modifiés et 41 nouveaux fichiers, soit 82 fichiers</summary>

```text
M CHANGELOG.md
M app/planning/admin.py
M app/planning/catalogue_habilitations.py
M app/planning/demandes_profil.py
M app/planning/fiches_agents.py
M app/planning/formulaires_profil.py
M app/planning/journal_actions.py
M app/planning/models.py
M app/planning/navigation.py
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
+ app/planning/migrations/0033_consulter_journal_actions.py
+ app/planning/migrations/_declencheurs_demandes_0032.py
+ app/planning/static/planning/js/demandes_groupees.js
+ app/planning/templates/planning/_detail_demande.html
+ app/planning/templates/planning/_element_demande.html
+ app/planning/templates/planning/_situation_selection_demande.html
+ app/planning/templates/planning/confirmation_demande.html
+ app/planning/test_correctif_c4bis.py
+ app/planning/test_demandes_groupees.py
+ app/planning/test_migration_demandes_groupees.py
+ app/planning/test_migration_journal_delegue.py
+ docs/LIVRAISON_MISSION_04_QUINQUIES_C4BIS.md
+ docs/LIVRAISON_MISSION_04_QUINQUIES_C4BIS_CORRECTIF.md
+ docs/captures/mission-04-quinquies-c4bis-correctif/actions-collectives-1440-light.png
+ docs/captures/mission-04-quinquies-c4bis-correctif/actions-collectives-390-dark.png
+ docs/captures/mission-04-quinquies-c4bis-correctif/element-reserve-390-light.png
+ docs/captures/mission-04-quinquies-c4bis-correctif/journal-delegue-1440-dark.png
+ docs/captures/mission-04-quinquies-c4bis-correctif/journal-delegue-320-light.png
+ docs/captures/mission-04-quinquies-c4bis-correctif/liste-compacte-1440-light.png
+ docs/captures/mission-04-quinquies-c4bis-correctif/liste-compacte-320-dark.png
+ docs/captures/mission-04-quinquies-c4bis-correctif/liste-preparee-390-dark.png
+ docs/captures/mission-04-quinquies-c4bis-correctif/qualification-depliee-320-light.png
+ docs/captures/mission-04-quinquies-c4bis-correctif/secours-sans-js-320-dark.png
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
+ scripts/test_sauvegarde_c4bis_correctif.py
```

</details>

## Contrôle final

Le HEAD reste `6e61ccc21786012e82485fbcd163e0faf403e19c`, sur
`fonctionnalite/profils-agents`, quatre commits devant la référence locale
`origin`. Les travaux de C4-bis initiale et du correctif restent dans
l’arbre de travail. `git diff --check` est conforme. Les deux cahiers
des charges sont intacts et ignorés. Le premier conserve l’empreinte
`7ff72526a85396f9c754d3abd02120f30f08208310bce09b88416f7b6e7c43bd`.

| Référence locale contrôlée | SHA256 |
| --- | --- |
| Correctif actif et `latest` | `a6a337c33a5f5266a0461c1d01c42e3cb03049154671f14af3e13b769604156d` |
| C4-bis initiale | `b2775f0786c8fa9ee59f242a54c0f37f5eb10c80d3e0dbe45a01df2e5f334b7c` |
| C4-final | `a8cb018f6405faa77e0cfabb5164b034a385a40aa9f8099b4e3526ece4c4b123` |
| C3-final | `922a54326328be14d9e2c1bc6ee1426bb17dee705d139275079280f7727a886c` |

L’état de déploiement ci-dessus reprend les contrôles communiqués
par le responsable. Cette clôture a vérifié l’état de Git en lecture
seule. Aucune opération sur la recette active, les images ou les
sauvegardes n’a été effectuée pendant la clôture documentaire.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
