# Rapport de livraison de la mission 04 quinquies A

Branche `fonctionnalite/profils-agents`, référence `b685518`, migration 0028.

## Analyse et architecture retenue

L’analyse de la migration 0027, des services et des tests a relevé trois
couplages. `auth.change_user` contrôlait à la fois la fiche agent,
l’assistance et certaines décisions de demande. La cible privilégiée
était bloquée même pour des modifications opérationnelles. L’ancienne
confirmation de droits signait l’état initial mais laissait le contenu
du choix dans le POST final. Le cahier des charges du lot A remplace
ces règles de la passation et des anciens guides.

Le catalogue identifie les permissions par code et type de contenu Django.
Les groupes portent la composition et les attributions, et
`user_permissions` porte les droits individuels. Une fiche métier par groupe
ajoute nom, description, archivage et révision. Le groupe réservé porte
uniquement le statut administrateur Dispo. Les nouveaux droits enregistrés
dans le catalogue sont automatiquement inclus dans ce statut.

La transaction SQLite `IMMEDIATE` déjà configurée acquiert le verrou
d’écriture avant la lecture des états. Elle sérialise la vérification du
dernier administrateur, la consommation d’un brouillon et les écritures.
Les prévisualisations d’habilitations utilisent le même code d’application
dans un point de sauvegarde annulé. Seul le brouillon est conservé.
À la confirmation, l’identifiant est lié à l’auteur et à 30 minutes de
validité. L’empreinte couvre l’état de sécurité, le catalogue concerné
et les titulaires. Les opérations et le journal réussissent ou échouent
ensemble.

## Fichiers et services principaux

| Domaine | Fichiers |
| --- | --- |
| Catalogue et vérification des droits | `catalogue_habilitations.py`, `autorisations.py`, `context_processors.py` |
| Profils, attributions, provenance et confirmations | `models.py`, `services/droits.py`, `habilitations.py` et leurs gabarits |
| Planning collectif | `views.py` et le menu limitent l’accès au profil opérationnel ou à un statut administrateur |
| Fiches et opérations métier | `gestion_agents.py`, `services/agents.py`, `services/fonctions*.py`, `services/competences.py`, `services/qualifications_collectives.py` |
| Demandes | `demandes_profil.py`, `services/demandes_profil.py` et `profil.py` |
| Sécurité des comptes | `admin.py`, `services/mots_de_passe.py`, `recuperation_compte.py`, `securite_vues.py`, `securite_sessions.py`, `services/securite.py` |
| CSV | `services/import_agents.py`, `services/imports_temporaires.py`, `services/export_agents.py` et `import_export_agents.py` |
| Migration et exploitation | `0028_habilitations_dispo.py`, commandes d’initialisation, d’inventaire et de récupération, purge et sauvegarde SQLite |

Les seuls éléments d’interface ajoutés sont le centre d’habilitations, les
formulaires, l’affichage de la provenance et les aperçus associés. Les
parcours et menus existants sont adaptés au catalogue.

## Catalogue final

Le catalogue comporte 24 habilitations. Les deux lectures sont distinctes.
Les quatre familles de demandes exigent en plus les droits nécessaires à
l’application de l’opération. Le guide indique les 24 codes stables, leur
domaine, leur libellé et leurs prérequis détaillés. [Catalogue](AUTORISATIONS.md#catalogue-du-lot-a)

| Domaine | Habilitations |
| --- | --- |
| Personnel | Consulter les fiches, créer, modifier les informations administratives, activer ou désactiver |
| Fonctions | Attribuer et retirer |
| Qualifications | Consulter le contexte opérationnel, attribuer, modifier les dates et retirer |
| Demandes | Traiter identité, grade, fonctions et qualifications |
| Assistance | Envoyer activation, envoyer récupération, définir un mot de passe, révoquer les sessions |
| CSV | Importer et exporter séparément |
| Référentiels | Administrer les grades, fonctions, qualifications et statuts de disponibilité |

## Décisions prises sans validation fonctionnelle préalable

- Une lecture limitée aux informations opérationnelles de qualification
  reprend l’accès historique des délégués. Les coordonnées privées de la
  fiche administrative exigent l’autre droit de lecture. Les deux
  habilitations de lecture seules conservent la politique de session ordinaire.
- Les administrateurs Dispo peuvent gérer le statut de comptes opérationnels
  protégés sous réserve du dernier administrateur. Les délégataires du
  changement de statut interviennent sur les comptes ordinaires.
- Le mot de passe d’un compte protégé passe par la récupération personnelle
  ou, si l’adresse est inaccessible, la procédure technique interactive.
  La commande exceptionnelle rétablit l’adresse officielle ou définit un
  mot de passe provisoire. Elle révoque les accès et journalise l’intervention.
- Un profil supprimable est archivé et sans titulaire. Un administrateur
  Dispo historique sans fiche peut rester administrateur. Toute nouvelle
  attribution du statut passe par une fiche d’agent.

## Migration et droits repris

La migration crée les trois profils initiaux sans les attribuer, reconduit
le statut Administrateurs Dispo et conserve les permissions métier
historiques de qualifications, directes ou issues de groupes. La reprise
des droits de lecture limités et de traitement de demandes de qualifications
conserve les parcours correspondants. Un groupe mêlant délégations métier
et permissions techniques voit sa partie fonctionnelle isolée dans un profil
d’habilitations. Les permissions ambiguës des autres groupes restent des
données techniques. `inventorier_habilitations_dispo` les affiche sans
identifier les titulaires. La composition historique du groupe réservé
est journalisée avant sa conversion.

Les relations historiques des agents, qualifications, fonctions, demandes,
photos et disponibilités restent utilisables. Les sessions anciennes
dont la version existe en base et les brouillons de l’ancien régime sont
invalidés à la mise à niveau. Les neuf déclencheurs et l’index unique
d’e-mail sont préservés. Un retour opérationnel à 0027 se fait par
restauration de la sauvegarde d’avant migration, base et photos associées.
Une migration descendante seule ne rétablit pas les compositions historiques.

## Validations de la livraison initiale

Image isolée `dispo-local-web:mission-04-quinquies-a`,
`sha256:ff43d721c8f9677de2458e09c986e16d1052a2b5adb8d78ff9a456861beeb793`.
Les suites Docker utilisent Python 3.13.18, Django 5.2.19, un conteneur
sans réseau et un répertoire `/data` jetable.

| Vérification | Résultat |
| --- | --- |
| Django, configuration standard | 872 réussis sur 902, 30 ignorés, aucun échec ni erreur (47,069 s) |
| Django, SQLite sur fichier | 901 réussis sur 902, seul le diagnostic historique est ignoré, aucun échec ni erreur (69,039 s) |
| Suites JavaScript | 9 réussis sur 9 |
| Copie et restauration SQLite | 2 réussis sur 2, dont la purge des brouillons et la conservation des marqueurs |
| Base neuve et mise à niveau 0027 → 0028 | Migrations validées, neuf déclencheurs et index d’e-mail conservés |
| Contrôles de livraison | Collecte statique, contrôles Django, cohérence des migrations et `git diff --check` validés |

La mise à niveau a aussi été reproduite sur une base 0027 créée
indépendamment avec des profils, des fonctions, une qualification
archivée attribuée, une demande, une photo référencée et une
disponibilité fictifs. L’essai a comparé les définitions SQL exactes des
protections avant et après ainsi que la provenance des autorisations,
la version de sécurité et les permissions techniques historiques.
L’inventaire réel des anciennes permissions sera à contrôler sur une copie
autorisée lors de la recette humaine.

L’ancien format de confirmation des droits a été remplacé dans les tests
par les scénarios du lot A. Les refus techniques, le CSRF, la
journalisation transactionnelle, les changements concurrents, le rejeu
et le dernier administrateur sont exercés.

## Limites et risques résiduels

- L’administration fonctionnelle repose sur des personnes de confiance.
  La politique retenue et le risque associé au retrait temporaire des droits
  sont décrits dans le correctif ci-dessous.
- La garantie du dernier administrateur couvre les écritures prises en
  charge par les interfaces et services. Une intervention directe via
  SQL ou le shell relève de l’exploitation et doit respecter les mêmes
  invariants. Une requête déjà passée par ses contrôles peut se terminer.
- La préparation d’un lien ne communique aucun jeton. L’envoi a lieu après
  la transaction. Un incident SMTP après la réservation du quota consomme
  le quota et impose une nouvelle tentative selon la politique existante.
- Les attributions collectives du lot A portent sur les profils ordinaires.
  Le statut administrateur et l’activation ou désactivation sont traités
  sur la fiche d’un compte à la fois.
- Les qualifications historiques restent nécessaires aux calculs existants.
  Le test historique des diagnostics reste suspendu. La recette tactile
  sur smartphone physique, le courrier réel et le proxy de recette
  demandent une validation humaine.

## Parcours de recette humaine

Utiliser l’image `dispo-local-web:mission-04-quinquies-a-final` sur une instance
indépendante avec base et photos jetables, courriels console et données
fictives. Préparer un superutilisateur technique, deux administrateurs
opérationnels, un référent, un délégué aux qualifications et deux agents
ordinaires. Prévoir deux navigateurs ou des profils de navigateur distincts.

1. Vérifier la connexion, les disponibilités et **Mon profil** d’un agent
   ordinaire sans groupe. Vérifier que les URL des habilitations, de
   l’export et de Django Admin restent protégées.
2. Créer un profil personnalisé, l’attribuer à deux agents, puis donner
   individuellement à l’un des agents le même droit. Modifier le profil.
   Examiner l’aperçu des gains, pertes et droits conservés, puis vérifier
   que seul l’agent qui perd un droit est déconnecté. Retirer le profil,
   l’archiver, le réactiver et essayer sa suppression.
3. Depuis deux onglets ou comptes, préparer une modification et changer
   les titulaires avant confirmation. Réessayer l’ancienne confirmation.
   Vérifier le refus du rejeu après une confirmation réussie.
4. Essayer de désactiver le dernier administrateur et de lui retirer son
   statut. Effectuer un transfert de responsabilité en attribuant
   d’abord le statut au successeur, puis retirer le statut précédent.
5. Modifier une fonction, une qualification et une information sur une
   fiche privilégiée. Tester l’accord supplémentaire pour ses propres
   qualifications et la trace correspondante dans Django Admin.
   Tester le refus de traiter sa propre demande et le traitement d’une
   demande d’un autre administrateur avec les droits nécessaires.
6. Séparer import et export entre deux délégués. Dans un import,
   tenter un changement dépourvu de l’habilitation correspondante.
   Vérifier que le lot n’écrit rien. Refaire avec les habilitations
   requises et vérifier aperçus, colonnes et données exportées.
7. Depuis le référent, confirmer un lien, définir un mot de passe et
   révoquer les sessions d’un compte ordinaire. Vérifier la protection
   tant que des droits sensibles sont effectifs. Retirer ces droits puis
   vérifier le retour à la politique ordinaire. Redonner un droit sensible
   après avoir défini le mot de passe et vérifier l’obligation de changement
   personnel à la connexion. Tester la demande d’adresse d’un compte
   ordinaire dont le mot de passe a été défini par un tiers.
8. Sur ordinateur et smartphone, vérifier l’aperçu des profils partagés,
   les formulaires longs, le clavier et les thèmes. Vérifier séparément
   la procédure technique sur une adresse fictive inaccessible.

## Correctif avant recette

### Politique retenue

L’assistance peut définir le mot de passe d’un compte ordinaire ou de
lecture seule. La protection est calculée selon les habilitations sensibles
effectives et le statut du compte. Elle est levée quand le compte redevient
ordinaire. Les habilitations sensibles d’un compte désactivé sont prises en
compte pour sa protection. Sa réactivation reste possible.

Lorsque le mot de passe actuel a été défini par un tiers, un gain de droit
sensible révoque les accès et impose un changement personnel. Les services
qui chargent un auteur des opérations métier relisent l’obligation. Le
changement personnel ou la récupération par lien efface l’indicateur. Les
imports restent limités aux opérations prévues dans leur format. Les comptes techniques, les
confirmations à usage unique et le dernier administrateur conservent
leurs protections. La récupération technique exceptionnelle reste disponible.

La migration 0028 a été ajustée avant recette. Elle ajoute le champ
`mot_de_passe_administre` à `SecuriteCompte` et garde le mécanisme de
changement obligatoire existant. Les migrations 0001 à 0027 sont intactes.
Pour des comptes historiques, l’absence d’historique des changements
personnels peut déclencher une demande de changement supplémentaire au
prochain gain sensible ou à la réactivation. Les bases fictives ayant
déjà appliqué la première 0028 doivent être recréées ou repartir de 0027.

### Requêtes avant et après

Les mesures ont été effectuées localement avec Python 3.14.10, Django
5.2.19, le client Django et
`CaptureQueriesContext` sur deux bases SQLite fictives avec le même jeu
de rôles. À chaque taille, un administrateur et un agent ordinaire étaient
présents. Les 13 ou 98 autres agents partageaient un profil qualifications,
dont un délégué disposait aussi de la lecture administrative et de la
révocation des sessions. Les pages avaient été chargées une première fois.
Les mesures incluent l’authentification, les gabarits et le compteur.
La colonne habilitations détaille le sous-ensemble SQL qui touche les
tables de groupes et de permissions Django. Les durées sont des passages
unitaires et varient avec la charge et la machine.

| Parcours | 15 agents total avant → après | 100 agents total avant → après | 100 agents habilitations avant → après | 100 agents durée avant → après |
| --- | ---: | ---: | ---: | ---: |
| Accueil ordinaire | 15 → 9 | 15 → 9 | 7 → 2 | 4,5 → 3,1 ms |
| Mon profil ordinaire | 23 → 10 | 23 → 10 | 14 → 2 | 8,3 → 4,4 ms |
| Mon profil délégué | 24 → 11 | 24 → 11 | 14 → 2 | 9,7 → 5,4 ms |
| Liste des agents | 30 → 12 | 30 → 12 | 19 → 2 | 25,4 → 20,8 ms |
| Matrice des qualifications | 34 → 14 | 34 → 14 | 21 → 2 | 89,3 → 78,3 ms |
| Centre des habilitations | 16 → 9 | 16 → 9 | 8 → 2 | 8,4 → 6,3 ms |
| Fiche agent, administrateur | 77 → 13 | 77 → 13 | 63 → 4 | 27,9 → 7,4 ms |
| Fiche agent, référent | 53 → 13 | 53 → 13 | 42 → 4 | 20,6 → 6,8 ms |
| Demandes à traiter | 18 → 9 | 18 → 9 | 10 → 2 | 10,7 → 7,5 ms |
| Aperçu de l’archivage d’un profil partagé | 366 → 41 | 2 491 → 41 | 1 096 → 19 | 479,4 → 18,2 ms |
| Aperçu du retrait collectif d’un profil | 550 → 34 | 3 950 → 34 | 1 971 → 13 | 851,2 → 17,5 ms |

Les répétitions étaient réparties entre le contrôle de session, les vues,
les formulaires, la navigation et le calcul des demandes. Un seul chargement
est partagé par requête GET, associé au compte et effectué avant le contrôle
de version de la session. Les vérifications d’écriture continuent de
relire les droits dans la transaction. Les attributions directes et de
groupe sont chargées en deux requêtes pour les comptes concernés. Les
aperçus collectifs calculent leurs empreintes et conséquences en bloc,
puis rejouent les droits après l’écriture provisoire. Les révocations et
les entrées de journal collectives sont enregistrées par lots. Les tests
sur 15 et 100 agents bornent la croissance SQL et vérifient la fraîcheur
après révocation, la concurrence et l’annulation transactionnelle.

### Validation du correctif

Image `dispo-local-web:mission-04-quinquies-a-correctif`,
`sha256:adc5227e5febf1a6b70470f7c9d3a2bc9039746ff26595509a6aa4721752a542`.
Les suites Docker ont tourné hors réseau, avec des données fictives et un
répertoire `/data` jetable, sous Python 3.13.18 et Django 5.2.19.

| Vérification | Résultat |
| --- | --- |
| Django standard | 879 réussis sur 909, 30 ignorés (47,191 s) |
| Django sur fichier SQLite | 908 réussis sur 909, 1 ignoré (68,896 s) |
| JavaScript | 9 réussis sur 9 |
| Sauvegarde et restauration | 2 réussis sur 2 |
| Base neuve et mise à niveau 0027 → 0028 | Validées, avec les neuf déclencheurs et l’index unique d’e-mail conservés |
| Contrôles de livraison | Contrôles Django, collecte statique, cohérence des migrations et `git diff --check` réussis |

Les deux suites Django totalisent zéro échec et zéro erreur. Les 29 tests
nécessitant SQLite sur fichier, dont les tests de concurrence, ont réussi.
Le test historique des diagnostics reste ignoré sur les deux configurations.
La mise à niveau sur une base 0027 indépendante a comparé les définitions
des protections SQL et vérifié les relations métier et la provenance des
droits après la migration.

### Limites et validation humaine

- Un administrateur malveillant peut retirer les droits d’un compte,
  intervenir sur son authentification puis les rétablir. Le changement
  obligatoire ne prouve pas l’identité de la personne qui le réalise.
  Cette limite est assumée. Le journal conserve les auteurs des opérations.
- Les limites SQL mesurées concernent les parcours et tailles ci-dessus.
  Le nombre de cellules à rendre continue d’affecter le temps des matrices.
- La recette humaine vérifiera l’assistance sur un compte de lecture seule,
  le retour à la politique ordinaire après retrait, le changement obligatoire
  après réattribution, la réactivation et la modification d’adresse. Le
  contrôle visuel sur smartphone et le courriel réel restent à réaliser.

## Dernier complément avant recette

### Changement d’adresse

`services/verification_email.py` réutilise les preuves signées des
demandes de profil, leurs quotas d’envoi et l’index d’unicité des demandes
ouvertes. À la préparation, le service contrôle le mot de passe et
l’unicité de la nouvelle adresse. La confirmation recontrôle le compte,
le contexte de sécurité et l’adresse, puis enregistre le changement,
consomme le code et révoque les accès dans la même transaction. L’ancienne
adresse reçoit une alerte informative après le commit. Les vues et
formulaires du profil portent le parcours. La liste, les compteurs et
les décisions administratives ne traitent plus les changements d’adresse.

La migration 0028 conserve le schéma historique des demandes et ferme
les demandes d’adresse ouvertes en 0027. Elle efface les preuves encore
stockées, explique comment recommencer et conserve les états et décisions
déjà clos. Les migrations 0001 à 0027 sont intactes. Pour une base fictive
ayant appliqué une variante antérieure de 0028, recréer la base ou repartir
d’une sauvegarde 0027.

### Récupération sans SMTP

La commande `reparer_compte_dispo` propose le mode `mot-de-passe` en plus
du mode `email` historique. Elle authentifie l’auteur technique, exige la
saisie exacte du compte cible et valide le mot de passe avec Django.
Ce dernier est saisi avec confirmation dans le terminal, puis stocké sous
forme hachée. Le changement obligatoire réutilise l’état de sécurité
existant. La récupération et ses révocations sont journalisées dans la
transaction, avec le mode utilisé. Le compte conserve son statut, son
adresse et ses données métier. Un compte opérationnel désactivé doit
être réactivé séparément pour permettre sa connexion.
[Modes opératoires](SECURITE_COMPTES.md#récupération-technique-exceptionnelle)

### Validation du complément

Image isolée `dispo-local-web:mission-04-quinquies-a-final`,
`sha256:8349ca3d23c296e8c4de556247394955083ea723cae072e89bbbc70c8e5658ba`.
Les suites Docker ont utilisé Python 3.13.18, Django 5.2.19, un conteneur
sans réseau et un répertoire `/data` jetable.

| Vérification | Résultat |
| --- | --- |
| Django standard | 891 réussis sur 922, 31 ignorés (53,100 s) |
| Django sur fichier SQLite | 921 réussis sur 922, 1 ignoré (75,604 s) |
| JavaScript | 9 réussis sur 9 |
| Sauvegarde et restauration | 2 réussis sur 2 |
| Migrations | Base neuve et mise à niveau 0027 → 0028 validées. Les neuf déclencheurs et l’index unique des e-mails sont conservés. |
| Contrôles de livraison | Contrôles Django, collecte statique, cohérence des migrations et `git diff --check` réussis |

Aucun échec ni erreur dans les suites. Les 30 tests supplémentaires qui
nécessitent SQLite sur fichier réussissent, dont la concurrence entre
deux agents vérifiant la même adresse. Seul le diagnostic historique est
ignoré sur fichier. Les tests de budget SQL du correctif restent au vert.
La migration a aussi été exécutée sur une base 0027 indépendante et
fictive avec des demandes d’adresse ouvertes et closes. L’adresse
officielle, l’historique et les définitions SQL ont été vérifiés.

### Points de recette humaine et limites

- Sur une base fictive, changer l’adresse d’un agent ordinaire puis du
  dernier administrateur actif. Vérifier la connexion avec l’ancienne
  adresse avant validation et avec la nouvelle après validation.
- Contrôler le refus des codes invalides, expirés et rejoués, la fermeture
  des autres sessions, puis simuler l’échec de la notification. Le
  changement personnel exige la disponibilité du courriel vers la
  nouvelle boîte. La notification à l’ancienne boîte reste informative.
- La fenêtre de 30 minutes commence à la confirmation du mot de passe.
  Les renvois conservent cette échéance. Vérifier l’ergonomie de ces messages
  et la visibilité du motif des anciennes demandes sur smartphone.
- Couper SMTP sur l’instance fictive, utiliser le mot de passe de secours
  sur un administrateur, puis vérifier le changement obligatoire, la
  révocation et les habilitations conservées. Confirmer l’identité du
  titulaire hors application et convenir du canal sûr de transmission.
- Valider les courriels réels en recette. Les validations automatisées
  utilisent des transports simulés et contrôlent l’indépendance du mode
  de secours par rapport à SMTP. Le mot de passe provisoire demeure
  utilisable jusqu’au changement imposé ou à une nouvelle intervention.

## Lots suivants

- **Lot B**. Référentiel des catégories de qualifications et ajout explicite
  de son habilitation lorsque le module existe.
- **Lot C**. Fiche unifiée, matrice des habilitations, harmonisation des
  matrices, association facultative profils/fonctions et point des demandes.

La recette active et ses données ont été préservées. La branche est restée
à `b685518`, sans commit, push ni merge. Morbox est resté hors intervention.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.
