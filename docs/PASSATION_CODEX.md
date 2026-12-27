# Passation du développement vers Codex

## Orientation stratégique applicable depuis le 11 décembre 2026

> **Historique neutralisé le 18 décembre 2026.** Avant la première
> publication, les commits non publiés postérieurs à `9ce47cc` ont été
> réécrits pour retirer des informations d’exploitation privées. Les
> références courantes de reprise ci-dessous utilisent les nouveaux SHA.
> Les sections historiques gardent les anciens : utiliser la
> [table de correspondance](CORRESPONDANCE_SHA_2026-12-18.md).

Cette section prévaut sur les orientations historiques
contradictoires présentes dans cette passation.

### Synchronisation GitHub du 18 décembre 2026

- `fonctionnalite/profils-agents` (avance rapide depuis `5a6e3b8`) et la
  nouvelle branche `developpement` sont publiées sur `2743e16`. Aucun
  push forcé, aucune référence privée envoyée ; l’ancien historique est
  absent de GitHub.
- `main` reste la branche par défaut, sur `9f4b882`. `fonctionnalite/pwa`
  est inchangée. Les PR Dependabot ne sont pas traitées.
- Ensemble de règles GitHub « Protection main et developpement » : push
  forcé et suppression interdits, sans obligation de pull request ni de
  revue.
- CI « Tests Dispo » réussie sur les deux branches : 1 262 tests Django
  dont 41 ignorés, 2 tests de sauvegarde fictive, 28 tests de
  concurrence.
- Méthode de travail :
  [branches et synchronisation](../CONTRIBUTING.md#branches-et-synchronisation).

**Point de reprise** · C6.7 est validé, **C6 est clôturé** (27 décembre
2026).
- Revue transversale automatisée sans écart ; recette physique Android
  par le réseau local (instance isolée, données fictives) : P0 à P10,
  P13 et P14 satisfaisants.
- C6.7-O01 : cibles « Hérité » des matrices d'habilitations à 44 px en
  tactile.
- C6.7-A01 : logos de centre sans fond imposé, transparence d'origine
  dans les deux thèmes.
- Zoom à 200 % et TalkBack retirés des critères de recette, sans
  chantier dédié ; acquis d'accessibilité conservés.
- Suites complètes réussies, lot intégré dans `developpement`.

Restent : parts iPhone et Windows (VER-06, VER-07, VER-17, VER-22) au
lot F ; contrôles d'installation au jalon PWA ; VER-20 en suivi.
Évolutions inscrites, non réalisées : catégories repliables des matrices
en vue par agent ; composant commun de gestion des images (recadrage,
prévisualisation, appareil photo ou galerie sur mobile, caméra frontale
pour les photos de profil), après la v0.2. Reportés à un futur lot ergonomique : revue des parcours
au regard de la règle des confirmations ; refonte de Mes demandes et du
dépôt côté agent.

**Point de reprise du lot E** · cadrage clôturé le 27 décembre 2026.
**EA validé** le 27 décembre 2026 (recette 16/16, EA-O01 contre-recettée,
aucune légende permanente), commité et poussé sur `fonctionnalite/lot-e`
avec le cadrage : [Livraison EA](LIVRAISON_MISSION_05_EA.md).
**EB validé** sur revue visuelle le 27 décembre 2026, commité et poussé
sur `fonctionnalite/lot-e` : [Livraison EB](LIVRAISON_MISSION_05_EB.md).
**EC validé** sur revue visuelle le 27 décembre 2026, commité et poussé
sur `fonctionnalite/lot-e` : [Livraison EC](LIVRAISON_MISSION_05_EC.md).
**EC bis validé** (répétition bornée des motifs) sur revue visuelle le
27 décembre 2026, commité et poussé sur `fonctionnalite/lot-e` :
[Livraison EC bis](LIVRAISON_MISSION_05_EC_BIS.md). **ED validé** sur revue
visuelle le 27 décembre 2026, commité et poussé sur `fonctionnalite/lot-e` :
[Livraison ED](LIVRAISON_MISSION_05_ED.md). **EE non lancé** : la recette
globale (recette humaine commune à EB, EC et ED, suites globales,
téléphone physique) reprendra à la disponibilité du responsable du
projet ; elle sera suivie des éventuelles corrections et de
l’harmonisation finale du lot E.
- Référence : branche `fonctionnalite/lot-e` créée depuis `developpement`
  sur `5e71840`, avec les modifications documentaires du cadrage.
  Arbitrages Q1 à Q5 et DEC-08, constats et découpage EA à EE :
  [CDC E §0 et §16](CDC_MISSION_05_E.md#0-arbitrages-du-27-décembre-2026).
- EA : composant `selection_dates.mjs` monté sur `[data-selection-dates]`,
  lecture `selection_dates_mois`, interface `racine.selectionDates`
  destinée à EB et ED ([architecture](ARCHITECTURE.md#évolution-mission-05--lot-e-ea)).
  Le support de recette `selection_dates_recette` a été retiré en EB.
  Son cadre « Dates sélectionnées » n’est pas à reproduire en ED.
- EB/EC/ED : sur PC, modale large sans onglets avec deux instances
  `[data-selection-dates]` (navigations indépendantes, montage explicite
  par `monterSelectionDates`, identifiants distincts) et
  prévisualisation multimois dans la même modale ; retour à la sélection
  sans perte ; écriture à la seule confirmation. Parcours séquentiel sur
  mobile. Réutiliser les modales et protections existantes
  (`dialogues.js`, `_formulaire_modal.html`, `modale_disponibilite.mjs`,
  protections C5 et D) après vérification de leurs contrats.
  Sur la page Mes disponibilités, le balayage de `calendrier_personnel.js`
  s’écoute sur tout le document : la modale doit être un `dialog[open]` ou
  un `.modal-overlay` visible pour qu’il s’efface devant celui du composant.
- Le moteur (`motif_copie`, `copier`, `supprimer_jours`) et les services
  d’écriture ne sont pas à recréer. L’accusé de décalage (Q4) est réalisé
  en EB : champ `accuse_decalage` à la confirmation, contrôlé par
  `_confirmer` ([architecture](ARCHITECTURE.md#évolution-mission-05--lot-e-eb)).
- EC : l’aperçu collectif (`projeter_apercu_collectif`,
  `composants/apercu_collectif.html`, `apercu_collectif.mjs`) est inclus
  par le gabarit d’aperçu commun dès que `_apercu` reçoit une opération
  de `OPERATIONS_COLLECTIVES` (`copier`, `supprimer_jours`)
  ([architecture](ARCHITECTURE.md#évolution-mission-05--lot-e-ec)).
  ED réutilise `copier_dates.html` et la boucle de confirmation de
  `copie_dates.mjs` comme modèle, avec un seul calendrier `suppression`
  et la commande `supprimer_jours` : l’aperçu collectif suit sans
  développement supplémentaire, hors vérification des libellés.
- Q3 : le code transitoire (`copier_journee.html`, `CopieJourneeForm`,
  libellé de `navigation.py`, `base_copie_integree.html` orphelin) a été
  retiré en EB.
- Aucune migration prévue. Ni lot F ni mission 06.
[Journal C6.7](LIVRAISON_MISSION_05_C6_7.md) ·
[Journal C6.6](LIVRAISON_MISSION_05_C6_6.md) ·
[Journal C6.5](LIVRAISON_MISSION_05_C6_5.md) ·
[Journal C6.4c](LIVRAISON_MISSION_05_C6_4C.md) ·
[Journal C6.4b](LIVRAISON_MISSION_05_C6_4B.md) ·
[Journal C6.4a](LIVRAISON_MISSION_05_C6_4A.md)

### Documents de référence

- ROADMAP.md : périmètre et priorités de réalisation.
- docs/VISION.md : vision stratégique à long terme.
- docs/CONCEPTION_COUVERTURE_OPERATIONNELLE.md :
  conception future des missions 08 et 09.
- docs/CONCEPTION_MATERIEL_INVENTAIRE.md :
  conception future du parc, des inventaires et du matériel.

### Gel du périmètre v0.2

Décision explicite du responsable du projet le 11 décembre 2026.

La priorité est la première mise en service réelle à
Noyant-d'Allier, pour environ 15 agents.

Restent obligatoires :

- Mission 05 dans son intégralité.
- C6 · Consolidation graphique, ergonomique et fonctionnelle de la mission 05.
- D : formulaire commun de déclaration.
- E : copie et suppression collective.
- F : recette générale de la mission 05.
- Mission 06 : planning collectif.
- Mission 07 : confirmation individuelle diSPo/NexSIS.
- Accueil agent.
- PWA et notifications push.
- Sécurité, documentation, sauvegardes et recette finale.
- Préparation et validation de la mise en service.

Les missions 08 et 09 sont reportées après la v0.2.

Aucun moteur de composition des équipages, référentiel
des engins ou calcul avancé de couverture ne doit être
introduit dans les lots de la v0.2 sans nouvel arbitrage
explicite du responsable.

La mission 06 conserve une synthèse élémentaire
des effectifs mobilisables et une mise en évidence
simple des périodes de surveillance.

L'accueil agent ne dépend plus de la mission 09.

Les anciennes maquettes de couverture restent des
références historiques et ne constituent pas une
commande de développement pour la v0.2.

### Évolutions ultérieures

Le bilan du 13 décembre 2026 fixe l’ordre des priorités exprimées par
les agents pour les évolutions après la v0.2. Les versions de livraison
restent à fixer. [Priorités après la v0.2](#priorités-après-la-v02)

La PWA est la solution mobile pérenne de diSPo (décision de pilotage du
17 décembre 2026). Aucune application native Android ou iOS n’est
planifiée et aucune publication sur les stores n’est prévue. Une solution
hybride ou native ne sera étudiée que si un besoin métier concret justifie
de dépasser les capacités de la PWA. Tous les futurs modules intègrent
l’ergonomie mobile dès leur conception. La v0.2 comprend une aide à
l’installation de la PWA depuis la page de connexion, adaptée au système
utilisé ; un générateur de QR code d’accès à l’instance (affichage en
caserne) y est facultatif selon le temps disponible. Ces décisions sont
documentaires à ce stade.

Une instance correspond toujours à un centre de secours.

### Discipline de réalisation

Ne pas étendre spontanément le périmètre de la v0.2.

Distinguer les corrections indispensables des nouvelles
fonctionnalités différables.

Les nouvelles idées doivent être documentées sans
conditionner automatiquement la première mise en service.

Toute utilisation de données réelles nécessite une
autorisation explicite du responsable.

Le responsable a décidé de différer tout push vers GitHub jusqu’à la v0.2.

Un intervenant principal conserve la responsabilité d’un lot, du cadrage
jusqu’à sa clôture. Les contre-expertises sont ponctuelles, indépendantes
et menées en lecture seule.

Méthode de validation, décidée le 27 décembre 2026 et généralisée à
toutes les missions ([AGENTS.md](../AGENTS.md#tests),
[CONTRIBUTING.md](../CONTRIBUTING.md)) : tests automatisés ciblés
pendant le développement et contrôles visuels sur ordinateur et
smartphone émulé ; captures pertinentes pour une revue visuelle rapide ;
pas de recettes humaines intermédiaires multipliées ; observations
ergonomiques mineures regroupées pour l’harmonisation finale ;
correction immédiate des anomalies bloquantes, métier ou compromettant
la suite ; suites globales et recette humaine complète à la clôture de
la mission (lot E : EB, EC et ED ensemble au début de EE) ; recette
physique intermédiaire seulement pour un risque concret, non couvert par
les tests automatisés et conditionnant la suite ; points de contrôle Git
et traçabilité documentaire maintenus.

### Ordre de reprise de la mission 05

L’anticipation de la mission 06-A est annulée. La mission 06 reprendra
après la clôture intégrale de la mission 05. L’analyse préalable 06-A
reste disponible pour cette reprise. La galerie B08 peut servir à
présenter le planning collectif aux agents. La présentation V6 destinée
à la manœuvre du 13 décembre 2026 constitue un support distinct.
[Analyse préalable 06-A](#mission-06-a--analyse-préalable-conservée)

1. La consolidation documentaire C6.1 est validée par le pilotage avec
   le complément des essais Firefox du 13 décembre 2026. Les rapports
   T01 à T04 couvrent l’inventaire, la comparaison avec B08,
   l’architecture graphique et le découpage.
   [Expertise C6.1](audits/mission-05-c6/README.md) ·
   [Registre des arbitrages](audits/mission-05-c6/ARBITRAGES.md)
2. Le responsable et le pilotage ont validé le socle C6.2-A. Les captures
   humaines en clair et sombre sont conformes. C6.2-B livre la comparaison
   interactive des frises PC dans l'espace 01. Le responsable a validé la
   proposition C6 avec les réglages G1 à G5 et G11 consignés au registre.
   La contre-recette humaine finale est validée et clôture C6.2-B-O01
   (cadre de sélection) et C6.2-B-O02 (hauteur de l’axe en lecture seule).
   C6.2-C est clos : le responsable a validé la recette humaine et
   arbitré G6, G8, G10 et G15 pour les commandes et la navigation PC.
   Les observations C6-O03 à C6-O05 sont consignées au registre, sans
   implémentation ; VER-15 et VER-16 restent à vérifier lors de
   l'intégration. C6.2-D livre l'espace 03 (calendriers mobiles,
   sélecteur intégré Date / Heure / Minute) :
   [CALENDRIERS_MOBILES.md](design/mission-05-c6/CALENDRIERS_MOBILES.md).
   C6.2-D est clos : recette humaine validée, G7, G16 et G17 arbitrés.
   Restent suivis C6.2-D-O01 et VER-17 à VER-20 (recette physique
   Android et iPhone non réalisée). L'identité visuelle est à cadrer en
   C6.2-G et C6.5. C6.2-E livre l'espace 04 (composants administratifs) :
   [COMPOSANTS_ADMINISTRATIFS.md](design/mission-05-c6/COMPOSANTS_ADMINISTRATIFS.md).
   C6.2-E est clos : recette validée, G9 (14 / 20 / 16 px), G11 adapté
   (sélection neutre) et G12 (variante a, séparateurs, lignes de 40 px)
   arbitrés ; C6.2-E-O01 et O02 intégrés. C6-O06 (demandes administratives
   individuelles) est à étudier avant la v0.2. C6-O03 est étendu aux
   trois vues mobiles (préférence par vue, maquette dans l'espace 03,
   sélecteur de vues masquable, intégration en C6.4c avec mémorisation
   dans le compte), sans
   régression du toucher d'un horaire libre (déclaration préremplie,
   à vérifier en recette applicative avant la v0.2) ; cette évolution
   attend sa validation humaine. C6.3 mutualisera les
   styles communs dupliqués par les maquettes. C6.2-F est clôturé : le
   responsable retient la proposition C6 de Codex (`326201f`) avec les
   corrections O01 à O03 comme référence des cinq matrices, avec les
   intitulés horizontaux. La contre-proposition ergonomique de Claude Code
   n’est pas retenue et a été retirée de la galerie. Les 12 tests
   JavaScript et les bancs Firefox `--corrections` et `--mesures` ont
   réussi. Les vérifications physiques et applicatives restent ouvertes
   (VER-14, VER-21). C6.2-G est clôturé :
   [IDENTITE_VISUELLE.md](design/mission-05-c6/IDENTITE_VISUELLE.md).
   G13 b et G14 b sont validés. `DISPO_NAME` n'est pas modifié avant
   C6.5, et son devenir y est documenté. En-tête PC de 64 px, en-tête
   mobile de 56 px. **C6.2 est clôturé.** Pour l'intégration (C6.3 à
   C6.5), partir de la
   [synthèse des décisions C6.2](design/mission-05-c6/SYNTHESE_C6_2.md)
   et du registre, qui fait foi. Les observations et vérifications
   ouvertes y restent suivies (dont VER-22).
   Prévoir la revue à 100 % de zoom aux formats
   1 366 × 768, 1 280 × 720, 1 024 × 768, 1 280 × 800 (DPR 1) et
   1 280 × 600 (DPR 1). Suivre les modalités du registre pour soumettre
   les arbitrages encore ouverts au responsable.
   Finaliser le cahier des charges après les arbitrages visuels.
   [Socle de la galerie](design/mission-05-c6/README.md) ·
   [Comparaison des frises PC](design/mission-05-c6/FRISES_PC.md) ·
   [Commandes et navigation PC](design/mission-05-c6/COMMANDES_NAVIGATION.md) ·
   [Décision G8 pour C6.2-C](audits/mission-05-c6/ARBITRAGES.md#décision-g8-pour-c62-c) ·
   [Point de sauvegarde des matrices](design/mission-05-c6/MATRICES.md#point-de-sauvegarde-intermédiaire)
3. **C6.3a est techniquement validé.** H01 à H08 sont validés sur PC
   sous Firefox et Chromium. Sur OnePlus 15 physique, la connexion, la
   navigation, la lisibilité des champs, le clavier virtuel et le parcours
   D essayé sont validés. La rotation n’a pas été confirmée. Restent ouverts
   le zoom au focus sur iPhone et le contraste forcé sous Windows réel,
   ainsi que les contrôles détaillés des lots concernés. C6.3a-O01 a été
   reproduit sur les deux glissières et les deux navigateurs, puis corrigé
   et validé en C6.4a.
   [Rapport C6.3a et reprise](LIVRAISON_MISSION_05_C6_3A.md)
4. **C6.3b est livré** sur `fonctionnalite/profils-agents` (base
   `b96d996`, commit de clôture `5018053`) : navigation générale G10/G15, composants administratifs
   G9/G11/G12, menus « … », annuaire mobile, crayon d’Identité (C6-O05),
   matrices C6-O01/C6-O02 avec migration `0038`. C6.3b-1 à C6.3b-6 sont
   validées ; la clôture C6.3b-7 est validée le 18 décembre 2026. Image
   finale `dispo-local-web:mission-05-c6-3b-final`, construite avant la
   neutralisation sur l’ancien `342a8a4`, dont l’arbre `app/` est identique
   à `5018053`. Les
   commandes PC et D3 relèvent de C6.4b. Terminer la recette physique
   détaillée de D après les corrections concernées.
   [Rapport C6.3b](LIVRAISON_MISSION_05_C6_3B.md)
   - **C6.4a** est validé en lecture et en édition. La frise horizontale
     commune est documentée pour la mission 06. C6.3a-O01 est résolue et
     le contrôle de l’annonce des glissières avec un lecteur d’écran
     réel reste ouvert (C52C-O02). Le contraste forcé sous Windows réel
     reste suivi en C6.7.
     [Rapport C6.4a](LIVRAISON_MISSION_05_C6_4A.md)
   - **C6.4b** est validé : barre de commandes PC unique (G6), légende PC
     supprimée (G8), D3 et VER-16 vérifiés, C6.4b-O01 résolue. R-01 :
     le bouton de période commande aussi le panneau latéral du
     mini-calendrier. Le mobile (légende, « Copier une journée », `+`
     flottant) reste en C6.4c.
     [Rapport C6.4b](LIVRAISON_MISSION_05_C6_4B.md)
   - **C6.5** est validé : identité visuelle G13 b et G14 b, D1 à D4.
     Ressources dans `static/planning/identite/`, documentées dans
     l'architecture ; `DISPO_NAME` obsolète et sans effet. VER-22 reste
     ouvert (C6.7, jalon PWA). La pastille claire des logos est
     supprimée en C6.7 (C6.7-A01).
     [Rapport C6.5](LIVRAISON_MISSION_05_C6_5.md)
   - **C6.6** reçoit la mutualisation des cartes par catégorie entre les
     matrices, Mon profil et les fiches agents, ainsi que le traitement
     compact des demandes administratives (C6-O06). Obligatoires avant la
     clôture de C6, vérifiés en C6.7.
     [Décisions de pilotage](audits/mission-05-c6/ARBITRAGES.md#décisions-de-pilotage-du-17-décembre-2026)
   - **C6.7** est validé : consolidation et recette globale, C6 clôturé.
     Les vérifications ont leur statut final dans le registre.
     [Rapport C6.7](LIVRAISON_MISSION_05_C6_7.md)
   [Découpage C6](../ROADMAP.md#c6--consolidation-graphique-ergonomique-et-fonctionnelle)
5. Réaliser E, puis F, et clôturer la mission 05 après C6.
6. Commencer la mission 06.

La consolidation C6.1 du 13 décembre 2026 part du HEAD
`07da949b032340fa011d1a09dbeb412fd370a948` (ancien `19e0999`) sur
`fonctionnalite/profils-agents`. Les sept fichiers non suivis
préexistants sont conservés.

Le dernier commit applicatif est
`e07c3b706a570229b8c331f33fbecee7ff26ce04` (ancien `fc26ec4`). Conserver la préproduction D
actuellement déployée sur Morbox dans son état actuel.

### Jalon obligatoire avant publication de la v0.2

Après l’achèvement des fonctionnalités, mener une phase dédiée
d’audit et de validation avant la publication et la première mise
en service réelle, dans le périmètre v0.2 déjà arrêté.

- Finaliser V02-UI-01 et instruire V02-REF-01.
- Mener un audit interne technique, fonctionnel et de sécurité.
  Examiner la maintenabilité, les performances, l’accessibilité
  et la reproductibilité des constructions Docker.
- Prévoir un audit indépendant, envisagé avec Claude, et confronter
  ses observations à celles de l’audit interne. Corriger les anomalies
  retenues.
- Exécuter la recette générale et les contrôles de non-régression.
- Valider le déploiement, les sauvegardes et la restauration.
  Vérifier les documentations et les licences.
- Obtenir l’autorisation humaine de publication.

V02-UI-01 reste la vérification et la finalisation transversales de la
cohérence graphique de diSPo, y compris les onglets des référentiels,
sur PC et smartphone en clair et sombre. C6 établit en amont la direction
graphique commune et stabilise les composants utiles aux prochains lots.
Les corrections de composants communs retenues lors du cadrage sont à
réaliser dans C6.

V02-REF-01 porte sur la possibilité de supprimer définitivement un
statut de disponibilité anciennement utilisé si aucune dépendance
encore présente ne nécessite sa conservation. Auditer les références
directes et indirectes, les journaux historiques, les reçus
transactionnels, les protections SQLite, le rôle et la pertinence
de `deja_utilise` et les conséquences d’une réutilisation ultérieure
du code. L’étude doit préserver l’intégrité de l’historique et la
protection du statut système IND. Toute évolution fonctionnelle sur
ce sujet relève de la finalisation v0.2.

### Clôture technique de C5.1

C5.1 intégralement clôturé au commit :

903a44fab9349fef46079ea5d7d77163a7fdf1f0

Dernière migration : 0036_statut_systeme_ind.

B03 : 26 nouveaux tests, 1134 réussites Django globales,
145 réussites ciblées SQLite fichier et test complémentaire
Docker isolé réussi.

### C5.2-A validé techniquement et commité

Branche `fonctionnalite/profils-agents`, commit
`3237e73127b24820357acd01b6e19f27f2c7f196`, migration 0036.
Les quatre routes JSON de brouillon raccordent
l’ouverture, la préparation, la confirmation et la consultation des
reçus B03. Le contrat inclut les identifiants sans perte de précision
et le signal d’activité explicite compatible avec B2B3-O02.
[Contrat HTTP et livraison C5.2-A](LIVRAISON_MISSION_05_C5_2_A.md)

Revue technique C5.2-A terminée sans correctif.
Reprendre les observations C52A-O01 à O04 du rapport.

### C5.2-B validé et committé

La semaine personnelle PC dispose du panneau et de la sélection
raccordés à l’ouverture HTTP. Les champs et repères présentent la
référence exacte de la portion sélectionnée. L’écriture reste
accessible par le formulaire classique. Le correctif rapproche le
rendu de V3, fixe la barre d’actions hors de la région défilante et
compare les instants UTC à la microseconde. La clôture est enregistrée
dans `48a69514036f18f9acfd3a2e3817b80b41ffc692`.
[Livraison C5.2-B, tests et captures](LIVRAISON_MISSION_05_C5_2_B.md)

Les dernières finitions C52B-O07 uniformisent les tuiles avec un
contour chaud comme repère visuel de sélection. La migration 0037
réduit la longueur maximale des codes de statut à six caractères.
Le responsable confirme l’activation locale de la candidate et de
0037, la conservation des 4 261 disponibilités, des statuts et de
leurs couleurs, ainsi que la conformité de Django.

V02-UI-01 reste à vérifier avant la livraison v0.2. Les onglets
des référentiels suivent partiellement les conventions harmonisées.
Prévoir une revue transversale sur PC et mobile, en clair et en sombre.

Le 11 décembre 2026, le responsable a validé C52B-O08 sur l’instance
locale corrigée. L’infobulle disparaît dès que le pointeur quitte le
créneau. La recette humaine générale de C5.2-B est favorable, sans
réserve bloquante.

### C5.2-C clôturé fonctionnellement le 12 décembre 2026

L’éditeur compose les actions avec la préparation HTTP C5.2-A,
affiche la projection serveur et maintient l’historique en mémoire.
Le mini-calendrier PC est escamotable. La barre porte le bouton **+**
classique et le panneau porte **Copier une journée**. C52B-O09 à O11
sont intégrées. Les métadonnées de journée sont conservées (O05) et
la synchronisation de la navigation (O06) a été vérifiée sous Firefox.
La recette humaine générale est favorable. Le 12 décembre 2026, le
responsable a validé la recette ciblée finale avec **7/7 contrôles OK**
et la clôture fonctionnelle de C5.2-C. C52C-O04 est résolue avec le
**+** à côté de **Semaine** et **Mois**. C52C-O05 est résolue avec
la conservation locale des deux bornes et la possibilité de restaurer
la projection acceptée.

Lors de la recette C5.2-C, une édition pouvait être refusée dès que
les premières secondes visées s’écoulaient après l’ouverture. Le
raccourcissement de la fin future a été vérifié avec une horloge qui
avance. C52C-O01 et l’arbitrage C52B-O03 ont été traités en C5.2-D.
Le bilan final C5.2-C sur base fictive isolée compte
74 tests JavaScript, 65 tests SQLite fichier et
1 158 tests Django standard réussis, avec 39 tests Django standard
ignorés.
[Livraison C5.2-C, résultats, captures et recette humaine](LIVRAISON_MISSION_05_C5_2_C.md)

## Mission 05 C5.2-D · Enregistrement et vie du brouillon

C5.2-D est clôturé fonctionnellement depuis le 12 décembre 2026.
Le responsable a validé **16/16 contrôles humains** et n’a signalé
aucune anomalie. Le bilan automatisé final compte 83 tests JavaScript,
72 tests SQLite fichier et 1 165 tests Django standard réussis, avec
39 ignorés. Les scénarios complexes de confirmation incertaine et de
changements d’heure ont été couverts par la recette technique, hors des
16 validations humaines.

L’éditeur utilise les routes B03 pour préparer et confirmer le lot
complet. Le brouillon, l’historique
et la saisie intermédiaire sont restaurés dans le même onglet après
revalidation. En cas d’incertitude, le client vérifie le reçu ou rejoue
la commande exacte sous le même UUID. Les reprises techniques ne
renouvellent pas la session.

Le changement de statut et la suppression d’un créneau entamé prennent
effet à l’instant exact de confirmation. Les commandes de fin restent
disponibles. Le début et le déplacement sont verrouillés dans
l’interface et par le moteur. Une action fixe qui s’écoule est refusée.
La prochaine étape est C5.3, synchronisation périodique et évolution
temporelle. C5.4 garde la recette d’intégration. Les observations
C52D-O01 à O07 gardent leur suivi dans le rapport de livraison.
[Livraison C5.2-D, vérifications et recette humaine](LIVRAISON_MISSION_05_C5_2_D.md)

Pour le futur lot D, refonte du formulaire classique, le responsable
a validé le 12 décembre 2026 le formulaire compact V2 commun PC/mobile
et ses règles de saisie, de préremplissage et de validation. Ces
décisions complètent le cahier des charges du lot D.
[Décisions détaillées pour le futur lot D](LIVRAISON_MISSION_05_C5_2_C.md#décisions-du-12-décembre-2026-pour-le-futur-lot-d)

Références obligatoires pour la suite de C5 :

- docs/CDC_MISSION_05_C5.md
- docs/CDC_MISSION_05_C5_1.md
- docs/LIVRAISON_MISSION_05_C5_1_B03.md
- docs/design/mission-05-c5/diSPo-C5-V3.html

C5.2 ne doit pas anticiper les missions ultérieures.

Conserver les protections transactionnelles, les droits,
les garanties temporelles et la gestion des reçus.

## Mission 05 C5.3 · Synchronisation et évolution temporelle

C5.3 est validé. L’éditeur consulte la semaine visible toutes
les 30 secondes, au retour sur l’onglet et à la reconnexion. La projection
des journées affectées par un brouillon reste attachée au contexte signé.
Les journées indépendantes sont actualisées. Une divergence bloquante
conserve le brouillon et donne accès à un aperçu de reprise explicite.

La reprise revalide les références et le journal B03 avant d’utiliser un
nouveau contexte. Les ajustements d’heure fixe ou les retraits sont proposés
avant toute confirmation. Les actions immédiates restent dynamiques à
l’instant réel de confirmation. La route de reprise ne produit aucune preuve.

B03-O02 est traité par des instantanés SQLite différés en consultation.
La mesure à 15 agents, deux onglets chacun et confirmation concurrente a
obtenu 90 lectures et trois confirmations, toutes en HTTP 200. Les garanties
IMMEDIATE de la confirmation et l’idempotence des reçus sont conservées.
[Livraison C5.3, résultats, limites et recette ciblée](LIVRAISON_MISSION_05_C5_3.md)

Recette humaine C5.3 validée le 12 décembre 2026 : 18/18,
sans anomalie ni remarque ergonomique. Résultats automatisés finaux :
88 tests JavaScript, 81 tests SQLite fichier, 1 173 tests Django
standard réussis et 40 ignorés. Aucune migration supplémentaire.

C53-O04, O05 et O06 sont validées par la recette humaine.
C53-O02 et O03 restent des limitations acceptées.
C52D-O06 reste affectée à l’audit de sécurité avant v0.2.

## Mission 05 C5.4 · Consolidation et recette d’intégration

Clôturé fonctionnellement le 12 décembre 2026 après une revue technique
ChatGPT favorable. Au départ du chantier,
HEAD `8c1f44a7ed5e68205f26cc1380cc3af683af48cc`, branche
`fonctionnalite/profils-agents`, 32 commits d’avance sur sa référence
locale d’origin.

B03-O01 est caractérisée sur les routes de préparation, de
confirmation, de synchronisation et de reprise. Le contexte de sécurité
modifié est refusé pour une nouvelle écriture. Un reçu déjà produit reste
accessible au seul périmètre actuellement autorisé. C52D-O04 inclut la
matrice bornée des intentions immédiates et fixes et le reliquat de
couverture de C52B-O03.

C53-O01 réutilise la preuve de provenance B03 pour reprendre les
références d’une scission multijour démontrée. Un changement logique,
un ABA, une ambiguïté ou une provenance absente écartent la journée de
la reprise. C52B-O06 est clôturée avec 8/8 contrôles humains sur Firefox
et 8/8 sur Chromium. C52C-O03 est clôturée sur les validations humaines
des interactions rapides, de la conservation des saisies et de la
restauration, complétées par les preuves techniques sur les réponses
retardées. La reprise fonctionnelle après scission multijour est validée.
Le rapprochement physique des PK relève des preuves techniques.
La validation C5.3 de la lisibilité des ajustements (C53-O04) est reconduite.
Aucune remarque ni anomalie humaine n’a été signalée.

La précision fonctionnelle de C52C-O02 a été vérifiée. L’écart
d’annonce du curseur graphique reste en F.
C52A-O03 est documentée avec les tests et la recette technique existants.

La candidate `dispo-local-web:mission-05-c5-4-candidate` est active sur
`dispo-local-recette-c0`. Son identifiant est
`sha256:e24a44650f11d96b9f1820fa8a97b72f8f76143d5c26fe43091bfaa3352a3fdd`.
La sauvegarde à froid `~/Projets/dispo-recettes/c5-4-20261212-203232/`
est vérifiée. L’activation a donné le HTTP 302 attendu, un contrôle
Django conforme, une intégrité SQLite correcte, aucune violation de
clé étrangère et aucune migration à appliquer.

Résultats C5.4. 89 tests JavaScript réussis. En Django, 1 180 réussis
et 40 ignorés en standard, 1 219 réussis et un ignoré en conteneur
SQLite dédié. Les 39 exclusions environnementales de la suite
standard sont couvertes dans le conteneur. Le diagnostic historique
reste suspendu pour les missions 08/09. Les deux configurations
font partie de la validation de livraison. L’harmonisation éventuelle
des décorateurs d’exclusion reste à examiner. Aucune migration.
[Rapport C5.4 et recette ciblée](LIVRAISON_MISSION_05_C5_4.md)
[Procédure de validation globale](../CONTRIBUTING.md)

La clôture C5.4 est committée dans `d734077`.

## Mission 05 D · Formulaire classique

Le lot D est déployé en préproduction HTTPS sur Morbox. La reprise de
la mission 05 passe par le cadrage de C6.

Le formulaire commun couvre la création, la modification et la
suppression, avec déclaration continue multijour, mini-calendriers,
roues à la minute et palette de statuts. La semaine PC ouvre également
le formulaire de création avec son ancre et son heure sélectionnée.
Le serveur B2/B3 prépare et confirme le plan signé. L’aperçu reste
obligatoire pour une suppression, un effet sur une autre déclaration
ou une correction nécessitant une validation explicite. Le résultat
incertain est résolu avec la preuve exacte conservée sous forme
chiffrée dans l’onglet.

La recette fonctionnelle humaine initiale du 12 décembre 2026 a
obtenu **17/17**. La candidate activée pour cette recette est
`sha256:f89e382a5d0eed4016473eee0febe198d457d9d5b4ebe3e8993ee5ee8f04b9ae`.
Activation locale et intégrité confirmées. La sauvegarde vérifiée est
`~/Projets/dispo-recettes/d-20261212-211605/`.

La contre-recette D-O01 à D-O05 a donné **7/7**. Le responsable a
validé visuellement D-O06 après cinq tests Django ciblés réussis.
Les suites complètes consignées dans le rapport datent de la validation
D-O01 à D-O05.

L’image finale est `dispo-local-web:mission-05-d-final`, identifiée
localement par
`sha256:b64ee4f7e2e23b4ce4aac90468fb9449bf0c0a7236f3ff02a2a75ce982f92aab`.
Le responsable confirme l’accès à `https://dispo.pompiers-noyant.fr`
avec un certificat Let's Encrypt valide, le démarrage sans erreur,
l’absence de migration en attente et les contrôles Django satisfaisants.
La préproduction utilise exclusivement des données fictives.

La recette sur smartphone physique est commencée. Les résultats par
scénario et la validation finale sont à compléter en C6, avec D-O07 et
les autres corrections résiduelles éventuellement identifiées. D-O07
reste non bloquante pour la livraison D. C52D-O06 reste au programme de
l’audit de sécurité avant v0.2.

Le lot D a été committé localement dans `fc26ec4`.
[Rapport D, vérifications et recette ciblée](LIVRAISON_MISSION_05_D.md)
[Inventaire exact du commit D](LIVRAISON_MISSION_05_D.md#inventaire-exact-du-commit-d)

## Suivi de la contre-expertise avant v0.2

La contre-expertise indépendante de Claude Code était une lecture
statique et reste suspendue jusqu’à décision du responsable. Les
constats hors C5.4 sont à examiner aux échéances déjà prévues.

**C52D-O06 · Audit de sécurité.** Le stockage de session peut conserver
le brouillon complet d’une confirmation incertaine après déconnexion
ou changement de compte. Le contexte est signé et lisible. Vérifier
les postes partagés en caserne, la restauration de session du
navigateur et la CSP. Évaluer la purge des données métier, la
conservation éventuelle des seuls identifiants de reçu et l’incidence
sur le rejeu. La priorité donnée à la confidentialité après
déconnexion reste une orientation à arbitrer.

| Point | Échéance existante |
| --- | --- |
| OBS-002 et OBS-019 | Volet déclaration traité techniquement en D. Recette sur smartphone physique commencée, résultats à confirmer en C6. La copie relève de E. |
| OBS-022 | Mission 06, planning collectif. |
| OBS-033 | PWA et notifications push obligatoires pour la v0.2. |
| OBS-032 et écart ARIA C52C-O02 | Audit d’accessibilité avant v0.2. L’annonce de C52C-O02 a été corrigée en C6.4a. La restitution avec un lecteur d’écran réel reste à vérifier. |
| OBS-036 | Audit des pertes de réponse et doubles soumissions dans les parcours administratifs. |
| OBS-026 | Hors périmètre v0.2. |
| R10 de C4 | Annulation administrative d’une décision, après v0.2. |
| Import/export | Actualiser le suivi historique à partir des livraisons et des résultats de concurrence avant l’audit final. |
| Mise en service HTTPS | Vérifier effectivement `SESSION_COOKIE_SECURE` lors de la mise en service. |
| Prototype historique de couverture | Conserver jusqu’à la reprise des missions 08/09. |

[Suivi des observations ergonomiques](SUIVI_OBSERVATIONS_MISSION_04_SEXIES_D.md)
[Étude R10](LIVRAISON_MISSION_04_QUINQUIES_C4.md)
[Feuille de route et audit final](../ROADMAP.md#jalon-obligatoire--audit-final-avant-publication-de-la-v02)

Les repères documentaires de la contre-expertise restent suivis.

- **E1** · L’ancienne échéance de janvier 2027 est abandonnée.
  La feuille de route fait foi. Les mentions historiques encore
  présentes dans la stratégie et la passation sont à contextualiser.
- **E2** · V02-SEC, V02-MAINT et V02-DOC restent des pistes à examiner.
  Leur adoption relève d’un arbitrage du responsable.
- **E3** · Documenter avant audit la politique de mots de passe
  volontairement peu contraignante. Le responsable conserve les
  exigences actuelles et accepte le risque associé.
- **E4 et E5** · Actualiser le README et le CHANGELOG avant publication.
- **E6** · Dater et contextualiser les indications historiques d’avance Git.
- **E7 et E8** · Conserver les fichiers `mission*.txt` et les trois
  éléments hors suivi déjà assumés.

---

## Référence historique · Mission 05 C5.1-B03

La branche `fonctionnalite/profils-agents` reste au HEAD
`acfd43fdb9ddc732a45e63fd1ac1d4b393654ec9`, à 24 commits devant la
référence locale d’origin. B2/B3, O02, B4, C0 et C1 sont validés et
commités. Le responsable a validé C2 et les correctifs R01 à R10.
C2 est commité. C3 et les correctifs R01 à R17 sont définitivement
validés, avec huit contrôles humains finaux réussis. C3 est commité.
C4 et C4-01 sont validés sur PC et Android physique. Le bilan est de
19/19 scénarios fonctionnels validés et 4/4 contrôles correctifs réussis.
C4 est commité. B01 a livré le statut système IND avec la migration 0036.
La recette humaine et la régénération du jeu local fictif ont été validées
avant le commit B01. B02 livre le rejeu en mémoire des intentions sur une
semaine ISO et le delta global B1. B02 est validée et commitée. B03 livre
les contrats serveur de contexte initial signé, de préparation, de
confirmation et de consultation des reçus. Le service d’écriture commun
applique les cycles sous les déclencheurs SQLite et préserve les PK et
dates de création. La validation humaine de B03 précède C5.2.
L’index Git est vide et la migration de référence est 0036.
[Livraison B03 et contrats pour C5.2](LIVRAISON_MISSION_05_C5_1_B03.md)
[Livraison B02 et point de reprise](LIVRAISON_MISSION_05_C5_1_B02.md)
[Rapport B01 et procédure de reprise](LIVRAISON_MISSION_05_C5_1_B01.md)
[Livraison C4, captures et grille de recette](LIVRAISON_MISSION_05_C4.md)

L’instance locale de recette a basculé sur **`dispo-local-recette-c0`**
le 10 décembre 2026 à 11:36:24. Ce volume externe est monté sur `/data`
en lecture-écriture via la surcharge locale ignorée par Git.
Le montage `/branding` est en lecture seule. Historiquement, l’image locale au départ de C2,
`dispo-local-web:mission-05-c1`
(`sha256:920feb3128475712f119fb7c009abd724c1bd5746a48878f8638f502b9ffd198`)
a été activée le 10 décembre 2026 à 12:13:45. L’inspection en lecture
seule au début de C2 avait confirmé ce montage et cette image. Le contrôle
historique portait sur la migration 0035 avec 53 migrations appliquées.
Les contrôles Django, SQLite et clés étrangères étaient conformes. La sauvegarde
`<sauvegardes-locales>/avant-c1-<horodatage>` et l’image O02
sont conservées.
[Recette indépendante C1](LIVRAISON_MISSION_05_C1.md#recette-indépendante-et-validation-finale)

Le volume original `dispo-local_dispo_data` est conservé. Pour toute
sauvegarde ou recette, identifier systématiquement le volume réellement
monté sur `/data`. Un retour arrière autorisé consiste à restaurer la
surcharge locale originale depuis `avant-c0-<horodatage>` puis
à recréer le service `web` et à vérifier le montage.
[Procédure de retour arrière](LIVRAISON_MISSION_05_C0.md#retour-arrière-local)

### C0 · Copie des données de recette

`regenerer_disponibilites_fictives` réutilise les motifs B4 sur une
copie neuve d’une sauvegarde fictive 0035. L’aperçu est en lecture seule.
Le remplacement exige une confirmation explicite. La copie conserve
les comptes, leurs mots de passe, les profils, les référentiels, les
habilitations et le journal préexistant. Les reçus de disponibilités et
les confirmations de statut sont invalidés et l’époque est renouvelée.
C0 est définitivement validé. La recette humaine obtient 4/4. Le jeu
maître vérifié, conservé dans `recette-c0-<horodatage>`,
contient 4 261 créneaux pour 15 agents actifs. La clôture est commitée
dans `aa8cc24`.
[Livraison C0](LIVRAISON_MISSION_05_C0.md)

### Lot B4 · Jeux fictifs et mesures

Les commandes Django `generer_disponibilites_fictives` et
`mesurer_disponibilites` préparent et évaluent le moteur sur une base
SQLite créée pour la recette. Les jeux de référence couvrent 15 et 100
agents et les transitions Europe/Paris sur trois ans et demi.
Chaque jeu maître sert de source vérifiée pour des copies jetables.
Réutiliser les jeux pour les prochains calendriers et conserver leur
manifeste. La validation technique de B4 s’appuie sur les 66 tests ciblés
réussis, les mesures reproductibles et les contrôles d’intégrité.
La clôture est commitée dans `3aff342`.
Les mesures sont une référence locale. Conserver pour les prochains lots
les observations sur les sélections éloignées, les lectures collectives,
le plafond de 1 500 jours et les preuves valables 20 minutes.
[Livraison B4](LIVRAISON_MISSION_05_B4.md)

### Lot C · Socle, navigation et sélecteur d’agent

C0 fournit les données de recette. C1 a livré le contexte civil, la
projection bornée et le sélecteur. La validation consolide 1 066 tests
Django standard réussis (37 ignorés), 1 102 sur fichier SQLite
(1 ignoré), 32 tests JavaScript et 9 scénarios humains sur 9, sans
échec. La recette fonctionnelle couvre le rendu transitoire FullCalendar.

C2 livre la semaine horizontale sur ordinateur avec axe civil commun,
hauteur adaptative, deux niveaux pendant l’heure répétée et sélecteur
avec recherche intégrée. La première recette humaine a validé la
structure. R01 à R04 allègent la frise avec un fond uni, des
libellés centrés plus lisibles et des créneaux moins hauts. R05
présente Semaine et Mois sur ordinateur. Sur smartphone, Jour
reste la vue principale aux côtés de Semaine et Mois. Au grand
format, une URL Jour ouvre la semaine de la même date et du même
agent. La recette intermédiaire avait validé huit scénarios sur neuf,
sans anomalie fonctionnelle. H07 avait été testé en partie, avec une
observation satisfaisante de la zone répétée du 25 octobre 2026.
La validation humaine complète des représentations aux passages à
l’heure d’été et à l’heure d’hiver est reportée à C6.
C2-R06 ajoute le mini-calendrier commun, avec panneau repliable
sur ordinateur et grille à la demande sur smartphone. C2-R07 ouvre
la liste d’agents sur smartphone sans donner le focus à la recherche.
C2-R08 à C2-R10 livrent le choix direct par groupes de douze années,
l’icône seule près du panneau et le surlignage rouge atténué de la
ligne sélectionnée. Le contraste de la date active sur smartphone
est validé.
Les dernières captures ont confirmé la conformité de la surbrillance,
de la grille d’années et de la position du bouton du mini-calendrier.
C2, C3 et C4 reprennent les contrats C1.
C3 introduit Jour et Semaine verticaux sur smartphone, deux densités
et le bandeau à mini-frises. C4 reprend ce composant pour la grille
mensuelle sur les deux formats et ouvre directement la vue détaillée.
La recette sur smartphone physique a relevé la place des commandes,
la largeur du sélecteur, les titres et dates répétés, le début trop
bas de la frise, les dates de la semaine serrées et le positionnement
initial Jour éloigné de l’heure actuelle. C3 réduit les commandes et
ouvre Jour près de l’heure courante en mode détaillé. Le bandeau aligne
les dates, réserve une hauteur constante aux indicateurs et remplace
les points par des mini-frises. Le mini-calendrier réunit le mois et
l’année dans la grille des jours. La grille des mois donne ensuite
accès aux années. Les deux préférences de densité sont indépendantes.
La recette ciblée de C3 obtient 72 tests Django réussis et 1 ignoré
en configuration standard, 73 réussis sur fichier SQLite et 40 tests
JavaScript réussis, sans échec. La recette Firefox couvre les formats
mobiles 390 × 844 et 320 × 740, les deux thèmes et densités, ainsi que
la semaine horizontale et le mois transitoire.
La première recette sur smartphone physique a validé 13 scénarios sur
15, dont les gestes, le clavier, le zoom hors frise, les densités,
le sélecteur, le mini-calendrier et les mini-frises. Les correctifs
C3-R01 à R10 reprennent la maquette de référence du responsable avec
la palette P2 de B08. Ils regroupent les commandes autour de la date,
allègent le quadrillage, libèrent la hauteur réservée au bouton `+`
et séparent l’accès à Jour par les en-têtes des actions directes dans
la grille Semaine. Sur PC, les représentations se rapprochent du
sélecteur. R11 à R16 retirent l’espace sous 24 h et placent le bouton
Déclarer à côté de la frise mobile. Ils allègent les commandes et
l’axe mobile. Sur PC, les flèches encadrent la période, les actions
sont alignées à droite et la frise et le panneau s’accordent avec les
maquettes. R17 rend toute leur largeur aux frises mobiles. Le bouton
Déclarer flotte en bas à droite et recouvre une petite zone de la grille.
Sur PC, il suit le bord droit de la frise principale au repli du panneau.
La recette humaine finale valide le rendu des deux densités sur
smartphone physique et les huit derniers contrôles fonctionnels. Les
simulations sans bandeau de préproduction et à hauteur de PWA autonome
sont validées graphiquement. La recette de la PWA réelle reste à faire
dans son lot. Le bandeau de l’instance reste inchangé. Les références
fournies à la racine et dans `maquettes-c3-pc/`, ainsi que la capture
intermédiaire non suivie de C2, sont conservées hors du futur commit.
[Navigation et mémorisation](LIVRAISON_MISSION_05_C1.md#navigation-et-mémorisation) ·
[Contrat de données](LIVRAISON_MISSION_05_C1.md#contrat-réutilisable) ·
[Livraison C2 et décisions C3/C4](LIVRAISON_MISSION_05_C2.md) ·
[Livraison C3](LIVRAISON_MISSION_05_C3.md)

### Lot C4 · Mois et navigation mobile commune

C4 reprend les projections civiles de C1 et C3 dans la grille mensuelle
du lundi au dimanche, avec accès au jour sur smartphone et à la semaine
sur PC. Les numéros ISO ouvrent Semaine sur les deux formats, y compris
en changement d’année ISO. La ligne garde l’ancre lorsqu’elle la
contient et utilise son lundi dans les autres cas. La V3 et C4-01
fixent la structure graphique du mois et la navigation mobile commune.
La barre du bas porte la période, le sélecteur commun et les trois
indicateurs de vue. Les zones de départ différencient gestes de période
et gestes de vue. Le menu regroupe les autres actions disponibles.

La recette humaine initiale donne 18 OK, H13 avec observation et aucun KO.
La recette corrective sur PC et Android physique valide R01, R02, R02-B
et R03. H13 est validé à l’issue des correctifs. La revue des captures
confirme le sélecteur d’agent avec le clavier virtuel, sur son propre
calendrier et en gestion d’autrui. Les fichiers de mission et les
références locales sont conservés hors inventaire.
[Rapport C4 et inventaire exact du commit](LIVRAISON_MISSION_05_C4.md#inventaire-exact-du-futur-commit)

- **C5** · Édition graphique intégrée PC après validation d’une maquette
  interactive, interactions sur zone libre, rafraîchissement automatique
  et renouvellement de session sur activité utilisateur réelle.
- **C6** · Les harmonisations des calendriers sont intégrées à la
  consolidation graphique, ergonomique et fonctionnelle de la mission 05.
  [Cadrage de C6](../ROADMAP.md#c6--consolidation-graphique-ergonomique-et-fonctionnelle)
- **Agenda** · Événements nommés sur PC, indicateurs visibles sur mobile
  et interactions distinctes dans les cellules mensuelles.

Pour les prochains lots d’interface, privilégier la validation des
maquettes PC et mobiles avant réalisation. Les transmettre en captures
et, lorsque pertinent, en sources HTML/CSS/JS autonomes. Comparer le
rendu réel aux références avant chaque livraison.

Afficher son propre calendrier par défaut. Réserver le sélecteur aux
titulaires du droit de gérer les disponibilités d’autrui. Lors du changement
d’agent, conserver autant que possible la date et la période consultées.
Signaler clairement la consultation ou la gestion d’un autre agent.
L’accès à son historique reste soumis au droit indépendant de consultation
de l’historique d’autrui. La date de référence est mémorisée en session.
L’URL conserve la date, la vue et la cible pendant la navigation et
les retours de formulaire. Une nouvelle entrée depuis une autre rubrique
revient au calendrier personnel à la dernière date consultée. Le
délégué sans profil choisit volontairement un agent.

### Mission 06-A · Analyse préalable conservée

La lecture seule du planning collectif a confirmé que `/planning/` et
le paramètre `semaine` peuvent être conservés. Une lecture collective
bornée avec les habilitations existantes peut alimenter les frises
depuis la même projection. Réutiliser les bornes civiles, les projections
de frises et les couleurs configurées de la mission 05. Garder distincts
les créneaux déclarés, les périodes sans déclaration et les journées
dont l’historique est masqué.
[Vue actuelle](../app/planning/views.py) ·
[Service de lecture](../app/planning/services/ecritures_disponibilites.py) ·
[Projections des frises](../app/planning/frise_civile.py)

La proposition à reprendre était une semaine synthétique sur PC et une
journée par agent sur smartphone, avec une date commune et le détail
des créneaux accessible. La semaine est de complexité moyenne, la vue
Jour représente un coût faible à moyen avec la projection commune et
un comptage instantané des agents distincts à statut mobilisable est
de faible coût. Le périmètre de présentation étudié pouvait tenir dans
la vue, le gabarit, une projection collective, des styles et des tests,
sans migration ni réécriture du moteur.

Les contrôles identifiés couvrent la confidentialité de l’historique,
les agents inactifs, les statuts, les passages à minuit, les journées de
23 h et 25 h, les créneaux courts, le nombre de lectures en base et le
rendu sur ordinateur et smartphone. L’analyse est conservée comme
base de discussion pour la future mission 06.

### Mission 06 · Accès à l’historique collectif à arbitrer

Étudier une fenêtre récente du planning collectif pour tous les agents.
La piste est de 14 jours civils glissants. Sa durée et sa configurabilité
restent à arbitrer. Le droit historique continuera de couvrir l’intégralité
de l’historique conservé. Chacun gardera l’accès intégral à son historique
personnel et le passé restera en lecture seule. La règle en vigueur reste
applicable jusqu’à la réalisation de cet arbitrage en mission 06.

### Priorités après la v0.2

La livraison de la v0.2 reste la priorité immédiate. Les agents ont
exprimé, le 13 décembre 2026, les priorités suivantes pour la suite.

1. Indicateurs de couverture opérationnelle.
2. Agenda partagé du centre, notamment les manœuvres et les notifications
   associées.
3. Inventaire et gestion du matériel.

Le cadrage fonctionnel détaillé viendra ultérieurement.
[Programme d’évolutions](../ROADMAP.md#après-la-v02--programme-dévolutions)

Agenda et événements doit fournir un calendrier partagé de la caserne
pour les manœuvres, réunions, formations et autres activités. Prévoir
les invitations individuelles et collectives, le suivi des réponses
et des participants, les relances manuelles ou automatiques,
l’inscription des stages pour lesquels des agents ont été retenus,
ainsi que les rappels et notifications.

Réutiliser le mini-calendrier pour consulter les événements ou choisir
une date de création. Dans les calendriers personnels et collectifs,
les événements et les disponibilités pourront coexister sur un axe
temporel commun, avec des couches et des interactions propres.
Un événement pourra chevaucher d’autres événements et des disponibilités
sans modifier les déclarations. Le chevauchement entre disponibilités
reste interdit. [Agenda et événements](../ROADMAP.md#agenda-et-événements)

### Mission 07 réintégrée à la v0.2

Le responsable réintègre la confirmation individuelle et la fin de
déclaration des disponibilités au périmètre obligatoire de la v0.2.
Définir la mission après la mission 06 et avant la mission 08.

Prévoir qu’un chef de centre ou un administrateur ou gestionnaire PO
disposant de l’habilitation appropriée puisse fixer une date limite de
déclaration. Cette échéance doit lui laisser le temps de vérifier
l’adéquation entre les disponibilités prévisionnelles de diSPo et celles
renseignées dans NexSIS. La vérification est manuelle.

La conception distinguera la date limite de déclaration, l’horizon
jusqu’auquel les disponibilités doivent être renseignées et la confirmation
explicite de l’agent. Les modalités précises, les permissions, les rappels,
la périodicité et l’ergonomie restent à définir. Aucun connecteur ni
synchronisation automatique avec NexSIS ne relève de cette décision.

### Clôture B2B3-O02

Le correctif O02 applique les arbitrages S01 à S05. Les secrets définis par
un tiers sont provisoires. Les changements de droits effectifs révoquent
les sessions. Le renouvellement obligatoire dépend de l’état du secret.
Les sessions persistantes opérationnelles expirent après 30 jours
d’inactivité, et le superutilisateur technique conserve le plafond de 8 h.
La fenêtre de connexion reste de 15 minutes avec un seuil de 10 échecs par
compte, 100 par source et un blocage de 5 minutes.

O02 est définitivement validé. La recette humaine obtient 4/4, dont la
connexion persistante sur smartphone physique. La sauvegarde antérieure,
l’empreinte de l’image et les sept paramètres effectifs vérifiés figurent
dans le rapport. Vérifier `SESSION_COOKIE_SECURE` à la mise en service HTTPS.

O02 est commité dans `da30a94`. Les interactions
exclusivement Fetch ne prolongent actuellement pas la session persistante.
Dans les calendriers dynamiques et la PWA, vérifier le renouvellement par
les interactions utilisateur et l’absence de renouvellement par les
rafraîchissements automatiques. La recette de la PWA installée et l’envoi
SMTP réel relèvent de leurs chantiers respectifs. Le 2FA, les passkeys et les
politiques avancées sont reportés après la v0.2.
[Livraison O02](LIVRAISON_MISSION_05_B2B3_O02.md)

### Recette de B1 et image de retour arrière

La recette indépendante finale sur
`dispo-local-web:experiment-python314-b1-final`
(`sha256:2196d05eda871306dab2bfe0dbe389da871261c6342ecb41fdae8776c4cde86e`)
confirme Python 3.14.11, Django 5.2.19 et SQLite 3.46.1, avec les
dépendances verrouillées inchangées et `pip check` conforme. Elle
compte 42 tests ciblés réussis, 1 027/1 062 en Django standard et
1 061/1 062 sur SQLite fichier, avec respectivement 35 et un ignorés,
aucun échec, 31/31 en JavaScript et quatre scénarios réussis de
sauvegarde et restauration. La procédure de vérification fournit
`DJANGO_SECRET_KEY` et collecte les fichiers statiques avant les suites.
[Résultats détaillés](LIVRAISON_MISSION_05_B1.md#recette-indépendante-finale)

Le Dockerfile commité utilise `python:3.14-slim`, avec
`requirements.txt` et `requirements.lock` inchangés. L’instance
de référence sexies E demeure arrêtée et préservée.

Conserver l’image Python 3.13
`dispo-local-web:mission-04-sexies-e-final` (ID
`sha256:df6499b3445c70e0b508ad05f04aa06b9edee0c17654c054218c6ee77ef3d2e2`)
comme référence de retour arrière. En cas de retour autorisé,
réutiliser cette image exacte avec les données compatibles avec
sexies E. Elle rétablit aussi le code sexies E. La substitution de
l’image de base seule ne modifie pas le schéma.
[Sauvegarde et restauration](SAUVEGARDES.md#restauration)

B2/B3 raccorde les anciens points d’entrée au même service avec des
aperçus signés, une confirmation explicite, un journal et un reçu
atomiques. Le journal distingue la frontière technique B1-O01.
La sauvegarde pré-D 0034 a été migrée sur copie temporaire. Refaire
l’inventaire d’une copie actuelle vérifiée avant toute activation.
Les preuves ouvertes sont invalidées en restauration par changement
d’époque. Les reçus présents restent consultables selon les droits.
La recette isolée finale compte 42/42 pour B1, 1 046 réussites Django
standard avec 37 ignorés, 1 082 réussites sur fichier SQLite avec un
ignoré et 31/31 en JavaScript. Le rapport détaille la procédure de
recette, la sauvegarde et le retour arrière.

La cible d’usage est la France, principalement Noyant-d’Allier.
La gestion complète des changements d’heure Europe/Paris est
obligatoire. Pour les autres fuseaux, viser une compatibilité au
coût raisonnable. Les cas exceptionnels peuvent faire l’objet de
limites documentées et de refus explicites. Aucune corruption
silencieuse ne doit être possible. Les correctifs B1-R01 et B1-R02 sont
acquis.

Reprendre `mission5.txt` (SHA256
`4544f1c9d6dce04756d09fe19bcfc7238f191c1bf02fe29ab534ea3a347c1076`),
les arbitrages et les contrats B1 avant les lots suivants. Vérifier la
reprise sur copie isolée avant activation. La conservation des disponibilités fictives
est facultative. Les autres données utiles de recette sont à préserver
et toute suppression effective requiert un accord.
[Livraison B1](LIVRAISON_MISSION_05_B1.md)

Les trois exports NexSIS confirmés sont des références locales
pour la recette F. L’archive d’octobre 2026 contient cinq plages
traversant le retour à l’heure d’hiver. Le passage de printemps et les
bornes à l’intérieur de l’heure répétée sont à couvrir par des cas
synthétiques.

[Audit consolidé et plan B1–B4](AUDIT_MISSION_05_A.md#proposition-de-réalisation-du-lot-b) ·
[Arbitrages A01 à A10](AUDIT_MISSION_05_A.md#décisions-de-clôture-a01-à-a10)

## Référence historique · Clôture définitive de la mission 04 sexies

Au moment du rapport E, le HEAD était
`0fb2f91259fc4f940da1c626cbef9a4ac07621a4`. La clôture de la
mission 04 sexies est ensuite entrée dans le commit de référence
de la mission 05 indiqué ci-dessus.

La recette humaine E est conforme à 6/6 contrôles obligatoires
et 2/2 particuliers. E-R01 et OBS-028 sont validés à 4/4, sans
remarque. Le contraste mesuré du point d’attente atteint 4,99:1
en clair et 6,66:1 en sombre. Pour E-H07, le lecteur d’écran a
été utilisé sur un smartphone physique Android. E-H08 a vérifié
une coupure Wi-Fi avant l’envoi.

Lors de la recette locale E, l’image
`dispo-local-web:mission-04-sexies-e-final`, `latest` et le conteneur
en service `dispo-local-web-1` correspondaient à l’ID
`sha256:df6499b3445c70e0b508ad05f04aa06b9edee0c17654c054218c6ee77ef3d2e2`.
Le relevé en lecture seule confirme le volume
`dispo-local_dispo_data` sur `/data` en lecture-écriture,
et `branding` sur `/branding` en lecture seule. La base active
a passé les contrôles d’intégrité et de clés étrangères.
Elle compte 34 tables, dont une interne SQLite, et 52 migrations.

L’image E finale a obtenu 985 réussites Django sur 1 020,
35 tests ignorés et aucun échec en 68,462 s. JavaScript a obtenu
31/31. `check`, `collectstatic` et le contrôle des migrations
sont conformes. SQLite sur fichier reste acquis sur D initiale
avec 1 019 réussites et un test ignoré. E-R01 est exclusivement
graphique.

Le favicon E-A02 est reporté à la PWA. La limite historique de
Django Admin à 320 px reste documentée. La perte d’une réponse
réseau après écriture effective sur le serveur reste non testée
spécifiquement. Les résultats d’accessibilité sont limités aux
parcours contrôlés.
[Clôture et validations](LIVRAISON_MISSION_04_SEXIES_E.md) ·
[Grille et 38 observations](RECETTE_MISSION_04_SEXIES_E.md)

### Prochaine mission · 05 Disponibilités personnelles

La poursuite après B1 requiert une autorisation explicite. Avant sa
réalisation, relire les instructions, la feuille de route, le cahier,
les arbitrages validés du lot A et la livraison B1. Lire les deux références B08 et
consulter les parcours de disponibilités, de déclaration et de copie
de la galerie. Les arbitrages B-R01 à B-R10 et le socle P2/C2 sont validés.
[AGENTS.md](../AGENTS.md) · [Feuille de route](../ROADMAP.md) ·
[Conventions ergonomiques B08](design/mission-04-sexies-b/CONVENTIONS.md) ·
[Exigences opérationnelles de la mission 05](design/mission-04-sexies-b/REFERENCES_OPERATIONNELLES.md#mission-05--disponibilités-personnelles) ·
[Galerie B08](design/mission-04-sexies-b/index.html)

Sur ordinateur, la semaine ISO présente sept frises proportionnelles.
Sur smartphone, Jour est la vue d’ouverture avec frise verticale.
La vue Semaine présente sept colonnes et conserve la date ancre.
Le formulaire commun utilise les statuts configurés, une plage
continue à la minute et le panneau mobile F4 avec alternatives
clavier. La surface sans déclaration reste distincte
d’`INDISPO` et le passé reste immuable. Reprendre les exigences
validées sur le découpage logique à minuit, l’édition indépendante par
jour et les créneaux contigus distincts. Appliquer les règles de
recouvrement, d’aperçu, de copie, de suppression et d’habilitation du
cahier consolidé et de la clôture A.

Les transactions, les conflits, l’idempotence et les changements
d’heure font partie des exigences de 05. La refonte du planning
général relève de 06. La PWA et le push restent obligatoires pour la
v0.2. À cette étape historique, la mission 07 était reportée.
[Décision produit en vigueur](#mission-07-réintégrée-à-la-v02)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Référence historique · Clôture de sexies D et D-R01

Branche `fonctionnalite/profils-agents`, HEAD
`f516999dc28956c8b07a2fbff4802563abaa0ddf`. Sexies A, B,
C1, C2 et C3 avec R01 sont les références validées et commitées.
La recette locale utilise `dispo-local-web:mission-04-sexies-d-final`
et `latest`, tous deux à l’ID
`sha256:140b5a66b50adae126fbe52ff011bfe1846da69a6c13be32bee39e9c29351366`.
Le relevé Docker confirme le conteneur `dispo-local-web-1` en cours
d’exécution, le volume `dispo-local_dispo_data` sur `/data` en lecture
et écriture et `branding` sur `/branding` en lecture seule.
Sauvegarde préventive
`<sauvegardes-locales>/avant-sexies-d-<horodatage>`.

D harmonise les pages personnelles et de compte, l’annuaire,
les interfaces d’administration, le journal et les commandes
des cinq matrices. Les composants C1-C3 et les protections
existantes sont réutilisés. Aucun modèle ou migration supplémentaire.
D est validée et prête à être commitée dans l’arbre de travail,
avec un index vide. L’image standard finale compte 985 réussites
et 35 tests ignorés sur 1 020 en Django, aucun échec en 68,210 s,
et 31/31 en JavaScript. `check`, `collectstatic` et le contrôle
des migrations sont conformes. La suite SQLite sur fichier reste
acquise sur D initiale (1 019 réussites, un ignoré), le correctif
D-R01 portant sur la présentation.

La livraison et la procédure de recette sur matériel réel sont
consignées dans le [rapport D](LIVRAISON_MISSION_04_SEXIES_D.md).
La future recette E peut reprendre chaque constat dans le
[suivi des 38 observations de l’audit A](SUIVI_OBSERVATIONS_MISSION_04_SEXIES_D.md).
La recette humaine de D sur ordinateur et smartphone physique est
globalement favorable. Sa seule réserve, sur la présentation des
cellules des matrices, a été levée par D-R01.

Le responsable a validé D-R01 et OBS-030 avec **18/18** contrôles
conformes, dont 9/9 sur ordinateur et 9/9 sur smartphone physique.
Les cinq matrices sont validées dans les deux thèmes, sans
remarque ni anomalie restante.

La prochaine mission est **04 sexies E**, recette finale de
l’harmonisation, à engager sur instruction explicite.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Référence historique · Clôture de sexies C3 et R01

Branche `fonctionnalite/profils-agents`, HEAD de référence
`dbaa5819d43518965d965547d35a9985f08c0c44`. Les fichiers C3
sont dans l’arbre de travail et l’index est vide. Les trois jalons
raccordent les formulaires et dialogues, la consultation et les
messages, puis les matrices et préférences. La migration
`0034_preference_ordre_matrice` ajoute uniquement le stockage
personnel de l’ordre des colonnes.

La recette humaine initiale de C3 a obtenu **52/52** (PC 28/28,
smartphone physique 18/18, habilitations et isolation 6/6).
Le responsable a accepté C3-R01 après la recette ciblée sur
ordinateur (8/8) et smartphone physique (7/7). Bilan humain
cumulé de **67/68**, avec un contrôle non testé humainement
(réduction des animations, vérifiée automatiquement dans Firefox),
aucun échec et aucune remarque restante.

Le conteneur `dispo-local-web-1` sert l’image standard
`dispo-local-web:mission-04-sexies-c3-final`, associée à
`dispo-local-web:latest`. Le relevé en lecture seule confirme
l’ID `sha256:77ba646170bd1be57cd3d6b808611775d1c998e01b882460f399e905a4e8f355`,
le volume `dispo-local_dispo_data` sur `/data` et le montage de
`branding` sur `/branding` en lecture seule.

L’image finale a obtenu 985 réussites et 35 tests ignorés sur
1 020 en Django standard, ainsi que 31/31 en JavaScript.
`check`, `collectstatic` et le contrôle des migrations sont
conformes. Les résultats avant R01 sur SQLite sur fichier
(1 019 réussites, un test ignoré), la réversibilité de `0034` sur
une copie et les contrôles de conservation des données restent acquis.

À cette clôture, le point de reprise suivant était **04 sexies D**,
harmonisation générale des interfaces existantes.

[Rapport C3, résultats et point de reprise](LIVRAISON_MISSION_04_SEXIES_C3.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Référence historique · Clôture de sexies C2

Branche `fonctionnalite/profils-agents`, HEAD de référence
`cc82ecbb1fbbb48c48be8d002dba0a3eb840834d`. C2 intègre le menu
latéral rétractable, la barre mobile permanente, la page Menu, les
en-têtes et le menu personnel. Les droits effectifs alimentent un
catalogue commun et les routes Django déterminent le parcours actif.
La barre mobile utilise **Planning / Mes dispos / Menu** selon les
accès. La racine continue de servir les disponibilités.

Le responsable a validé C2 le **8 décembre 2026** avec **19/19**
contrôles conformes. Navigation PC 6/6, navigation sur smartphone
physique 7/7, permissions et protections 6/6. Aucune remarque ni
anomalie. Aucun correctif nécessaire. La barre transitoire est
acceptée jusqu’à l’arrivée d’Accueil et de Couverture.

La mise en recette locale de C2 a réussi. Le conteneur
`dispo-local-web-1`, le tag `dispo-local-web:mission-04-sexies-c2`
et `dispo-local-web:latest` utilisent l’image standard
`sha256:57655cec489b9ab35d67b0833eade17ad2ac96d50581fccdd5cd0216a1dc8906`.
L’inspection en lecture seule relève le volume existant
`dispo-local_dispo_data` sur `/data` en lecture et écriture, et le
montage `/branding` en lecture seule.

L’image standard compte 981 réussites et 35 tests ignorés sur
1 016 en 66,926 s, sans échec. `check`, `collectstatic` et le
contrôle des migrations ont réussi. La validation isolée avait
également obtenu 27 réussites JavaScript et 120 rendus Firefox
conformes.

La sauvegarde préventive vérifiée est
`<sauvegardes-locales>/avant-sexies-c2-<horodatage>`.
Intégrité SQLite conforme, 33 tables, 51 migrations, archive des
données complémentaires et empreintes SHA256 conformes.

À la clôture documentaire de C2, les fichiers validés étaient
dans l’arbre de travail. C2 a ensuite été commitée avant le
démarrage de C3.

[Rapport C2, vérifications et recette](LIVRAISON_MISSION_04_SEXIES_C2.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Référence historique · Clôture de sexies C1

Branche `fonctionnalite/profils-agents`, HEAD de départ et de livraison
`0fb991dd2ef1fcf2fffc6d825a4df41c95c5348f`. C1 intègre P2/C2 dans
l’application Django, avec Inter et Lucide locaux, les trois modes
d’apparence par appareil, les primitives communes et les largeurs
adaptatives. Les gabarits de connexion, du site connecté et d’erreur
partagent l’entrée du thème.

Le responsable a validé C1 le **8 décembre 2026** avec **15/15**
contrôles conformes. Apparence sur PC 6/6, interfaces existantes 5/5,
smartphone physique 4/4. Aucune remarque ni anomalie. Aucun correctif
nécessaire.

À la clôture de C1, l’image standard
`dispo-local-web:mission-04-sexies-c1` était active dans
`dispo-local-web-1` et associée au tag `latest`, ID
`sha256:0ede6359c066777cb7a11b3ad3a4d8be4f3270c3ea52c6bc64465f6ebb5a213e`.
Le volume `dispo-local_dispo_data` est préservé. La sauvegarde
préventive a été vérifiée. Intégrité SQLite conforme, 33 tables,
51 migrations, archive des données complémentaires et empreintes
SHA256 conformes.

L’image standard a obtenu 976 réussites et 35 tests ignorés sur
1 011 en 65,565 s, sans échec. `check`, `collectstatic` et le
contrôle des migrations ont réussi. La validation isolée avait
également obtenu 27 réussites JavaScript et 104 rendus Firefox
conformes aux quatre formats.

À cette étape, C2 restait à engager.

[Rapport C1, réutilisation et recette](LIVRAISON_MISSION_04_SEXIES_C1.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Référence historique · Clôture documentaire de sexies A et B

Le relevé du 8 décembre 2026 a pour référence la branche
`fonctionnalite/profils-agents` et le HEAD
`853caa4003834c450c316a937e4e7cbaa3e32209`.
La direction P2/C2 et les décisions B-R01 à B-R10 forment le socle
ergonomique à reprendre. Avant tout travail d’interface, consulter
les documents imposés par [AGENTS.md](../AGENTS.md).

| Lot | État et rôle |
| --- | --- |
| Sexies A | Audit réalisé. 169 interfaces recensées, 116 auditées sur le périmètre défini et 53 partiellement, avec 759 captures distinctes. Sur l’environnement fictif d’audit, Django a recensé 1 008 tests, dont 973 réussis et 35 ignorés, et les 24 tests JavaScript ont réussi. |
| Sexies B | Conventions et galerie de référence réalisées, corrections B-R01 à B-R10 livrées. 6 tests de plages réussis et 144 contrôles de rendu Firefox en non-régression après B-R01 à B-R09. B-R10 a été vérifié sur 14 routes à 1920 × 1080 avec menu déployé puis réduit, avec contrôles ciblés complémentaires à 1440 × 900 et 320 × 740. |
| Sexies C | À ce stade, l’intégration du socle et de la navigation restait à engager. |
| Sexies D | À venir. Harmoniser les interfaces existantes à partir du socle commun. |
| Sexies E | À venir. Recette finale de l’harmonisation. |

La première recette de B a été effectuée sur ordinateur et Android
physique. Le responsable a ensuite jugé satisfaisant le résultat visuel
du correctif B-R01 à B-R09 et a demandé l’extension de largeur B-R10.
**La dernière recette Android physique après correctif reste à
effectuer.** Les mesures Firefox relèvent de la validation technique.
Cette clôture historique précédait le démarrage de sexies C et
avait préservé l’application et l’environnement de recette.

Les huit empreintes de la sauvegarde ont été contrôlées. Avant les
retouches documentaires, les archives correspondaient aux 810
fichiers de A et aux 36 fichiers de B. Les 759 PNG de A ont été
restaurés et contrôlés dans une copie temporaire, puis la galerie
complète a été consultée dans Firefox. La galerie B08 a passé six
tests de plages et une recette Firefox ciblée depuis une copie
hors du dépôt. Les suites Django n’ont pas été relancées pour cette
clôture.

[Rapport de l’audit A](audit/mission-04-sexies-a/RAPPORT.md) ·
[Conservation de l’audit A](audit/CONSERVATION_SEXIES_A.md) ·
[Conventions](design/mission-04-sexies-b/CONVENTIONS.md) ·
[Rapport B08](design/mission-04-sexies-b/RAPPORT.md) ·
[Recette de la galerie](design/mission-04-sexies-b/RECETTE.md)

### Références à reprendre dans les missions 05, 06, 08 et 09

- **05 · Disponibilités personnelles.** Jour vertical par défaut et
  Semaine personnelle mobile à sept colonnes ouvrant le Jour choisi.
  Semaine en lignes sur PC. Formulaire commun, statuts configurables
  sélectionnés graphiquement, précision à la minute et accès contextuel
  à la déclaration.
- **06 · Planning général.** Jour, semaine et mois. En mobile,
  données immédiatement visibles, densité opérationnelle,
  interaction directe sur les créneaux, filtres et autres commandes
  secondaires à la demande. Les vues distinguent le passé et la ligne
  personnelle sans changer les couleurs métier.
- **08 · Moteur générique.** Maintenir la séparation entre disponibilité
  et capacité opérationnelle. Évaluer les exigences et périodes
  configurées à partir des qualifications valides et des statuts
  mobilisables. Les codes, couleurs et l’ordre visuel n’indiquent
  aucune priorité opérationnelle. Les chiffres et alertes de B08
  illustrent l’interface.
- **09 · Configuration et présentation de la couverture.** Prévoir
  une vue opérationnelle compacte avec accès direct aux périodes
  problématiques et commandes secondaires à la demande. Couverture
  appartient à la navigation quotidienne et aux cinq onglets cibles
  sur mobile lorsque le parcours correspondant est implémenté et
  accessible. La définition finale de l’accueil agent suit les
  missions opérationnelles nécessaires, notamment la 09.

La PWA et les notifications push sont obligatoires pour la v0.2.
À cette étape historique, la mission 07 était reportée.
[Décision produit en vigueur](#mission-07-réintégrée-à-la-v02)
La mise en service
interviendra après validation fonctionnelle et de sécurité, sans
échéance calendaire imposée.

[Références opérationnelles détaillées](design/mission-04-sexies-b/REFERENCES_OPERATIONNELLES.md) ·
[Feuille de route](../ROADMAP.md)

Clôture préparée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Référence historique · Clôture de C4-bis

Branche `fonctionnalite/profils-agents`, HEAD
`6e61ccc21786012e82485fbcd163e0faf403e19c`. À l’étape 1735,
la recette locale et `latest` utilisaient
`dispo-local-web:mission-04-quinquies-c4bis-correctif`, SHA256
`a6a337c33a5f5266a0461c1d01c42e3cb03049154671f14af3e13b769604156d`.
Le volume de recette est `dispo-local_dispo_data` et la migration
active est `0033_consulter_journal_actions`.

La recette humaine est clôturée avec **197/197 contrôles conformes**
sur ordinateur et smartphone physique. La recette initiale des
étapes 1713 à 1722 a obtenu 151/151. La recette complémentaire a obtenu
16/16 pour R01 à l’étape 1737, 14/14 pour R02 à l’étape 1738 et 16/16
pour R04 à l’étape 1739. Le périmètre validé ne présente plus d’anomalie.

Les migrations 0032 et 0033 ont été répétées sur des copies de la
véritable base avant leur application locale. Les sauvegardes
prémigration SQLite et photos ainsi que les empreintes ont été
vérifiées. Le bilan de conservation et les emplacements figurent dans
les rapports de [C4-bis initiale](LIVRAISON_MISSION_04_QUINQUIES_C4BIS.md)
et du [correctif](LIVRAISON_MISSION_04_QUINQUIES_C4BIS_CORRECTIF.md).

R03 de C4-bis, le double surlignage du menu, est reporté à sexies.
Le responsable ne l’a pas constaté en recette. R10 de C4, l’annulation
administrative d’une décision, reste reportée après v0.2.
Le tag final et le commit seront réalisés ultérieurement sous le contrôle
du responsable.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Référence historique — clôture de C4 le 8 décembre 2026

Branche `fonctionnalite/profils-agents`, version v0.2.0 en développement.
Django standard 950 réussis, 33 ignorés. SQLite sur fichier 982 réussis,
1 ignoré. JavaScript 24 réussis.

La recette humaine 1695 du 8 décembre 2026 a validé les **17 contrôles
sur 17**, sur ordinateur et smartphone physique, en clair et en sombre.
Aucune anomalie ni remarque supplémentaire.

L’image active et le tag `latest` correspondent à
`dispo-local-web:mission-04-quinquies-c4-correctif`, SHA256
`a8cb018f6405faa77e0cfabb5164b034a385a40aa9f8099b4e3526ece4c4b123`.
Le volume `dispo-local_dispo_data` est préservé et la migration 0031
est appliquée. Les accès via localhost et le réseau local ont renvoyé
HTTP 302. Le contrôle Django est conforme et `makemigrations` a renvoyé
`No changes detected`.

La sauvegarde avant correctif se trouve dans
`<sauvegardes-locales>/avant-quinquies-c4-correctif-<horodatage>`.
La base `dispo_<horodatage>.sqlite3` et l’archive des photos
ont été vérifiées. Leurs empreintes SHA256 sont conformes. Aucune
restauration effective n’a été effectuée.

R01 à R08 sont validées. R09, l’harmonisation graphique des pages
d’erreur, est reportée à sexies. R10, l’annulation administrative d’une
décision, est reportée après la v0.2.0 conformément à l’étude.
Le contrôle P07 est validé, avec la limite documentée de perte
éventuelle du commentaire lors d’une coupure réseau.

C4 est validée et prête à être commitée. C4-bis sera définie séparément
avec le responsable avant sexies.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

[Rapport de livraison C4](LIVRAISON_MISSION_04_QUINQUIES_C4.md#validation-humaine-finale)

Les sections historiques ci-dessous retracent les étapes successives.
Les validations récentes et les décisions ultérieures priment sur les
anciens états et objectifs.

## État du projet

- Version en développement : v0.2.0.
- Branche d’intégration : developpement (depuis le 18 décembre 2026).
- Dernière version stable : v0.1.0.
- Objectif de mise en service réelle : dès que la v0.2.0 est fonctionnellement aboutie, sécurisée et validée. Aucune échéance calendaire impérative.
- Les données actuellement utilisées sont des données de test.
- Aucun déploiement de cette branche en production.

## Validation historique de référence

Suite globale du 28 novembre 2026, étape 1213 :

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

## Référence historique · Import et export CSV à la transition vers Codex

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

## Chantiers envisagés à la transition vers Codex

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

## Mission Codex 03 — Authentification et sécurité des comptes

La connexion fonctionnelle accepte le matricule, l’identifiant historique
ou l’adresse e-mail. Django Admin conserve la connexion par identifiant.
Les deux entrées partagent les limites de connexion persistées en SQLite.
La maintenance périodique purge les limites expirées et traite la file
des demandes publiques de mot de passe oublié. Les envois administratifs
utilisent un quota distinct.

La fiche agent permet de définir un mot de passe temporaire. Un changement
obligatoire en cours est levé par le parcours personnel. Les utilisateurs
peuvent fermer toutes leurs sessions depuis leur profil. Les modifications
techniques effectives du statut ou de l’identité révoquent les accès.

La migration 0022 ajoute l’obligation de changement à `SecuriteCompte`,
les compteurs et la file de récupération. Elle conserve les sept
déclencheurs 0020 ainsi que l’index d’unicité 0015. À la mise à niveau,
les mots de passe existants restent valables. Une reconnexion établit
l’échéance absolue des anciennes sessions. La recette peut utiliser
l’image isolée `dispo-local-web:mission-03`.

Validation de cette image sous Python 3.13.18 et Django 5.2.19, hors réseau
et avec des bases jetables.

- 99 tests Django ciblés réussis.
- 844 tests recensés dans la suite globale, dont 824 réussis et 20 ignorés.
- 27 tests réussis sur SQLite sur disque, dont les 19 ignorés en configuration
  standard pour leur besoin de SQLite sur disque.
- Un test historique de couverture reste suspendu. Aucun échec ni erreur.
- Deux tests de sauvegarde et de restauration réussis.
- Migrations vérifiées sur une base neuve et une base de version 0021
  contenant un compte et un profil fictifs. Sept déclencheurs vérifiés
  sur chacune des bases.
- Collecte statique, contrôles Django, cohérence des migrations et
  `git diff --check` vérifiés.

Le conteneur et la base de recette restent disponibles pour la validation
humaine. Les réglages, les limites, les effets de la mise à niveau et le
parcours de recette PC, mobile et reverse proxy sont documentés.
[Sécurité des comptes](SECURITE_COMPTES.md)
[Configuration](CONFIGURATION.md)

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Correction ciblée de la mission 03 — File de récupération

Le superviseur de l’image isolée `dispo-local-web:mission-03-bis` lance
Gunicorn et planifie deux commandes indépendantes. La purge des imports,
des prévisualisations de qualifications et des compteurs reste à cinq
minutes. `traiter_demandes_recuperation` est planifiée toutes les
30 secondes. Un verrou par base protège la file contre le chevauchement,
y compris lors d’un lancement manuel. À l’arrêt, le processus de courriel
termine l’envoi en cours et rend la main au superviseur. Le délai SMTP
reste de dix secondes et l’arrêt coordonné est borné à 34 secondes.

Les liens publics et administratifs utilisent l’origine configurée avec
`DISPO_DOMAIN` et `DJANGO_HTTPS`. En accès local, renseigner le port
visible du navigateur dans `DISPO_DOMAIN` si nécessaire. Les journaux
Django et Gunicorn masquent les jetons. La migration 0022 suffit. La
correction utilise les dépendances déjà verrouillées dans la mission 03.
[Configuration des courriels](CONFIGURATION.md)
[Sécurité des comptes](SECURITE_COMPTES.md)

Validation sur l’image isolée et une base jetable.

- 54 tests ciblés réussis.
- 852 tests recensés dans la suite globale, dont 832 réussis et 20 ignorés.
- Les trois tests de concurrence de l’authentification ignorés dans la
  suite standard ont réussi sur SQLite sur disque.
- L’horloge simulée du superviseur vérifie les cadences et le verrou de
  processus. L’essai conteneur exerce la purge initiale, le cycle réel
  des courriels, le verrou sur la base et un serveur SMTP muet sur la
  boucle locale.
- Gunicorn et la purge restent disponibles pendant l’attente SMTP. Les
  journaux masquent les jetons et l’arrêt sous verrou SQLite est coordonné.
- Collecte statique, contrôle Django avec la base, cohérence des migrations
  et `git diff --check` vérifiés.

Correction réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Recette humaine des missions 03 et 03 bis

Date : 29 novembre 2026.

Validations effectuees sur AsthePC :

- Sauvegarde SQLite avant migration : integrite verifiee.
- Migration 0022 appliquee avec succes.
- Controles Django et coherence des migrations valides.
- Demarrage de Gunicorn et maintenance valides.
- Connexion par matricule complet validee.
- Connexion par adresse e-mail validee.
- Definition administrative du mot de passe validee.
- Changement obligatoire du mot de passe valide.
- Definition sans changement obligatoire validee.
- Connexion persistante validee fonctionnellement.
- Revocation des sessions validee.

La recette fonctionnelle sur PC est validee par le
responsable du projet.

### Validations restantes avant mise en service

- Recette sur smartphone physique.
- Validation SMTP reel.
- Validation derriere Traefik.
- Verification des cookies persistants en HTTPS.
- Configuration des proxys de confiance.
- Recette generale de securite.
- Correction du test historique de couverture suspendu.

### Decisions de deploiement

Domaine de production retenu :
https://dispo.pompiers-noyant.fr

Hebergement initial sur Morbox, puis migration eventuelle
vers un VPS apres stabilisation de l'application.

Adresses e-mail retenues :
- noreply@pompiers-noyant.fr
- contact@pompiers-noyant.fr

Configuration DNS et SMTP a effectuer lors du deploiement.

Les notifications manuelles et l'envoi Web Push pourront
etre reportes a la v0.2.1 ou v0.2.2.

La v0.2.0 doit toutefois preparer les abonnements Web Push,
la demande d'autorisation apres installation de la PWA,
la gestion des appareils et la persistance des cles VAPID.

La branche fonctionnalite/pwa reste separee.

Travaux realises avec la collaboration de ChatGPT
(OpenAI) et Codex.

## Mission Codex 03 ter — Connexion par matricule numérique

L’écran Dispo accepte les variantes numériques avec ou sans zéros initiaux.
Le matricule exact est conservé en base, dans les fiches et dans les CSV.
Les variantes et l’e-mail partagent le compteur du compte. Django Admin
demande toujours l’identifiant exact. Une collision historique rend la
connexion numérique ambiguë et l’e-mail unique reste utilisable.

Les imports rapprochent les comptes sur le matricule exact et vérifient
les collisions à la prévisualisation et à la confirmation. SQLite sérialise
les écritures des parcours web. La migration 0023 protège aussi les écritures
directes, dont `createsuperuser`, avec deux déclencheurs qui conservent les
collisions historiques. [Sécurité des comptes](SECURITE_COMPTES.md)
[Import et export des agents](IMPORT_EXPORT_AGENTS.md)

Validation dans `dispo-local-web:mission-03-ter`, hors réseau et sur
bases jetables, avec Python 3.13.18 et Django 5.2.19.

- 275 tests ciblés réussis.
- 863 tests recensés dans la suite globale, dont 842 réussis et 21 ignorés.
- 36 tests réussis sur SQLite sur disque, dont les 20 ignorés en
  configuration standard pour leur besoin d’une base sur disque.
- Le test historique de couverture reste suspendu. Aucun échec ni erreur.
- Migration 0023 vérifiée sur une base neuve et sur une base 0022 contenant
  une collision historique. Collecte statique, contrôles Django, cohérence
  des migrations et `git diff --check` vérifiés.

Pour la recette humaine, utiliser des comptes fictifs sur une base isolée.
Vérifier les variantes d’un matricule, l’e-mail, le quota commun, la saisie
exacte dans Django Admin et le refus d’un CSV contenant une variante.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Mission Codex 04 — Catalogue des statuts de disponibilité

Le catalogue fonctionnel permet de créer, modifier, archiver, réactiver
et supprimer les statuts inutilisés. Les modifications sont soumises aux
permissions Django dédiées et les opérations effectives sont journalisées.
Une version par statut protège contre les modifications concurrentes.

La migration 0024 installe le catalogue initial et rattache les créneaux
historiques à A1. Les déclarations affichent leur statut dans le planning
collectif et le calendrier personnel. Les calculs SSUAP et INC ne prennent
en compte que les statuts mobilisables. Le [guide des statuts](STATUTS_DISPONIBILITE.md)
décrit les effets de la modification et de l’archivage, les conditions de
copie et la recette humaine.

Validation dans `dispo-local-web:mission-04`, hors réseau et sur bases
jetables, avec Python 3.13.18 et Django 5.2.19.

- 76 tests ciblés recensés, dont 74 réussis et 2 ignorés.
- 877 tests recensés dans la suite globale, dont 855 réussis et 22 ignorés.
- 37 tests réussis sur SQLite sur disque, dont les 21 écartés en
  configuration standard pour leur besoin d’une base sur disque.
- Le test historique de couverture reste suspendu. Aucun échec ni erreur.
- Migration 0024 vérifiée sur une base neuve et en mise à niveau depuis
  0023. Vérification de l’index d’e-mail 0015 et des déclencheurs 0020 et
  0023. Collecte statique, contrôles Django, cohérence des migrations et
  `git diff --check` vérifiés.
- Catalogue, confirmation d’édition, planning collectif, calendrier et
  formulaires de déclaration contrôlés sous Firefox à 1 440 × 900 et
  390 × 844, dans les thèmes clair et sombre, sur des pages rendues par
  Django avec données fictives. La recette sur smartphone physique reste à
  effectuer.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Mission Codex 04 ter — Ergonomie du calendrier personnel

Le fond et la bordure du créneau reprennent la couleur du statut.
Le texte noir ou blanc est choisi selon le contraste. La vue Semaine
s’ouvre par défaut sur tous les écrans. Sur smartphone, le code reste
visible dans les colonnes étroites et les vues Jour et Mois restent
accessibles.
[Guide des statuts](STATUTS_DISPONIBILITE.md)

Validation dans `dispo-local-web:mission-04-ter`, hors réseau et sur bases
jetables. Les tests ciblés comptent 38 réussites et un test ignoré. La suite
globale compte 856 réussites sur 878 tests. Parmi les 22 tests ignorés,
21 ont réussi au rejeu sur SQLite sur disque, qui totalise 37 réussites.
Le test historique de couverture reste suspendu. Les contrôles Django,
la cohérence des migrations et `git diff --check` sont vérifiés.

Firefox a été vérifié à 1 440 × 900 et 390 × 844, en clair et en sombre.
Les essais ont couvert les six statuts initiaux, deux couleurs personnalisées,
le contraste du texte, la vue Semaine par défaut, le changement manuel de vue,
l’ouverture du formulaire et les repères du planning collectif.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Mission Codex 04 bis — Référentiels des agents

Les grades, fonctions et qualifications sont administrables dans
**Configuration → Référentiels** à côté des statuts de disponibilité.
La migration 0025 ajoute les versions de concurrence et associe les
galons initiaux aux grades dont le champ est vide. Les imports et lots
collectifs vérifient les versions utilisées. Le sélecteur de thème de
la connexion partage la préférence du menu latéral.
[Référentiels](REFERENTIELS.md) · [Galons](GALONS.md)

Validation dans `dispo-local-web:mission-04-bis`, hors réseau et sur bases
jetables, avec Python 3.13.18 et Django 5.2.19.

- Suite ciblée de 318 tests, dont 316 réussis et 2 ignorés.
- Suite globale de 890 tests, dont 867 réussis et 23 ignorés.
- 38 tests rejoués avec succès sur SQLite sur disque. Les 22 tests
  nécessitant cette configuration sont couverts. Le test historique de
  couverture reste suspendu.
- Suite JavaScript existante de la matrice réussie avec Node.
- Installation neuve, migration depuis 0024, index d’e-mail et neuf
  déclencheurs SQLite vérifiés. Collecte statique, contrôles Django,
  cohérence des migrations et `git diff --check` vérifiés.
- Firefox contrôlé sur l’application avec connexion et déconnexion
  effectives, à 1 440 × 900 et 390 × 844, dans les deux thèmes. Les quatre
  catalogues, menus selon les rôles, alignements, galons, formulaires et
  confirmations ont été vérifiés. La recette tactile sur smartphone
  physique reste à effectuer.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Correctif des galons de la mission 04 bis

La recette humaine a validé les fonctionnalités de la mission 04 bis.
Les cinq SVG de SAP1, CPL, CCH, SGT et SCH reprennent les demi-chevrons
montants de la planche des galons de poitrine de la DGSCGC. La migration
0026 associe le support carré uni à SAP2 lorsque son champ galon est vide.
[Galons](GALONS.md)

Le correctif a été vérifié sur l’image isolée
`dispo-local-web:mission-04-bis-galons` et sur des bases jetables.
La suite ciblée a donné 13 réussites et un test ignoré. La suite globale
a donné 869 réussites et 23 tests ignorés sur 892. Sur SQLite sur disque,
891 tests ont réussi. Seul le test historique de couverture reste suspendu.
La migration 0026 a été vérifiée sur base neuve et depuis 0025, avec un
champ SAP2 vide puis personnalisé.

Firefox a affiché les six galons à 24 × 24 pixels dans le catalogue
des grades, la gestion des agents, la matrice des qualifications et le
profil, en clair et en sombre, aux formats 1 440 × 900 et 390 × 844.

Correctif réalisé avec la collaboration de ChatGPT (OpenAI) et Codex.

## Exigences historiques pour la mission 05

Les passages ci-dessous décrivent les spécifications historiques. Appliquer
le cahier consolidé et les décisions du lot A pour la mission 05,
notamment le découpage logique, les créneaux contigus distincts
et le préremplissage du formulaire. [Arbitrages du lot A](AUDIT_MISSION_05_A.md#décisions-de-clôture-a01-à-a10)

**Découpage journalier des disponibilités.** Toute déclaration sur plusieurs
jours doit produire des créneaux indépendants, découpés à minuit. Une journée
complète court de 00h00 à 00h00 le lendemain. La modification ou suppression
d’une journée doit préserver les autres journées. Préserver la couverture
continue et gérer les changements d’heure.

**Insertion de disponibilités par remplacement.** Depuis la fenêtre ouverte
par un clic sur un créneau existant, permettre l’insertion d’un créneau
d’un autre statut, avec préremplissage de l’heure cliquée. Découper
automatiquement les créneaux concernés, conserver les portions non
recouvertes et empêcher les chevauchements. Effectuer l’opération
dans une seule transaction.

## Recette humaine des missions 04 et 04 ter — 30 novembre 2026

Migration 0024 appliquee avec succes sur AsthePC.
Catalogue initial conforme et declarations historiques conservees.
Rendu des couleurs du calendrier valide par le responsable du projet.

La vue hebdomadaire reste la vue par defaut sur tous les ecrans.

Le decoupage journalier et l'insertion par remplacement
restent integralement dans la mission 05.

La recette sur smartphone physique reste a effectuer.
Le test historique de couverture reste suspendu.

## Complements pour la mission 04 bis

- Gestion fonctionnelle des grades, fonctions et qualifications.
- Conserver la colonne Fonctions dans la gestion des agents.
- Reorganiser le menu lateral avec une rubrique Configuration.
- Prevoir une navigation extensible vers les futurs referentiels.
- Conserver le bouton de theme a son emplacement actuel.
- Ajouter un bouton de theme sur la page de connexion.
- Conserver la preference de theme entre connexion et deconnexion.
- Corriger l'alignement des colonnes et des boutons dans
  les referentiels, meme lorsque certaines actions sont absentes.
- Appliquer cette coherence visuelle aux nouveaux referentiels.

## Orientations architecturales a long terme

Une instance diSPo correspond a un seul centre de secours.

La gestion multicentre dans une meme instance est exclue.
Un organisme souhaitant equiper plusieurs centres devra
deployer plusieurs instances independantes.

Une authentification commune entre instances pourra etre
etudiee a long terme pour les agents en double affectation.
Les droits et les donnees resteront propres a chaque centre.
Aucun developpement anticipe sur ce sujet.

Conserver une architecture de monolithe Django modulaire,
avec un socle commun et des modules metier facultatifs.

Chaque centre doit pouvoir activer les modules necessaires
et attribuer les permissions independamment par module.

Les fonctions des agents et leurs permissions doivent
rester deux notions distinctes.

diSPo s'inspire de la separation fonctionnelle de NexSIS
sans chercher a reproduire ses fonctions operationnelles.

diSPo reste un outil de gestion quotidienne du centre,
complementaire aux outils institutionnels du SDIS.
Il ne doit pas devenir un systeme de gestion departemental.

## Pistes de modules futurs

- Gestion des vehicules et suivi des anomalies.
- Gestion du materiel et des stocks.
- Pharmacie et consommables.
- Habillement.
- Formation et manoeuvres.
- Communication interne.
- Annuaire des services et contacts utiles.

Pour la gestion des stocks, tous les agents doivent pouvoir
declarer les sorties de stock.

Les referents autorises doivent pouvoir preparer les commandes
ou generer un export des besoins de commande.

L'annuaire doit etre entierement configurable par centre :
rubriques, services, liens externes, adresses e-mail,
numeros de telephone et ordre d'affichage.

Prevoir notamment des liens cliquables vers le webmail,
l'extranet et les coordonnees des services du SDIS.
Aucune coordonnee propre a un SDIS ne doit etre codee en dur.

Ces orientations ne modifient pas le perimetre de la v0.2.0.
Les futurs modules seront etudies et valides individuellement.

Travaux realises avec la collaboration de ChatGPT
(OpenAI) et Codex.

## Recette humaine de la mission 04 bis — 30 novembre 2026

Recette fonctionnelle sur AsthePC validee :

- Navigation et sous-menu Referentiels.
- Gestion des grades et selection des galons.
- Creation et attribution des fonctions.
- Protection des fonctions deja attribuees.
- Archivage et reactivation des fonctions.
- Creation et attribution des qualifications.
- Conservation des qualifications archivees.
- Refus des nouvelles attributions archivees.
- Alignement des colonnes et des actions.
- Selecteur de theme sur la connexion.
- Conservation du theme entre connexion et deconnexion.
- Refus des modifications concurrentes obsoletes.

Le correctif graphique des galons est valide :

- SAP2 : carre noir sans distinction interieure.
- SAP1, CPL, CCH, SGT et SCH : galons de poitrine.
- Les sept autres galons restent inchanges.
- Les galons sont des representations graphiques
  simplifiees a vocation illustrative.

Les migrations 0025 et 0026 sont appliquees en recette.

Derniere image active :
sha256:5dc7a4b0bfb5202aea396bbfff33641167c34e9b207d94e47290c36ed4074241

Controles Django et coherence des migrations valides.

Dernier bilan automatise :
891 tests reussis sur 892 apres rejeu sur SQLite sur disque.

Restent a verifier avant publication de la v0.2.0 :

- Recette sur smartphone physique.
- Recette humaine des confirmations CSV obsoletes.
- Recette humaine des lots de qualifications obsoletes.
- Test historique de couverture suspendu.

Aucune intervention sur Morbox.

## Future mission 04 quater — Profil personnel

Permettre a chaque agent de tenir son profil a jour.

L'agent doit pouvoir demander la modification de ses
informations personnelles et professionnelles.

Certaines modifications sont directes, d'autres sont
soumises a validation par un administrateur ou un
referent disposant des permissions appropriees.

### Modifications directes

- Numero de telephone.
- Photo de profil facultative.
- Mot de passe selon le parcours securise existant.

La photo de profil doit pouvoir etre ajoutee,
remplacee ou supprimee.

Afficher une silhouette generique en l'absence de photo.

Prevoir un stockage local persistant et protege,
une validation des images et la suppression des
metadonnees personnelles inutiles.

Les informations de profil devront etre reutilisables
dans le futur annuaire interne.

### Modifications soumises a validation

Etudier et definir precisement les procedures pour :

- Nom et prenom.
- Matricule.
- Adresse e-mail.
- Grade.
- Fonctions.
- Qualifications.
- Dates de validation et d'expiration des qualifications.

L'adresse e-mail necessite une attention particuliere
en raison de son utilisation pour l'authentification
et la recuperation du mot de passe.

Les permissions applicatives restent exclues
de l'autoedition du profil.

Les donnees officielles restent inchangees tant que
la demande n'est pas validee.

Prevoir le suivi, l'acceptation, le refus et
l'annulation des demandes encore en attente.

Journaliser les modifications et decisions.

Verifier les droits du validateur au moment
de la validation effective.

Les demandes de qualifications doivent rester sans
effet sur la couverture avant validation.

### Perimetre des workflows

Pour la v0.2.0, limiter les mecanismes de demandes
et validations aux deux domaines suivants :

- Profil personnel.
- Qualifications.

Ne pas developper de moteur de workflow generique.

Conserver une architecture permettant une future
mutualisation si plusieurs modules en ont besoin.

Les besoins de validation pour l'habillement,
le materiel, la pharmacie, la formation,
la communication et les vehicules seront etudies
lors du developpement de chaque module.

Ne pas developper ces modules par anticipation.

La mission 04 quater doit rester proportionnee
aux besoins d'un centre d'une quinzaine d'agents.

Les exigences de la mission 05 restent prioritaires
et integralement conservees.

Travaux realises avec la collaboration de ChatGPT
(OpenAI) et Codex.

### Complement mission 04 quater : gestion collective des fonctions

Etendre la matrice collective existante afin de permettre
l'attribution et le retrait des fonctions des agents.

Conserver egalement la gestion individuelle des fonctions
depuis la fiche de chaque agent.

Proposition ergonomique :

- Renommer la page Fonctions et qualifications.
- Deux modes d'affichage : Fonctions et Qualifications.
- Conserver les mecanismes de selection collective.
- Reutiliser la previsualisation et la confirmation.
- Alimenter les menus deroulants depuis les referentiels.
- Prevoir des selections multiples avec recherche
  pour les fonctions et les qualifications.
- Conserver les filtres et tris existants.

Les fonctions ne necessitent pas de dates de validite.

Respecter les protections des fonctions archivees.

Les permissions d'attribution des fonctions doivent
rester distinctes de celles des qualifications.

Une delegation de qualifications ne confere aucun
droit supplementaire sur les fonctions.

Ne pas confondre attribution de fonctions et attribution
de permissions applicatives.

Conserver les protections de concurrence, la journalisation
et les transactions atomiques.

Ne pas refondre inutilement la matrice existante.

Les menus de selection doivent egalement etre disponibles
aux endroits appropries dans les fiches individuelles
et les demandes de modification du profil.

## Mission Codex 04 quater — Profil personnel et fonctions collectives

Le profil permet la modification immédiate du téléphone et de la photo,
les demandes par information et le suivi des décisions. La preuve de
possession de la nouvelle adresse e-mail précède la validation
administrative. Une qualification demandée prend effet sur les
attributions après acceptation. Les droits, les états du compte et les
valeurs comparées sont relus dans la transaction de décision.
[Profil personnel et demandes](PROFIL_PERSONNEL.md)

La matrice **Fonctions et qualifications** reprend les contrôles de lot
des qualifications dans un mode Fonctions distinct. Les attributions de
fonctions restent dans la relation ManyToMany. Les brouillons ont un auteur,
une échéance et une empreinte par sélection. Le retrait d’une fonction
archivée attribuée reste possible.
[Matrice](QUALIFICATIONS_COLLECTIVES.md)

Le menu **Mon planning** dépend de la présence d’un profil opérationnel.
Un compte technique sans profil conserve le planning de l’équipe. Le retour
des qualifications individuelles mène à la liste autorisée de gestion des
agents ou des qualifications.

La migration 0027 ajoute la référence de photo et les tables de demandes et
de brouillons de fonctions. Pillow 13.0.0 traite les JPEG, PNG et WebP.
Les JPEG recomposés sont privés et persistants sous `/data/photos-profils`.
[Modèle de données](MODELE_DONNEES.md) · [Sauvegardes](SAUVEGARDES.md)

Validation isolée dans `dispo-local-web:mission-04-quater` avec Python
3.13.18, Django 5.2.19 et Pillow 13.0.0.

- Image `sha256:ddbb0bbb1f20c0fbf22673dba6093358afa54ba7cb8a3a01110fa839da44fff5`.
- Tests ciblés Docker. 65 réussis sur 69, quatre courses rejouées sur disque.
- Suite globale standard. 897 réussis sur 924, 27 ignorés.
- Suite globale SQLite sur disque. 923 réussis sur 924, aucun échec ni
  erreur. Le test historique des diagnostics SSUAP et INC reste suspendu.
- Neuf tests JavaScript réussis avec Node.
- Migration sur base neuve et depuis 0026 avec données fictives.
  Les profils, comptes protégés, attributions archivées, l’index d’e-mail
  et les neuf déclencheurs SQLite ont été vérifiés. La photo privée a
  été relue après recréation du conteneur sur le même volume temporaire.
- Collecte statique, contrôles Django, cohérence des migrations et
  `git diff --check` vérifiés.
- Firefox 160 a validé le profil avec et sans photo, le téléphone, les
  formulaires, le suivi personnel, le compteur, la comparaison et les
  deux modes de matrice à 1 440 × 900 et 390 × 844, en clair et en
  sombre. Un toucher a été simulé à 390 × 844.

Restent à valider par le chef de centre la manipulation sur smartphone
physique, la recette du courriel réel derrière le proxy et la restauration
couplée de la base et des photos. Les essais ont utilisé des données
fictives et des environnements indépendants de la recette active.
Les travaux de la mission 05 restent à réaliser.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Validation finale de la recette humaine 04 quater

Recette PC : 26 controles valides sur 26.

Le compteur des demandes a ete teste une seconde fois.
Il affiche correctement le nombre de demandes en attente.

Aucun dysfonctionnement constate pendant cette recette.

Evolution ergonomique validee pour la mission 04 quinquies :

- Remplacer le compteur numerique du menu par un point
  lumineux avec une pulsation douce.
- Privilegier la couleur orange pour les demandes en attente.
- Reserver le rouge aux alertes operationnelles importantes.
- Maintenir le point tant qu'une demande est traitable.
- Respecter les habilitations de l'utilisateur.
- Respecter les preferences de reduction des animations.
- Prevoir un composant reutilisable pour les futures
  notifications internes.

Cette evolution est une amelioration ergonomique
et non la correction d'un dysfonctionnement.

Restent a valider avant le deploiement reel :

- Recette sur smartphone physique.
- Courriels reels derriere le reverse proxy.
- Restauration couplee SQLite et photos.
- Automatisation des sauvegardes couplees.
- Test historique de couverture suspendu.

Etudier ulterieurement la mutualisation de l'envoi
des courriels de verification avec la file existante.

Aucune intervention sur Morbox.

Mission realisee avec la collaboration de
ChatGPT (OpenAI) et Codex.

## Future mission 04 quinquies
## Habilitations, administration et harmonisation ergonomique

Decisions prises avec le chef de centre le 30 novembre 2026.

Cette mission doit etre realisee avant la mission 05.
Elle ne doit pas etre lancee pendant la session du 30 novembre.

### 1. Philosophie des autorisations

Distinguer quatre dimensions independantes :

- Grade : rang dans le centre de secours.
- Fonction : responsabilite exercee dans le centre.
- Qualification : competence operationnelle.
- Habilitation : droit applicatif dans diSPo.

Le grade et la fonction ne doivent jamais accorder
automatiquement des droits applicatifs.

Un caporal peut etre administrateur diSPo.
Un chef de centre ou son adjoint peut etre un utilisateur
standard ou un gestionnaire selon ses besoins.

Ne pas reproduire automatiquement la hierarchie
du centre de secours dans les autorisations applicatives.

### 2. Profils applicatifs fondamentaux

Superutilisateur Django :
- Maintenance technique exceptionnelle.
- Administration technique de l'installation.
- Distinct de l'administration fonctionnelle.
- Non attribuable depuis les interfaces ordinaires de diSPo.

Administrateur diSPo :
- Tous les droits fonctionnels de l'application.
- Administration des agents et des habilitations.
- Configuration des modules.
- Acces aux fonctionnalites des futurs modules.
- Aucun besoin de passer par Django pour la gestion courante.
- Aucun acces automatique aux privileges techniques Django.

Referent diSPo :
- Assistance de proximite aux utilisateurs.
- Resolution des problemes courants.
- Assistance aux comptes dans les limites autorisees.
- Reinitialisation des mots de passe ordinaires.
- Revocation des sessions ordinaires.
- Diagnostic des problemes d'acces.
- Aucune elevation automatique de privileges.

Gestionnaire :
- Gestion administrative ou metier selon ses habilitations.
- Gestion du personnel, des fonctions et qualifications.
- Validation des demandes selon les droits accordes.
- Possibilite de gerer les futurs modules.

Agent :
- Utilisation standard de diSPo.
- Declaration des disponibilites.
- Consultation collective.
- Gestion de son profil personnel.
- Demandes de modifications.
- Possibilite de recevoir des habilitations supplementaires.

Les responsabilites applicatives sont cumulables.
Les profils types ne doivent pas devenir des roles rigides.

### 3. Profils d'habilitations personnalisables

Permettre aux administrateurs diSPo de creer,
modifier et attribuer des profils de droits.

Un profil regroupe des habilitations metier.

Les habilitations disponibles sont definies par les
modules de l'application.

Leur regroupement dans les profils est configurable.

Prevoir :
- Des profils types initiaux.
- Des profils personnalises par installation.
- L'attribution de plusieurs profils a un agent.
- Des habilitations individuelles supplementaires.
- Une presentation compréhensible des droits.
- La consultation des droits effectifs.
- L'identification de l'origine de chaque droit.

Un droit accorde par plusieurs profils reste effectif
tant qu'au moins une source autorisee le confere.

La modification d'un profil doit presenter son impact
sur l'ensemble des agents concernes avant confirmation.

Les futurs modules enrichiront le catalogue
des habilitations disponibles.

Exemple futur :
Un profil Referent pharmacie regroupe les droits
de gestion des stocks et des commandes.
Les agents ordinaires peuvent declarer les sorties
de stock sans disposer des droits de gestion.

Ne pas developper les futurs modules maintenant.
Ne pas afficher de droits sans fonctionnalite existante.

Privilegier les groupes et permissions Django
comme fondation technique, avec une couche metier diSPo.

### 4. Relations entre fonctions et profils de droits

Conserver le referentiel des fonctions.
Conserver la matrice collective des fonctions.
Conserver les fonctions dans les fiches agents.

Les profils d'habilitations restent independants.

Une association facultative peut aider a proposer
des fonctions lors de l'attribution d'un profil.

Exemples :
- Referent pharmacie.
- Chef de centre.
- Adjoint au chef de centre.

Toute attribution simultanee doit etre explicite
et confirmee.

Le retrait d'un profil ne doit pas supprimer
automatiquement une fonction.

L'attribution d'une fonction ne doit jamais accorder
automatiquement une habilitation.

Cette association est une aide ergonomique,
pas un mecanisme implicite d'autorisation.

### 5. Revoir la protection des comptes

Les protections actuelles sont trop restrictives
pour les agents possedant des droits applicatifs.

Un agent operationnel reste administrable
meme lorsqu'il est administrateur ou referent.

Distinguer strictement :
- Gestion administrative du personnel.
- Gestion operationnelle.
- Gestion des habilitations.
- Securite du compte.
- Administration technique Django.

Un responsable disposant des droits appropries doit
pouvoir gerer ses propres qualifications et fonctions,
ainsi que celles des autres agents operationnels,
y compris les administrateurs et referents.

Appliquer le meme principe aux informations
administratives ordinaires et au grade.

Ne pas imposer le passage par le compte technique admin.

Un responsable autorise peut effectuer directement
une modification relevant de ses habilitations.

Conserver l'interdiction de valider formellement
ses propres demandes dans le workflow.

Conserver les parcours securises pour le matricule,
l'adresse e-mail et le mot de passe.

Ne pas affaiblir les protections contre :
- L'elevation de privileges.
- La prise de controle de comptes privilegies.
- Les modifications non autorisees des droits.
- Les modifications des comptes techniques.
- Les confirmations obsoletes.
- Le rejeu des operations.

Ne pas supprimer globalement les controles existants.
Les remplacer lorsque necessaire par des controles
specifiques a la nature de chaque operation.

Revoir les services, vues, formulaires, imports CSV,
matrices et demandes de validation concernes.

### 6. Centre de gestion des habilitations

Creer une interface fonctionnelle accessible
aux administrateurs diSPo.

Permettre :
- La consultation des profils de droits.
- Leur creation et modification.
- Leur attribution et retrait.
- La gestion des habilitations individuelles.
- La consultation des droits effectifs.
- L'identification de leurs sources.

Prevoir une matrice collective des habilitations.

Reutiliser les principes des matrices existantes :
- Selection individuelle et collective.
- Previsualisation.
- Confirmation explicite.
- Journalisation.
- Atomicite.
- Protection contre les modifications concurrentes.
- Protection contre les abandons involontaires.
- Protection contre le rejeu.

Afficher les consequences d'un changement
avant sa confirmation.

Les revocations doivent prendre effet sans attendre
une nouvelle connexion de l'utilisateur.

Empecher la perte accidentelle du dernier
administrateur fonctionnel.

Prevoir une procedure technique de recuperation.

Les modalites precises de delegation, de revocation
et de securisation des modifications sensibles
seront arretees lors du cadrage technique.

### 7. Harmonisation des matrices

Harmoniser les trois matrices :
- Fonctions.
- Qualifications.
- Habilitations.

Utiliser des composants graphiques communs
sans confondre les regles metier et les autorisations.

Adopter une presentation plus compacte,
lisible et coherente avec les maquettes discutees.

Conserver les couleurs des themes diSPo.

Prevoir notamment :
- En-tetes fixes.
- Colonnes d'identification fixes.
- Alternance discrete des lignes.
- Filtres et menus deroulants homogenes.
- Recherche des agents.
- Tris.
- Selection collective.
- Compteur des modifications preparees.
- Utilisation au clavier et sur ecran tactile.
- Themes clair et sombre.

Convention graphique validee :

- Tiret discret : aucune attribution.
- Coche neutre : attribution existante.
- Coche verte : attribution en attente.
- Croix rouge : retrait en attente.
- Coche orange : modification de dates en attente.

Supprimer les fonds colores des cellules en attente.
Supprimer les symboles supplementaires superflus.

Une cellule doit presenter un symbole principal.

Les etats doivent rester identifiables autrement
que par la seule couleur.

Conserver la distinction entre qualifications
valides, expirees, futures et archivees.

Conserver la presentation actuelle des pages
de previsualisation, appreciee par le chef de centre.

### 8. Reorganisation de la gestion des agents

Conserver la page Gestion des agents.

La transformer en liste administrative lisible
permettant d'acceder aux dossiers individuels.

Privilegier :
- Photo ou silhouette.
- Nom et prenom.
- Matricule.
- Grade et galon.
- Fonctions.
- Etat du compte.

Supprimer la longue liste des qualifications
dans chaque ligne.

Supprimer les multiples boutons redondants
en bout de ligne.

Le clic sur le nom ouvre la fiche individuelle.

Conserver les recherches, filtres et tris utiles.

Distinguer clairement un compte inactif
d'un compte dont l'activation reste a effectuer.

### 9. Fiche agent unifiee

Mon profil doit devenir la vue personnelle
de la fiche agent commune.

Ne pas maintenir deux interfaces graphiques
independantes.

Mutualiser la presentation, les composants
et l'organisation des informations.

Adapter les actions et informations accessibles
au contexte et aux habilitations.

Rubriques envisagees :
- Profil.
- Fonctions.
- Qualifications.
- Habilitations.
- Demandes.
- Compte et securite.

Afficher uniquement les rubriques pertinentes
et autorisees.

Les agents consultent leurs propres habilitations.

Les administrateurs peuvent consulter et modifier
les habilitations depuis la fiche individuelle.

Afficher les droits effectifs et leur provenance :
- Profil attribue.
- Habilitation individuelle.
- Administration diSPo.

Conserver les parcours individuels de modification.
Les matrices ne remplacent pas les fiches agents.

Les futurs modules pourront enrichir cette fiche
avec les informations individuelles pertinentes.

Ne pas developper les futurs modules maintenant.

### 10. Navigation entre les matrices et les fiches

Rendre les noms des agents cliquables
dans les matrices de gestion.

Ouvrir directement la rubrique pertinente :
- Matrice des fonctions vers Fonctions.
- Matrice des qualifications vers Qualifications.
- Matrice des habilitations vers Habilitations.

Le retour doit conserver les filtres et tris
et si possible la position de defilement.

Conserver les protections contre l'abandon
d'une selection collective non enregistree.

Un lien vers une fiche ne doit pas accorder
de droit de consultation supplementaire.

### 11. Indicateur des demandes en attente

Le compteur actuel fonctionne correctement.

Remplacer son affichage numerique dans le menu
par un point orange avec une pulsation douce.

Le point reste visible tant qu'au moins une demande
est effectivement traitable par l'utilisateur.

Respecter les habilitations et les preferences
de reduction des animations.

Privilegier le rouge pour les alertes
operationnelles importantes.

Prevoir un composant visuel reutilisable
pour les futures notifications internes.

### 12. Tracabilite et evolutions futures

Etudier une interface de consultation du journal
metier existant pour les responsables autorises.

Un historique dans la fiche agent et un journal
global pourraient etre pertinents.

Le perimetre exact reste a definir.

La delegation temporaire avec expiration
reste une piste d'evolution, non une exigence
immediate de la v0.2.0.

Ne pas construire de moteur de workflow generique.

Les workflows des futurs modules seront etudies
lors de leur developpement.

### 13. Priorites et methode

La qualite et la coherence priment sur la precipitation.

Le chef de centre souhaite continuer a recevoir
des propositions d'amelioration, y compris lorsque
celles-ci remettent en cause des choix precedents.

Les evolutions pertinentes peuvent etre integrees
avant le deploiement apres discussion et validation.

L'objectif de deploiement debut janvier 2027
reste une cible et non une obligation au detriment
de la qualite.

Conserver integralement les exigences des missions
05 et suivantes.

Ne pas commencer les disponibilites ni la refonte
de la couverture dans la mission 04 quinquies.

La presente section constitue une passation
fonctionnelle et architecturale.

Le cahier des charges technique definitif devra
etre construit apres analyse du code issu
de la mission 04 quater.

Aucune modification de Morbox.

Travaux realises avec la collaboration de
ChatGPT (OpenAI) et Codex.

## Mission Codex 04 quinquies A — Habilitations et comptes

La migration 0028 introduit le catalogue explicite, les profils d’habilitations
cumulables, les attributions individuelles et la provenance. Les chemins
agents, demandes, qualifications, fonctions, référentiels et CSV utilisent
le catalogue fonctionnel. Les sessions et les confirmations obsolètes
sont gérées à partir des mécanismes de sécurité existants. La récupération
exceptionnelle et l’amorçage du statut Dispo sont documentés.

Le rapport décrit les essais isolés, les droits migrés et les choix à
valider. Le lot B reste consacré aux catégories de qualifications. Le
lot C conserve la fiche unifiée, la matrice des habilitations,
l’harmonisation graphique, l’association facultative aux fonctions et
l’indicateur de demandes. Les missions suivantes gardent leur périmètre.

[Rapport de livraison et recette](LIVRAISON_MISSION_04_QUINQUIES_A.md)
[Catalogue des habilitations](AUTORISATIONS.md)
[Sécurité des comptes](SECURITE_COMPTES.md)

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Correctif avant recette de la mission 04 quinquies A

La revue humaine a validé le socle du lot A et retenu une protection fondée
sur les droits sensibles actuels. Un mot de passe défini par un tiers
n’empêche plus l’attribution de droits ni le dépôt d’une demande d’adresse.
Un gain sensible ou une réactivation sensible peut rendre obligatoire le
changement personnel du mot de passe. La migration 0028 a été ajustée
avant usage réel et le seul indicateur restant a rejoint `SecuriteCompte`.

Les lectures GET partagent les droits de l’auteur à l’échelle de leur
requête. Les écritures et les confirmations relisent les données dans
leur transaction. Avec 100 agents fictifs, la fiche administrative passe
de 77 à 13 requêtes, l’aperçu d’archivage partagé de 2 491 à 41 et
l’aperçu de retrait collectif de 3 950 à 34.
L’image de recette isolée est `dispo-local-web:mission-04-quinquies-a-correctif`.
Validation Django standard de 879 réussites sur 909, puis 908 sur 909
sur fichier SQLite, sans échec ni erreur. Le test historique des
diagnostics reste ignoré. Neuf tests JavaScript et deux tests de
sauvegarde et restauration ont réussi. L’installation neuve, la montée
depuis 0027, les neuf déclencheurs et l’index d’e-mail ont été vérifiés.

[Mesures, limites et recette du correctif](LIVRAISON_MISSION_04_QUINQUIES_A.md#correctif-avant-recette)

Correctif réalisé avec la collaboration de ChatGPT (OpenAI) et Codex.

## Dernier complément de la mission 04 quinquies A

Le titulaire confirme son mot de passe et vérifie sa nouvelle adresse
depuis **Mon profil**. Le changement est appliqué directement. La migration
0028 clôt les demandes d’adresse ouvertes de l’ancien parcours. Les
autres demandes restent soumises à leurs règles habituelles.

`reparer_compte_dispo --mode mot-de-passe` donne au superutilisateur technique
un parcours de secours indépendant de SMTP. Le mode adresse officielle est
conservé. L’image isolée est `dispo-local-web:mission-04-quinquies-a-final`.
Les lots B, C et la mission 04 sexies conservent leur périmètre.

Validation sur bases jetables, avec 891 réussites sur 922 en standard et
921 sur 922 sur fichier SQLite, sans échec ni erreur. Le diagnostic
historique reste ignoré sur fichier. Les neuf tests JavaScript, les deux
tests de sauvegarde et restauration et les contrôles Django ont réussi.
Les migrations sur base neuve et depuis 0027 conservent les neuf
déclencheurs et l’index unique des e-mails.

[Dernier complément, validation et recette](LIVRAISON_MISSION_04_QUINQUIES_A.md#dernier-complément-avant-recette)

Complément réalisé avec la collaboration de ChatGPT (OpenAI) et Codex.

## Clôture de la recette humaine — Mission 04 quinquies A

Recette réalisée le 1er décembre 2026.

Image finale validée et déployée en recette locale :
dispo-local-web:mission-04-quinquies-a-final

Migration 0028 appliquée avec succès.
Contrôles Django et cohérence des migrations sans anomalie.
Inventaire des groupes et habilitations hors catalogue vide.

### Recette humaine validée

- Conservation des accès administratifs existants.
- Création et attribution collective des profils d'habilitations.
- Cumul des habilitations individuelles et des profils.
- Affichage de la provenance des habilitations.
- Révocation sélective des sessions lors des pertes de droits.
- Archivage, réactivation, retrait et suppression des profils.
- Protection des comptes selon leurs habilitations sensibles effectives.
- Retour à la politique ordinaire après retrait des droits sensibles.
- Changement obligatoire du mot de passe après réattribution sensible.
- Protection du dernier administrateur diSPo actif.
- Transfert des responsabilités administratives.
- Refus des confirmations obsolètes et des rejeux.
- Délégation des opérations relatives aux qualifications.
- Séparation des droits d'import et d'export CSV.
- Refus des modifications non autorisées par import CSV.
- Récupération technique des comptes sans SMTP.
- Refus des identifiants et confirmations incorrects.
- Changement autonome d'adresse e-mail d'un agent.
- Changement autonome d'adresse du dernier administrateur diSPo.
- Notification informative à l'ancienne adresse.

Recette effectuée avec Firefox, une session privée indépendante
et un smartphone physique.

La révocation des sessions sur smartphone est validée.
Les courriels ont été vérifiés avec le transport local simulé.

### Réserves ergonomiques à traiter dans le lot C

Les confirmations d'habilitations remplacées ou déjà consommées
produisent actuellement une page 404 générique.

Le refus de l'opération est correct.
Aucune modification non autorisée n'a été constatée.

Prévoir des messages explicites et un retour vers l'interface
concernée pour les confirmations invalides, expirées, remplacées
ou déjà consommées.

Harmoniser les pages d'erreur 403, 404 et 500 de diSPo :
- Interface en français.
- Identité graphique de diSPo.
- Compatibilité avec les thèmes clair et sombre.
- Adaptation aux smartphones.
- Absence de divulgation d'informations techniques sensibles.

Ne pas affaiblir les contrôles de sécurité existants.

### Révision fonctionnelle des demandes personnelles — Lot C

La recette a mis en évidence une incohérence entre la possibilité
de modifier directement ses propres qualifications et l'interdiction
de traiter ses propres demandes.

La règle fonctionnelle doit évoluer.

Les habilitations détenues doivent déterminer les opérations
autorisées, y compris sur sa propre fiche.

Un agent dépourvu des habilitations nécessaires conserve
le parcours de demande soumis à validation.

Un agent habilité peut modifier directement les informations
relevant de ses responsabilités depuis sa propre fiche.

Un agent habilité à traiter une demande et à appliquer
l'opération correspondante doit pouvoir traiter sa propre demande.

Conserver une confirmation explicite et une journalisation
des modifications administratives réalisées sur soi-même.

Adapter les contrôles serveur, les compteurs, les listes
de demandes, les interfaces et les tests automatisés.

Ne pas créer de possibilité d'élévation de privilèges
par ce mécanisme.

Cette décision remplace l'interdiction générale de traiter
ses propres demandes définie dans les missions précédentes.

### Visibilité des habilitations — Lot C

Un agent ordinaire ne doit pas voir le catalogue des habilitations,
les modules administratifs indisponibles ni les menus inaccessibles.

Un agent disposant de responsabilités supplémentaires peut consulter
une présentation compréhensible de ses responsabilités effectives,
sans exposition inutile du catalogue technique.

Note C6.6 (C6.6-O03) : l’onglet « Mes responsabilités » est retiré de
Mon profil. Chaque outil qu’il listait reste accessible par la navigation,
qui n’affiche que les rubriques permises par les droits effectifs.

Les administrateurs conservent la consultation détaillée
des habilitations et de leur provenance.

Cette décision remplace les anciennes dispositions prévoyant
l'affichage systématique des habilitations dans Mon profil.

### Présentation des demandes — Lot C

Présenter les demandes effectivement traitables en priorité,
avec des cartes détaillées, un indicateur orange et la comparaison
des valeurs actuelles et proposées.

Conserver un parcours d'examen avant décision.

Présenter ensuite l'historique sous une forme chronologique
plus compacte, avec accès aux détails.

Conserver l'indicateur orange dans la navigation tant qu'au moins
une demande est effectivement traitable par l'utilisateur.

### Sauvegarde avant migration

Première sauvegarde couplée de la base SQLite et des photos réalisée.

Intégrité SQLite, relations, archive des photos et empreintes
SHA256 vérifiées.

Le répertoire des photos était vide lors de cette sauvegarde.

La restauration complète du couple base et photos n'a pas
encore été testée.

### Points restant à traiter avant la mise en service réelle

- Validation des courriels avec le véritable service SMTP.
- Vérification de DISPO_ORIGINE dans chaque environnement.
- Correction de l'origine locale des liens de vérification,
  actuellement générés sans le port 18000.
- Automatisation des sauvegardes couplées base et photos.
- Test de restauration complète sur une instance isolée.
- Poursuite de la recette physique sur smartphone.
- Validation des parcours derrière le reverse proxy.

L'ergonomie mobile fonctionnelle dans le navigateur constitue
une exigence de la v0.2.0 et sera traitée notamment
dans la mission 04 sexies.

### Conclusion

Lot A fonctionnellement validé avec réserves ergonomiques
et évolutions fonctionnelles explicitement reportées au lot C.

Le lot B reste consacré au référentiel des catégories
de qualifications.

Les missions 05 et suivantes conservent leur périmètre.

Aucune modification de Morbox.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Mission Codex 04 quinquies B — Catégories de qualifications

Livraison du 2 décembre 2026. La migration 0029 transforme le texte en une
relation facultative et protégée vers `CategorieQualification`. Elle
normalise les espaces et la casse pour regrouper les variantes, avec
conservation des accents. Le nom du plus petit identifiant détermine
le libellé affiché du groupe. Sur une base neuve, les huit qualifications
de 0007 produisent quatre catégories reprises. L’archivage conserve les
associations, les dates et les résultats de couverture.

Le référentiel et l’administration des qualifications sont accessibles
via deux habilitations distinctes. Le filtre de la matrice repose sur
l’identifiant de catégorie. Les confirmations concernées intègrent la
révision de catégorie et le CSV conserve son format.

L’image isolée est `dispo-local-web:mission-04-quinquies-b`. Les essais
sur bases jetables ont donné 902 réussites sur 934 en standard et 933
sur 934 sur fichier SQLite, sans échec ni erreur. Le diagnostic
historique de couverture reste ignoré. Les neuf tests JavaScript, les
deux tests de sauvegarde et restauration et les contrôles Django ont
réussi. L’installation neuve, la montée depuis 0028, les neuf
déclencheurs, l’index d’e-mail et les budgets SQL du lot A sont vérifiés.
La recette sur smartphone physique reste à valider.

[Rapport du lot B et parcours de recette](LIVRAISON_MISSION_04_QUINQUIES_B.md)
· [Référentiels](REFERENTIELS.md) · [Autorisations](AUTORISATIONS.md)

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Clôture de la recette humaine — Mission 04 quinquies B

Recette terminée le 2 décembre 2026.

Image validée et déployée en recette locale :
dispo-local-web:mission-04-quinquies-b

Migration 0029 appliquée avec succès.
Contrôles Django et cohérence des migrations sans anomalie.

### Recette humaine

- Reprise des catégories historiques.
- Conservation des associations existantes.
- Création, modification et classement des catégories.
- Refus des doublons.
- Archivage et réactivation.
- Protection contre les suppressions invalides.
- Conservation des qualifications et de leurs attributions
  lors de l'archivage d'une catégorie.
- Conservation des dates de validité.
- Gestion des qualifications sans catégorie.
- Isolation de la nouvelle habilitation.
- Révocation des sessions après retrait de cette habilitation.
- Refus des prévisualisations devenues obsolètes.
- Recette sur smartphone physique en thèmes clair et sombre.
- Nettoyage des éléments temporaires de recette.

Aucune anomalie bloquante constatée.

### Amélioration ergonomique facultative

Le classement numérique des catégories est fonctionnel
mais peu intuitif.

Étudier ultérieurement un classement dynamique par
glisser-déposer, notamment horizontalement dans la matrice
des qualifications.

Prévoir une alternative accessible au clavier et au tactile.

Conserver le champ ordre existant comme support de stockage.

Cette amélioration est de faible priorité et ne constitue
pas une exigence de la v0.2.0.

Étudier éventuellement sa réutilisation dans les autres
référentiels sans complexification inutile.

### Sauvegarde avant migration

Sauvegarde couplée réalisée avant la migration 0029.
Le répertoire des photos était vide.
La restauration complète reste à tester.

## Préparation historique des missions 04 quinquies C et 04 sexies

Ce cadrage précède les arbitrages validés de sexies B. Les
[conventions actuelles](design/mission-04-sexies-b/CONVENTIONS.md)
font foi pour le socle ergonomique.

Avant tout lancement de Codex, reprendre et revalider
avec le chef de centre l'ensemble des décisions fonctionnelles
et ergonomiques de chacune des deux missions.

Poser les questions nécessaires, proposer les améliorations
pertinentes et étudier les effets de bord.

Envisager un découpage en sous-lots si nécessaire.

Pour la fiche agent et Mon profil, privilégier :
- Onglets sur ordinateur.
- Accordéons sur smartphone et PWA.
- Composants métier et formulaires communs.
- Aucun dédoublement des règles métier et de sécurité.

La présentation définitive reste à valider avec le chef
de centre et sur smartphone physique.

Les réserves du lot A restent à traiter dans le lot C.

## Documentation publique de diSPo

Décision retenue : MkDocs avec publication sur GitHub Pages.

Prévoir une mission documentaire après la mission 09
et avant la publication officielle de la v0.2.0.

La documentation doit permettre à un autre centre
de découvrir, installer, configurer, utiliser et maintenir
diSPo de manière autonome.

Prévoir notamment :
- Présentation et principes de fonctionnement.
- Installation et configuration.
- Guides agents, gestionnaires et administrateurs.
- Sécurité, sauvegardes, restauration et maintenance.
- Documentation des futurs modules.
- Captures et illustrations utilisant des données fictives.
- Recherche intégrée et consultation sur smartphone.

Conserver les sources Markdown dans le dépôt Git.
Automatiser la publication depuis la branche principale.
Séparer la documentation publique des passations internes.
Privilégier une maintenance simple et peu chronophage.

La mise à jour documentaire devra accompagner
les futures évolutions fonctionnelles.

Cette documentation est distincte du futur centre
d'aide intégré à l'application.

Ne pas commencer sa réalisation maintenant.

Aucune modification de Morbox.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI)
et Codex.

## Mission Codex 04 quinquies C1 — Annuaire et fiches individuelles

Livraison sur la branche `fonctionnalite/profils-agents`, à partir de
`5a6e3b8`. L’annuaire des agents actifs et les fiches partagent une
politique de visibilité et la navigation responsive. Les habilitations
existantes continuent de limiter les désactivés, les informations
administratives, les mutations, les demandes et les parcours CSV.
Les formulaires et confirmations des lots précédents sont réutilisés
pour les modifications individuelles. La migration reste 0029.

L’image isolée est `dispo-local-web:mission-04-quinquies-c1`.
La recette active et son volume sont préservés. Le rapport détaille
les mesures SQL, les validations et le parcours humain. Le contrôle
sur smartphone physique, C2, C3, C4 et 04 sexies restent à traiter.
[Rapport de livraison C1](LIVRAISON_MISSION_04_QUINQUIES_C1.md)

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.


## Mission Codex 04 quinquies C1 bis

Le correctif prolonge l’arbre de travail C1 sur
`fonctionnalite/profils-agents`. Le profil de l’auteur a une destination
canonique, les recherches de l’annuaire utilisent un fragment autorisé et
le menu latéral mobile gère la fermeture et la restitution du focus.

Le blocage du seul worker synchrone a été reproduit sur l’image C1
isolée. L’image C1 bis utilise un worker gthread à quatre threads, avec
le superviseur existant et la migration 0029. La recette humaine a validé
18 contrôles sur 18, dont l’annuaire sur ordinateur et smartphone. Sur
smartphone physique, aucune erreur HTTP ni aucun remplacement de worker
Gunicorn n’a été observé.
[Rapport de livraison C1 bis](LIVRAISON_MISSION_04_QUINQUIES_C1_BIS.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Mission Codex 04 quinquies C1 ter

C1 ter finalise le bloc **Identité** et intègre les formulaires personnels
dans **Compte et sécurité**. Le rapport donne les résultats sur données
fictives et les éléments de recette. [Rapport C1 ter](LIVRAISON_MISSION_04_QUINQUIES_C1_TER.md)

### Évolutions reportées

- **C3.** Gérer les habilitations directement dans la fiche et distinguer
  les attributions individuelles des habilitations héritées des profils.
  Conserver les protections du lot A et les exigences C3 déjà établies.
- **C4.** Intégrer le formulaire **Nouvelle demande** dans **Mes demandes**,
  harmoniser l’historique et reprendre les autres exigences C4 déjà
  définies, dont les parcours de décision, de navigation et d’erreur.
  Afficher les commentaires de décision dans le détail déplié de l’historique.
- **Sexies.** Étudier la modernisation des icônes de contact et le
  masquage ou la désactivation de **Réinitialiser** en l’absence de filtre.
  Harmoniser la navigation mobile dans l’ensemble de l’application.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Mission Codex 04 quinquies C2

Les deux matrices partagent une recherche dynamique, des en-têtes
triables et une sélection des agents affichés. Les en-têtes et les
colonnes d’identification restent accessibles pendant le défilement.
Chaque matrice conserve son lot lors des changements de contexte dans
l’onglet du navigateur. Les qualifications se préparent directement
dans la rubrique de la fiche selon les droits effectifs.
[Rapport C2](LIVRAISON_MISSION_04_QUINQUIES_C2.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

### Clôture de la mission 04 quinquies C2 — 3 décembre 2026

C2 déployée et validée localement par le responsable.
Recette humaine : 32/32, smartphone physique compris.
Migration 0029 inchangée. Gunicorn stable.

Point non bloquant à intégrer à C3 :
dans les matrices, le symbole d'une opération préparée doit
remplacer visuellement celui de l'état enregistré, et non
s'y juxtaposer. L'état enregistré doit rester disponible
pour les contrôles métier et l'accessibilité.
L'annulation de l'opération restaure son affichage initial.
Appliquer cette convention aux composants mutualisés,
sans masquer les informations distinctes de provenance
des habilitations héritées.

À la clôture de C2, C3, C4 et sexies restaient à réaliser.

## Mission Codex 04 quinquies C3

La livraison technique C3 complète les rubriques Habilitations et Fonctions
à partir du commit C2 `9ce47cc2295dab9bf19e950a410fc2d7ab75b89e`.
Les trois lots de matrice sont indépendants. Une confirmation serveur
reste liée à son auteur. Le calcul du bilan prend en compte toutes les
sources des droits des titulaires avant et après l’ensemble des opérations.

La migration 0030 introduit l’association facultative de la fonction
vers le profil proposé. Les associations existantes entre agents, fonctions
et profils sont préservées. Les opérations combinées se confirment et se
journalisent dans une même transaction. Le rapport regroupe les résultats,
les captures Firefox et les références d’image pour la revue et la recette
humaine sur smartphone. [Livraison C3](LIVRAISON_MISSION_04_QUINQUIES_C3.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.


### Clôture de la mission 04 quinquies C3 — 7 décembre 2026

C3 est validée techniquement, fonctionnellement et visuellement.
La première recette humaine a validé 45/45 contrôles. Après les
corrections ergonomiques, la recette finale valide 18/18 contrôles,
sur ordinateur et smartphone physique, en clair et en sombre.

La création de profils s'effectue directement dans la matrice.
Le panneau intégré permet de gérer les informations du profil sans
dupliquer l'édition de ses habilitations. Les symboles des droits
directs et hérités et les brouillons sont conformes aux exigences.

La migration reste 0030. Les contrôles Django, le démarrage Gunicorn
et la vérification HTTP sont conformes.

Sauvegarde avant déploiement final :
`avant-quinquies-c3-final-<horodatage>`.

La sauvegarde SQLite et les empreintes ont été vérifiées.
Les deux tests automatisés de sauvegarde et restauration proviennent
de la livraison précédente. Aucune restauration réelle n'a été nécessaire.

#### Évolutions à intégrer à sexies

- Harmoniser la position des boutons d'ajout, avec l'annuaire
  comme référence.
- Étudier la création d'un agent dans un panneau intégré.
- Permettre la réorganisation personnelle des colonnes et catégories
  dans toutes les matrices existantes et futures.
- Privilégier les poignées de déplacement permanentes, avec un mode
  Réorganiser comme solution de repli.
- Mutualiser le mécanisme et enregistrer les préférences par utilisateur,
  côté serveur, entre les connexions et les appareils.
- Prévoir le rétablissement de l'ordre par défaut et une alternative
  accessible au clavier et au toucher.
- Préserver les brouillons, les référentiels communs et les droits.

#### Suite du développement

C4, puis sexies et les missions opérationnelles de la v0.2.0.
La PWA est désormais obligatoire pour la v0.2.0.
À cette étape historique, la mission 07 était reportée.
[Décision produit en vigueur](#mission-07-réintégrée-à-la-v02)
Prévoir la documentation publique, la continuité des données lors
des mises à jour et un audit final avant la mise en service réelle.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.


## Mission Codex 04 quinquies C4

Travail à partir du commit C3 `7099bf296847500b98efa5b2b7b917a2cdb66859`.
La migration 0031 ajoute l’index de lecture du journal. Les demandes,
la navigation et les confirmations utilisent les contrôles métier
existants. Le rapport détaille la revue et les validations du candidat.
[Rapport C4](LIVRAISON_MISSION_04_QUINQUIES_C4.md)

La recette humaine, le déploiement local éventuel et le commit relèvent
du responsable du projet. C3-final constitue la référence locale active
jusqu’à ces étapes.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.


## Ajustements après la recette humaine de C4

La recette de C4 initiale a eu lieu sur ordinateur et smartphone physique,
en clair et en sombre. La sauvegarde avant C4 est
`<sauvegardes-locales>/avant-quinquies-c4-<horodatage>`.
Avant le déploiement du correctif, le tag `latest` pointait sur C4
initiale et la migration 0031 était déjà appliquée.
L’image isolée est `dispo-local-web:mission-04-quinquies-c4-correctif`,
SHA256 `a8cb018f6405faa77e0cfabb5164b034a385a40aa9f8099b4e3526ece4c4b123`.
Le correctif garde la migration 0031.

L’iconographie définitive du menu et l’alignement de la palette des
pages 403 et 404 sont reportés à 04 sexies. Les pages actuelles ont été
validées pendant la recette de C4. Le rendu 500 et les pages
d’indisponibilité continuent de fonctionner indépendamment de la base.

Consulter l’[étude R10 et le contrôle réseau P07](LIVRAISON_MISSION_04_QUINQUIES_C4.md).
La pastille reflète les demandes encore traitables. L’étude d’annulation
d’une décision recommande un chantier après la v0.2.0.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.


## Mission Codex 04 quinquies C4-bis

Travail à partir du commit C4 validé
`6e61ccc21786012e82485fbcd163e0faf403e19c`. La migration 0032 conserve
les historiques et bloque tant que des demandes administratives sont en
attente. Les décisions groupées réutilisent les habilitations et les
services métier. Le rapport tient l’état de reprise et recense les
validations. Le responsable a déployé l’image initiale après vérification
de la migration et clôturé cette recette à 151/151.
[Rapport C4-bis](LIVRAISON_MISSION_04_QUINQUIES_C4BIS.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.


## Correctif de recette 04 quinquies C4-bis

La recette humaine de C4-bis initiale a validé 151 contrôles sur 151.
La migration 0032 a été vérifiée sur une copie de la base de recette
puis appliquée sur l’instance active par le responsable. Le correctif
traite la sélection compacte dépliable (R01), la lisibilité des actions
collectives (R02) et la délégation indépendante du journal (R04). Le double
surlignage de l’adresse directe d’une demande est reporté à sexies (R03).
L’annulation administrative d’une décision (R10) reste après v0.2.
Le responsable a déployé le correctif à l’étape 1735 et clôturé la
recette complémentaire à 46/46. Les réserves ergonomiques sont levées
et l’habilitation indépendante est validée.
[Rapport du correctif](LIVRAISON_MISSION_04_QUINQUIES_C4BIS_CORRECTIF.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Complément de passation — C5.1-B01

B01 validé le 11 décembre 2026.

Migration 0036 appliquée à l'environnement local fictif.
Recette humaine 12/12 et complémentaire 4/4 réussies.
Générateur C0 adapté et ses quatre tests réussis.
Nouveau jeu fictif de 4 261 disponibilités pour 15 agents.

Règle générale de développement :
tant que le responsable n'a pas explicitement annoncé
la mise en service d'une base réelle, les données diSPo
sont considérées comme fictives et recréables.
Ne pas surdimensionner les reprises de données des versions
intermédiaires. Maintenir les exigences de qualité,
de sécurité et d'intégrité du produit final.

Le commit `c6dad7f` clôture B01. Le commit `acfd43f` clôture B02.
La confirmation B03 traite la limite relevée en B02 sur les échanges
de positions. Les tests de concurrence utilisent exclusivement des bases
jetables, dont le chemin exact demandé dans le conteneur de recette isolé.

## Validation finale C5.1 — 11 décembre 2026

B01, B02 et B03 validés.

Le socle serveur de l'éditeur hebdomadaire est terminé.
Prochaine phase : C5.2, raccordement HTTP et éditeur
graphique PC conforme à la maquette V3.

Points à reprendre :

- Contrats serveur documentés dans la livraison B03.
- Gestion explicite des expirations et des conflits.
- Conservation du brouillon en cas de résultat incertain.
- C5.3 : surveiller la contention SQLite IMMEDIATE
  lors des lectures régulières.
- C5.4 : tester explicitement le changement de fuseau
  entre ouverture et confirmation du brouillon.
- Maintenir les garanties transactionnelles existantes.

Aucune migration supplémentaire après 0036.
Aucune modification du volume de recette nécessaire
pour clôturer le socle serveur.
