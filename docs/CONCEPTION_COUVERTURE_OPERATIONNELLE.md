# Conception de la couverture opérationnelle

État des réflexions au 11 décembre 2026.

## Positionnement

Le développement du moteur de couverture opérationnelle
et des fonctions d'administration associées est reporté
après la v0.2.

Les missions 08 et 09 restent identifiées mais ne
conditionnent plus la première mise en service.

Ce document conserve les orientations métier validées
et les propositions à approfondir.

Il ne constitue pas encore un cahier des charges
d'implémentation exhaustif.

## Objectifs

Faire évoluer le planning collectif vers un tableau de
bord de couverture opérationnelle prévisionnelle.

Permettre aux agents et responsables de comprendre :

- Qui est mobilisable et à quel moment.
- Quelles qualifications sont disponibles.
- Quels engins peuvent être armés.
- Quels engins peuvent être armés simultanément.
- Quels besoins humains ou matériels restent à satisfaire.

Les résultats restent des aides à l'anticipation.
Ils ne remplacent pas les décisions opérationnelles
institutionnelles.

## Périmètre simplifié de la v0.2

Le planning collectif doit permettre la consultation des
disponibilités individuelles et une synthèse élémentaire
des effectifs mobilisables.

Aucun référentiel des engins ni moteur de composition
des équipages n'est requis pour cette première livraison.

Les périodes de surveillance peuvent être mises en
évidence sans calcul avancé de couverture.

## Référentiel des engins

Chaque centre configure ses moyens opérationnels.

Un engin peut comporter :

- Une identité et un type configurables.
- Une ou plusieurs configurations d'armement.
- Des postes à pourvoir.
- Des qualifications obligatoires ou alternatives.
- Des règles explicites de cumul de fonctions.
- Des statuts de disponibilité compatibles.
- Un état actif ou archivé.

Les conditions d'armement ne doivent pas être codées
en dur pour un centre ou un SDIS particulier.

Le référentiel doit pouvoir évoluer vers la gestion
du parc, des affectations et des inventaires.

## Double analyse d'armement

### Armement individuel

Évaluer chaque engin indépendamment des autres.

Un même agent peut apparaître comme candidat pour
plusieurs engins lors de ces analyses indépendantes.

### Armement simultané

Évaluer les combinaisons réalisables avec les agents
disponibles.

Un agent ne peut pas être affecté simultanément à
plusieurs engins dans une même combinaison.

Le moteur doit résoudre les contraintes de qualification
et d'effectif sans double comptage.

Les éventuels cumuls de postes au sein d'un même engin
doivent respecter les configurations autorisées.

Le nombre de qualifications détenues par un agent
ne doit pas être confondu avec le nombre d'agents.

## Explication des résultats

Le moteur doit expliquer les insuffisances :

- Effectif insuffisant.
- Qualification manquante.
- Incompatibilité de statut.
- Affectations concurrentes impossibles.
- Moyen matériel indisponible.

Identifier les besoins susceptibles de compléter
une configuration d'armement.

Ces résultats pourront ultérieurement alimenter
des notifications ciblées et proportionnées.

## Profils de couverture

Distinguer :

- Les capacités théoriquement réalisables.
- Les objectifs de couverture souhaités.
- Les priorités entre configurations réalisables.

Prévoir un profil standard par défaut et des profils
supplémentaires configurables.

Exemples :

- Couverture habituelle.
- Saison des feux de végétation.
- Dispositif particulier.
- Événement ponctuel.

Les profils peuvent s'appliquer sur des périodes définies.

L'impossibilité d'armer tous les engins ne constitue pas
nécessairement un défaut de couverture si les objectifs
applicables sont atteints.

Les modalités de priorité, de combinaison des objectifs
et de résolution des périodes concurrentes restent à cadrer.

## Périodes de surveillance

Les périodes doivent être configurables par le centre.

Pour Noyant-d'Allier, les périodes actuellement définies
sont :

- Nuits du lundi au mardi, mardi au mercredi,
  mercredi au jeudi et jeudi au vendredi : 21h à 06h.
- Du vendredi 21h au lundi 06h en continu.

Ces périodes ne doivent pas être codées en dur.

Le reste du temps demeure consultable.

Les calculs devront respecter le fuseau local, les
minuits civils et les changements d'heure.

## Disponibilité des moyens matériels

Distinguer trois informations :

- Disponibilité déclarée du moyen matériel.
- Capacité humaine à armer le moyen.
- Satisfaction des objectifs de couverture applicables.

Un engin peut être temporairement absent pour :

- Mécanique ou maintenance.
- Formation extérieure.
- Prêt à un autre centre.
- Contrôle technique.
- Autre motif configurable.

Prévoir un début, une fin prévisionnelle éventuellement
inconnue, un motif, un commentaire facultatif et la
possibilité de retour anticipé.

Une absence déclarée doit retirer l'engin du calcul
des moyens à armer, sans générer artificiellement
une alerte de manque de personnel.

Si un objectif matériel explicitement maintenu ne peut
plus être atteint, le signaler séparément comme une
insuffisance matérielle.

L'état déclaré dans diSPo ne prétend pas reproduire
automatiquement l'état opérationnel réel de NexSIS.

## Remplacements et renforts

Prévoir :

- Les engins de remplacement temporaires.
- Les renforts matériels temporaires.
- Les conditions d'armement héritées ou spécifiques.
- Les périodes d'affectation et leurs prolongations.
- Le retour à la configuration habituelle à échéance,
  sous réserve des règles de confirmation à définir.

Ne pas modifier définitivement le parc titulaire pour
représenter un remplacement temporaire.

## Présentation et ergonomie

Afficher les capacités sur un axe temporel commun avec
les disponibilités.

Prévoir des vues adaptées au PC et au smartphone.

Distinguer clairement les résultats individuels,
les combinaisons simultanées et les objectifs.

Ne pas surcharger le planning principal.

Prévoir des indications textuelles et des explications
en complément des couleurs.

## Évolutions avec le module matériel

À terme, une anomalie sur un équipement ou un lot
pourra affecter une capacité opérationnelle précise.

Une panne n'implique pas nécessairement
l'immobilisation complète d'un engin.

Le responsable habilité conserve la maîtrise
des décisions d'indisponibilité.

Un simple écart d'inventaire ne doit pas immobiliser
automatiquement un engin.

## Points restant à définir

- Algorithme de composition des équipages.
- Règles exactes des qualifications et de leur validité.
- Incidence des statuts mobilisables et délais associés.
- Configurations et objectifs multiples.
- Marges de couverture.
- Priorités et chevauchements entre profils.
- Habilitations d'administration.
- Historisation des règles et résultats.
- Performances et fréquence de recalcul.
- Ergonomie détaillée.
- Notifications ciblées.

La priorité de réalisation sera déterminée après la v0.2
en fonction des besoins et des retours des agents.
