# Disponibilités et couverture opérationnelle

## Principes

Dispo doit pouvoir être adapté aux doctrines
opérationnelles des différents SDIS.

Les statuts de disponibilités, les compétences,
les périodes de surveillance et les règles de
couverture doivent être configurables.

## Catalogue initial des statuts

| Code | Libellé | Couleur | Mobilisable | Priorité |
|---|---|---|---|---|
| A1 | Astreinte priorité 1 | #008000 | Oui | 1 |
| A2 | Astreinte priorité 2 | #90EE90 | Oui | 2 |
| D1 | Disponible priorité 1 | #007BFF | Oui | 3 |
| D2 | Disponible priorité 2 | #87CEFA | Oui | 4 |
| CONV | Conventionné | #FFA500 | Oui | 5 |
| INDISPO | Indisponible | #808080 | Non | - |

CONV correspond à un agent au travail ou susceptible
de rejoindre son travail.

CONV utilise exactement les mêmes mécanismes que
les autres statuts, sans traitement spécifique.

L'absence de déclaration est représentée par un fond
transparent, sans créneau ni statut enregistré.

## Configuration administrative

Chaque statut dispose notamment de :

- Un code unique.
- Un libellé.
- Une description.
- Une couleur personnalisable.
- Un ordre d'affichage.
- Un caractère mobilisable ou non mobilisable.
- Une priorité de mobilisation.
- Un état actif ou archivé.

L'ordre d'affichage et la priorité de mobilisation
sont deux paramètres indépendants.

Le catalogue initial doit pouvoir être modifié
par les administrateurs habilités.

Aucun code ne doit être inscrit en dur dans
les calculs de couverture.

Les statuts utilisés ne doivent pas être supprimés
au détriment des déclarations historiques.

## Calculs de couverture

Tous les statuts mobilisables ont la même valeur
dans le calcul standard des effectifs.

La priorité de mobilisation ne constitue pas
un coefficient de pondération des effectifs.

Un agent A1 compte autant qu'un agent D2 ou CONV
dans le calcul standard de couverture.

Les règles pourront sélectionner certains statuts
si la doctrine locale le nécessite.

Un même agent ne doit jamais être comptabilisé
plusieurs fois dans un effectif simultané.

Un agent ne possède qu'un seul statut à un instant donné.

L'absence de déclaration ne doit pas être assimilée
à une indisponibilité volontairement déclarée.

Le moteur de couverture doit être indépendant
des interfaces et directement testable.

## Déclaration des disponibilités

Les agents doivent pouvoir :

- Déclarer des créneaux horaires libres.
- Modifier leurs déclarations.
- Supprimer leurs déclarations.
- Déclarer des créneaux traversant minuit.
- Déclarer des journées complètes.
- Copier une journée depuis le planning.

La copie doit conserver les statuts associés.

La copie d'une journée doit être fonctionnelle
avant la mise en service réelle.

## Modèles personnels

Chaque agent pourra enregistrer plusieurs modèles
nommés, journaliers ou hebdomadaires.

Exemple de modèle hebdomadaire :

- Du lundi au vendredi : D1 de 18 h à 21 h.
- Du lundi au jeudi : A1 de 21 h à 6 h le lendemain.
- Du vendredi à 21 h au lundi à 6 h : A1.

Les modèles sont appliqués volontairement
à des journées ou des semaines choisies.

Fonctionnalités prévues :

- Création, modification et duplication.
- Suppression des modèles personnels.
- Enregistrement d'une période comme modèle.
- Prévisualisation avant application.
- Détection des conflits.
- Application à plusieurs périodes.
- Recalcul de la couverture après application.

Par défaut, compléter les créneaux non renseignés
sans écraser les déclarations existantes.

Le remplacement des déclarations doit rester
explicite et soumis à confirmation.

Les modifications apportées à un modèle ne doivent
pas modifier rétroactivement les déclarations.

Les changements d'heure, les limites de période
et les statuts archivés doivent être traités.

Les modèles personnels constituent une évolution
prioritaire, mais ne doivent pas retarder la mise
en service si la copie des journées est fonctionnelle.

## Validation

Les tests devront notamment couvrir :

- La personnalisation du catalogue.
- L'archivage des statuts utilisés.
- Les statuts mobilisables et non mobilisables.
- L'indépendance des calculs vis-à-vis des codes.
- L'absence de double comptabilisation.
- Les chevauchements de créneaux.
- Les passages à minuit.
- Les changements d'heure.
- La copie et l'application des modèles.
- Les conflits avec les déclarations existantes.
- Le respect des autorisations.
