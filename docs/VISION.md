# Vision du projet diSPo

Orientation stratégique actualisée le 11 décembre 2026.

## Origine et ambition

diSPo est une application libre et auto-hébergée, née d'un
besoin concret de gestion et de visibilité des disponibilités
des sapeurs-pompiers volontaires.

Sa première vocation est de répondre aux besoins insuffisamment
couverts par les outils institutionnels utilisés au sein du centre.

À long terme, diSPo a vocation à devenir une plateforme modulaire,
autonome et évolutive de gestion interne des centres de secours.

La gestion des disponibilités constitue son premier module,
mais ne définit pas exclusivement son identité.

Si NexSIS évolue favorablement, cette fonctionnalité pourra
devenir secondaire, facultative ou interconnectée, sans remettre
en cause la pertinence générale du projet.

## Philosophie

- Répondre aux besoins réels des agents et des responsables.
- Simplifier les tâches quotidiennes.
- Favoriser l'autonomie et la responsabilisation collective.
- Réduire les tâches administratives répétitives.
- Privilégier la simplicité, la fiabilité et la maintenabilité.
- Construire progressivement le produit à partir des usages.
- Préserver la liberté de configuration des centres.

La première mise en service reste prioritaire.

Les ambitions à long terme ne doivent pas conduire à reporter
indéfiniment la livraison des fonctionnalités essentielles.

## Complémentarité avec NexSIS

diSPo est un outil complémentaire des logiciels institutionnels.

Il facilite la préparation et l'organisation interne du centre,
sans se substituer aux systèmes officiels d'alerte, d'engagement,
de commandement et de gestion des interventions.

Les informations de couverture produites par diSPo sont
prévisionnelles. Elles ne constituent pas une garantie de
capacité opérationnelle réelle.

Toute interopérabilité doit reposer sur des interfaces
autorisées et documentées.

Aucune intégration automatique avec NexSIS n'est présumée
disponible.

## Disponibilités et responsabilisation collective

Les agents doivent pouvoir :

- Déclarer simplement leurs disponibilités.
- Consulter et modifier leurs déclarations.
- Renseigner plusieurs semaines à l'avance.
- Consulter le planning collectif.
- Identifier les périodes où leur disponibilité serait utile.
- Accéder facilement à l'application depuis leur smartphone.

Les responsables doivent disposer d'une visibilité prévisionnelle
sur les déclarations, notamment à l'échelle du mois.

La disponibilité est une information individuelle.
La couverture est un résultat collectif.

Une couverture satisfaisante ne dispense jamais un agent
de renseigner ses disponibilités.

L'application distingue une indisponibilité explicitement
déclarée d'une absence de déclaration.

La confirmation individuelle constitue une information
distincte de la disponibilité et de la couverture.

## Bienveillance

diSPo ne doit pas devenir un outil de culpabilisation
ou de compétition entre les agents.

Le projet exclut notamment :

- Les classements individuels selon les disponibilités.
- La désignation publique des agents n'ayant pas répondu.
- Les objectifs individuels de disponibilité imposés
  par l'application.

Les notifications, rappels et relances doivent rester
proportionnés et respecter les contraintes personnelles.

## Domaines fonctionnels

Les domaines suivants constituent la vision cible du projet,
sans engagement de livraison dans une version particulière.

### Personnel

- Annuaire, profils, grades et fonctions.
- Qualifications et dates de validité.
- Habilitations et responsabilités.
- Gestion personnelle des informations autorisées.
- Demandes et validations administratives selon les champs.
- Photos de profil facultatives.

Le grade, les qualifications, les fonctions et les droits
informatiques constituent des notions distinctes.

### Disponibilités

- Déclarations individuelles.
- Calendriers personnels et collectifs.
- Historique et confirmations individuelles.
- Comparaison avec les données institutionnelles.
- Notifications et rappels adaptés.

### Couverture opérationnelle prévisionnelle

- Analyse des effectifs et qualifications mobilisables.
- Capacités théoriques d'armement individuel et simultané.
- Profils de couverture et objectifs configurables.
- Identification des besoins humains et matériels.

Voir [la conception de la couverture](CONCEPTION_COUVERTURE_OPERATIONNELLE.md).

### Parc et moyens opérationnels

- Référentiel des engins.
- Configurations d'armement.
- Indisponibilités temporaires.
- Remplacements et renforts matériels.
- Affectations et historique.

### Matériel et inventaires

- Lots opérationnels et emplacements.
- Dotations théoriques et inventaires réels.
- Suivi quantitatif et individualisé.
- Numéros de série et d'inventaire.
- QR codes, mouvements et affectations.

### Stocks et pharmacie

- Consommables et déclarations de consommation.
- Quantités disponibles et dates de péremption.
- Besoins de réapprovisionnement.
- Préparation des commandes et exports.

### Maintenance et contrôles

- Contrôles périodiques et fiches de vérification.
- Signalement des anomalies.
- Historique des opérations.
- Échéances et rappels.
- Conséquences des anomalies sur les capacités matérielles.

Voir [la conception matériel et inventaires](CONCEPTION_MATERIEL_INVENTAIRE.md).

### Agenda et vie du centre

- Manœuvres, réunions, formations et stages.
- Invitations et suivi des participations.
- Événements et calendriers partagés.
- Rappels et notifications.
- Consultation croisée avec les disponibilités.

### Services et ressources utiles

- Annuaire des services.
- Contacts et liens utiles.
- Ressources documentaires.
- Informations configurables par le centre.

## Architecture et modularité

Privilégier un monolithe Django modulaire, adapté aux
ressources des petits centres et facile à maintenir.

Les modules doivent être activables selon les besoins.

La désactivation d'un module ne doit pas empêcher le
fonctionnement des fonctionnalités indépendantes.

Les modules peuvent s'enrichir mutuellement lorsqu'ils
sont activés conjointement.

Les données communes ne doivent pas être dupliquées
inutilement entre les modules.

Le socle partagé comprend notamment les agents, les
habilitations, les qualifications, les référentiels,
l'authentification et la journalisation.

Les futurs référentiels des engins, lots, équipements et
emplacements serviront plusieurs domaines fonctionnels.

## Autonomie des centres

Une instance diSPo correspond à un centre de secours.

Chaque centre maîtrise sa configuration, ses référentiels,
ses modules et ses données.

Une éventuelle interconnexion ou authentification commune
entre instances pourra être étudiée ultérieurement.

La gestion de plusieurs centres dans une même instance
n'est pas prévue.

## Mobilité

L'ergonomie mobile est une exigence permanente.

La PWA constitue la solution privilégiée pour Android
et iOS et fait partie du périmètre obligatoire de la v0.2.

Elle doit pouvoir évoluer vers un accès quotidien aux
différents services du centre.

Des applications natives ne seront étudiées que si les
limites de la PWA le justifient.

## Sécurité et confidentialité

Les principes suivants sont transversaux :

- Minimisation des données collectées.
- Contrôle des accès côté serveur.
- Habilitations granulaires.
- Protection des communications et des sauvegardes.
- Séparation des environnements.
- Utilisation de données fictives pour le développement.
- Journalisation proportionnée des opérations sensibles.
- Gestion du cycle de vie des comptes.
- Révocation effective des accès.

Les coordonnées personnelles et les informations
administratives restent accessibles uniquement selon
les habilitations applicables.

L'utilisation de données réelles nécessite une validation
préalable des conditions d'hébergement, de sécurité
et de protection des données.

## Limites du projet

diSPo n'a pas vocation à assurer :

- Le traitement des alertes.
- La mobilisation officielle des secours.
- La gestion ou le commandement des interventions.
- La disponibilité opérationnelle officielle en temps réel.
- La gestion de la paie et des indemnités.
- La gestion exhaustive des ressources humaines.
- La conservation de données médicales individuelles.

## Indicateurs de réussite

La réussite du projet ne se mesure pas uniquement
au nombre de fonctionnalités développées.

Les résultats recherchés sont notamment :

- L'adoption régulière par les agents.
- La simplicité d'utilisation.
- La visibilité prévisionnelle des disponibilités.
- La réduction du temps consacré aux tâches répétitives.
- L'amélioration de la circulation des informations.
- L'utilité concrète pour la vie quotidienne du centre.
- La satisfaction des agents et des responsables.

## Développement et gouvernance

diSPo est développé sous licence AGPL-3.0.

Le projet est réalisé en collaboration avec ChatGPT (OpenAI)
et Codex, sous la responsabilité humaine du mainteneur.

Les évolutions sont priorisées à partir des besoins réels,
des retours des agents et de l'expérience d'utilisation.

La vision décrit la direction à long terme.
La [roadmap](../ROADMAP.md) définit les travaux à réaliser.

La vision ne constitue pas un engagement de livraison
pour une version particulière.

diSPo : répondre aux besoins d'aujourd'hui,
accompagner la vie des centres de secours de demain.
