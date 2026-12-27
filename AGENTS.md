# Instructions permanentes pour Codex — Dispo

## Mission

Dispo est une application de gestion des disponibilités
et d'anticipation collective pour les centres de secours.

Devise : Déclarer simplement, anticiper collectivement.

Le responsable du projet définit les besoins fonctionnels,
les orientations et les validations de versions.

Codex assure la réalisation technique des tâches confiées.
Il ne doit pas inventer de nouvelles exigences métier.

Communiquer en français.
Conserver les conventions de nommage du projet.

## Prise de connaissance

Avant tout nouveau chantier, consulter les documents
pertinents parmi :

- README.md
- CONTRIBUTING.md
- SECURITY.md
- CHANGELOG.md
- ROADMAP.md
- docs/VISION.md
- docs/STRATEGIE_DEVELOPPEMENT.md
- docs/ARCHITECTURE.md
- docs/MODELE_DONNEES.md
- docs/AUTORISATIONS.md
- docs/SECURITE_COMPTES.md
- docs/IMPORT_EXPORT_AGENTS.md
- docs/PASSATION_CODEX.md

Lire les sources et les tests avant de modifier le code.

En cas de contradiction entre la documentation et les
sources, signaler le problème et vérifier les décisions
fonctionnelles avant de choisir une solution.

## Architecture technique

- Monolithe Django modulaire.
- Python 3.14 dans Docker.
- Django et dépendances selon requirements.lock.
- SQLite.
- Gunicorn et WhiteNoise.
- Interface web responsive.
- Priorité aux solutions simples et maintenables.
- Ne pas introduire de nouvelle infrastructure sans accord.

## Ergonomie et interfaces

Avant toute intervention concernant une interface, lire les
[conventions ergonomiques](docs/design/mission-04-sexies-b/CONVENTIONS.md)
et les [références opérationnelles](docs/design/mission-04-sexies-b/REFERENCES_OPERATIONNELLES.md).
Consulter aussi la [galerie B08](docs/design/mission-04-sexies-b/index.html)
pour les composants et parcours concernés. La direction P2/C2 et les
décisions B-R01 à B-R10 s’appliquent aux futures missions. Seul un
nouvel arbitrage explicite du responsable peut les faire évoluer.

- Réutiliser systématiquement les composants communs et maintenir
  la cohérence graphique entre les fonctionnalités.
- Concevoir chaque interface en responsive dès le début. L’ergonomie
  mobile est obligatoire. Sur ordinateur, exploiter la surface hors
  navigation. Réserver les plafonds de largeur aux parcours qui
  demandent une lecture ou une saisie ciblée.
- Distinguer les interfaces opérationnelles des interfaces administratives.
  Sur les écrans opérationnels, montrer d’abord les informations utiles,
  permettre d’agir directement sur les données et rendre les commandes
  secondaires accessibles à la demande.
- Suivre la navigation mobile cible **Accueil, Planning, Mes dispos,
  Couverture, Menu**. N’afficher dans la navigation réelle que les
  rubriques implémentées et accessibles selon les habilitations effectives.
- Une instance représente un seul centre de secours.
- La PWA et les notifications push sont obligatoires pour la v0.2.
- Intégrer la recette ergonomique sur ordinateur et smartphone dans
  chaque chantier d’interface. Mettre à jour les conventions après
  chaque nouvel arbitrage ergonomique validé.

## Bibliothèque commune et réutilisation

diSPo dispose d’une bibliothèque graphique et fonctionnelle commune,
unique, documentée et évolutive. Principe validé par le pilotage :
[Architecture](docs/ARCHITECTURE.md#bibliothèque-commune-et-réutilisation).

- Réutiliser en priorité les fondations, composants, gabarits et
  services existants : réutiliser avant de créer, étendre avant de
  dupliquer.
- Différencier uniquement lorsque le besoin métier le justifie.
- Mutualiser progressivement les fonctionnalités réellement communes.
- Préserver les particularités métier et les habilitations spécifiques
  de chaque module.
- Vérifier les composants existants avant toute création.
- Documenter les nouveaux composants réutilisables.
- Vérifier leurs consommateurs existants lors d’une évolution.
- Maintenir la cohérence graphique et ergonomique entre tous les
  modules, sur PC et smartphone.
- Éviter la généralisation prématurée et la surarchitecture.

## Principes fonctionnels

Dispo doit être générique et configurable.

Ne jamais imposer dans le moteur métier :

- Des compétences propres à un SDIS.
- Des règles opérationnelles particulières.
- Des horaires fixes de surveillance.
- Des effectifs minimaux prédéfinis.
- Des véhicules ou équipages imposés.
- Des tests de couverture obligatoires.

Les compétences, périodes, seuils et règles de couverture
doivent provenir de la configuration de l'installation.

Les exemples métier ne constituent pas des valeurs imposées.

Sans règle active, afficher les disponibilités sans
évaluation de couverture.

Distinguer une absence de déclaration d'une indisponibilité.

Ne jamais transformer Dispo en système de déclenchement
opérationnel des secours.

Les prévisions destinées à NEXSIS doivent faciliter
le travail du responsable, sans intégration non autorisée.

## Gestion des agents

- Matricules conservés comme chaînes de caractères.
- Préserver les zéros initiaux.
- Adresses e-mail obligatoires et uniques.
- Aucune génération automatique d'adresse e-mail.
- Les changements d'adresse e-mail suivent une procédure
  distincte des imports.
- Ne jamais écraser les mots de passe ou les droits
  administratifs par import.
- Ne jamais supprimer les agents absents d'un fichier.
- Confirmer explicitement les retraits de qualifications.
- Utiliser exclusivement des données fictives en développement.

## Sécurité applicative

- Appliquer le principe du moindre privilège.
- Centraliser les contrôles d'autorisation.
- Vérifier les droits côté serveur.
- Ne jamais se fier uniquement aux restrictions visuelles.
- Protéger les opérations sensibles contre le CSRF.
- Utiliser des transactions pour les écritures liées.
- Contrôler les conflits et les modifications concurrentes.
- Journaliser les opérations administratives pertinentes.
- Protéger les données personnelles et les secrets.
- Ne pas affaiblir les protections pour faire passer un test.

Ne jamais consulter ou divulguer les secrets des autres
applications, les clés SSH ou les jetons d'authentification.

Ne jamais afficher le contenu complet du fichier .env.

Le dépôt est public. Appliquer les
[règles des documents destinés au dépôt public](CONTRIBUTING.md#documents-destinés-au-dépôt-public)
à tout fichier suivi, capture et message de commit : aucune adresse du
réseau local, aucun détail d’infrastructure d’hébergement, aucun chemin
personnel, aucun emplacement ni nom précis de sauvegarde. Numéros fictifs
dans les plages Arcep réservées à la fiction.

## Environnement de développement

Le développement est effectué sur AsthePC, poste de référence.
Un autre poste suit la procédure de changement de poste de
[CONTRIBUTING.md](CONTRIBUTING.md#branches-et-synchronisation).

- Répertoire : ~/Projets/dispo
- Projet Docker : dispo-local
- Image Docker : dispo-local-web
- Adresse locale : http://localhost:18000
- Configuration privée : .env
- Surcharge locale : docker-compose.override.yml
- SELinux reste actif.
- Les courriels sont simulés dans la console.

Morbox est réservé à l'hébergement des versions validées.

Interdiction de se connecter à Morbox ou de modifier
ses services.

## Autonomie

Après attribution explicite d'une tâche, Codex peut :

- Analyser les fichiers du projet.
- Modifier le code nécessaire à la tâche.
- Créer ou renforcer les tests.
- Corriger les anomalies rencontrées.
- Mettre à jour la documentation.
- Préparer les migrations.
- Préparer des commits cohérents.

Ne pas demander une validation pour chaque modification
ordinaire comprise dans une tâche autorisée.

Demander une validation humaine avant :

- Une modification importante de l'architecture.
- Une décision fonctionnelle non spécifiée.
- Une suppression irréversible.
- Une opération Docker nécessitant une sortie du sandbox.
- Une installation système.
- Un commit Git.
- Un push Git.
- Une fusion de branche.
- Une publication de version.
- Un déploiement.

Ne jamais utiliser sudo.
Ne jamais désactiver le sandbox.
Ne jamais désactiver SELinux.

Ne jamais demander une autorisation permanente et générique
pour Docker, Git, SSH ou les interpréteurs de commandes.

## Docker

Le démon Docker du PC est partagé avec d'autres applications.

Toute commande Docker doit être limitée au projet Dispo
et soumise aux restrictions effectives de l'environnement.

Ne jamais utiliser :

- docker system prune
- docker volume prune
- docker image prune
- docker network prune
- docker compose down -v sans accord spécifique
- Un conteneur privilégié
- Un montage du socket Docker dans un conteneur

Ne pas modifier les configurations globales de Docker.

## Tests

Consulter la [passation Codex](docs/PASSATION_CODEX.md) et les rapports
de livraison concernés pour les résultats, commandes et jeux de test
de référence.

Commande de construction :

    docker compose -p dispo-local build --quiet

Commande de validation globale :

    docker run --rm \
        --network none \
        --tmpfs /data:rw,mode=1777 \
        -e DJANGO_SECRET_KEY=cle-fictive-reservee-aux-tests-dispo \
        -e DISPO_DOMAIN=localhost \
        --entrypoint sh \
        dispo-local-web \
        -c 'python manage.py collectstatic --noinput --verbosity 0 && python manage.py test planning --verbosity 1 --failfast'

Ces commandes nécessitent une autorisation Docker adaptée.

Exécuter les tests ciblés pendant le développement et la suite globale
applicative avant de clôturer un chantier qui modifie l’application.
Pour un chantier documentaire ou isolé, vérifier le périmètre du diff
et tester les livrables concernés.

Méthode de validation des missions (décisions du 27/12/2026,
généralisée à toutes les missions) :

- Privilégier les tests automatisés ciblés pendant le développement,
  avec des contrôles visuels automatisés sur ordinateur et smartphone
  émulé pour les interfaces.
- Fournir les captures pertinentes de l’interface réellement intégrée,
  dans les deux thèmes si pertinent, pour une revue visuelle rapide.
- Ne pas multiplier les recettes humaines intermédiaires ni préparer
  d’instance de recette intermédiaire.
- Regrouper les observations ergonomiques mineures pour l’harmonisation
  finale.
- Corriger immédiatement les anomalies bloquantes, les anomalies métier
  et celles qui pourraient compromettre les étapes suivantes.
- Réserver les suites globales et la recette humaine complète à la
  clôture de la mission (lot E : recette commune à EB, EC et ED au
  début de EE, puis corrections et harmonisation finale).
- Ne demander une recette physique intermédiaire que pour un risque
  concret, non couvert par les tests automatisés et conditionnant la
  suite du développement, en le justifiant.
- Maintenir les points de contrôle Git (commit et push sur
  autorisation) et la traçabilité documentaire existants.

Ne jamais supprimer, ignorer ou assouplir un test dans
le seul but de masquer une anomalie.

Distinguer les tests réussis, ignorés et non exécutés.

Vérifier `git diff --check` et `git diff --cached --check` avant chaque commit.

## Git

Dépôt : https://github.com/morbyd03/dispo

- Préserver l'historique existant.
- Commits cohérents et rédigés en français.
- Aucun secret dans les fichiers suivis.
- Ne pas écraser les modifications du responsable du projet.
- Aucun push automatique.
- Aucun force-push.
- Aucune fusion automatique.
- Respecter la licence AGPL-3.0.

Méthode de branches et de synchronisation :
[CONTRIBUTING.md](CONTRIBUTING.md#branches-et-synchronisation).

- Travailler sur `developpement`, ou sur `fonctionnalite/<lot>` si le
  chantier le justifie. `main` reçoit uniquement les versions stables.
- Au début de chaque séance : `git status`, `git fetch origin`, puis
  `git pull --ff-only` sur la branche de travail.
- Committer aux points de stabilité validés. Proposer un push explicite
  de la branche en fin de séance et avant un changement de poste.
- Pousser uniquement une branche nommée, jamais `--all` ni `--mirror`,
  ni une référence privée (`refs/sauvegardes/…`).
- Pas de squash systématique : préserver la traçabilité des commits.
- Développements parallèles : se coordonner avant de modifier le socle
  commun ou d’ajouter une migration.

Mentionner la collaboration de ChatGPT (OpenAI) et Codex
dans la documentation et les descriptions de contribution.

## Fin de tâche

Présenter :

- Les fonctionnalités réalisées.
- Les fichiers principaux modifiés.
- Les tests exécutés et leurs résultats.
- Les décisions prises.
- Les limites et anomalies restantes.
- Les opérations nécessitant une validation humaine.

Mettre à jour la documentation concernée.

Ne pas commencer spontanément le chantier suivant.

## État du projet

Consulter la [passation Codex](docs/PASSATION_CODEX.md), la
[feuille de route](ROADMAP.md) et les rapports de livraison pour l’état
de référence, les jalons et les validations restantes.

Commencer un nouveau chantier uniquement sur demande explicite
du responsable du projet.
