# Feuille de route de Dispo

Dispo — Déclarer simplement, anticiper collectivement.

Les orientations du projet évoluent selon les besoins
opérationnels et les retours des utilisateurs.

## v0.1.0 — Socle initial

Statut : terminée et déployée en production.

- [x] Gestion individuelle des disponibilités.
- [x] Planning collectif hebdomadaire.
- [x] Analyse initiale de la couverture SSUAP et incendie.
- [x] Gestion des agents et des qualifications.
- [x] Activation et réinitialisation des comptes.
- [x] Installation autonome avec Docker Compose.
- [x] Sauvegarde et restauration.
- [x] Documentation et tests automatisés.
- [x] Environnement de préproduction.

## v0.2.0 — Mise en service réelle

Objectif : début janvier 2027.

Les éléments cochés correspondent aux développements
réalisés, sans préjuger de leur validation finale
en préproduction.

### Gestion des agents

- [x] Catalogue des grades et abréviations.
- [x] Fiches agents enrichies.
- [x] Gestion des droits et délégations.
- [x] Gestion individuelle des qualifications.
- [x] Documentation du format CSV.
- [x] Import et export des agents et qualifications.
- [x] Prévisualisation et confirmation des imports.
- [x] Sécurisation des imports et exports.
- [x] Désactivation et révocation des accès.
- [x] Journalisation des opérations sensibles.
- [ ] Gestion collective des qualifications.
- [ ] Tri, recherche et filtrage des agents.
- [ ] Connexion par e-mail ou matricule.
- [ ] Limitation des tentatives de connexion.
- [ ] Activation des comptes en masse.
- [ ] Authentification renforcée des administrateurs.
- [ ] Annuaire accessible aux agents connectés.
- [ ] Modification sécurisée des coordonnées.

### Disponibilités et anticipation

- [x] Déclaration individuelle des disponibilités.
- [x] Planning collectif hebdomadaire.
- [ ] Finalisation de la modification depuis le planning.
- [ ] Copie de journées depuis le planning.
- [ ] Types de disponibilités configurables.
- [ ] Planning collectif mensuel.
- [ ] Horizon de prévision glissant à un mois.
- [ ] Confirmation individuelle des déclarations.
- [ ] Suivi administratif des déclarations manquantes.

### Couverture opérationnelle

- [ ] Moteur générique de calcul de couverture.
- [ ] Règles de couverture configurables.
- [ ] Compétences et effectifs requis configurables.
- [ ] Périodes de surveillance configurables.
- [ ] Marges de couverture configurables.
- [ ] Indicateurs de couverture insuffisante,
      fragile, satisfaisante et non évaluée.

Aucune doctrine opérationnelle ne doit être imposée
dans le code.

En l'absence de règle active, Dispo affiche les
disponibilités sans évaluation de couverture.

Une couverture satisfaisante ne dispense jamais
un agent de renseigner ses disponibilités.

### Application mobile PWA

- [x] Nouvelle identité graphique diSPo.
- [x] Manifest dynamique.
- [x] Icônes et variantes graphiques.
- [x] Service Worker.
- [x] Page générique hors connexion.
- [x] Tests automatisés des fondations PWA.
- [ ] Installation validée sur Android et iOS.
- [ ] Connexion persistante, sécurisée et révocable.
- [ ] Guide d'installation pour les agents.
- [ ] Validation derrière HTTPS et Traefik.

La PWA constitue la solution mobile principale
et durable de Dispo.

### Centre de notifications

- [ ] Catalogue configurable de thèmes.
- [ ] Création manuelle de notifications.
- [ ] Sélection des destinataires.
- [ ] Envoi réservé aux utilisateurs habilités.
- [ ] Historique individuel des notifications.
- [ ] Distinction entre messages lus et non lus.
- [ ] Notifications Web Push.
- [ ] Gestion des abonnements et permissions.
- [ ] Journalisation des envois.

Exemples de thèmes : disponibilités, véhicules,
caserne, pharmacie, manœuvres et information générale.

Le service de notifications doit être réutilisable
par les futurs modules et automatismes.

Les notifications ne constituent pas un système
de déclenchement opérationnel des secours.

### Validation avant mise en service

- [ ] Tests automatisés complets.
- [ ] Recette fonctionnelle.
- [ ] Validation de la sécurité.
- [ ] Validation en préproduction.
- [ ] Documentation utilisateur.
- [ ] Validation des conditions d'hébergement
      et de protection des données.
- [ ] Publication et déploiement.

## Évolutions prioritaires après la mise en service

Les versions suivantes seront définies selon les
retours des agents et des responsables du centre.

### Vie du centre

Priorité élevée.

- [ ] Manœuvres.
- [ ] Réunions.
- [ ] Événements.
- [ ] Inscriptions et réponses des agents.
- [ ] Suivi des participations.

### Modèles personnels de disponibilités

Priorité élevée, intégration possible dès la v0.2.0
si elle ne retarde pas la mise en service.

- [ ] Modèles journaliers personnels.
- [ ] Modèles hebdomadaires personnels.
- [ ] Application à des journées ou semaines choisies.
- [ ] Enregistrement d'une période comme modèle.
- [ ] Prévisualisation et gestion des conflits.
- [ ] Copie de semaines complètes.

Les modèles sont appliqués volontairement par l'agent.
Ils ne constituent pas des déclarations récurrentes
automatiques.

### Notifications automatisées et communications

- [ ] Identification des besoins de renfort.
- [ ] Demandes de renfort et réponses.
- [ ] Rappels configurables.
- [ ] Relances individuelles ciblées.
- [ ] Accusés de lecture explicites.

Les relances doivent encourager la participation
sans culpabiliser les agents.

### Véhicules, matériels et inventaires

Priorité élevée.

- [ ] Gestion des véhicules.
- [ ] Gestion des lots et matériels.
- [ ] Inventaires des véhicules.
- [ ] Suivi des matériels manquants.

### Stocks et pharmacie

Priorité élevée.

- [ ] Gestion des stocks.
- [ ] Gestion de la pharmacie.
- [ ] Suivi des dates de péremption.
- [ ] Alertes et besoins de réapprovisionnement.

## Réserve de fonctionnalités

L'ordre de développement sera décidé selon
les besoins exprimés après la mise en service.

- Consultation hors connexion sécurisée.
- Disponibilités récurrentes et exceptions.
- Vérifications périodiques.
- Signalement et suivi des anomalies.
- Logistique et maintenance.
- Import direct XLSX.
- Représentations graphiques des galons.
- Statistiques prévisionnelles.
- Suivi des échéances des qualifications.
- Authentification à deux facteurs des agents.

La consultation hors connexion devra afficher
un avertissement et la dernière synchronisation.

Les écritures hors connexion restent hors périmètre,
mais pourront être étudiées pour les inventaires
et la gestion des matériels.

## Préparation NEXSIS

Chantier secondaire.

- [ ] Interface de préparation du report.
- [ ] Filtres par période et par agent.
- [ ] Export des créneaux prévisionnels.
- [ ] Suivi des disponibilités déjà reportées.
- [ ] Détection des modifications et suppressions.
- [ ] Historique des modifications.

Interface réservée aux utilisateurs habilités :
chefs de garde, gestionnaires PO et chefs de centre.

Les habilitations doivent rester configurables.

Dispo ne remplace pas NEXSIS.
Le report manuel reste le fonctionnement de référence.

## Architecture et interopérabilité

Dispo repose sur une architecture Django modulaire
séparant interfaces, services métier et modèles.

Les services métier doivent rester indépendants
de leur mode d'exposition.

Des routes API seront développées progressivement
lorsqu'elles apportent un bénéfice concret.

Une API REST complète ou des applications natives
ne constituent pas des prérequis.

Le développement natif sera étudié uniquement
si une limitation concrète de la PWA le justifie.

## Principes de développement

Chaque évolution significative suit un cycle comprenant :

1. Définition du besoin.
2. Développement sur une branche dédiée.
3. Tests automatisés.
4. Validation en préproduction.
5. Pull Request et revue.
6. Publication d'une version.
7. Déploiement en production.

Après la mise en service, les priorités seront
réévaluées avec les utilisateurs.

La sécurité, la confidentialité, l'accessibilité,
la modularité, la documentation et la maintenabilité
sont des exigences transversales.

Consulter également [la vision du projet](docs/VISION.md).
