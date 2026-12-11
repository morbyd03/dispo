# Références opérationnelles des missions 05, 06, 08 et 09

## Actualisation du périmètre — 11 décembre 2026

Les missions 05, 06 et 07 restent obligatoires pour la v0.2.

Les missions 08 et 09 sont reportées après la première
mise en service.

Les références de couverture ci-dessous restent
conservées pour les futurs travaux de conception.

Pour la v0.2 :

- Le planning collectif présente les disponibilités
  et une synthèse élémentaire des effectifs mobilisables.
- Aucun moteur avancé de couverture n'est requis.
- L'accueil agent ne dépend plus de la mission 09.
- L'onglet Couverture reste indisponible tant que
  le module correspondant n'est pas livré.
- Les illustrations de couverture de B08 ne doivent
  pas être présentées comme des résultats calculés.

La navigation cible à long terme reste valable.

Pour la première livraison, seules les destinations
effectivement disponibles sont proposées.

Consulter en priorité :

- [Roadmap actualisée](../../../ROADMAP.md)
- [Vision du projet](../../VISION.md)
- [Conception future de la couverture](../../CONCEPTION_COUVERTURE_OPERATIONNELLE.md)
- [Conception future du matériel](../../CONCEPTION_MATERIEL_INVENTAIRE.md)

Les exigences détaillées de la mission 05 restent
applicables, sous réserve des arbitrages ultérieurs
documentés dans les cahiers des charges et rapports
de livraison.

---

Les décisions validées sont issues du cahier des charges 04 sexies B et
de ses compléments B-R01 à B-R10, repris dans la
[passation Codex](../../PASSATION_CODEX.md#références-à-reprendre-dans-les-missions-05-06-08-et-09).
Sur ordinateur, les pages utilisent par défaut la largeur utile hors
navigation. Sur mobile, elles donnent la priorité aux informations,
aux interactions directes et aux commandes secondaires à la demande.
La navigation cible est **Accueil / Planning / Mes dispos / Couverture /
Menu**, avec des destinations accessibles selon leur disponibilité et
les habilitations effectives.

## Mission 05 · Disponibilités personnelles

### Exigences validées

Le cahier consolidé de la mission 05 et les arbitrages du lot A
précisent les choix ci-dessous. Les écrans B08 restent des références
de conception datées. [Rapport consolidé](../../AUDIT_MISSION_05_A.md)

- PC. Semaine par défaut et Mois. Semaine ISO et année, sept jours en lignes adaptatives sur un axe civil commun de 00:00 à 24:00. Week-end, aujourd’hui, passé et date sélectionnée distingués. Fond uni pour le temps non renseigné et libellés centrés. Navigation par semaine, Aujourd’hui et saut à une date depuis l’en-tête. En Europe/Paris, heure inexistante hachurée et heure répétée sur deux niveaux explicites. Une URL Jour en grand format ouvre la semaine correspondante en conservant la date et l’agent.
- Smartphone. Vue Jour par défaut avec frise verticale immédiatement visible, bandeau de sept jours en mini-frises proportionnelles, date active, navigation par jour et semaine, numéro ISO, accès direct. L’environnement passé est atténué sans modifier les couleurs des statuts. Aucun trait d’heure courante.
- Smartphone, vue Semaine (B-R09 et C3-R02). Sept colonnes du lundi au dimanche, axe vertical commun, créneaux proportionnels, en-têtes figés, jour courant et week-end identifiables. La surface neutre reste distincte de l’indisponibilité déclarée. Toucher l’en-tête ouvre Jour. Dans la grille, l’appui ouvre la déclaration préremplie, l’édition ou le détail en lecture seule selon la zone et les droits. La date ancre est commune aux vues et le jour relatif est conservé au changement de semaine.
- Mini-calendrier commun. Panneau repliable à droite dans la semaine PC, grille à la demande sur smartphone, en vue Mois et sur écran étroit. Le bouton mois et année ouvre les mois, dont l’en-tête donne accès aux années. Le choix d’un jour conserve la vue et l’agent. Parcourir les mois ou années de la grille conserve la période principale. L’ouverture du sélecteur d’agent sur smartphone conserve le clavier fermé jusqu’au focus volontaire sur la recherche. [Livraison C3](../../LIVRAISON_MISSION_05_C3.md)
- Jour et Semaine sur smartphone. Densités compacte et détaillée avec réglage tactile, alternative accessible et préférences distinctes. Mois sur les deux formats. Sept colonnes journalières, mini-frises civiles et colonne ISO cliquable sur les deux formats. Une date ouvre Jour sur smartphone ou Semaine sur PC. Un numéro ISO ouvre Semaine en conservant l’agent. [Livraison C4](../../LIVRAISON_MISSION_05_C4.md)
- Navigation mobile commune. En-tête compact et options, libellé de période dans la barre du bas avec accès au choix de date, flèches et trois indicateurs de vue. Le balayage change la période sur le calendrier et change la vue dans les zones libres de l’en-tête ou sur toute la barre temporelle. La ligne habilitée porte le sélecteur et Déclarer, avec avertissement permanent au nom de la cible d’autrui. Le champ de recherche reste visible au-dessus de la liste défilable quand le clavier réduit la hauteur disponible.
- Zone vide cliquable ou tactile et sélection à la souris par pas de 15 minutes. Un créneau existant ouvre le formulaire commun ou son détail selon l’édition possible. Une seule plage continue, un seul statut, début et fin à la minute. Sélection directe du statut sur des rectangles affichant couleur et code configurés, coche et bordure de sélection, libellé complet accessible sur PC et téléphone (B-R06). Sur mobile, F4 avec roues tactiles de date, d’heure et de minute, alternatives clavier et champs, raccourcis Aujourd’hui et Demain, passage d’un jour et pas permanent d’une minute.
- La fin PC 24:00 représente exactement le lendemain à 00:00. Les roues passent de 23:59 à 00:00 le lendemain. Les plages multijours sont découpées logiquement à minuit et chaque journée reste éditable indépendamment. Les créneaux contigus du même statut restent distincts et discrètement séparés. Il n’y a ni option Journée entière ni mode de répétition ou confirmation ordinaire.
- Une insertion recouvre les portions voisines et conserve les fragments extérieurs. Modifier les bornes tout en conservant le statut déplace ou redimensionne le créneau initial. Un changement de statut sur une sous-plage conserve les parties extérieures. Aperçu avant/après dynamique et dépliable si pertinent. Le passé est immuable pour tous. Retour au calendrier sans récapitulatif, même période et même position. Saisie conservée en cas d’erreur.
- Copier sur PC présente les calendriers source et destination côte à côte. Mobile présente Source, Destination, Aperçu. Sélection de jours ou de semaines, reproduction des écarts, remplacement complet des destinations sélectionnées, source vide qui efface la journée cible et jours non sélectionnés préservés. Aperçu avant confirmation, choix de remplacement des statuts archivés. Destinations à partir de demain, sources passées possibles, copie sur le même agent.
- Bouton flottant circulaire `+` avec libellé accessible Déclarer. Sur mobile, il se superpose à l’angle inférieur droit de la frise, qui conserve sa pleine largeur. Sur PC, il suit le bord droit de la frise principale. Sur l’ancre aujourd’hui, proposer l’heure actuelle. Sur une date future, proposer 00:00. Sur une date passée, revenir à aujourd’hui et à l’heure actuelle avec une information explicite. Fin et statut vides. En cliquant dans une zone libre, le préremplissage utilise la date et l’heure cliquées, avec recherche du trou limitée à cette journée. Copier et Suppression collective dans le menu des actions du calendrier (B-R05). Suppression par jours ou période, aperçu et confirmation. Passé intact. Gestion d’autrui soumise au droit correspondant, soi par défaut à l’ouverture normale, avertissement permanent et agent identifié dans le formulaire.
- Les deux occurrences d’une heure répétée sont identifiables et sélectionnables. Les transactions, révisions, conflits et rejeux idempotents relèvent de la mission 05. Les modèles réutilisables et la copie entre agents sont reportés.

### Simulation B08

Les créneaux fictifs s’organisent autour de la date locale d’ouverture et se modifient seulement en mémoire. La bibliothèque prépare trois scénarios reproductibles, recouvrement le lendemain de 12:00 à 14:00, plage de nuit et conflit au premier enregistrement. Le découpage et la proportionnalité sont observables sur les frises. L’horloge de référence est prise à l’ouverture de la galerie. La saisie multijour est plafonnée à 366 jours uniquement pour borner le scénario JavaScript.

## Mission 06 · Planning général

### Exigences validées

- Jour, semaine et mois sur PC et smartphone, date ancre commune. PC par défaut en semaine, agents en lignes et sept colonnes de jours avec frises de 24 h. Mobile par défaut en jour, axe horizontal, nom figé, défilements internes et zoom 24/12/6 h. En-têtes et noms fixes, week-ends distincts, mêmes données pour toutes les vues.
- Vue mensuelle secondaire. Agents en lignes, jours en colonnes, frises verticales 00:00–24:00. Toucher ou clic d’une cellule pour le détail, puis ouverture en vue Jour.
- Précédent/suivant, Aujourd’hui, période cliquable, semaine ISO lorsque pertinente et bandeau de sept jours sur mobile. Conservation de l’ancre, des critères, du tri et du zoom. Passage cohérent depuis Mes disponibilités.
- Recherche nom/prénom/matricule, grade et ordre hiérarchique, fonction et qualification valide à la date concernée, désactivés masqués par défaut, comptage des résultats. Ligne personnelle légèrement différenciée, y compris dans la colonne figée, avec mention Moi, ordre de tri préservé et couleurs des créneaux conservées dans les trois vues (B-R01). Nom cliquable. Sur mobile, matricule recherché et disponible sur la fiche. Il figure dans la grille si des homonymes doivent être distingués (B-R05).
- Sur mobile, données immédiatement visibles sous des commandes compactes. Recherche, filtres et tri à la demande avec critères actifs visibles. Heure de mise à jour et actualisation manuelle discrètes, avertissement si les données sont anciennes (B-R05).
- Les agents ordinaires peuvent consulter le planning collectif futur et toute la journée courante. Les journées passées d’autrui exigent le droit de consultation historique. L’historique d’un agent désactivé reste accessible aux personnes habilitées depuis sa fiche. Clic ou toucher précis sur un créneau ou une zone vide selon les habilitations, avec réutilisation du formulaire personnel. Les créneaux passés sont en lecture seule. Détail disponible même pour les plages courtes sans déformer les durées. Légende repliable, archives visibles si présentes.
- Actualisation future toutes les 30 secondes lorsque l’onglet est visible, au retour et après enregistrement. Préserver formulaire, zoom, défilement et critères. En cas de perte du réseau, afficher les données déjà chargées accompagnées d’une heure de dernière actualisation. Aucun cache métier persistant ni file hors ligne.

### Évolution à étudier en mission 06

Étudier l’accès de tous les agents à une fenêtre récente du planning
collectif, avec une piste de 14 jours civils glissants. La durée exacte
et sa configurabilité restent à arbitrer. Le droit historique continuera
de donner accès à tout l’historique conservé. Chacun gardera l’accès
intégral à son historique personnel. Le passé restera en lecture seule.
Les règles en vigueur restent applicables durant ce cadrage.

### Simulation B08

La commande **Actualiser** déclenche immédiatement une mise à jour simulée de l’horodatage. L’action **Simuler une perte de connexion** conserve la vue et permet de vérifier le message de données anciennes. Aucune temporisation de polling n’est nécessaire. Les seules données affichées sont fictives.

## Mission 08 · Moteur générique de couverture

Les capacités dépendent des exigences et périodes configurées, des
qualifications valides et des statuts mobilisables. L’ordre visuel,
les codes et les couleurs des statuts restent des propriétés de
présentation. L’interface de couverture garde son propre vocabulaire
visuel et textuel, distinct des déclarations et du planning général.
En l’absence de règle active, la couverture reste non évaluée.

## Mission 09 · Configuration et présentation de la couverture

Couverture est une destination quotidienne sur PC et le quatrième
onglet mobile (B-R08) dès que le parcours est disponible et que
l’utilisateur y a accès. Présenter en premier les capacités, les
lacunes et les alertes pertinentes, avec accès direct au détail des
périodes problématiques. Les commandes de gestion sont accessibles
à la demande. Sur ordinateur, adapter les colonnes à l’espace utile
(B-R10). La mission 09 définit la configuration, les périodes de
surveillance et la présentation détaillée.

### Illustrations B08 et accueil

B08 illustre un bilan d’effectifs et de qualifications, des capacités
et des alertes fictives. L’accueil montre la salutation, le statut
actuel ou le prochain créneau, l’accès à Déclarer et au Planning, une
semaine et des exemples de couverture. Cette synthèse reste provisoire
jusqu’à la définition de l’accueil après les missions opérationnelles
nécessaires, notamment la 09. La mission 07 est obligatoire pour la v0.2.
[Décision de réintégration](../../PASSATION_CODEX.md#mission-07-réintégrée-à-la-v02)
