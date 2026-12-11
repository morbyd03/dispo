# Conception du matériel, du parc et des inventaires

État des réflexions au 11 décembre 2026.

## Positionnement

La gestion du matériel constitue une évolution naturelle
de diSPo vers un outil de gestion interne du centre.

Ces fonctionnalités sont reportées après la v0.2.

Le présent document conserve les orientations validées
et les propositions à approfondir.

Aucun schéma de données définitif n'est imposé à ce stade.

## Référentiel matériel commun

Concevoir un référentiel réutilisable par les modules :

- Couverture opérationnelle.
- Gestion du parc.
- Inventaires.
- Pharmacie et stocks.
- Maintenance et contrôles.

Éviter les catalogues indépendants et les duplications
inutiles entre modules.

## Catégories fonctionnelles

Distinguer notamment :

- Engins et remorques.
- Lots opérationnels.
- Équipements individualisés.
- Matériels suivis quantitativement.
- Consommables.
- Emplacements et contenants.

Exemples de lots : SSUAP, éclairage, épuisement,
balisage, tronçonnage et matériel incendie.

Chaque centre définit ses catégories et référentiels.

## Organisation physique

Permettre de représenter les locaux et emplacements :

- Remises.
- Réserves.
- Armoires.
- Engins.
- Coffres et compartiments.
- Contenants et lots.

Un lot possède une identité indépendante de son
emplacement actuel.

Il peut être déplacé dans un autre engin ou stocké
en réserve sans perdre son inventaire ni son historique.

Les affectations et mouvements doivent être traçables.

Éviter les structures circulaires et les doubles
affectations physiques incompatibles.

## Dotation théorique et inventaire réel

Distinguer :

- Le contenu théorique attendu.
- Le contenu réellement constaté.
- Les quantités manquantes ou excédentaires.
- Les anomalies d'état.
- Les dates de contrôle et de péremption.

Prévoir des modèles de dotation réutilisables pour
plusieurs engins ou lots similaires.

Chaque lot conserve son inventaire réel indépendant.

Une modification de dotation ne doit pas modifier
silencieusement les quantités réellement constatées.

Les modalités de propagation et de versionnement des
modèles seront définies lors du cadrage détaillé.

## Double mode de suivi

### Suivi quantitatif

Adapté aux matériels courants et consommables.

Prévoir selon les besoins :

- Référence.
- Unité de comptage.
- Quantité.
- Emplacement.
- Seuil de réapprovisionnement.
- Lot de fabrication.
- Date de péremption.
- Historique des mouvements.

### Suivi individualisé

Adapté aux équipements identifiables, par exemple
les motopompes, ARI, radios ou tronçonneuses.

Prévoir selon les besoins :

- Identifiant d'inventaire stable.
- Numéro de série facultatif.
- Marque et modèle.
- Date de mise en service.
- Affectation.
- État.
- Contrôles et échéances.
- Historique de maintenance.
- Photographie facultative.

Ne pas imposer tous les champs à chaque équipement.

Un même lot opérationnel peut contenir des matériels
suivis quantitativement et individuellement.

## QR codes

Prévoir des étiquettes pour les engins, lots,
emplacements et équipements.

Le scan depuis un smartphone doit permettre
d'ouvrir rapidement la fiche correspondante.

Envisager la génération de planches d'étiquettes
imprimables.

Les identifiants doivent être stables.

Les QR codes ne doivent pas contourner les règles
d'authentification et d'habilitation.

## Inventaires et vérifications

Distinguer plusieurs opérations :

- Inventaire de présence et de quantité.
- Contrôle fonctionnel.
- Contrôle périodique.
- Entretien.
- Réapprovisionnement.
- Signalement d'anomalie.
- Mouvement et changement d'affectation.

Prévoir des fiches de contrôle configurables et des
périodicités adaptées au matériel.

Une vérification d'engin peut inclure ses compartiments,
ses lots et les équipements qu'il transporte.

Favoriser la réalisation des inventaires sur smartphone,
notamment coffre par coffre ou lot par lot.

## Stocks et pharmacie

Permettre aux agents de déclarer les consommations
et les sorties de stock selon les droits applicables.

Les référents habilités doivent pouvoir :

- Consulter les besoins de réapprovisionnement.
- Suivre les quantités et péremptions.
- Consolider les besoins des engins et lots.
- Préparer les commandes.
- Produire des exports destinés aux services compétents.

Les habilitations pharmacie et matériel restent
indépendantes et configurables.

Ce module ne doit pas conserver de données médicales
individuelles relatives aux patients.

## Gestion du parc

Réutiliser le référentiel des engins pour :

- Les affectations.
- Les immobilisations.
- Les remplacements et renforts.
- Les opérations de maintenance.
- Les échéances et vérifications.
- L'historique.

La gestion du parc doit évoluer progressivement
selon les besoins réels des centres.

## Anomalies et capacités opérationnelles

Une anomalie matérielle peut avoir différents niveaux
de gravité.

À terme, un équipement ou un lot pourra être associé
à une capacité opérationnelle précise.

Une indisponibilité peut affecter une capacité
particulière sans rendre tout l'engin indisponible.

La décision opérationnelle demeure sous la maîtrise
des responsables habilités.

Ne pas immobiliser automatiquement un engin sur
la seule base d'un écart d'inventaire.

## Modularité

Les modules peuvent fonctionner indépendamment.

Exemples :

- Sans inventaire, déclarer manuellement une
  indisponibilité matérielle.
- Avec inventaire, signaler une anomalie au référent.
- Avec maintenance, suivre les opérations nécessaires.
- Avec couverture, intégrer les restrictions validées.
- Avec notifications, informer les personnes concernées.

L'activation d'un module supplémentaire ne doit
pas imposer une ressaisie des référentiels existants.

## Points restant à définir

- Modèle relationnel.
- Catégories, unités et références.
- Gestion des affectations et de leur historique.
- Traçabilité des mouvements.
- Contrôles, périodicités et échéances.
- Habilitations détaillées.
- Règles de réapprovisionnement.
- Versions des dotations.
- Ergonomie des inventaires.
- Imports et exports.
- Intégration progressive des QR codes.
- Articulation avec la couverture opérationnelle.

L'ordre de développement sera déterminé après la
première mise en service, à partir des retours des
agents et des responsables.
