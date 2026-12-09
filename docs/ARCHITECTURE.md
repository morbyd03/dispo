# Architecture de Dispo

## Principes directeurs

- Stabilité avant rapidité de développement.
- Simplicité avant complexité technique.
- Séparation des responsabilités.
- Normalisation des données relationnelles.
- Référentiels configurables.
- Intégrité des données garantie par la base.
- Permissions indépendantes des fonctions opérationnelles.
- Migrations sans perte de données.
- Tests automatisés adaptés à chaque domaine.

## Domaines fonctionnels

- Comptes et authentification.
- Agents, grades et fonctions.
- Compétences et qualifications.
- Disponibilités.
- Couverture opérationnelle.
- Communications internes.
- Logistique et inventaires.
- Pharmacie.

## Organisation technique

Dispo privilégie une architecture monolithique modulaire.

Les domaines métier sont séparés dans le code, tout en
partageant une application et une base relationnelle.

Les interfaces utilisent des services métier dédiés.

L’annuaire et les fiches utilisent le périmètre de consultation défini
dans `planning.autorisations`. La fiche et **Mon profil** partagent un
gabarit, des composants et les présentations des qualifications et des
habilitations. Les formulaires individuels réutilisent les services
d’identité, d’attribution et de confirmation. Les onglets et accordéons
affichent un seul jeu de champs dans le navigateur. Les formulaires
personnels et les anciennes routes adressant le profil de l’auteur
utilisent les mêmes services et retournent vers `/profil/`. La cible
et les habilitations effectives déterminent les opérations accessibles.

Le fragment d’annuaire et la page complète utilisent une même sélection
SQL autorisée. La requête partielle indique `X-Dispo-Resultats: 1`. Les
deux variantes utilisent `Vary: X-Dispo-Resultats` et les en-têtes
interdisant la mise en cache. Le navigateur temporise la recherche et
ignore les réponses des requêtes annulées.

Gunicorn 23 utilise un worker gthread avec quatre threads HTTP. Django
ouvre ses connexions SQLite dans le thread propriétaire et les ferme à
la fin de la requête selon sa configuration par défaut. Les écritures
continuent de se sérialiser avec les transactions SQLite `IMMEDIATE` et
un délai d’attente de verrou de 20 secondes. Le superviseur maintient
purges et courriels dans des processus distincts. La configuration et
ses limites de charge sont détaillées dans le guide.
[Configuration](CONFIGURATION.md#serveur-http)

Les calculs de couverture ne modifient pas les référentiels
et ne déterminent pas la structure des agents.

## Fondations des interfaces

Les gabarits diSPo partagent la feuille `planning/css/theme.css`, le
thème par appareil et les ressources tierces locales. Les classes des
listes et formulaires existants s’appuient sur les mêmes primitives.
Les pages de gestion denses conservent leurs conteneurs à défilement
interne. [Conventions de réutilisation et recette C1](LIVRAISON_MISSION_04_SEXIES_C1.md)

Les composants C3 réutilisent les formulaires et URL Django pour les
panneaux, les confirmations et la consultation dynamique. Les matrices
réorganisent leurs cellules sans intervenir dans les lots métier.
La préférence d’ordre appartient au compte et à la matrice. Une
révision compare les écritures concurrentes. Le thème et le menu
latéral restent propres à l’appareil.
[Composants et contrats C3](LIVRAISON_MISSION_04_SEXIES_C3.md)

Les parcours publics d’accès et de récupération partagent
`registration/base_compte.html`. Les champs Django des pages de
compte, des référentiels et du CSV utilisent les composants C3.
Le journal garde un seul rendu de ses événements, présenté en
tableau sur ordinateur et en cartes sur mobile. Les aperçus F3
restent des pages dédiées avec les formulaires de confirmation
des vues existantes.
[Inventaire et réutilisation en sexies D](LIVRAISON_MISSION_04_SEXIES_D.md)

## Configuration

Les référentiels et les futures règles de couverture
doivent être configurables sans modification du code source.

Les contraintes de sécurité et d'intégrité restent imposées
par l'application.

## Stratégie de refonte

La version v0.1.0 reste la référence stable en production.

Les anciens traitements de couverture seront temporairement
neutralisés durant la construction du nouveau socle.

Le code historique et les tests restent accessibles dans Git.

Aucune version intermédiaire incomplète ne sera déployée
en production.

## Ordre de développement

1. Structure et intégrité des données.
2. Référentiels et importation.
3. Gestion des agents et des compétences.
4. Authentification et sécurité.
5. Gestion des disponibilités.
6. Règles et calculs de couverture.
7. Validation complète et mise en production.
