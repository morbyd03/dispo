# Sauvegarde et restauration

Les données de Dispo sont stockées dans une base SQLite
située dans un volume Docker persistant.

## Prérequis

Les scripts de maintenance nécessitent :

- Docker et Docker Compose.
- Python 3 avec le module sqlite3 sur l'hôte.
- Les commandes flock, mktemp, stat et ln.
- Un dossier de sauvegarde privé sur un système de fichiers
  prenant en charge les liens physiques.

## Effectuer une sauvegarde

Depuis le répertoire du projet :

    ./scripts/backup.sh

Les sauvegardes sont enregistrées dans le dossier backups/.

Un autre emplacement peut être défini avec la variable
DISPO_BACKUP_DIR.

Le dossier de sauvegarde doit avoir les permissions 700.

Les fichiers de sauvegarde sont créés avec les permissions 600.

La sauvegarde utilise l'API native de SQLite et peut être
réalisée sans interrompre l'application.

Chaque sauvegarde possède un nom unique.

L'intégrité SQLite et les relations entre les tables
sont vérifiées avant publication du fichier.

## Sauvegardes automatiques

Exemple de tâche cron quotidienne à 3 heures :

    0 3 * * * /opt/dispo/scripts/backup.sh

Adapter le chemin au répertoire réel de l'installation.

Si un nom de projet Docker Compose spécifique est utilisé,
définir également COMPOSE_PROJECT_NAME.

Les scripts ne suppriment pas automatiquement les anciennes
sauvegardes. Prévoir une politique de conservation adaptée.

## Restauration

Sélectionner une sauvegarde :

    ls -lh backups/

Lancer la restauration :

    ./scripts/restore.sh backups/dispo_DATE_SUFFIXE.sqlite3

Le script effectue les opérations suivantes :

1. Acquisition d'un verrou exclusif.
2. Copie et validation de la sauvegarde sélectionnée.
3. Demande de confirmation explicite.
4. Arrêt de Dispo.
5. Création d'une sauvegarde préventive.
6. Remplacement atomique du fichier SQLite.
7. Vérification de l'intégrité de la base.
8. Redémarrage de Dispo.

Les sauvegardes invalides sont refusées avant l'arrêt du service.

Prévoir une interruption temporaire de l'application.

## Gestion des erreurs

En cas d'échec après l'arrêt de Dispo, le script tente
automatiquement de redémarrer le service.

Ce redémarrage ne constitue pas un rollback automatique.

Consulter les messages d'erreur et les journaux :

    docker compose ps
    docker compose logs --tail=50 web

La sauvegarde préventive permet de retrouver l'état
de la base avant la restauration.

Si la base actuelle est corrompue, la sauvegarde préventive
peut échouer et nécessiter une intervention manuelle.

Une restauration entre versions différentes de Dispo
n'est pas garantie compatible.

Les sessions et les mots de passe enregistrés dans la
sauvegarde peuvent également être restaurés.

## Verrouillage

Les sauvegardes et restaurations utilisent un verrou
exclusif commun au répertoire d'installation.

Le fichier .dispo-maintenance.lock peut rester présent
après une opération. Ce comportement est normal.

Ne pas supprimer ce fichier pendant une opération.

Ce verrou ne protège pas contre les interventions Docker
manuelles ou les opérations lancées depuis un autre
répertoire d'installation.

## Éléments complémentaires à sauvegarder

La sauvegarde SQLite ne contient pas :

- Le fichier .env.
- La clé secrète Django.
- La configuration SMTP.
- Le logo personnalisé.
- La configuration du reverse proxy.

Ces éléments doivent être sauvegardés séparément,
dans un emplacement sécurisé.

## Confidentialité

Les sauvegardes contiennent des données personnelles
et opérationnelles.

Elles ne doivent jamais être publiées sur GitHub.

Restreindre les accès et conserver des copies chiffrées
sur un support indépendant du serveur.

Définir une durée de conservation adaptée aux besoins
et aux obligations applicables.

Tester régulièrement la restauration des sauvegardes.

## Imports d’agents et demandes de récupération en attente

La sauvegarde reconstruit sa copie privée après suppression des brouillons
d’import CSV et des demandes de récupération de compte, puis vérifie
l’absence de pages libres, l’intégrité et les relations. La base utilisée
par le service reste disponible. La reconstruction
nécessite de l’espace temporaire supplémentaire proportionnel à la taille
de la base.

La restauration assainit aussi la copie de travail d’une ancienne archive,
et renouvelle les générations de confirmation présentes avant de remplacer
la base. Les archives historiques restent intactes. Les données définitives
des agents, les journaux et les confirmations consommées restent sauvegardés.

La suppression logique dans la base active ne garantit pas l’effacement
physique des anciennes pages, journaux SQLite, instantanés du système de
fichiers, supports SSD ou copies déjà archivées. La reconstruction porte sur
le contenu du nouveau fichier publié. Restreindre les accès aux supports et
appliquer la politique de conservation de l’installation.
## Reçus et confirmations de disponibilités

À partir de la migration 0035, une sauvegarde emporte les disponibilités,
leurs reçus durables, le journal et les attributions d’habilitation.
La restauration change l’époque des preuves de disponibilités sur la
copie de travail. Un reçu présent permet de retrouver son résultat
selon les droits actuels. Une preuve ouverte sans reçu dans la sauvegarde
ne peut plus déclencher d’écriture automatique. Vérifier le résultat
de toute opération incertaine postérieure à la sauvegarde avant de
préparer une nouvelle demande. La remise en service d’une image
antérieure nécessite une sauvegarde correspondant à son schéma.
[Recette B2/B3](LIVRAISON_MISSION_05_B2_B3.md)


## Sauvegarde couplée avec les photos de profil

Une archive complète associe une copie SQLite et le répertoire
`/data/photos-profils` du même instant. Le script de sauvegarde SQLite
continue de produire un fichier de base vérifié. Il faut prendre une
copie du répertoire des photos pour compléter ce fichier.

1. Suspendre les écritures, tâches de maintenance incluses, et arrêter le
   service du projet concerné. Dans un conteneur de maintenance du même
   projet, monter le volume de données et utiliser
   `scripts/_sqlite_maintenance.py` en mode `backup` comme dans
   `scripts/_backup_common.sh`. Valider le fichier SQLite publié.
2. Copier le répertoire `photos-profils` du même volume avant reprise des
   écritures. Conserver les noms et rassembler les deux copies sous le même
   identifiant de sauvegarde. Conserver un dossier vide si aucune photo
   n’a encore été enregistrée.
3. Pour restaurer, tester d’abord le couple de copies sur un volume isolé.
   Garder un couple préventif de la base et des photos actuelles. Arrêter le
   service et préparer les photos de l’archive dans le volume avec le compte
   de service et des droits privés. Valider leur déploiement avant de lancer
   `restore.sh` sur la base de la même archive, car ce script relance le
   service.
4. Contrôler plusieurs photos avec les comptes autorisés après redémarrage.
   Si la restauration échoue après remplacement des photos, suspendre les
   écritures avant de remettre en place le couple préventif correspondant.
5. Conserver les deux copies privées et chiffrées. Exclure les courriels
   fictifs de vérification des sauvegardes. La restauration renouvelle les
   générations de confirmation et invalide ainsi les preuves d’adresse
   sauvegardées. Une ancienne demande d’e-mail dont le contexte a changé
   doit être clôturée ou annulée et déposée à nouveau.

Une copie à froid du volume entier pendant que les écritures sont arrêtées
est également possible. L’assainissement de SQLite effectué par le script
reste préférable pour la copie de base utilisée en restauration.

## Transition des demandes C4 vers C4-bis

Avant d’appliquer la migration 0032, traiter ou faire annuler dans C4
toutes les demandes administratives en attente. Vérifier le résultat en
exécutant `python manage.py verifier_transition_c4bis` avec le code
C4-bis sur une copie de la base. Cette commande lit le nombre d’attentes
sans modifier les dossiers. La migration vérifie de nouveau dans la
base à migrer et s’arrête si une attente subsiste. Les vérifications
personnelles d’adresse e-mail suivent leur cycle habituel.

Prendre une sauvegarde cohérente de la base et des photos après cette
vérification, avant la migration. Pour revenir à C4-final, restaurer la
sauvegarde antérieure à C4-bis avec l’image correspondante. Conserver
aussi une sauvegarde de la base C4-bis avant un éventuel retour. Les
dossiers créés après la transition restent dans cette sauvegarde C4-bis.


## Correctif de recette C4-bis

La migration 0033 ajoute uniquement la permission de lecture du journal.
Prendre une sauvegarde de la base et des photos avant de déployer le
correctif. Pour revenir à l’image C4-bis initiale avec le schéma 0032,
arrêter les écritures et conserver d’abord une sauvegarde du correctif.
Un retour ciblé de 0033 à 0032 retire le droit du journal et ses
attributions. Les dossiers et événements sont conservés. Une
restauration de la sauvegarde prémigration remet l’intégralité de
l’état sauvegardé, y compris les permissions de cette date.


### Contrôles de sauvegarde sur la recette locale C4-bis

Le responsable a vérifié la base SQLite, l’archive des photos et les
empreintes SHA256 dans les sauvegardes avant 0032 et avant 0033.
Les migrations ont été répétées sur des copies des bases. Ces
sauvegardes n’ont pas été restaurées sur l’instance active.
[Emplacements et contrôles](LIVRAISON_MISSION_04_QUINQUIES_C4BIS_CORRECTIF.md#migration-0033-et-déploiement-local)
