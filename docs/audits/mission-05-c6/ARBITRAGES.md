# Registre des arbitrages · Expertise C6.1

Ce registre consigne les orientations du pilotage communiquées pendant
l'expertise C6.1 et les décisions prises à la suite de la présentation
aux agents du 13 décembre 2026.

- **Statut de C6.1** · Les rapports T01 à T04 sont acceptés comme bases de
  travail. Les retours communiqués sont consignés et le découpage est
  arrêté. Le pilotage valide la consolidation documentaire avec le
  complément des essais Firefox du 13 décembre 2026. Les décisions
  ultérieures sur les frises PC figurent dans ce registre. La rédaction
  définitive du cahier des charges reste à venir.
- **Prévalence** : le cahier des charges C6 validé, les décisions
  explicites du responsable et les arbitrages du pilotage prévalent sur
  les rapports.
- **Mise à jour** : chaque nouvelle décision est ajoutée avec sa date, sa
  source et le rapport concerné. Une décision qui révise un arbitrage
  ergonomique déjà validé est aussi reportée dans les
  [conventions ergonomiques](../../design/mission-04-sexies-b/CONVENTIONS.md).

[Index de l'expertise](README.md) ·
[T01](T01_INVENTAIRE_OBSERVATIONS.md) ·
[T02](T02_COMPARAISON_B08.md) ·
[T03](T03_ARCHITECTURE_GRAPHIQUE.md) ·
[T04](T04_SYNTHESE_DECOUPAGE.md)

## Acceptation des rapports

| Moment de la session | Objet | Décision du pilotage |
|---|---|---|
| Lancement de T02 | T01 | Accepté comme base d'inventaire. Les arbitrages définitifs seront consolidés après T04 et les retours des agents. Ne pas le consigner par une modification de fichier pendant l'analyse. |
| Lancement de T03 | T01 et T02 | Acceptés comme bases de travail. Les propositions graphiques ne sont pas définitivement validées. |
| Lancement de T04 | T01, T02 et T03 | Acceptés comme bases de cadrage. |
| Après T04 | T04 | Accepté comme base de cadrage. Les tâches T01 à T04 sont terminées. |

## Recommandations acceptées

| Réf. | Recommandation | Orientation communiquée par le pilotage | Rapport |
|---|---|---|---|
| ACC-01 | Découpage C6.1 à C6.7 avec subdivisions de C6.3 et C6.4 | Confirmé le 13 décembre 2026 dans le cadrage C6.1. C6.3b inclut les interfaces administratives et les deux observations sur les matrices. [Découpage retenu](../../../ROADMAP.md#c6--consolidation-graphique-ergonomique-et-fonctionnelle) | T04 §1, DEC-01 |
| ACC-02 | Maquette comparative C6.2 avant toute modification applicative | Retenue : la maquette C6.2 précédera les modifications applicatives. | T04 §1 |
| ACC-03 | B08 comme référence graphique prioritaire | Retenue. | T02 ; T04 §5 |
| ACC-04 | Conserver CSS natif et l'architecture actuelle, sans changement de framework | Retenue. | T03 §6 |
| ACC-05 | Composants communs et variables sémantiques ; harmonisation progressive des familles de composants | Retenue. | T03 §3, §4 et §6 |
| ACC-06 | Principe anti-accumulation : remplacer la règle dans son fichier responsable plutôt qu'ajouter une surcharge | Retenue. | T03 §6 |
| ACC-07 | L'éditeur conserve ses comportements spécifiques | Retenue. | T03 §3 ; T04 C6.4a |
| ACC-08 | Distinguer l'identité de l'application de celle du centre | Retenue. | T03 §5 |
| ACC-09 | Réaliser le favicon pendant C6 ; préparer la cohérence des futures icônes PWA | Retenue. | T03 §5 ; T04 C6.5 |
| ACC-10 | Manifeste, service worker et installation au jalon PWA ; ne pas fusionner directement l'ancienne branche PWA | Retenue. | T03 §5 |
| ACC-11 | Accessibilité dans C6 : focus cohérent et distinct de la sélection, contrastes, cibles tactiles, champs mobiles à 16 px lorsque pertinent, `prefers-reduced-motion`, vérification du contraste forcé | Retenue. L'audit complet d'accessibilité reste prévu avant la v0.2. | T03 §4 ; T04 C6.3a |
| ACC-12 | Examen de C52C-O02 pendant la reprise de l'éditeur | Retenue. | T01 B4 ; T04 C6.4a |
| ACC-13 | Inclure A1 à A13 de T01, D-O07, et regrouper les observations redondantes | Retenue. | T01 ; T04 §3 |
| ACC-14 | Examiner D3 à 1 024 px | Retenue. | T02 §6 ; T04 C6.4b |
| ACC-15 | Ne pas imposer l'ancien emplacement du `+` sur PC | Retenue. L'emplacement final reste à arbitrer (G6). | T02 §6 ; T04 G6 |
| ACC-16 | Terminer la recette physique D après les corrections concernées | Retenue. | T01 A2 ; T04 C6.7 |
| ACC-17 | Répartition des changements d'heure : recette humaine des calendriers et de D dans C6, copie dans E, validation globale dans F | Retenue. | T01 A9 ; T04 §3 |
| ACC-18 | Suites complètes Django dans les deux configurations et suites JavaScript en clôture de C6 | Retenue. | T01 A13 ; T04 C6.7 |

## Recommandations modifiées

| Réf. | Recommandation initiale | Modification par le pilotage | Rapport |
|---|---|---|---|
| MOD-01 | Composant commun de frise et de créneau, avec variantes d'orientation et de taille | Mutualiser les conventions, les dimensions et les styles fondamentaux des frises, avec des variantes horizontales, verticales, miniatures, comparatives et éditables. **Ne pas imposer** une abstraction HTML ou JavaScript commune si elle augmente inutilement la complexité. | T03 §3 et §6 ; T04 C6.4 |
| MOD-02 | Proportions B08 (ligne de 52 px, créneau de 42 px), piste teintée, quadrillage simplifié, légende repliable, jour courant sur l'étiquette, hachures pour le non déclaré, repères distincts pour les changements d'heure, barre de commandes PC harmonisée, barre mobile compacte | Orientations initiales, favorables à l'issue de l'expertise. Les dimensions et dispositions servent de références à adapter aux situations particulières. Préserver les deux niveaux de l'heure répétée, les contraintes de faible largeur, les gestes et les densités mobiles. Les décisions ultérieures pour les frises PC et G8 sont consignées ci-dessous. | T02 §5 à §9 ; T04 G1 à G8 et G16 |

## Recommandations refusées

Aucune recommandation n'a été explicitement refusée pendant la session.

## Orientations complémentaires du pilotage

Ces orientations ont été communiquées sans être des réponses à une
recommandation précise, ou en tranchant un point signalé comme incertain.

| Réf. | Orientation | Entrée concernée |
|---|---|---|
| ORI-01 | La mission 06 ne sera pas anticipée. | T01, contexte |
| ORI-02 | C6 précède E et F. | T04 §1 |
| ORI-03 | V02-UI-01 reste la revue graphique transversale finale avant v0.2. | T01 A12 et B1 |
| ORI-04 | Les fonctionnalités, habilitations, protections et comportements métier existants sont conservés. | T02 §8 ; T04 |
| ORI-05 | Graphie officielle : **diSPo**. La conséquence sur la valeur par défaut de `DISPO_NAME` reste à arbitrer (G14). | T03 §5 ; T04 G14 |
| ORI-06 | Intégrer le nouvel emblème après validation visuelle ; étudier les variantes du logo et leurs usages. | T03 §5 ; T04 G13 |
| ORI-07 | Les notifications push sont obligatoires en v0.2 ; cet arbitrage n'est pas rouvert. | T01 D8 |
| ORI-08 | Il n'existe plus d'échéance ferme début janvier 2027. | T01 B18 (E1) |
| ORI-09 | Les missions 08 et 09 restent hors du périmètre obligatoire de la v0.2. | T01 C3 |
| ORI-10 | Les décisions définitives de disposition, de dimensions, de typographie, de sélection et de branding restent soumises à validation humaine. | T04 §2 |
| ORI-11 | La rédaction définitive du cahier des charges et les arbitrages relèvent du pilotage ChatGPT et du responsable du projet. | — |

## Retours de la présentation du 13 décembre 2026

**DEC-01 · Intégration des retours.** Le responsable du projet a communiqué
le bilan dans le cadrage C6.1 du 13 décembre 2026. Les retours des agents
sont globalement positifs. Le bilan répond au point D2 de T01 et suit le
classement proposé en T04 §4.

Les agents ont exprimé les priorités suivantes pour les évolutions après
la v0.2, dans cet ordre.

1. Indicateurs de couverture opérationnelle.
2. Agenda partagé du centre, notamment les manœuvres et les notifications
   associées.
3. Inventaire et gestion du matériel.

Le périmètre obligatoire de la v0.2 reste celui du 11 décembre 2026.
Les versions de livraison de ces évolutions restent à fixer.
[Programme d'évolutions](../../../ROADMAP.md#après-la-v02--programme-dévolutions)

Le responsable confirme pour C6.2-A que les deux observations concernent
les cinq matrices de l'application. La gestion des profils présente des
profils d'habilitations en ligne. Les quatre autres matrices présentent
des agents. C6.2 comparera les variantes sur maquette avant leur
développement en C6.3b. Les solutions visuelles restent à arbitrer.
[Inventaire complémentaire](../../design/mission-05-c6/INVENTAIRE_MATRICES.md)

### C6-O01 · Hauteur des matrices

Sur l'écran plus petit du PC du chef de centre, seules une ou deux lignes
sont visibles. Le défilement vertical de la page ne suffit pas à agrandir
la zone visible et le chef de centre réduit le zoom du navigateur.

Les essais du 13 décembre 2026, réalisés sur la préproduction dans le
mode adaptatif de Firefox et communiqués par le responsable, confirment
le manque de hauteur utile.

| Dimensions | DPR | Lignes d'agents visibles |
|---|---|---|
| 1 280 × 800 | 1 | Trois lignes complètes |
| 1 280 × 600 | 1 | Deux lignes |

Le responsable a ensuite signalé une seule ligne complète à 1 280 × 600
sur la matrice des habilitations, où les en-têtes occupent une grande
part de la hauteur. Le défilement du menu latéral fonctionne correctement.

L'inventaire C6.2-A a identifié un plafond commun de 240 px dans cette
configuration PC, en-têtes compris. La hauteur des en-têtes, des lignes
et le recouvrement par la barre de validation selon l'écran restent à
mesurer ensemble sur le rendu réel.
[Analyse des règles CSS](../../design/mission-05-c6/INVENTAIRE_MATRICES.md#hauteur-et-défilement--c6-o01)

Viser une utilisation confortable à 100 % de zoom, avec une hauteur
adaptée à l'espace disponible et un défilement naturel. Conserver les
en-têtes utiles et l'accès aux actions de validation, ainsi que les
modifications en cours. Les variantes de défilement sont à examiner
au regard de la convention B05 en vigueur.
[Convention B05](../../design/mission-04-sexies-b/CONVENTIONS.md#b05--listes-tableaux-et-matrices)

### C6-O02 · Encombrement des colonnes d'identification

Les essais Firefox du 13 décembre 2026 confirment l'encombrement des
premières colonnes d'identification. Le libellé « Matricule » se répartit
sur deux lignes et seules trois colonnes de qualifications sont visibles.

L'orientation validée prévoit de pouvoir masquer individuellement les
colonnes d'identification facultatives, d'optimiser les largeurs et les
espacements, et de mémoriser les préférences par utilisateur et par
matrice. Une commande permet de réinitialiser l'affichage des colonnes.

Dans les lignes d'agents, le nom et le prénom restent visibles. Dans la
gestion des profils, c'est le nom du profil qui identifie la ligne.
L'identification doit rester sans ambiguïté, y compris pour les homonymes,
et son repère principal doit rester visible lors du défilement horizontal.
Le changement d'affichage préserve les tris, les filtres, les sélections
et les modifications en cours. Il est sans effet sur les données, les
habilitations et les traitements métier.

Vérifier les colonnes réellement présentes dans chaque matrice avant
d'arrêter la liste de celles qui pourront être masquées. L'inventaire
C6.2-A relève notamment que la gestion des profils doit conserver
l'identification du profil, avec ses propres contraintes d'affichage.
[Colonnes et contraintes](../../design/mission-05-c6/INVENTAIRE_MATRICES.md#colonnes-et-identification--c6-o02)

### C6-O03 · Navigation depuis le mois sur mobile

Exigence v0.2. Une préférence individuelle, associée au compte de
l'agent, choisit la destination d'un toucher sur une journée du
calendrier. Élargie après C6.2-E aux trois vues mobiles, avec une
préférence indépendante pour chacune :

| Vue | Destinations | Défaut (comportement actuel) |
|---|---|---|
| Jour | Vue actuelle, Semaine, Mois | Vue actuelle |
| Semaine | Vue actuelle, Jour, Mois | Jour |
| Mois | Vue actuelle, Jour, Semaine | Jour |

« Vue actuelle » sélectionne la date sans changer d'affichage. La date
sélectionnée est conservée dans tous les cas. Le réglage se fait dans le
menu « … » de chaque vue, avec une coche sur le choix actif. Il n'interfère
pas avec la consultation, la déclaration ou la modification des créneaux.
Le comportement PC ne change pas.

Maquette dans l'espace 03 de la galerie (mémorisation locale). Intégration
prévue en C6.4c avant la v0.2, avec mémorisation dans le compte de l'agent
et accès depuis ses préférences personnelles.

**Sélecteur de vues facultatif.** Le menu « … » propose « Masquer le
sélecteur de vues », puis « Afficher le sélecteur de vues ». Une fois
masquée, la ligne Jour / Semaine / Mois ne prend plus aucune place, ce qui
agrandit le calendrier (50 px à 390 px dans la maquette). Le menu donne
alors un accès direct aux trois vues. La préférence est commune aux trois
vues mobiles, avec le sélecteur visible par défaut. La date et la vue
active sont conservées, et le PC ne change pas. Intégration en C6.4c avec
les autres préférences C6-O03, mémorisées dans le compte de l'agent.

**Exigence de non-régression pour C6.4c.** Sur mobile, en vue Jour ou
Semaine, toucher un horaire libre d'une piste ouvre directement le
formulaire de déclaration, prérempli avec la date et l'heure touchées
(comportement actuel de l'application). La navigation configurable C6-O03
ne concerne que les zones de sélection des journées (bandeau des jours,
cases du mois). Elle ne doit intercepter ni les pistes horaires, ni la
consultation et la modification des créneaux existants. La maquette ne
reproduit pas ce toucher, sans correction prévue. Vérification
obligatoire lors de la recette applicative avant la v0.2.

### C6-O04 · Menu secondaire mobile « … »

Remplacer le panneau de gros boutons par une liste verticale compacte.
Masquer la rubrique générale « Détail des créneaux » du menu et
supprimer la légende conformément à G8. L'accès au détail individuel
des créneaux est préservé. Cadrage en C6.2-D, implémentation prévue en
C6.4c.

### C6-O05 · Modification de l'adresse e-mail

Exigence avant la v0.2. Le formulaire existant de modification de
l'adresse e-mail devient aussi accessible depuis le crayon de la
rubrique Identité, et reste accessible dans Compte et sécurité. Le
formulaire, les validations et la logique serveur existants sont
réutilisés. Aucune demande administrative n'est réintroduite pour
l'adresse e-mail, et les autres arbitrages concernant l'identité ne
changent pas. Traitement envisagé en C6.3b ou dans un correctif dédié
avant la v0.2.

Ces trois observations ne sont pas encore implémentées.

### C6-O06 · Demandes administratives individuelles

Retour des agents du 13 décembre 2026, consigné pendant C6.2-E.
Exigence avant la v0.2.

**Orientation souhaitée**
- Un agent peut toujours transmettre plusieurs modifications à la fois.
- Chaque modification métier indépendante est présentée au gestionnaire
  comme une demande individuelle.
- Les informations indissociables restent ensemble.
- Le commentaire global du dossier est supprimé.
- Les commandes « Tout accepter » et « Tout refuser » sont supprimées.
- Le parcours de décision est simplifié, surtout sur mobile.

**Objectif** : réduire les panneaux imbriqués, les commandes redondantes
et le défilement nécessaire au traitement d'une demande.

**Étude à mener avant la v0.2** : architecture technique, modèle de
données, et conséquences sur les habilitations, les compteurs, les
notifications et la journalisation. Rien n'est implémenté à ce stade, et
le parcours actuel ne fait l'objet d'aucun perfectionnement graphique
supplémentaire.

**Complément du 17 décembre 2026 (C6.3b-2)** : le traitement reste trop
volumineux. Objectifs : traitement plus compact ; suppression des
informations et commandes redondantes ; présentation individuelle par
modification métier ; parcours de soumission et de décision simplifiés,
surtout sur mobile.

**Affectation** : C6.6, par décision de pilotage du 17 décembre 2026.
Obligatoire avant la clôture de C6, vérifiée en C6.7.
[Décisions de pilotage](#décisions-de-pilotage-du-17-décembre-2026)

### Pistes à examiner en C6.2

Les variantes suivantes restent soumises à l'arbitrage visuel du
responsable.

- Défilement vertical naturel.
- Regroupement et repli des filtres.
- Légende repliable.
- Accès aux instructions à la demande.
- Présentation compacte du grade.
- Regroupement éventuel du nom et du prénom.
- Visibilité personnalisable des colonnes.
- Encombrement des en-têtes.
- Comportement de la matrice lorsque la barre de validation des
  modifications apparaît.

## Décisions sur les frises PC

Le responsable valide la direction graphique de la **proposition C6**
réglée selon le tableau ci-dessous. Cette décision fait foi pour la
préférence générale. Le choix global « Application actuelle » figurait
dans l'export provisoire de la galerie.

| Réf. | Décision validée pour les frises PC |
|---|---|
| G1 | Hauteur fixe de référence de 52 px, créneaux de 42 px, marge verticale minimale de 5 px et arrondi de 4 px. La ligne peut s'adapter aux situations particulières, notamment à l'heure répétée. |
| G2 | Fond uni. Les périodes non déclarées sont sans hachures et restent distinctes de l'indisponibilité explicite IND. Les motifs qui signalent les anomalies temporelles restent distincts. |
| G3 | Quadrillage à deux niveaux C5. |
| G4 | Barre verticale rouge au début de la ligne du jour courant et trait rouge à l'heure actuelle. Le fond de la journée conserve sa teinte ordinaire. |
| G5 | Format intermédiaire, colonne de référence de 100 px. |
| G11 | Cadre orange fermé et continu autour de la journée sélectionnée, du libellé jusqu'au bout de la piste. La sélection conserve les couleurs ordinaires du libellé, de la ligne, de la piste et des créneaux. Si le jour courant est sélectionné, le cadre coexiste avec les deux repères rouges de G4. Le focus clavier garde son contour distinct. |

**C6.2-B-O01 · Cadre de sélection.** La recette humaine a signalé un
contour discontinu, particulièrement sur le fond teinté. Le cadre de la
proposition est corrigé dans la galerie. La contre-recette humaine a
confirmé G4 et G11. L'observation est clôturée.
[Correction de recette](../../design/mission-05-c6/FRISES_PC.md#correction-du-cadre-de-sélection)

**C6.2-B-O02 · Axe horaire en lecture seule.** La carte de la proposition
C6 suit désormais la hauteur de ses contenus et l’axe mesure 21 px.
Correction vérifiée dans Firefox aux quatre formats de référence en
clair et sombre. Le responsable a validé la dernière contre-recette
humaine. L'observation est clôturée.
[Correction et vérifications](../../design/mission-05-c6/FRISES_PC.md#correction-de-la-hauteur-de-laxe-horaire)

## Décision G8 pour C6.2-C

Le responsable décide de supprimer entièrement la légende permanente
et le bouton **Légende**, et de conserver les libellés des créneaux.
L’application de cette décision est prévue dans le prochain lot C6.2-C.

## Décisions sur les commandes et la navigation PC

Le responsable valide la recette humaine de C6.2-C, notamment le repli
automatique et le déploiement au survol. Les valeurs ci-dessous sont
les valeurs de référence de la proposition C6 dans la galerie. Elles ne
modifient pas G1 à G5 et G11, quels que soient les réglages locaux.
[Comparaison et recette](../../design/mission-05-c6/COMMANDES_NAVIGATION.md)

| Réf. | Décision validée |
|---|---|
| G6 | Barre de commandes intégrée dans la carte, « + Déclarer » à droite. Accès à une date par le bouton de période avec icône, inspiré de B08. « Aujourd'hui » après la période. Libellé de semaine avec la plage de dates et le numéro de semaine. Libellé exact « Copie dates ». « Déclarer » et « Copie dates » présents dans toutes les vues PC et mobiles, sous réserve des habilitations. |
| G8 | Suppression complète de la légende dans toutes les vues des calendriers PC et mobiles, mois compris. Aucun bouton ni accès de substitution. Libellés des créneaux et identification individuelle conservés. |
| G10 | Liens du menu de 13 px, gris secondaire, style B08. Titres de groupe en capitales espacées de 10 px. Repère actif en barre arrondie de 3 px. En-tête de 64 px. |
| G15 | Repli automatique sous 1 100 px. Déploiement temporaire au survol, en superposition, sans déplacement ni redimensionnement du contenu. Délai de fermeture de référence de 350 ms. Choix manuel prioritaire et mémorisé. Accès équivalent au clavier. Aucun déclenchement au survol sur appareil exclusivement tactile. |

**Clôture de la recette C6.2-C.** La validation humaine finale est
acquise. Deux limites restent suivies, sans bloquer la clôture de la
maquette : VER-15 et VER-16.

## Décisions sur les calendriers mobiles

Le responsable valide la recette humaine de C6.2-D : rendu graphique des
calendriers mobiles, menu secondaire et sélecteur intégré Date / Heure /
Minute. Les valeurs ci-dessous sont les valeurs de référence de la
proposition C6 dans la galerie. Elles ne modifient aucun arbitrage PC.
[Comparaison et recette](../../design/mission-05-c6/CALENDRIERS_MOBILES.md)

| Réf. | Décision validée |
|---|---|
| G7 | Barre temporelle fixe sur deux lignes : flèches, période courte et menu « … » sur la première ; sélecteur segmenté Jour / Semaine / Mois en toutes lettres sur la seconde. Menu secondaire en liste ancrée au bouton. « Déclarer » flottant. Sélecteur d'agent en puce compacte dans l'en-tête. Navigation principale inférieure permanente. « Déclarer » et « Copie dates » accessibles depuis toutes les vues, selon les habilitations. |
| G8 | Confirmé sur mobile : suppression complète de la légende, sans accès de substitution ; détail individuel des créneaux conservé. |
| G16 | Retrait latéral et arrondi des créneaux de 4 px. Calendrier bord à bord. Mini-frises mensuelles : piste de 24 h sous le numéro du jour. |
| G17 | Présentation et fonctionnement de la maquette validés : ouverture depuis la date ou l'heure de chaque borne, trois roues indépendantes Date / Heure / Minute au pas d'une minute, aucun clavier virtuel ni bouton de saisie manuelle sur mobile, validation explicite et annulation sans modification, dates éloignées par le mini-calendrier, conventions de minuit et de 24:00 conservées. La suppression définitive de la saisie manuelle mobile est conditionnée à la recette physique (VER-17). Saisie clavier PC inchangée. |

**Clôture de la recette C6.2-D.** La validation humaine finale est
acquise. C6-O03 : conception retenue, tests automatisés conformes ; la
vérification humaine des destinations Jour et Semaine est conservée pour
l'intégration (VER-18). C6-O04 : menu secondaire validé. Limites suivies :
C6.2-D-O01, VER-17 à VER-20.

### C6.2-D-O01 · Retour à la ligne à 430 px

Dans la variante de barre à une ligne, le retour à la ligne est
déséquilibré à 430 px. Non bloquant : cette variante n'est pas retenue.

### Identité visuelle à cadrer en C6.2-G et C6.5

À traiter avant la v0.2, sans implémentation à ce stade : préférence du
responsable pour l'emblème B08 plutôt que le calendrier rouge actuel ;
logo facultatif du centre ; identité propre de diSPo conservée même en
présence du logo du centre ; cohérence entre PC, mobile, favicon et
future icône PWA (G13).

C6.2-G a présenté ces éléments dans l'espace 06 de la galerie. Les
décisions figurent dans la section
[Décisions sur l'identité visuelle](#décisions-sur-lidentité-visuelle).

## Décisions sur les composants administratifs

Le responsable valide la recette humaine de C6.2-E. Les valeurs ci-dessous
sont les valeurs de référence de la proposition C6 pour les composants
administratifs. G10 et les arbitrages précédents sont conservés ; G11 reste
inchangé pour les frises PC.
[Comparaison et recette](../../design/mission-05-c6/COMPOSANTS_ADMINISTRATIFS.md)

| Réf. | Décision validée |
|---|---|
| G9 | Texte courant administratif de 14 px, titres de page de 20 px, titres de section de 16 px. Champs à 16 px sur mobile. |
| G11 (administration) | Sélection par fond neutre et barre latérale foncée. Onglet actif (soulignement de 3 px en couleur d'accent) et focus clavier (contour bleu) traités distinctement. Couleurs d'état réservées aux états métier. |
| G12 | Variante a : bordures discrètes pour les cartes et les boutons secondaires, bordures contrastées pour les champs. Séparateurs fins, une carte par bloc. Lignes de tableau d'au moins 40 px. |

**Clôture de la recette C6.2-E.** La validation humaine finale est
acquise. Corrections intégrées à la maquette :
- **C6.2-E-O01** : annuaire mobile densifié ; carte d'agent compacte avec
  le libellé « Mat. », coordonnées avec icônes, « Actif » non répété ;
- **C6.2-E-O02** : menu « … » des listes administratives mobiles, en liste
  compacte, convention à réutiliser pour les autres listes et les
  matrices.

C6-O06 est consigné pour étude avant la v0.2. C6.3 mutualisera les styles
communs que les maquettes dupliquent.

## Premières observations de recette C6.2-F

Le responsable valide le style général des matrices, le mode étendu et
le principe du redimensionnement et du compactage des colonnes.

| Réf. | Retour et correction dans la proposition C6 |
|---|---|
| C6.2-F-O01 | Les listes d’archives dans une cellule pouvaient étirer la ligne à faible largeur. La cellule présente une icône et un compteur. Elle ouvre le détail en lecture seule. Mesure Firefox à 1 280 × 600 : la ligne aux cinq archives passe de 1 065 à 101 px ; on gagne 2 lignes entières en mode normal et 3 en mode étendu. |
| C6.2-F-O02 | Le panneau **Colonnes visibles** couvre la visibilité seule. Les groupes repliables affichent un compteur et une case à trois états. Les choix sont immédiats et mémorisés. Le redimensionnement dispose de ses propres commandes dans les en-têtes. |
| C6.2-F-O03 | Le menu « … » conserve son style. Il conserve le compactage et regroupe les trois choix de restauration sous **Rétablir l’affichage**. Le libellé **Colonnes visibles** est commun au menu et à la barre développée. |

[Rapport et vérifications des corrections](../../design/mission-05-c6/MATRICES.md#premières-corrections-de-recette-humaine)

## Décisions sur les matrices

Le responsable retient la **proposition C6** de Codex (commit `884b43f`),
avec les corrections C6.2-F-O01 à O03, comme référence définitive des
cinq matrices. C6.2-F est clôturé.
[Décision et mesures](../../design/mission-05-c6/MATRICES.md#décision-du-14-décembre-2026)

Sont validés :
- le style général et le mode étendu ;
- les colonnes d’identification fixes ;
- le masquage individuel et par groupe ;
- le redimensionnement adaptatif et le compactage global ;
- le panneau simplifié **Colonnes visibles** ;
- les menus secondaires ;
- les archives compactes avec détail consultable ;
- les commandes adaptatives ;
- les présentations mobiles de la proposition ;
- les préférences indépendantes par matrice ;
- l’extensibilité des catalogues et des domaines d’habilitations.

Les **intitulés horizontaux** sont la présentation de référence des
en-têtes.

**Contre-proposition non retenue.** Une révision ergonomique de Claude
Code (Anthropic) a été comparée à titre expérimental. Elle proposait des
cellules sur une ligne, une rangée unique de commandes et des menus par
colonne. Le responsable ne la retient pas. Son ergonomie n’apporte pas
assez au regard de celle, déjà satisfaisante, de la proposition, de la
fréquence d’utilisation des matrices et du temps de conception. Elle a été
retirée de la galerie. Aucune nouvelle recherche ergonomique n’est
engagée.

Cette validation porte sur la direction graphique et ergonomique des
maquettes. Les vérifications physiques et applicatives restent à faire :
VER-14 et VER-21.

## Décisions sur l'identité visuelle

Le 14 décembre 2026, le responsable valide définitivement la proposition
C6 de l'espace 06, avec les réglages ci-dessous. G13 et G14 sont clos.
Ce sont les valeurs de référence de la galerie.
[Comparaison, décision et orientation pour C6.5](../../design/mission-05-c6/IDENTITE_VISUELLE.md)

| Réf. | Décision validée |
|---|---|
| G13 | Variante b : le logo du centre remplace l'emblème principal, accompagné de la mention « diSPo » et de son repère graphique (emblème de 16 px), comme dans la maquette. Sans logo personnalisé : emblème B08. Gamme : bouclier plein à 16 px, traits épaissis de 24 à 32 px, emblème B08 d'origine à partir de 40 px. Favicon et icônes PWA toujours diSPo, jamais le logo du centre. Logos personnalisés lisibles dans les deux thèmes. Nom complet du centre accessible lorsqu'il est tronqué. |
| G14 | Variante b : graphie officielle « diSPo » fixe. `DISPO_NAME` n'intervient plus dans l'identité affichée. Le paramètre n'est ni supprimé ni modifié dans l'application à ce stade. Son devenir et la compatibilité des configurations existantes sont documentés pour C6.5. |

**Références communes pour C6.3 et C6.5.**
- En-tête PC de 64 px (G10) et en-tête mobile de 56 px.
- Les propositions des espaces 04 et 05 de la galerie appliquent 64 px
  aux deux formats. L'intégration suit cette distinction.
- L'affichage facultatif du logo du centre dans la page Menu mobile est
  prévu à l'intégration, sans nouvelle phase de maquettage.

**Galerie.** La consultation de B08 depuis le comparateur ne modifie plus
durablement les préférences locales de la galerie B08 originale.

### Intégration C6.5 du 20 décembre 2026

Le responsable valide la recette graphique de C6.5. G13 b et G14 b sont
intégrés dans l'application.
[Livraison C6.5](../../LIVRAISON_MISSION_05_C6_5.md)

| Réf. | Décision validée |
|---|---|
| D1 | Objet des courriels : « diSPo · Nom du centre », ou « diSPo » seul sans nom de centre. |
| D2 | Gamme des trois emblèmes G13 validée définitivement sur la planche comparative (16, 24-32, 40 px et plus ; clair et sombre). |
| D3 | Forme du logo du centre déduite automatiquement de ses proportions (horizontal au-delà de 3:2), sans nouveau réglage ni migration. Proportions d'origine préservées. |
| D4 | Favicons SVG et ICO (16, 32, 48) conservés. |

VER-22 reste ouvert pour C6.7 (navigateurs et appareils réels, DPR 2
et 3, logos de centre réels) et pour le jalon PWA (masques Android et
iOS).

## Clôture de C6.2

C6.2-G est clôturé, et avec lui l'ensemble de C6.2 (lots A à G), le
14 décembre 2026. La
[synthèse des décisions C6.2](../../design/mission-05-c6/SYNTHESE_C6_2.md)
résume pour l'intégration les arbitrages consignés dans ce registre, qui
fait foi.

Restent ouverts :
- les observations C6-O03, C6-O05, C6-O06 et C6.2-D-O01 ;
- les vérifications VER-01 à VER-22 ;
- les décisions DEC-02 à DEC-08.

## Recette C6.3a et observation reportée

Le pilotage et le responsable valident techniquement C6.3a et affectent
**C6.3a-O01** à **C6.4a**. L’observation est reproduite sur les glissières
Début et Fin de l’éditeur hebdomadaire sous Firefox et Chromium avec
l’image candidate C6.3a. Son antériorité est établie par analyse statique.
L’essai sur l’ancienne image n’a pas été effectué. Le rapport de recette
sert de référence pour le cadrage C6.4a.
[Recette et suivi C6.3a](../../LIVRAISON_MISSION_05_C6_3A.md#c63a-o01--glissières-de-léditeur-hebdomadaire)

## Livraison C6.3b

C6.3b intègre dans l’application G9, G10, G11 (administration), G12, G15,
C6-O01, C6-O02, C6-O04, C6-O05, C6.2-E-O01 et O02, et C6.2-F-O01 à O03. Les
sous-étapes C6.3b-1 à C6.3b-6 ont été validées par le responsable le
17 décembre 2026. C6.3b-7 consolide la livraison ; sa recette finale est
validée le 18 décembre 2026 et clôture C6.3b.
[Rapport de livraison C6.3b](../../LIVRAISON_MISSION_05_C6_3B.md)

Décisions de réalisation acceptées au cadrage (A1 à A5) :

| Réf. | Décision |
|---|---|
| A1 | Migration additive `0038` : réglages d’affichage des matrices liés au compte (C6-O02) |
| A2 | 14 / 20 / 16 px et bordures discrètes limités à l’administration ; écrans opérationnels en C6.4 |
| A3 | En-tête du calendrier mobile ramené à 56 px, comme ailleurs |
| A4 | Lien « Exporter les agents » dans le menu « … » de l’annuaire, selon les droits |
| A5 | Onglets entre les matrices conservés |

Arbitrages et corrections du responsable pendant la recette :

| Réf. | Décision |
|---|---|
| C6.3b-2 | Noms longs et intitulés jamais tronqués dans les listes et matrices |
| C6.3b-6 | Affichage compact par défaut des cinq matrices, sur PC et mobile ; préférences enregistrées respectées ; développement possible par colonne ou global |
| C6.3b-6-O05 | « Tout rétablir » (largeurs, compactage, visibilité) en commande principale, avec focus initial sans action ; « Largeurs » et « Visibilité » conservés |
| C6.3b-6-O07 | Vue Par agent / Par profil : une carte par catégorie, éléments en lignes compactes, grille de cartes sur PC, une carte par rangée sur mobile |

Le rapport de livraison détaille les observations C6.3b-5-O01 et
C6.3b-6-O01 à O08, toutes corrigées. C6.3b-6-O08 (confirmation de départ
provoquée par le remplissage des mots de passe) est un défaut antérieur à
C6.3b.

## Décisions de pilotage du 17 décembre 2026

**C6.4a** conserve **C6.3a-O01** (perte du focus clavier des glissières
de l’éditeur hebdomadaire PC).

**C6.6** reçoit deux évolutions, **obligatoires avant la clôture de C6**
et **vérifiées en C6.7** :
- la mutualisation des cartes par catégorie entre les vues individuelles
  des matrices, Mon profil et les fiches agents (onglets Fonctions,
  Qualifications et Habilitations). Les présentations sont partagées ; les
  traitements métier, les demandes et les contrôles d’habilitation restent
  distincts. Le travail restant est décrit dans le
  [rapport C6.3b](../../LIVRAISON_MISSION_05_C6_3B.md#étude--cartes-par-catégorie-dans-la-fiche-agent-et-mon-profil) ;
- la simplification et le compactage du traitement des demandes
  administratives ([C6-O06](#c6-o06--demandes-administratives-individuelles)).

**Stratégie mobile à long terme** :
- la PWA est la solution mobile pérenne de diSPo ;
- la PWA et les notifications push sont obligatoires pour la v0.2 ;
- aucune application native Android ou iOS n’est planifiée, et aucune
  publication sur les stores n’est prévue ;
- une solution hybride ou native ne sera étudiée que si un besoin métier
  concret justifie de dépasser les capacités de la PWA ;
- tous les futurs modules intègrent l’ergonomie mobile dès leur
  conception ;
- une aide à l’installation de la PWA, adaptée au système utilisé, est
  proposée depuis la page de connexion. Elle fait partie de la v0.2 ;
- un générateur de QR code d’accès à l’instance, notamment pour
  l’affichage en caserne, est facultatif pour la v0.2, selon le temps
  disponible.

Ces décisions PWA sont documentaires : aucun développement n’est engagé.

## Livraison C6.4a

Le responsable valide la frise PC commune en lecture et en édition et
les libellés reprojetés. G1 à G5 et G11 sont intégrés dans la vue Semaine.
Le cadre continu et l’axe compact validés en C6.2-B sont repris dans
l’application. Les deux occurrences gardent chacune un créneau de 42 px
dans une ligne de 104 px (VER-04).

**C6.3a-O01 est résolue.** Les glissières gardent le focus pendant la
projection et restent quittables par Tab. Les bornes réellement en
lecture seule gardent leur désactivation native. Pour C52C-O02, l’annonce
distingue la position de la glissière et la borne exacte, avec
l’occurrence si nécessaire. La restitution avec un lecteur d’écran réel
reste à vérifier. Le contraste forcé a été contrôlé en émulation
Chromium. L’essai Windows réel reste ouvert (VER-07).

Les commandes PC, la légende et D3 restent en C6.4b. Les adaptations
mobiles et les autres observations conservent leurs affectations.
[Rapport de livraison C6.4a](../../LIVRAISON_MISSION_05_C6_4A.md)

## Livraison C6.4b

Le responsable valide définitivement la recette humaine de C6.4b, ainsi
que les décisions de réalisation R-01 à R-03. **C6.4b-O01**
(en-tête du Mois devant le menu du sélecteur d’agents, conflit
d’empilement antérieur au lot) est corrigée et sa contre-recette
validée. L’observation est clôturée. G6 et G8 sont intégrés dans
les vues PC de la Semaine, en lecture et en édition, et du Mois : barre
solidaire de la carte, bouton de période, « Aujourd’hui », « Copie
dates » et « + Déclarer » à droite selon les droits. La légende PC est
supprimée et le `+` flottant disparaît sur PC seulement. D3 (VER-01) est
vérifié par mesure à 1 024 × 800 et 1 024 × 768. **R-01** : le bouton de
période commande aussi le panneau latéral du mini-calendrier validé en
C2-R06 et R09. Le mobile reste en
C6.4c.
[Rapport de livraison C6.4b](../../LIVRAISON_MISSION_05_C6_4B.md)

## Livraison C6.4c

Le responsable valide la recette humaine de C6.4c, faite sous Firefox en
mode adaptatif, ainsi que les décisions de réalisation R-04, R-06 et
R-08. Intégrations :
- **G7** : barre basse à deux lignes et sélecteur segmenté ;
- **G8 mobile** : ni légende ni détail général. Détail individuel
  conservé ;
- **G16** : retrait et rayon de 4 px, calendrier bord à bord, mini-frise
  du Mois ;
- **C6-O04** : menu « … » en liste ;
- **C6-O03** : destination du toucher d’une journée par vue, plus le
  masquage du sélecteur de vues. Ces préférences sont rattachées au
  compte et validées par le serveur ;
- **G17** : sélecteur Date / Heure / Minute du formulaire mobile.

Décisions de réalisation :
- **R-04** : le « … » du Mois PC, qui ne portait que la légende et le
  détail général, est retiré en application de G8 ;
- **R-06** : la saisie au clavier mobile reste accessible derrière un
  bouton. Son retrait définitif reste conditionné à VER-17 ;
- **R-08** : l’heure répétée n’a qu’une entrée, la seconde occurrence
  étant retenue. VER-20 reste ouvert.

La recette physique Android et iPhone est reportée à C6.7. Les aperçus D
et la convention commune des hachures de T04 sont reportés à C6.6, sans
perte d’exigence.
[Rapport de livraison C6.4c](../../LIVRAISON_MISSION_05_C6_4C.md)

## Arbitrages et livraison C6.6

Plan validé le 20 décembre 2026, avec les décisions suivantes :
- **A-1** : O07 est la référence définitive des cartes par catégorie, soit
  une carte par catégorie avec des lignes compactes, commune aux matrices,
  à Mon profil et aux fiches agents ;
- **A-2** : une ligne par élément de demande indépendant ; les éléments
  indissociables restent ensemble ;
- **A-3** : plus de commentaire global dans les nouvelles demandes et
  décisions. Les commentaires historiques restent lisibles et les motifs
  sont donnés par élément ;
- **A-4** : les compteurs portent sur les éléments à traiter. Le journal
  enregistre chaque élément, rattaché à sa demande. Les notifications
  restent regroupées.

Maquette [C6-O06](#c6-o06--demandes-administratives-individuelles)
validée le même jour, avec compléments :
- **J2** : justification facultative par élément ; migration additive
  autorisée ; commentaires historiques conservés sans recopie ;
- **traitement indépendant** : acceptation, refus avec motif obligatoire,
  ou classement sans suite. La demande reste en attente jusqu'au dernier
  élément ;
- **Classer sans suite** : réservé aux demandes devenues sans objet ou
  dont la situation a changé depuis le dépôt. Confirmation explicite et
  motif obligatoire, prérempli avec la cause connue. Jamais automatique,
  sans modification des données métier, sorti du compteur, tracé et
  visible dans Mes demandes. Il n'est assimilé ni à un refus ni à une
  acceptation (états « Classée sans suite » et « Clôturée ») ;
- **garanties** : contrôle des habilitations côté serveur, atomicité,
  protection contre la concurrence et la double soumission, journal par
  élément, traçabilité des anciennes demandes.

Réalisés en C6.6 : aperçus D sous G2, T04 étant reporté de C6.4c ;
composant commun des cartes ; fiches agents et Mon profil ; C6-O06
(migration 0040) ; résidus tactiles. Part C6.6 de VER-21 : émulation
tactile Chromium sans écart.

Recette humaine du 20 décembre 2026 : satisfaisante. Le responsable valide :
- le style d'action principale de « Confirmer le classement » ;
- « Partiellement acceptée » pour un mélange d'acceptations et de
  classements ;
- la conservation des justifications et des motifs ;
- les hachures et les aperçus D.

Corrections demandées puis validées en contre-recette le même jour :
- **C6.6-O01** : cartes en colonnes adaptées à la largeur, avec un
  chevron, les états et dates des matrices, et sans recherche par carte
  hors des matrices ;
- **C6.6-O02** : décisions depuis la liste, sans page intermédiaire, et
  une carte par agent ;
- **C6.6-O03** : retrait de l'onglet « Mes responsabilités ».

O01 à O03 sont clos.

Règle transversale des confirmations, applicable à toutes les
fonctionnalités : confirmation dans la carte ou la ligne ; modale pour les
cas complexes, les prévisualisations et les lots ; aucun changement de
page. Les parcours existants seront revus dans un futur lot ergonomique.
La refonte de Mes demandes et du dépôt côté agent est reportée.
[Conventions](../../design/mission-04-sexies-b/CONVENTIONS.md#confirmations-et-prévisualisations--règle-transversale-c66)
[Rapport de livraison C6.6](../../LIVRAISON_MISSION_05_C6_6.md)

## Recette et clôture C6.7

Plan validé le 27 décembre 2026, avec les précisions suivantes : pas
d'anticipation du jalon PWA, suites globales réservées à la
consolidation, logo réel utilisé uniquement dans l'instance temporaire,
exposition réseau limitée à la recette, et quatre statuts (validée, non
conforme, non réalisée, reportée).

- **C6.7-O01** (anomalie avérée, revue automatisée) : dans les matrices
  d'habilitations, la commande « Hérité » des sources du droit restait à
  25 px de haut en tactile, au lieu de 44 px. Une règle de C5 plus
  spécifique l'emportait. Corrigée dans `habilitations.css`, sans effet
  sur PC.
- **C6.7-A01** (arbitrage du responsable, 27 décembre 2026) : la recette
  physique avec le logo réel d'un centre a révélé un fond blanc ajouté en
  thème sombre. La pastille claire de C6.5 est supprimée : les logos de
  centre gardent leur transparence d'origine dans les deux thèmes, à tous
  les emplacements, avec les dimensions et proportions de C6.5. L'emblème
  diSPo n'est pas concerné.
- **Critères de recette** (décision du 27 décembre 2026) : le zoom à
  200 % et TalkBack sont retirés des critères, sans chantier dédié. Les
  acquis d'accessibilité existants sont conservés. C52C-O02 (restitution
  des glissières par un lecteur d'écran réel) est classée avec eux.
- **Évolutions inscrites, non réalisées** : catégories repliables dans
  les matrices en vue par agent (repliées par défaut sur mobile, ouvertes
  sur PC) ; composant commun de gestion des images (logos et photos de
  profil) après la v0.2 : redimensionnement, recadrage et
  prévisualisation, et sur mobile prise de photo ou sélection dans la
  galerie, caméra frontale privilégiée pour les photos de profil.

Recette humaine du 27 décembre 2026 validée : P0 à P10, P13 et P14
satisfaisants. Les arbitrages G1 à G17 et les décisions de C6 sont clos ;
DEC-02 à DEC-08 restent hors du périmètre de C6. **C6 est clôturé.**
[Rapport de livraison C6.7](../../LIVRAISON_MISSION_05_C6_7.md)

## État des arbitrages

### Arbitrages graphiques G1 à G17

Le tableau indique l'état des arbitrages. Les alternatives initiales et
leurs conséquences figurent dans le rapport de synthèse.
[T04 §2](T04_SYNTHESE_DECOUPAGE.md#2-arbitrages-graphiques-à-soumettre)

| # | Objet | Maquette C6.2 | Statut |
|---|---|---|---|
| G1 | Proportions de la frise PC | oui | validé pour les frises PC, 52 / 42 px, marge 5 px et arrondi 4 px |
| G2 | Fond de piste et sens des hachures | oui, clair et sombre | validé pour les frises PC, fond uni sans hachures pour le non déclaré |
| G3 | Quadrillage | oui | validé pour les frises PC, deux niveaux C5 |
| G4 | Jour courant | oui | validé pour les frises PC, barre et trait rouges sur fond ordinaire |
| G5 | Colonne des jours | oui | validé pour les frises PC, format intermédiaire à 100 px |
| G6 | Barre PC et emplacement de « Déclarer » (D1) | oui | validé (C6.2-C), barre dans la carte, « + Déclarer » à droite, « Copie dates » |
| G7 | Barre temporelle mobile | oui, avec essai tactile | validé (C6.2-D), barre sur deux lignes, vues en toutes lettres, liste ancrée, « Déclarer » flottant |
| G8 | Légende | C6.2-C | validé, suppression complète dans toutes les vues PC et mobiles, sans substitut, libellés des créneaux conservés |
| G9 | Taille du texte | oui | validé (C6.2-E), texte administratif 14 px, titres 20 / 16 px |
| G10 | Navigation latérale et en-tête | oui (avec G9) | validé (C6.2-C), liens 13 px, groupes en capitales 10 px, barre active 3 px, en-tête 64 px sur PC ; en-tête mobile de 56 px (C6.2-G) |
| G11 | Couleur de la sélection | oui | validé pour les frises PC, cadre orange continu seul, compatible avec les deux repères de G4 ; composants administratifs (C6.2-E) : fond neutre et barre latérale foncée |
| G12 | Bordures | oui (C6.2-E) | validé (C6.2-E), variante a, séparateurs fins, lignes d'au moins 40 px |
| G13 | Identité : emblème, variantes, usages | oui (C6.2-G) | validé (C6.2-G), variante b : logo du centre à la place de l'emblème avec mention diSPo ; emblème B08 et gamme 16 / 24-32 / 40 px ; favicon et icônes toujours diSPo ; intégré en C6.5 ; pastille claire supprimée en C6.7 (C6.7-A01) |
| G14 | Graphie et `DISPO_NAME` | oui (C6.2-G) | validé (C6.2-G), variante b : « diSPo » fixe, `DISPO_NAME` hors de l'identité affichée (devenir en C6.5) ; intégré en C6.5 |
| G15 | 1 024 px : repli de la barre latérale | oui | validé (C6.2-C), repli automatique sous 1 100 px et déploiement superposé au survol (350 ms) ; voir E-01 |
| G16 | Créneaux mobiles | oui (avec G7) | validé (C6.2-D), retrait et arrondi de 4 px, bord à bord, piste de 24 h |
| G17 | D-O07 : détection et saisie libre | oui (C6.2-D) | validé (C6.2-D), sélecteur à trois roues intégré en C6.4c ; saisie au clavier mobile conservée derrière un bouton (R-06), retrait conditionné à VER-17 |

### Autres décisions

| Réf. | Objet | Rapport |
|---|---|---|
| DEC-02 | Rédaction définitive et validation du cahier des charges C6 après les arbitrages visuels | T04 §5 |
| DEC-03 | Révision éventuelle des arbitrages déjà validés : C2-01, C2-R01, C2-R03, C2-R04, quadrillage C3, C52C-O04, C52B-O07 | T02 §1 ; T04 §2 |
| DEC-04 | Définition ou abandon des pistes E2 (V02-SEC, V02-MAINT, V02-DOC) | T01 D4 |
| DEC-05 | Orientation de confidentialité de C52D-O06 | T01 B3 |
| DEC-06 | Politique de conservation | T01 B14 |
| DEC-07 | Fenêtre de l'historique collectif (mission 06) | T01 B22 |
| DEC-08 | Absorption éventuelle de E1 par la mise à jour documentaire C6.7. Non tranchée en C6.7. **Tranchée le 27 décembre 2026** : correction des mentions obsolètes de janvier 2027 lors de la clôture du lot E ([CDC E §0](../../CDC_MISSION_05_E.md#0-arbitrages-du-27-décembre-2026)). | T04 §3 (B18) |

## Vérifications restant à réaliser

| Réf. | Vérification | Lot proposé | Rapport |
|---|---|---|---|
| VER-01 | Rendu à 1 024 × 800 avec panneau ouvert (D3). Mesuré en C6.4b, recette humaine C6.4b validée. Revue transversale C6.7 à 1 024 × 800 sans débordement ni erreur. | **Validée** (C6.4b, C6.7) | [Recette C6.4b](../../LIVRAISON_MISSION_05_C6_4B.md#vérifications-ciblées) · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-02 | Barre mobile compactée à 320 px, gestes et cibles. En C6.4c, mesures sur 90 cas de 320 × 568 à 430 × 932 et en paysage : aucune cible de la barre sous 44 px, aucun débordement, libellé de période entier. Gestes vérifiés. Recette humaine validée. | C6.4c (fait) | T02 §6 · [Recette C6.4c](../../LIVRAISON_MISSION_05_C6_4C.md#vérifications-ciblées) |
| VER-03 | Rendu sombre de la piste teintée et des hachures. Revue sombre C6.7 et recette physique des changements d'heure (P4) satisfaisantes. | **Validée** (C6.7) | T02 §9 ; T03 §7 · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-04 | Deux niveaux de l’heure répétée, 42 px par créneau sur une ligne de 104 px, vérifiés en lecture et en édition | C6.4a (fait) | [Recette C6.4a](../../LIVRAISON_MISSION_05_C6_4A.md#vérifications-ciblées-c64a-2-et-c64a-3) · T02 §5 |
| VER-05 | Hauteurs et rendus estimés marqués [H] dans T02 | C6.2 | T02 |
| VER-06 | Plancher de 16 px vérifié en C6.3a ; lisibilité et clavier virtuel validés sur OnePlus 15. Le zoom au focus sur iPhone physique n'est pas réalisé, faute d'appareil. | **Non réalisée** (iPhone), reprise au lot F | [Recette C6.3a](../../LIVRAISON_MISSION_05_C6_3A.md#résultats-de-recette) · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-07 | Contraste forcé vérifié en émulation Chromium (C6.3a, C6.4a) et sur la revue transversale C6.7 sans débordement ni erreur. Essai sous Windows réel non réalisé, faute d'appareil. | **Non réalisée** (Windows), reprise au lot F | [Recette C6.4a](../../LIVRAISON_MISSION_05_C6_4A.md#vérifications-ciblées-c64a-2-et-c64a-3) · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-08 | Seuil de 3:1 sur les bordures et contours (C6.3a, C6.3b). Recette transversale C6.7 : aucun texte sous 4,5:1 (3:1 en grand corps), clair et sombre, sur 315 mesures. | **Validée** (C6.3b, C6.7) | [Recette C6.3a](../../LIVRAISON_MISSION_05_C6_3A.md#résultats-de-recette) · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-09 | Styles présumés inutilisés (I9) avant tout retrait | facultatif | T03 §2 |
| VER-10 | Recette physique D (5 scénarios) et protections de fermeture sur mobile. Réalisée sur OnePlus 15 (Chrome Android) par le réseau local : P2, P3, P5 et P7 satisfaisants. | **Validée** (C6.7, Android) | T01 A2 à A4 · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-11 | Recette humaine des changements d'heure pour les calendriers et D (P4). | **Validée** (C6.7) | T01 A9 · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-12 | Suites complètes Django (deux configurations) et JavaScript, rejouées à la clôture de C6. | **Validée** (C6.7) | [Validation C6.7](../../LIVRAISON_MISSION_05_C6_7.md#validation-technique-finale) · T01 A13 |
| VER-13 | `DISPO_ORIGINE` et port ; écrans C1 ter sur smartphone physique | F | T01 D6, D7 |
| VER-14 | Les cinq matrices à 100 % : mesures complètes de C6.3b aux cinq formats ; revue transversale C6.7 à 1 366 × 768, 1 280 × 600 et 1 024 × 800 sans écart. | **Validée** (C6.3b, C6.7) | [C6-O01](#c6-o01--hauteur-des-matrices), [C6-O02](#c6-o02--encombrement-des-colonnes-didentification) · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-15 | G15 sur appareil réellement tactile : aucun déploiement au survol. Contrôlé sur OnePlus 15 physique en C6.3b-3 (M05). | C6.3b (fait) | [COMMANDES_NAVIGATION](../../design/mission-05-c6/COMMANDES_NAVIGATION.md) |
| VER-16 | Ergonomie des retours à la ligne de la barre de commandes en gestion d'autrui. En C6.4b, les actions passent sur une seconde ligne, alignée à droite, dès 1 280 px avec le sélecteur, sans chevauchement. Rendu accepté en recette humaine C6.4b. | C6.4b (fait) | [COMMANDES_NAVIGATION](../../design/mission-05-c6/COMMANDES_NAVIGATION.md) · [Recette C6.4b](../../LIVRAISON_MISSION_05_C6_4B.md#vérifications-ciblées) |
| VER-17 | Recette physique de G7 et G17. Android (OnePlus 15) : inertie, précision, gestes et absence de clavier virtuel satisfaisants (P1, P2). TalkBack retiré des critères de recette (C6.7). Zones système en PWA installée : reportées au jalon PWA. iPhone et VoiceOver : non réalisés, faute d'appareil. | **Validée** (Android) ; **reportée** (PWA) ; **non réalisée** (iPhone, lot F) | [CALENDRIERS_MOBILES](../../design/mission-05-c6/CALENDRIERS_MOBILES.md#à-vérifier-sur-android-et-iphone-réels) · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-18 | Vérification humaine des destinations Jour et Semaine depuis le mois (C6-O03). Destinations réglables par vue, vérifiées en C6.4c par tests et parcours ; recette humaine validée. | C6.4c (fait) | [C6-O03](#c6-o03--navigation-depuis-le-mois-sur-mobile) · [Recette C6.4c](../../LIVRAISON_MISSION_05_C6_4C.md#vérifications-ciblées) |
| VER-19 | Débordement de 8 px du menu « … » de l'application actuelle à 390 px, à confirmer sur l'application réelle. Résolu en C6.4c : nouveau menu en liste, borné par l'espace au-dessus de la barre, jamais hors de l'écran, 320 × 568 et paysage compris. | C6.4c (fait) | [CALENDRIERS_MOBILES](../../design/mission-05-c6/CALENDRIERS_MOBILES.md#constat-sur-le-rendu-actuel) |
| VER-20 | Sélection explicite de la première occurrence d'une heure répétée dans le formulaire classique : la transmission de l'occurrence demande un arbitrage. Non rouverte en C6.7. | **Reportée** (suivi, arbitrage à venir) | [CALENDRIERS_MOBILES](../../design/mission-05-c6/CALENDRIERS_MOBILES.md#changements-dheure--maquette-et-application) |
| VER-21 | Recette physique des matrices. Tactile réel sur OnePlus 15 satisfaisant (P9), après correction C6.7-O01 (cibles « Hérité » à 44 px). Zoom à 200 % et lecteurs d'écran retirés des critères de recette (C6.7), sans chantier dédié. Activation au clavier physique : non rejouée en C6.7, acquis C6.3b conservés. | **Validée** (tactile) ; **retirée** (zoom, lecteurs d'écran) ; clavier au lot F | [MATRICES](../../design/mission-05-c6/MATRICES.md#vérifications-et-recette-humaine) · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |
| VER-22 | Identité visuelle réelle. Favicons dans Chromium et Firefox sur PC et Chrome Android (DPR 3) : satisfaisants. Logo réel d'un centre dans les deux thèmes, à tous les emplacements, après l'arbitrage C6.7-A01 : validé (P13). Masques d'installation Android et iOS : reportés au jalon PWA. iOS : non réalisé. | **Validée** (favicons, logo) ; **reportée** (installation, jalon PWA) ; **non réalisée** (iOS) | [IDENTITE_VISUELLE](../../design/mission-05-c6/IDENTITE_VISUELLE.md) · [Rapport C6.7](../../LIVRAISON_MISSION_05_C6_7.md#vérifications) |

## Corrections et errata

| Réf. | Rapport | Constat | Correction |
|---|---|---|---|
| E-01 | T02 §6 (D3) et §9 | Le repli de la barre latérale y est présenté comme un arbitrage à part entière. | Correction apportée en T04 : le **repli manuel existe déjà**. Le bouton « Réduire le menu » (`app/planning/templates/planning/base.html` l.26-30 ; `app/planning/static/planning/js/navigation.js` l.5-30) mémorise son état dans `localStorage` (clé `dispo-navigation-compacte`). Seul un **repli automatique** reste en question (G15). |
| E-02 | T04, section C6.6 | « La règle de détection se décide en G18. » | Il s'agit de **G17**. La liste des arbitrages s'arrête à G17. |
| E-03 | T01 à T04 | Les rapports mentionnent « 4 éléments non suivis ». | Ce sont quatre entrées de `git status`, soit **sept fichiers** : le dossier `maquettes-c3-pc/` en contient quatre. Le décompte de T01 D5 (E8 : « trois éléments » devenus « quatre ») est à lire de la même façon. |

Le texte des rapports archivés n'est pas modifié. Ces errata sont
signalés par une note d'archivage en tête des rapports concernés.
