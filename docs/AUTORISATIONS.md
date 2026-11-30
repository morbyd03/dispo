# Autorisations de Dispo

## Principes

Les autorisations sont independantes des grades,
des fonctions et des qualifications operationnelles.

Les services metier controlent les droits de leur auteur.
Les interfaces transmettent l'identifiant issu de la
session authentifiee, jamais celui fourni par un formulaire.

Les controles des services ne reposent pas uniquement
sur la visibilite des boutons dans les interfaces.

## Agent

- Gestion de ses propres disponibilites.
- Consultation du planning collectif.
- Consultation de ses informations personnelles.
- Changement de son mot de passe.
- Déconnexion de toutes ses sessions depuis son profil.
- Aucune administration des autres comptes.

Un profil operationnel est necessaire pour declarer
des disponibilites.

## Administrateur Dispo

L'administration fonctionnelle repose sur le groupe
Administrateurs Dispo et les permissions correspondantes.

Ce groupe dispose des permissions suivantes :

- auth.view_user
- auth.add_user
- auth.change_user
- planning.view_competenceagent
- planning.add_competenceagent
- planning.change_competenceagent
- planning.delete_competenceagent
- planning.view_statutdisponibilite
- planning.add_statutdisponibilite
- planning.change_statutdisponibilite
- planning.delete_statutdisponibilite
- planning.view_grade, planning.add_grade, planning.change_grade, planning.delete_grade
- planning.view_fonctionagent, planning.add_fonctionagent, planning.change_fonctionagent, planning.delete_fonctionagent
- planning.view_competence, planning.add_competence, planning.change_competence, planning.delete_competence

Les administrateurs peuvent consulter, creer et modifier
les agents ordinaires, gerer leur statut et transmettre
des liens d'activation ou de reinitialisation.
Ils peuvent définir le mot de passe d’un agent ordinaire et exiger
son changement à la prochaine connexion. L’opération est journalisée
et révoque les sessions et anciens liens du compte cible.

Ils peuvent gerer les qualifications selon leurs droits.

Ils ne peuvent pas modifier leurs propres droits,
administrer les comptes techniques ou administrer
les comptes privilegies.

La commande initialiser_dispo maintient la composition
exacte des permissions du groupe reserve.

Pour chaque référentiel, la consultation exige la permission `view`. La création,
les modifications (dont archivage et réactivation) et la suppression
exigent en plus leur permission respective. Les services contrôlent
l’appartenance au groupe ou la qualité de superutilisateur actif.
La délégation individuelle des qualifications n’ouvre aucun accès au
catalogue. Django Admin affiche les référentiels en lecture seule. Une
fonction opérationnelle attribuée à un agent ne lui donne aucun droit dans diSPo.

## Superutilisateur

- Administration generale de Dispo.
- Gestion des agents disposant de droits administratifs.
- Attribution et retrait des droits administratifs.
- Attribution et retrait des delegations.
- Import et export des agents par les services metier.
- Rattachement des profils aux comptes existants.
- Administration technique Django si le compte est
  egalement actif et staff.

Les restrictions relatives a l'auto-administration
et aux comptes techniques restent applicables dans
les services fonctionnels.

## Delegation des qualifications

Les permissions suivantes peuvent etre accordees
individuellement, sans appartenance au groupe
Administrateurs Dispo :

- planning.add_competenceagent
- planning.change_competenceagent
- planning.delete_competenceagent

Une delegation permet d'acceder a la gestion des
qualifications sans autoriser la modification generale
des informations administratives des agents.

Un validateur ne peut pas modifier ses propres
qualifications.

Les comptes techniques sont proteges.
La gestion des qualifications des comptes privilegies
necessite un superutilisateur.

## Protection des comptes

Un compte est considere comme privilegie s'il dispose :

- Du statut superutilisateur.
- Du statut staff.
- D'une appartenance a un groupe.
- De permissions individuelles.

Les services agents exigent un auteur actif et identifie.

Les comptes staff et superutilisateurs sont exclus
des operations fonctionnelles de gestion des agents.

Un changement de mot de passe obligatoire limite le compte aux parcours
de changement, de récupération et de déconnexion. Les autorisations
ordinaires s’appliquent de nouveau après un changement valide.

## Modification des droits

L'interface de modification des droits est reservee
aux superutilisateurs.

Elle permet de modifier :

- L'appartenance au groupe Administrateurs Dispo.
- Les trois permissions individuelles delegables.

Les autres groupes et permissions sont conserves.

Une confirmation signee, valable 30 minutes, associe
l'auteur, le profil concerne et l'etat initial des droits.

Le service refuse une confirmation invalide, expiree
ou correspondant a un etat devenu obsolete.

Cette confirmation n'est pas un jeton a usage unique.
Les droits obtenus par d'autres groupes ne sont pas
automatiquement retires.

## Journalisation

Les operations suivantes sont journalisees :

- Creation d'un agent.
- Modification de son profil.
- Rattachement d'un profil.
- Activation et desactivation.
- Modification des droits.
- Attribution, modification et retrait des qualifications.
- Import des agents.

Les modifications sans changement effectif ne generent
pas de journal de modification correspondant.

Les operations transactionnelles et leurs journaux
sont annules ensemble en cas d'echec.

## Etat implementation

Les services metier et les interfaces individuelles
de gestion des agents, qualifications et droits sont
implementes et testes.

Le profil personnel et la gestion des disponibilites
utilisent le nouveau modele ProfilAgent.

Les services d'import et d'export sont implementes.
Leurs interfaces web exigent un superutilisateur actif. Le même contrôle
est effectué par les services au moment de l’opération.

La [matrice des qualifications](QUALIFICATIONS_COLLECTIVES.md) réutilise
les mêmes permissions pour chaque opération et chaque agent du lot.
À la confirmation, le service relit les droits, compare l’état des cellules
et vérifie la version de sécurité et la révision du compte suivie par
les déclencheurs SQLite. Une opération interdite bloque le lot entier.

Le planning mensuel reste à implémenter.

Voir SECURITE_COMPTES.md pour la gestion des sessions,
des mots de passe et des revocations.

## Profil personnel et décisions

Un compte authentifié avec profil opérationnel peut éditer son téléphone et
sa photo. La photo est lisible par le titulaire et, depuis la fiche
administrative, par un administrateur autorisé à modifier ce compte.
L’identité, le grade et les fonctions se valident par un administrateur Dispo
ayant `auth.change_user`. Cette permission, avec le rôle administratif,
donne également accès à la matrice des fonctions. Les trois permissions de
qualification restent appliquées par opération. Le renouvellement et la
correction utilisent `planning.change_competenceagent`.

Les restrictions sur les comptes techniques et les comptes privilégiés
s’appliquent aux validations comme aux attributions existantes.
L’auto-validation est interdite. Les comptes staff et superutilisateurs
restent exclus de la gestion fonctionnelle des cibles. Un administrateur
opérationnel hors de ces catégories dépose une demande personnelle comme
les autres agents. Seul un autre superutilisateur peut traiter cette demande
si le compte du demandeur est privilégié.

Les droits dictent la liste, le détail, le compteur du menu et la décision.
Le compteur porte sur les demandes en attente des comptes actifs dont le
profil est toujours rattaché. Les demandes d’un compte désactivé restent
consultables et clôturables par un responsable habilité.
[Profil et demandes](PROFIL_PERSONNEL.md)
