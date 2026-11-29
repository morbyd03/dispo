# Passation du développement vers Codex

Date : 28 novembre 2026.

## État du projet

- Version en développement : v0.2.0.
- Branche : fonctionnalite/profils-agents.
- Dernière version stable : v0.1.0.
- Objectif de mise en service réelle : début janvier 2027.
- Les données actuellement utilisées sont des données de test.
- Aucun déploiement de cette branche en production.

## Validation de référence

Dernière suite globale, étape 1213 :

- 738 tests recensés.
- 734 tests réussis.
- 4 tests ignorés.
- Aucun échec.
- Aucune erreur.
- Durée : 101,935 secondes.
- Code de retour : 0.

Les tests ignorés concernent notamment les diagnostics
historiques de couverture et les tests nécessitant une
configuration SQLite de concurrence spécifique.

Les tests de concurrence exécutés séparément lors des
étapes précédentes devront être relancés.

## Dernier chantier réalisé

Import et export CSV des agents :

- Import avec adresse e-mail obligatoire.
- Aucune génération automatique d'adresse e-mail.
- Conservation des matricules et de leurs zéros initiaux.
- Export de consultation et export de réimportation.
- Prévisualisation détaillée des modifications.
- Traduction des identifiants techniques en libellés.
- Stockage temporaire réservé au superutilisateur concerné.
- Durée de confirmation limitée à 30 minutes.
- Confirmation transactionnelle.
- Protection contre le rejeu.
- Confirmation spécifique des retraits de qualifications.
- Annulation explicite.
- Commande Django de purge des imports temporaires.
- Bilans prévisionnel et définitif harmonisés.
- Interfaces HTTP réservées aux superutilisateurs.
- Protection CSRF et absence de cache HTTP.
- Migration 0019 validée sur une base de test.

Tests dédiés :

- 247 tests du chantier import/export réussis.
- 24 tests HTTP d'import réussis.

Ces tests sont inclus dans la suite globale.

## Travaux restant sur le chantier import/export

- Automatiser la purge des imports temporaires.
- Tester les confirmations réellement concurrentes.
- Vérifier la concurrence entre préparation, confirmation,
  annulation et purge.
- Garantir la cohérence des référentiels entre la
  prévisualisation et la confirmation.
- Vérifier les conséquences des changements de droits
  et des révocations de comptes.
- Renforcer les limites de téléversement côté serveur.
- Vérifier la confidentialité des données dans les
  journaux et les rapports d'erreur.
- Traiter la conservation des données temporaires dans
  les sauvegardes et les fichiers SQLite.
- Effectuer la validation visuelle sur PC et mobile.
- Compléter les tests HTTP des scénarios complexes.
- Envisager la centralisation des messages Django.
- Étudier la prise en charge directe des fichiers XLSX.

Un export CSV ne constitue pas une sauvegarde complète.

## Prochains chantiers fonctionnels

- Gestion collective des qualifications.
- Connexion par adresse e-mail ou matricule.
- Protection contre les tentatives de connexion répétées.
- Planning mensuel.
- Confirmation des disponibilités déclarées.
- Distinction entre indisponibilité et absence de réponse.
- Moteur générique de couverture opérationnelle.
- Interface de configuration des règles de couverture.
- Périodes de surveillance entièrement configurables.
- Préparation des prévisions mensuelles pour NEXSIS.

## Principes fonctionnels impératifs

Dispo doit rester générique et configurable.

Ne jamais imposer dans le moteur métier :

- Des codes de compétences propres à un SDIS.
- Une doctrine opérationnelle particulière.
- Des horaires fixes de surveillance.
- Des effectifs minimaux prédéfinis.
- Des règles de couverture obligatoires.
- Des types de véhicules propres à une organisation.

Les règles historiques SSUAP et INC servent de référence
de test, mais ne doivent pas devenir des règles imposées.

En l'absence de règle de couverture active, le planning
affiche les disponibilités sans évaluation de couverture.

Les exemples discutés avec le responsable du projet
ne constituent pas des paramètres obligatoires.

## Nouvelle organisation du développement

Décision du responsable du projet :

Codex sera installé sur son PC, et non sur Morbox.

Le développement doit être effectué dans un environnement
local indépendant utilisant des données fictives.

Conserver l'architecture Django, SQLite et Docker.

GitHub reste le référentiel central du projet.

Morbox reste réservé à l'hébergement des versions validées.

Aucun accès SSH à Morbox ne sera nécessaire pour Codex.

Ne pas transférer les secrets, les bases de production,
les identifiants SMTP ou les clés SSH du serveur.

## Autonomie attendue de Codex

Dans l'environnement de développement local :

- Analyser les sources existantes.
- Développer les fonctionnalités demandées.
- Créer et exécuter les tests.
- Corriger les erreurs constatées.
- Vérifier les migrations.
- Maintenir la documentation.
- Préparer des commits cohérents.

Une validation humaine reste nécessaire avant :

- Un push vers GitHub.
- Une fusion de branche.
- Une publication de version.
- Une modification importante de l'architecture.
- Une suppression irréversible de données.
- Un déploiement en préproduction ou en production.

Ne jamais neutraliser un test pour masquer une anomalie.
Ne jamais considérer un test ignoré comme réussi.

## Documentation à consulter

- README.md
- CONTRIBUTING.md
- SECURITY.md
- CHANGELOG.md
- docs/VISION.md
- docs/STRATEGIE_DEVELOPPEMENT.md
- docs/ARCHITECTURE.md
- docs/MODELE_DONNEES.md
- docs/AUTORISATIONS.md
- docs/SECURITE_COMPTES.md
- docs/IMPORT_EXPORT_AGENTS.md
- docs/CONFIGURATION.md
- docs/INSTALLATION.md
- docs/SAUVEGARDES.md
- docs/REVERSE_PROXY.md

La présente passation constitue un point de reprise,
et non une nouvelle spécification exhaustive.

Les décisions fonctionnelles détaillées restent à
consolider dans la documentation du projet.

## Reprise après la pause

1. Examiner l'environnement du PC.
2. Installer et configurer Codex.
3. Récupérer la branche de développement.
4. Préparer un environnement Docker local isolé.
5. Rédiger les instructions permanentes AGENTS.md.
6. Reproduire la suite globale de référence.
7. Terminer les travaux ouverts du chantier import/export.
8. Poursuivre la feuille de route v0.2.0.

## Collaboration

Projet développé avec la collaboration de ChatGPT (OpenAI).
La contribution de Codex sera également documentée.

## Configuration locale réalisée le 28 novembre 2026

Environnement AsthePC :

- Fedora Linux 44 KDE Plasma.
- AMD Ryzen 7 9800X3D.
- 32 Go de mémoire vive.
- Docker 29.10.0.
- Docker Compose 5.8.0.
- Codex CLI 0.172.0.
- Authentification Codex avec ChatGPT.
- Authentification GitHub via GitHub CLI et HTTPS.
- Dépôt local : ~/Projets/dispo.
- Projet Docker : dispo-local.
- Image Docker : dispo-local-web.
- Application : http://localhost:18000.
- Base de données locale indépendante.
- Superutilisateur local créé.
- Connexion à Dispo vérifiée.
- SELinux actif en mode Enforcing.
- Configuration privée ignorée par Git.

### Validation locale

Suite globale reproduite au commit 6f7c52b :

- 738 tests recensés.
- 734 réussis.
- 4 ignorés.
- Aucun échec ni erreur.
- Durée : 24,655 secondes.
- Code de retour : 0.

### Configuration Codex

Instructions permanentes : AGENTS.md.

Configuration utilisateur dans ~/.codex/config.toml :

    approval_policy = "on-request"
    sandbox_mode = "workspace-write"

    [sandbox_workspace_write]
    network_access = false

Contrôles réalisés :

- Lecture du projet autorisée.
- Écriture dans le projet autorisée.
- Écriture dans le dossier personnel hors projet bloquée.
- Connexion au socket Docker principal bloquée.
- Premier essai Codex en lecture seule réussi.
- Compréhension des instructions de passation vérifiée.

Ces contrôles ne constituent pas un audit exhaustif
de l'isolation du sandbox.

Les commandes Docker nécessitant une sortie du sandbox
doivent rester soumises à une approbation ponctuelle.
Ne pas accorder une autorisation Docker permanente.

WinBoat utilise le même démon Docker et doit être préservé.

### Point d'arrêt de la configuration

Aucun développement fonctionnel commencé avec Codex.

Le prochain chantier devra faire l'objet d'une demande
explicite du responsable du projet.

Priorité proposée : terminer les travaux ouverts du
chantier import/export avant les nouvelles fonctionnalités.

Aucune modification de Morbox.

## Reprise de la mission 01

Les travaux de finalisation de l’import/export, leurs règles de sécurité
et le parcours de recette PC/mobile sont décrits dans
[Import et export des agents](IMPORT_EXPORT_AGENTS.md). Les listes d’étapes
et bilans précédents décrivent le point de départ historique. La validation
visuelle et la décision de publication appartiennent au responsable du projet.

## Cloture de la mission Codex 01 — 29 novembre 2026

Finalisation et securisation du module import/export CSV.

Validation :

- 772 tests recenses.
- 759 reussis dans la suite globale.
- 12 tests ignores reussis separement sur SQLite sur disque.
- Un test historique de couverture reste suspendu.
- Aucun echec ni erreur.
- Migration 0020 appliquee sur la recette locale.
- Recette fonctionnelle PC et responsive validee.
- Purge automatique observee en fonctionnement.

Limites et travaux reportes :

- Recette derriere un proxy Traefik reel.
- Verification des protections du routeur de preproduction.
- Validation sur smartphone physique.
- Maintenance des declencheurs lors des futures migrations.
- Ergonomie mobile de la gestion administrative des agents.

Decision du responsable du projet :

La priorite est donnee aux fonctionnalites operationnelles.
L'ergonomie mobile des interfaces administratives reste
secondaire et ne bloque pas la version v0.2.0.

Prochain chantier : gestion collective des qualifications.


## Mission Codex 02 — Gestion collective des qualifications

La [matrice et le parcours de recette](QUALIFICATIONS_COLLECTIVES.md)
décrivent les opérations prévues. La migration 0021 crée une table distincte
pour les prévisualisations de qualifications. Un brouillon par auteur
contient les identifiants de la sélection, les dates proposées, l’empreinte
de l’état initial et l’échéance. La préparation d’un nouveau brouillon purge
les brouillons expirés. Les modèles d’import CSV restent séparés.

Validation sur l’image isolée `dispo-local-web:mission-02` :

- 95 tests ciblés réussis.
- 799 tests recensés dans la suite globale, dont 783 réussis et 16 ignorés.
- 15 tests réussis séparément sur SQLite sur disque.
- Un test historique de couverture reste suspendu.
- Aucun échec ni erreur dans la validation finale.
- Migration 0021 appliquée sur la base jetable. Contrôles Django et
  cohérence des migrations vérifiés.

La recette visuelle sur PC et smartphone reste à effectuer.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Mission Codex 02 bis — Matrice interactive

Le responsable du projet a validé sur la recette locale l’attribution
collective de la mission 02 et la migration 0021. La mission 02 bis ajoute
les modifications de cellule, les actions collectives alimentant le même
lot et la reprise depuis la prévisualisation. Le [guide et le parcours de
recette](QUALIFICATIONS_COLLECTIVES.md) décrivent les interactions et la
purge des brouillons expirés par la commande périodique existante.

Validation dans l’image isolée `dispo-local-web:mission-02-bis` avec une
base jetable.

- 158 tests Django ciblés réussis.
- 811 tests recensés dans la suite globale, dont 794 réussis et 17 ignorés.
- 16 tests réussis séparément sur SQLite sur disque.
- Un test historique de couverture reste suspendu.
- 4 tests JavaScript réussis avec Node et un DOM simulé.
- Aucun échec ni erreur dans la validation finale.
- La migration 0021 suffit. Les contrôles Django et la cohérence des
  migrations sont vérifiés.

La recette visuelle et tactile de la mission 02 bis reste à effectuer.
Le conteneur de recette et sa base ont été préservés. Les modifications
des deux missions sont encore dans l’arbre de travail.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Mission Codex 02 ter — Ergonomie et harmonisation graphique

La liste des agents affiche les actions dans son en-tête et propose le
tri directement depuis ses cinq colonnes triables. Le sens s’inverse au
clic suivant sur la même colonne. Le tri reste validé côté serveur et les
filtres sont conservés.

La liste, la matrice et la prévisualisation partagent les styles des
formulaires, boutons et tableaux. La matrice utilise un panneau collectif
repliable et un bouton de cellule qui couvre sa surface, avec un calendrier
indépendant. La barre de validation est sous la zone défilante. L’aperçu
regroupe les compteurs et les confirmations et met en évidence les retraits.
Les formulaires serveur permettent toujours l’action collective sans
JavaScript.

Validation dans `dispo-local-web:mission-02-ter`, hors réseau et sur une
base jetable.

- 122 tests Django ciblés réussis.
- 813 tests recensés dans la suite globale, dont 796 réussis et 17 ignorés.
- Seize tests ignorés en configuration standard réussis séparément sur
  SQLite sur disque. Le test historique de couverture reste suspendu.
- Six tests JavaScript réussis avec Node et un DOM simulé.
- Aucun échec ni erreur. Contrôles Django, cohérence des migrations et
  `git diff --check` vérifiés. La migration 0021 suffit.

Les trois écrans ont été contrôlés dans Firefox sur des pages rendues
avec des données fictives, à 1 440 × 900 et 390 × 844, dans les deux
thèmes. Les contrôles couvrent la surface cliquable des cellules, le
calendrier indépendant, la conservation du lot au repli, le défilement
de la matrice, l’accès au clavier et les confirmations de l’aperçu.

Le [guide de recette](QUALIFICATIONS_COLLECTIVES.md) décrit le parcours
de bout en bout à valider par le responsable, y compris sur appareil
tactile. Le conteneur de recette et sa base ont été préservés. Les trois
missions sont encore dans l’arbre de travail.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Recette humaine des missions 02, 02 bis et 02 ter

Date : 29 novembre 2026.

Validations effectuees sur AsthePC :

- Migration 0021 appliquee.
- Demarrage et controles Django reussis.
- Gestion des agents et tri par en-tetes valides.
- Matrice interactive fonctionnellement satisfaisante.
- Presentation de la previsualisation validee.
- Attribution collective validee.
- Enregistrement d'un lot mixte valide.
- Modification des dates de validite validee.
- Retrait de qualification valide.
- Detection des conflits entre deux onglets validee.
- Absence d'enregistrement partiel du lot en conflit.
- Six tests JavaScript reproduits localement.
- Execution de la commande periodique de purge observee.

Validations complementaires :

- Annulation de la previsualisation validee.
- Protection contre l'abandon involontaire du lot validee.
- Actions collectives depuis le panneau repliable validees.

La recette fonctionnelle sur PC est validee par le
responsable du projet.

Travaux restant a verifier ou reportes :

- Recette sur appareil tactile physique.
- Recette generale avant la mise en service.
- Amelioration esthetique des symboles de la matrice
  apres la version v0.2.0.

La priorite reste le developpement fonctionnel.

La feuille de route actualisee reste disponible sur
la branche fonctionnalite/pwa.

Travaux realises avec la collaboration de ChatGPT
(OpenAI) et Codex.
