# Vision du projet Dispo

## Notre philosophie

Déclarer simplement, anticiper collectivement.

Dispo est une application libre et auto-hébergée
de gestion prévisionnelle des disponibilités des
sapeurs-pompiers volontaires.

Le projet est né d'un besoin concret au sein
d'un centre de secours.

## Objectif principal

Disposer d'une visibilité prévisionnelle à un mois
sur les disponibilités des agents et la couverture
du centre.

Cette visibilité doit permettre aux responsables
d'anticiper les manques d'effectifs ou de qualifications
et de rechercher des solutions suffisamment tôt.

Dispo est un outil d'aide à la préparation.
NEXSIS demeure l'outil opérationnel de référence.

## Objectifs pour les agents

- Déclarer leurs disponibilités simplement et rapidement.
- Consulter et modifier leurs propres déclarations.
- Renseigner plusieurs semaines à l'avance.
- Visualiser le planning collectif du centre.
- Identifier les besoins de renfort.
- Contribuer volontairement à la couverture collective.
- Accéder facilement à l'application depuis leur téléphone.

## Objectifs pour les responsables

- Disposer d'un annuaire des agents.
- Gérer leurs qualifications et leurs dates de validité.
- Identifier les périodes de couverture insuffisante.
- Anticiper les difficultés du mois à venir.
- Identifier les qualifications manquantes.
- Solliciter les agents susceptibles de renforcer la couverture.
- Suivre les déclarations restant à compléter.
- Faciliter le report des disponibilités dans NEXSIS.
- Identifier les modifications intervenues après ce report.

## Responsabilisation collective

La disponibilité est une information individuelle.
La couverture est un résultat collectif.
L'une ne doit jamais conditionner la déclaration de l'autre.

Le planning prévisionnel et les indicateurs de couverture
sont accessibles à tous les agents connectés.

Une couverture insuffisante doit permettre aux agents
d'identifier les périodes pendant lesquelles leur
disponibilité serait particulièrement utile.

Une couverture satisfaisante ne doit pas conduire
les agents à cesser de renseigner leurs disponibilités.

Les indicateurs envisagés sont :

- Rouge : couverture insuffisante.
- Orange : couverture fragile.
- Vert : couverture satisfaisante avec une marge définie.
- Gris : couverture non évaluée.

Ces indicateurs reposent sur des déclarations
prévisionnelles et ne garantissent pas une capacité
opérationnelle réelle.

## Déclarations individuelles

L'état des déclarations individuelles doit rester
indépendant de l'état de la couverture collective.

L'application doit distinguer une période non renseignée
d'une période sans disponibilité après confirmation
du planning individuel.

Chaque agent doit pouvoir confirmer ses déclarations
jusqu'à une date choisie et les modifier ensuite.

## Bienveillance

Dispo ne doit pas devenir un outil de culpabilisation
ou de compétition entre les agents.

Le projet exclut notamment :

- Les classements individuels selon les disponibilités.
- La désignation publique des agents n'ayant pas répondu.
- Les objectifs individuels de disponibilité imposés
  par l'application.

Les rappels et relances doivent rester proportionnés
et respecter les contraintes personnelles des agents.

## Gestion des agents

Les fiches agents doivent contenir les informations
nécessaires à la gestion prévisionnelle :

- Matricule ou identifiant.
- Nom et prénom.
- Grade et représentation graphique du galon.
- Fonction éventuelle dans le centre.
- Qualifications et dates de validité.
- Coordonnées nécessaires à l'utilisation de l'application.
- État du compte.

L'annuaire est accessible aux agents connectés.

Les coordonnées personnelles et les informations
administratives ne doivent être accessibles qu'aux
personnes habilitées et à l'agent concerné.

Les modifications de coordonnées proposées par un agent
sont soumises à validation administrative.

Les photos de profil ne sont pas prévues actuellement.

Le grade, les qualifications, la fonction et les droits
informatiques constituent des notions distinctes.

## Adoption mobile

L'adoption par les agents constitue une priorité.

Dispo doit être utilisable depuis un ordinateur,
un smartphone Android ou un iPhone.

La PWA constitue la solution mobile principale et
durable de Dispo.

Les applications natives ne seront étudiées que si
une limitation concrète de la PWA le justifie.

Le centre de notifications manuelles et les
notifications Web Push font partie des objectifs
de la mise en service réelle.

Les services métier restent indépendants des interfaces.
Des routes API pourront être ajoutées selon les besoins,
sans imposer une API REST complète.

La déclaration des disponibilités doit rester rapide,
simple et accessible.

## Complémentarité avec NEXSIS

Dispo fournit des informations prévisionnelles destinées
à faciliter la préparation des disponibilités.

Il ne doit pas être considéré comme une source de vérité
opérationnelle en temps réel.

Toute éventuelle interopérabilité avec NEXSIS devra
reposer sur des interfaces autorisées et documentées.

Aucune intégration automatique n'est présumée disponible.

## Périmètre volontairement exclu

Dispo n'a pas vocation à assurer :

- Le traitement des alertes.
- La mobilisation des secours.
- La gestion des interventions.
- La disponibilité opérationnelle en temps réel.
- La gestion des véhicules et des équipements.
- La gestion de la paie et des indemnités.
- La gestion exhaustive des ressources humaines.
- La conservation de données médicales.

## Confidentialité et sécurité

Dispo traite des données personnelles et des informations
relatives à la disponibilité prévisionnelle des agents.

Le projet doit respecter les principes suivants :

- Minimisation des données collectées.
- Contrôle des accès.
- Protection des communications.
- Protection des sauvegardes.
- Séparation des environnements.
- Utilisation de données fictives pour le développement.
- Journalisation proportionnée des actions sensibles.
- Gestion du cycle de vie des comptes.

L'utilisation de données réelles doit être encadrée
par les responsables compétents et les règles applicables.

## Indicateurs de réussite

La réussite de Dispo ne se mesure pas uniquement
au nombre de fonctionnalités développées.

Les principaux résultats recherchés sont :

- L'adoption régulière par les agents.
- La simplicité de déclaration.
- La proportion de plannings individuels renseignés.
- La visibilité prévisionnelle à un mois.
- L'identification anticipée des manques.
- La réduction du temps de préparation dans NEXSIS.

## Développement du projet

Dispo est développé en collaboration avec ChatGPT (OpenAI),
dans une démarche de développement assisté par intelligence
artificielle, sous la responsabilité humaine du mainteneur.

La feuille de route est disponible dans
[ROADMAP.md](../ROADMAP.md).
