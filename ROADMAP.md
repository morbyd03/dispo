# Feuille de route de diSPo

Feuille de route révisée le 13 décembre 2026.

## Orientation générale

diSPo est une application libre et auto-hébergée destinée
à devenir progressivement une plateforme modulaire de
gestion interne des centres de secours.

La première priorité reste la gestion prévisionnelle
des disponibilités et la mise en service réelle au
centre de secours de Noyant-d'Allier.

Une instance correspond à un centre de secours.

La [vision du projet](docs/VISION.md) décrit les ambitions
à long terme. La présente roadmap définit les priorités
de réalisation.

## v0.1.0 — Socle initial

Version publiée et identifiée par le tag Git `v0.1.0`.

- [x] Gestion individuelle des disponibilités.
- [x] Planning collectif hebdomadaire.
- [x] Prototype de couverture SSUAP et incendie.
- [x] Gestion des agents et des qualifications.
- [x] Activation et réinitialisation des comptes.
- [x] Installation autonome avec Docker Compose.
- [x] Sauvegarde et restauration.
- [x] Documentation et tests automatisés.
- [x] Environnement de préproduction.

Les prototypes historiques de couverture ne constituent
pas le futur moteur générique des missions 08 et 09.

## v0.2.0 — Première mise en service réelle

### Objectif

Permettre aux agents de déclarer, modifier et consulter
leurs disponibilités simplement, sur ordinateur et
smartphone, et de consulter le planning de leur centre.

Faciliter le suivi des déclarations et leur concordance
avec NexSIS.

Le périmètre fonctionnel est gelé depuis le 11 décembre
2026, sous réserve des corrections, des exigences de
sécurité et des besoins indispensables identifiés
pendant les recettes.

Aucune échéance calendaire impérative n'est fixée.

Livrer dès que raisonnablement possible, sans sacrifier
la fiabilité, la sécurité ou la maintenabilité.

### Acquis administratifs et techniques

Les fonctionnalités suivantes sont réalisées dans la
branche de développement. Elles restent soumises à la
recette générale de la version.

- [x] Matricule et connexion avec variantes numériques.
- [x] Gestion des agents et référentiels.
- [x] Catalogue des grades et galons SVG.
- [x] Fiches individuelles et annuaire.
- [x] Profil personnel et coordonnées.
- [x] Photos de profil facultatives.
- [x] Demandes de modifications administratives.
- [x] Gestion des qualifications et dates de validité.
- [x] Matrices et opérations collectives.
- [x] Imports et exports CSV des agents et qualifications.
- [x] Prévisualisation et confirmation des imports.
- [x] Gestion des comptes et activations.
- [x] Profils et habilitations.
- [x] Protection des comptes administrateurs.
- [x] Révocation des accès.
- [x] Protection contre les tentatives de connexion.
- [x] Journalisation des opérations sensibles.
- [x] Statuts de disponibilité configurables.
- [x] Harmonisation générale des interfaces.
- [x] Adoption de Python 3.14.

Les imports ne doivent jamais écraser les mots de passe,
modifier implicitement les droits administratifs ou
supprimer automatiquement les agents absents du fichier.

Références :

- [Passation Codex](docs/PASSATION_CODEX.md)
- [Clôture ergonomique 04 sexies E](docs/LIVRAISON_MISSION_04_SEXIES_E.md)
- [Conventions ergonomiques](docs/design/mission-04-sexies-b/CONVENTIONS.md)
- [Conservation de l'audit](docs/audit/CONSERVATION_SEXIES_A.md)

### Mission 05 — Disponibilités personnelles

Mission obligatoire pour la v0.2.

#### Lot A — Audit et arbitrages

- [x] Audit initial et décisions A01 à A10.

[Rapport consolidé](docs/AUDIT_MISSION_05_A.md)

#### Lot B — Moteur serveur

- [x] B1 : calcul temporel et plans d'opération.
- [x] B2/B3 : écritures transactionnelles, habilitations
      et migration 0035.
- [x] B2B3-O02 : simplification de l'authentification
      et de la gestion des sessions.
- [x] B4 : générateur reproductible de données fictives
      et mesures sur des jeux de 15 et 100 agents.

Références :

- [B1](docs/LIVRAISON_MISSION_05_B1.md)
- [B2/B3](docs/LIVRAISON_MISSION_05_B2_B3.md)
- [Correctif O02](docs/LIVRAISON_MISSION_05_B2B3_O02.md)
- [B4](docs/LIVRAISON_MISSION_05_B4.md)

Le moteur utilise des intervalles UTC semi-ouverts,
un découpage logique en journées civiles, la protection
du passé, des transactions atomiques et des protections
SQLite contre les chevauchements.

La gestion complète des changements d'heure Europe/Paris
est obligatoire.

#### Lot C — Calendriers personnels

- [x] C0 : régénération des disponibilités fictives.
- [x] C1 : socle commun et navigation temporelle.
- [x] C2 : calendrier hebdomadaire horizontal PC.
- [x] C3 : calendriers journalier et hebdomadaire mobiles.
- [x] C4 : calendrier mensuel et navigation mobile commune.

Références :

- [C0](docs/LIVRAISON_MISSION_05_C0.md)
- [C1](docs/LIVRAISON_MISSION_05_C1.md)
- [C2](docs/LIVRAISON_MISSION_05_C2.md)
- [C3](docs/LIVRAISON_MISSION_05_C3.md)
- [C4](docs/LIVRAISON_MISSION_05_C4.md)

##### C5 — Éditeur graphique intégré PC

- [x] C5.1-A : audit technique.
- [x] C5.1-B01 : statut système IND, migration 0036
      et protections. Commit `935ef6a`.
- [x] C5.1-B02 : composition du brouillon hebdomadaire.
      Commit `26b795f`.
- [x] C5.1-B03 : confirmation transactionnelle,
      contexte signé, conflits, cycles et reçus.
      Commit `91de123`.

Socle serveur C5.1 intégralement validé le 11 décembre 2026.

Validation B03 : 26 nouveaux tests, 1 134 réussites
Django globales, 145 réussites ciblées SQLite fichier
et test complémentaire Docker isolé réussi.

État des lots suivants :

- [x] C5.2 : raccordement HTTP et éditeur graphique PC,
      conformément à la maquette interactive V3.
  - [x] C5.2-A : raccordement HTTP, 16 tests HTTP et revue technique validés.
  - [x] C5.2-B : structure graphique et sélection terminées.
        Recette humaine favorable et C52B-O08 validée le
        11 décembre 2026. Migration 0037 appliquée en recette.
        Clôture committée dans `6374f27`.
  - [x] C5.2-C : interactions et composition du brouillon.
        Clôture fonctionnelle validée le 12 décembre 2026. Recette
        humaine générale favorable et recette ciblée finale **7/7 OK**.
        C52C-O04 et C52C-O05 sont résolues. Bilan final de 74 tests
        JavaScript, 65 tests SQLite fichier et 1 158 tests Django standard
        réussis, avec 39 tests Django standard ignorés.
  - [x] C5.2-D : enregistrement et cycle de vie du brouillon.
        Clôture fonctionnelle validée le 12 décembre 2026 avec
        **16/16 contrôles humains OK** et aucune anomalie signalée.
        Bilan automatisé final de 83 tests JavaScript, 72 tests SQLite
        fichier et 1 165 tests Django standard réussis, avec 39 ignorés.
        Les scénarios complexes de confirmation incertaine et de changements
        d’heure relèvent de la recette technique, hors des 16 contrôles
        humains. C52A-O03, C52C-O01 et l’arbitrage C52B-O03 sont traités
        dans ce périmètre.
- [x] C5.3 : synchronisation périodique, évolution temporelle, reprise
      des contextes expirés et traitement des conflits. Recette humaine
      validée le 12 décembre 2026 : 18/18, aucune anomalie signalée.
      88 tests JavaScript, 81 tests SQLite fichier et 1 173 tests Django
      standard réussis, 40 ignorés. C53-O04, O05 et O06 validées.
- [x] C5.4 : consolidation et recette d’intégration clôturées le
      12 décembre 2026. Revue technique favorable et candidate locale
      activée après vérification. Navigation humaine 8/8 sur Firefox
      et 8/8 sur Chromium, saisies et restauration validées, reprise
      après scission multijour validée. Les réponses HTTP retardées
      et le rapprochement des PK relèvent des preuves techniques.
      Aucune anomalie humaine signalée.

Références :

- [Cahier des charges C5](docs/CDC_MISSION_05_C5.md)
- [Cahier des charges C5.1](docs/CDC_MISSION_05_C5_1.md)
- [Maquette V3](docs/design/mission-05-c5/diSPo-C5-V3.html)
- [B01](docs/LIVRAISON_MISSION_05_C5_1_B01.md)
- [B02](docs/LIVRAISON_MISSION_05_C5_1_B02.md)
- [B03](docs/LIVRAISON_MISSION_05_C5_1_B03.md)
- [Contrat HTTP et livraison C5.2-A](docs/LIVRAISON_MISSION_05_C5_2_A.md)
- [Livraison et captures Firefox C5.2-B](docs/LIVRAISON_MISSION_05_C5_2_B.md)
- [Livraison et captures Firefox C5.2-C](docs/LIVRAISON_MISSION_05_C5_2_C.md)
- [Livraison et recette ciblée C5.2-D](docs/LIVRAISON_MISSION_05_C5_2_D.md)
- [Livraison, mesures SQLite et recette C5.3](docs/LIVRAISON_MISSION_05_C5_3.md)
- [Livraison, concurrence et recette ciblée C5.4](docs/LIVRAISON_MISSION_05_C5_4.md)

Points de vigilance issus de la revue B03 :

- C5.3 a isolé les consultations en lectures différées et mesuré
  15 agents avec deux onglets par agent et confirmation concurrente.
- C5.4 a vérifié le changement de fuseau entre l’ouverture et la
  confirmation du brouillon, ainsi qu’à la préparation et à la reprise.

##### C6 — Consolidation graphique, ergonomique et fonctionnelle

C6 précède les lots E et F. La mission 06 reprendra après la clôture
de la mission 05. Le pilotage a validé la consolidation documentaire
C6.1 avec le bilan et le complément des essais Firefox du 13 décembre
2026. Le responsable et le pilotage ont validé le socle C6.2-A à partir
des captures en clair et sombre. Le responsable a validé la proposition
C6 pour les frises PC et la contre-recette finale C6.2-B. Les observations
C6.2-B-O01 et C6.2-B-O02 sont clôturées. La recette humaine de C6.2-C
est validée : G6, G8, G10 et G15 sont arbitrés pour les commandes et la
navigation PC. Les observations C6-O03 à C6-O05 du 13 décembre 2026 sont
consignées au registre, sans implémentation. C6.2-D livre l’espace 03
(calendriers mobiles et sélecteur intégré) ; sa recette humaine est
validée et G7, G16 et G17 sont arbitrés. L’identité visuelle (emblème
B08 préféré, logo facultatif du centre, cohérence favicon et icône PWA)
est à cadrer en C6.2-G et C6.5, avant la v0.2. C6.2-E livre l’espace 04
(composants administratifs) ; sa recette est validée et G9, G11 adapté
et G12 sont arbitrés. C6.2-F livre l’espace 05 (matrices) et le clôture :
la proposition C6 est retenue avec les corrections O01 à O03 ; les
vérifications physiques et applicatives restent à réaliser (VER-14,
VER-21). C6.2-G livre l’espace 06 (identité visuelle) ; G13 b (logo du
centre à la place de l’emblème avec la mention diSPo, emblème B08 et gamme
16 / 24-32 / 40 px, favicon et icônes toujours diSPo) et G14 b (« diSPo »
fixe) sont validés. En-têtes de référence : 64 px sur PC, 56 px sur mobile.
**C6.2 est clôturé** ; la reprise applicative s’appuie sur la
[synthèse des décisions C6.2](docs/design/mission-05-c6/SYNTHESE_C6_2.md).
Les observations et vérifications ouvertes restent suivies au registre
(VER-22 pour l’identité).
[Ordre de reprise dans la passation](docs/PASSATION_CODEX.md#ordre-de-reprise-de-la-mission-05)

**C6.3a est techniquement validé.** La recette couvre H01 à H08 sur PC
sous Firefox et Chromium et les parcours essayés sur OnePlus 15 physique.
Les contrôles sur iPhone et en contraste forcé sous Windows réel restent
ouverts. C6.4a a corrigé C6.3a-O01.
[Rapport C6.3a](docs/LIVRAISON_MISSION_05_C6_3A.md)

**C6.3b est clôturé** (recette finale validée le 18 décembre 2026). Navigation
générale (G10, G15), composants administratifs (G9, G11, G12), menus « … »,
annuaire mobile, crayon d’Identité (C6-O05) et matrices (C6-O01, C6-O02,
C6.2-F-O01 à O03) sont intégrés. Les sous-étapes C6.3b-1 à C6.3b-6 sont
validées ; l’affichage compact par défaut et la vue par ligne en cartes par
catégorie ont été arbitrés en recette.
[Rapport C6.3b](docs/LIVRAISON_MISSION_05_C6_3B.md)

**C6.4a est validé en recette humaine et consolidé techniquement** sur
`fonctionnalite/c6-4a`. La frise horizontale est commune à la lecture PC
et à l’éditeur hebdomadaire.
G1 à G5, G11 et les deux niveaux de l’heure répétée (VER-04) ont été
vérifiés. Le focus des glissières est corrigé et le contrôle avec un
lecteur d’écran réel reste ouvert. C6.4a est intégré dans
`developpement` (`1d9f0c9`).
[Rapport C6.4a](docs/LIVRAISON_MISSION_05_C6_4A.md)

**C6.4b est validé en recette humaine et consolidé techniquement** sur
`fonctionnalite/c6-4b`. La barre de commandes PC unique (G6) sert la
Semaine, en lecture et en édition, et le Mois. Elle comprend le bouton de
période, « Copie dates » et « + Déclarer ». La légende PC est supprimée
(G8). D3 (VER-01) et VER-16 sont vérifiés, et C6.4b-O01 est résolue.
C6.4b est intégré dans `developpement` (`6b2bd86`).
[Rapport C6.4b](docs/LIVRAISON_MISSION_05_C6_4B.md)

**C6.4c est validé en recette humaine et consolidé techniquement.** Les
calendriers mobiles ont désormais :
- une barre basse à deux lignes avec un sélecteur Jour · Semaine · Mois
  masquable (G7) ;
- un menu « … » compact, sans légende ni détail général (G8, C6-O04) ;
- un `+` flottant et une puce d’agent ;
- des créneaux G16 et un calendrier bord à bord ;
- des destinations du toucher d’une journée et un masquage du sélecteur,
  réglés par compte (C6-O03, migration `0039`) ;
- un sélecteur Date / Heure / Minute dans le formulaire mobile (G17).

VER-02, VER-18 et VER-19 sont vérifiés. La recette physique Android et
iPhone (VER-17) est reportée à C6.7. VER-20 reste ouvert. Les aperçus D
et la convention des hachures passent en C6.6. Le prochain lot prévu est
C6.5.
[Rapport C6.4c](docs/LIVRAISON_MISSION_05_C6_4C.md)

**C6.5 est validé en recette graphique et consolidé techniquement.**
L'identité visuelle G13 b et G14 b est intégrée :
- emblème B08 et gamme 16 / 24-32 / 40 px validée (D2) ;
- logo du centre à la place de l'emblème, avec la mention « diSPo » ;
  forme déduite des proportions (D3) ; pastille claire en sombre,
  supprimée en C6.7 (transparence d'origine respectée) ;
- graphie « diSPo » fixe, `DISPO_NAME` obsolète et sans effet ;
- objet des courriels « diSPo · Nom du centre » (D1) ;
- favicons SVG et ICO (D4), page Menu avec le nom complet du centre.

VER-22 reste ouvert pour C6.7 et le jalon PWA. Le prochain lot prévu
est C6.6.
[Rapport C6.5](docs/LIVRAISON_MISSION_05_C6_5.md)

**C6.6 est validé en recette et consolidé techniquement.** Contenu :
- aperçus D sous G2 ;
- cartes par catégorie communes, dans Mon profil et les fiches agents ;
- C6-O06, traitement par élément avec classement sans suite (migration
  `0040`) ;
- corrections C6.6-O01 à O03 issues de la recette humaine, validées en
  contre-recette.

Les vérifications restantes, VER-21 (appareils réels, zoom à 200 %,
lecteurs d'écran), VER-17, VER-20 et VER-22, relèvent de C6.7. Le
prochain lot prévu est C6.7.
[Rapport C6.6](docs/LIVRAISON_MISSION_05_C6_6.md)

**C6.7 est validé et C6 est clôturé.** Consolidation et recette globale
du 27 décembre 2026 :
- revue transversale automatisée sans écart (pages, formats, thèmes,
  contraste forcé, tactile) ;
- recette physique Android sur le réseau local, avec une instance
  isolée et des données fictives, P0 à P10, P13 et P14 satisfaisants ;
- correction C6.7-O01 (cibles « Hérité » des matrices d'habilitations à
  44 px en tactile) ;
- arbitrage C6.7-A01 : transparence d'origine des logos de centre dans
  les deux thèmes, pastille claire supprimée ;
- le zoom à 200 % et TalkBack sont retirés des critères de recette, sans
  chantier dédié ; les acquis d'accessibilité sont conservés.

Les parts iPhone et Windows ne sont pas réalisées faute d'appareil et
reviennent au lot F. Les contrôles d'installation PWA relèvent du jalon
PWA. VER-20 reste suivi. Le prochain lot prévu par la feuille de route
est E, sur demande explicite du responsable.
[Rapport C6.7](docs/LIVRAISON_MISSION_05_C6_7.md) ·
[Vérifications](docs/audits/mission-05-c6/ARBITRAGES.md#vérifications-restant-à-réaliser)

**Évolutions inscrites en C6.7, non réalisées :**
- catégories repliables dans les matrices en vue par agent, toutes
  repliées par défaut sur mobile et ouvertes sur PC ;
- composant commun de gestion des images (logos et photos de profil) :
  redimensionnement, recadrage et prévisualisation ; sur mobile, prise de
  photo ou sélection dans la galerie, caméra frontale privilégiée pour
  les photos de profil ; après la v0.2
  ([programme d'évolutions](#composants-communs-de-médias)).

| Sous-lot | Objet |
|---|---|
| C6.1 | Cadrage et consolidation |
| C6.2 | Maquettes comparatives et arbitrages |
| C6.3a | Variables graphiques et accessibilité |
| C6.3b | Composants communs, interfaces administratives et navigation générale (G10, G15) |
| C6.4a | Frises PC communes et correction validée de C6.3a-O01 |
| C6.4b | Commandes des calendriers PC (G6, G8) et contrôle D3, validés |
| C6.4c | Calendriers mobiles, commandes, navigation et préférences (G7, G8, G16, G17, C6-O03, C6-O04), validés |
| C6.5 | Identité visuelle (G13 b, G14 b, D1 à D4), validée |
| C6.6 | Corrections résiduelles et ergonomie tactile ; aperçus D et convention commune des hachures (reportés de C6.4c) ; cartes par catégorie mutualisées (matrices, Mon profil, fiches agents) ; traitement compact des demandes administratives (C6-O06), validés |
| C6.7 | Consolidation et recette globale, validées ; C6 clôturé |

**Identité visuelle.** Réalisée en C6.5 : emblème, gamme des petites
tailles, logo du centre, graphie « diSPo » et favicons validés et
intégrés. Les icônes PWA reprendront les mêmes ressources au jalon PWA.

**Harmonisation avec B08.** Le responsable retient le rendu de B08
comme référence graphique prioritaire. L’expertise C6.1 a comparé les
sources de la galerie et de l’application. En C6.2, comparer les variantes
sur PC et smartphone, en clair et sombre. Examiner les proportions et
l’épaisseur des frises, la hiérarchie visuelle, la typographie, les
espacements, la densité, le regroupement des commandes, les boutons et
formulaires, la navigation des calendriers, les légendes, les panneaux et
bordures, l’usage de l’espace et l’ergonomie tactile. Privilégier les
composants partagés et les styles mutualisés.
Préserver les fonctionnalités, les protections, les habilitations et
les exigences d’accessibilité acquises. Soumettre les choix graphiques
structurants à la validation du responsable avant leur réalisation.
[Galerie B08](https://morbyd03.github.io/dispo-demo/b08/) ·
[Dépôt de la galerie](https://github.com/morbyd03/dispo-demo) ·
[Sources locales](docs/design/mission-04-sexies-b/)

**Harmonisations déjà prévues.** Optimiser la hauteur de la barre
temporelle mobile et rapprocher les indicateurs de vue du libellé de
période en préservant les cibles tactiles. Soumettre l’emplacement de
« Déclarer » sur PC à l’arbitrage G6. Pour C6.2-C, G8 prévoit la
suppression de la légende permanente et du bouton Légende, avec
conservation des libellés des créneaux. Affiner les libellés horaires et
approfondir les contrôles des changements d’heure.

**Suites du lot D.** Traiter D-O07 et les autres corrections résiduelles
de D éventuellement identifiées. Terminer la recette sur
smartphone physique. [Suivi du lot D](docs/LIVRAISON_MISSION_05_D.md#observations)

**Matrices.** Comparer en C6.2, pour les cinq matrices, les
variantes de hauteur et de défilement (C6-O01) et de réglage des colonnes
d’identification (C6-O02). Les deux observations sont intégrées en C6.3b ;
la recette physique tactile des matrices reste ouverte (VER-21). Prévoir des revues de maquettes et des recettes à
100 % de zoom aux formats 1 366 × 768, 1 280 × 720, 1 024 × 768,
1 280 × 800 (DPR 1) et 1 280 × 600 (DPR 1).
[Observations et vérifications](docs/audits/mission-05-c6/ARBITRAGES.md#retours-de-la-présentation-du-13-décembre-2026)

**Navigation depuis une journée (C6-O03 étendu).** En C6.4c, avant la
v0.2 : préférence indépendante pour chacune des vues mobiles Jour,
Semaine et Mois (vue actuelle ou l’une des deux autres), réglée dans le
menu « … », date conservée, défauts égaux aux comportements actuels.
S’y ajoute le masquage facultatif du sélecteur Jour / Semaine / Mois
(préférence commune, visible par défaut, vues toujours accessibles dans
le menu « … »). Ces préférences sont mémorisées dans le compte de
l’agent. La maquette est dans l’espace 03 de la galerie. Non-régression à vérifier en recette
applicative : toucher un horaire libre en vue Jour ou Semaine ouvre
toujours la déclaration préremplie (date et heure), et C6-O03
n’intercepte ni les pistes horaires ni la modification des créneaux.
[C6-O03](docs/audits/mission-05-c6/ARBITRAGES.md#c6-o03--navigation-depuis-le-mois-sur-mobile)

**Cartes par catégorie (C6.6).** Mutualiser la présentation en cartes par
catégorie des vues individuelles des matrices avec les onglets Fonctions,
Qualifications et Habilitations de Mon profil et des fiches agents. Seule la
présentation est partagée : traitements métier, demandes et contrôles
d’habilitation restent distincts. Obligatoire avant la clôture de C6,
vérifié en C6.7.
[Travail restant](docs/LIVRAISON_MISSION_05_C6_3B.md#étude--cartes-par-catégorie-dans-la-fiche-agent-et-mon-profil)

**Règle transversale des confirmations (arbitrage C6.6).** Pour toutes
les fonctionnalités actuelles et futures :
- confirmation intégrée dans la carte ou la ligne concernée ;
- modale pour les confirmations complexes, les prévisualisations et les
  opérations par lot ;
- aucun changement de page pour confirmer ou prévisualiser ;
- composants mutualisés et interactions harmonisées ;
- contrôles métier et de sécurité maintenus côté serveur.

Un futur lot ergonomique passera en revue les parcours existants et les
harmonisera ; C6.6 ne l'applique qu'aux demandes administratives.
[Conventions](docs/design/mission-04-sexies-b/CONVENTIONS.md#confirmations-et-prévisualisations--règle-transversale-c66)

**Mes demandes et dépôt côté agent (reporté).** La refonte ergonomique
générale de la rubrique Mes demandes et du formulaire de dépôt est
reportée à un lot ultérieur, décidé par le responsable. C6.6 n'y apporte
que les adaptations nécessaires à C6-O06 (justification par élément,
décision et motif par élément).

**Demandes administratives individuelles (C6-O06).** Affecté à C6.6,
obligatoire avant la clôture de C6 et vérifié en C6.7. Simplifier et
compacter le traitement, supprimer les informations et commandes
redondantes, puis étudier et traiter la présentation de chaque modification métier
indépendante comme une demande individuelle au gestionnaire. Les envois
multiples restent possibles pour l’agent, les informations indissociables
restent ensemble, le commentaire global et « Tout accepter / Tout
refuser » sont supprimés, et la décision est simplifiée sur mobile.
L’étude porte sur l’architecture, le modèle de données, les
habilitations, les compteurs, les notifications et la journalisation.
[C6-O06](docs/audits/mission-05-c6/ARBITRAGES.md#c6-o06--demandes-administratives-individuelles)

**Mutualisation des styles (C6.3).** Les maquettes dupliquent certains
styles communs, dont la navigation G10 reprise dans les espaces 02, 04 et 06.
C6.3 les mutualisera dans les feuilles communes de l’application au lieu
de reproduire ces duplications.

**Préparation des arbitrages.** Les rapports T01 à T04 servent de base
aux maquettes comparatives. Les arbitrages graphiques G1 à G17 sont
tous validés au terme de C6.2 (registre, état des arbitrages). Le pilotage
finalisera le cahier des charges après les arbitrages visuels (DEC-02).
[Index de l’expertise C6.1](docs/audits/mission-05-c6/README.md) ·
[Registre des arbitrages](docs/audits/mission-05-c6/ARBITRAGES.md) ·
[Socle de la galerie comparative](docs/design/mission-05-c6/README.md)

#### Lot D — Formulaire commun de déclaration

Le lot D est déployé en préproduction HTTPS sur Morbox avec des
données exclusivement fictives. La mise en service opérationnelle
suit son propre calendrier de validation.

Maintenu intégralement dans la v0.2. Les décisions du 12 décembre 2026
précisent le formulaire compact V2 commun sur PC et mobile, ses valeurs
par défaut, le parcours multijours et la validation selon les
conséquences sur les créneaux. [Complément au cahier des charges du lot D](docs/LIVRAISON_MISSION_05_C5_2_C.md#décisions-du-12-décembre-2026-pour-le-futur-lot-d)

- [x] Harmonisation du formulaire PC et smartphone.
- [x] Déclaration continue, y compris sur plusieurs jours.
- [x] Sélection graphique des statuts.
- [x] Saisie à la minute et alternatives accessibles.
- [x] Roues tactiles sur smartphone.
- [x] Préremplissage depuis les calendriers.
- [x] Modification et suppression.
- [x] Aperçu des recouvrements et corrections.
- [x] Gestion des conflits et réponses incertaines.
- [x] Conservation de la saisie et du contexte.
- [x] Recette fonctionnelle humaine initiale du 12 décembre 2026 · 17/17.
- [x] Contre-recette des correctifs D-O01 à D-O05 · 7/7.
- [x] Validation visuelle de D-O06 par le responsable et vérifications
      techniques ciblées.
- [x] Déploiement de l’image finale sur Morbox. Démarrage, HTTPS,
      migrations et contrôles Django confirmés par le responsable.
- [x] Recette tactile sur smartphone physique Android validée en C6.7
      (réseau local, instance isolée, données fictives). La part iPhone
      revient au lot F.

D-O07, amélioration ergonomique non bloquante de la saisie horaire,
est affectée à C6.

[Livraison D, captures et recette ciblée](docs/LIVRAISON_MISSION_05_D.md)

Le formulaire reste le parcours principal de déclaration
sur smartphone et le complément de l'éditeur graphique PC,
notamment pour les déclarations continues multijours.

#### Lot E — Copie et suppression collective

Maintenu dans la v0.2 par décision du 11 décembre 2026.

- [ ] Sélection des jours et semaines source.
- [ ] Sélection des destinations et reproduction du motif.
- [ ] Copie de périodes multiples sur un même agent.
- [ ] Gestion des exclusions et collisions.
- [ ] Substitution des statuts archivés.
- [ ] Aperçu avant confirmation.
- [ ] Suppression collective sélective.
- [ ] Opérations atomiques et protection du passé.
- [ ] Recette des changements d'heure.
- [ ] Recette de concurrence et performances.

Cadrage clôturé le 27 décembre 2026 (arbitrages Q1 à Q5 et
DEC-08) : deux commandes distinctes « Copie dates » et
« Supprimer dates » sur des composants mutualisés, aucune
présélection de dates, accusé de décalage des jours de la semaine
contrôlé côté serveur, route existante conservée, correction des
mentions de janvier 2027 à la clôture de E. Découpage EA à EE,
branche `fonctionnalite/lot-e`, recette Android intermédiaire
après EA.
[Cahier des charges et arbitrages du lot E](docs/CDC_MISSION_05_E.md)

- [x] EA · Calendrier de sélection mutualisé et recette Android intermédiaire.
      Validé le 27 décembre 2026 : recette EA-R01 à R16 (16/16, PC et Android),
      EA-O01 corrigée et contre-recettée, aucune légende permanente (G8).
      [Livraison EA](docs/LIVRAISON_MISSION_05_EA.md)
- [x] EB · Parcours « Copie dates » PC et mobile.
      Validé le 27 décembre 2026 sur revue visuelle : modale large PC,
      parcours mobile en trois étapes, collisions, substitutions, accusé
      Q4 côté serveur, retrait du code transitoire. Observations
      EB-O01 à EB-O04 traitées en EC. Recette humaine commune à EB, EC
      et ED au début de EE.
      [Livraison EB](docs/LIVRAISON_MISSION_05_EB.md)
- [x] EC · Aperçu collectif mensuel Avant / Après.
      Réalisé le 27 décembre 2026 : calendriers mensuels en mini-frises
      calculés par le serveur, bascule Avant / Après, effets distincts,
      détail journalier, semaines ISO, synthèse et conséquences
      regroupées ; EB-O01 à EB-O04 puis EC-O01 à EC-O03 traitées. Tests
      ciblés et contrôles automatisés conformes. Validé sur revue
      visuelle le 27 décembre 2026.
      [Livraison EC](docs/LIVRAISON_MISSION_05_EC.md)
- [x] EC bis · Répétition bornée des motifs sur les cibles de copie.
      Validé sur revue visuelle le 27 décembre 2026 (ECbis-O01 et
      ECbis-O02 corrigées).
      [Livraison EC bis](docs/LIVRAISON_MISSION_05_EC_BIS.md)
- [x] ED · Parcours « Supprimer dates ».
      Validé sur revue visuelle le 27 décembre 2026.
      [Livraison ED](docs/LIVRAISON_MISSION_05_ED.md)
- [ ] EE · Recette, suites globales, documentation et DEC-08.
      Commence par la recette humaine commune à EB, EC et ED, suivie des
      éventuelles corrections et de l’harmonisation finale du lot E.

Les modèles réutilisables, récurrences automatiques et
copies entre agents restent des évolutions ultérieures.

#### Lot F — Recette générale de la mission 05

- [ ] Tests Django standard et SQLite fichier.
- [ ] Tests JavaScript et contrôles d'intégrité.
- [ ] Contrôle des migrations.
- [ ] Sauvegarde et restauration isolées.
- [ ] Recettes PC et smartphones physiques.
- [ ] Accessibilité, clavier, tactile et thèmes.
- [ ] Non-régression des fonctionnalités administratives.
- [ ] Comparaison temporelle avec les exports NexSIS.
- [ ] Tests synthétiques des journées de 23 et 25 heures.
- [ ] Documentation et clôture.

### Mission 06 — Planning collectif

Mission obligatoire pour la v0.2.

La mission 06 commence après la clôture complète de la mission 05.
L’anticipation 06-A est annulée. Les résultats de la lecture préalable
sont conservés pour la reprise. La galerie B08 peut servir à présenter le
planning collectif aux agents. La présentation V6 destinée à la manœuvre
du 13 décembre 2026 constitue un support distinct.
[Analyse préalable 06-A](docs/PASSATION_CODEX.md#mission-06-a--analyse-préalable-conservée)

- [ ] Planning général en jour, semaine et mois.
- [ ] Adaptation PC et smartphone.
- [ ] Disponibilités des agents immédiatement visibles.
- [ ] Recherche, filtres et tris.
- [ ] Consultation des qualifications selon les droits.
- [ ] Synthèse élémentaire des effectifs mobilisables.
- [ ] Mise en évidence simple des périodes de surveillance.
- [ ] Modification des disponibilités selon les habilitations.
- [ ] Actualisation automatique et gestion des données anciennes.
- [ ] Historique collectif et protection du passé.

Étudier et arbitrer une fenêtre d'historique collectif
récent accessible à tous les agents.

Piste actuellement retenue pour étude : 14 jours civils
glissants. Durée et configurabilité à valider en mission 06.

Le droit historique permet l'accès à tout l'historique
conservé. Chaque agent conserve son historique personnel.
Le passé reste en lecture seule.

Aucun moteur de composition des équipages, référentiel
des engins ou calcul de couverture avancée n'est requis
pour la v0.2.

### Mission 07 — Confirmation individuelle

Mission obligatoire pour la v0.2.

- [ ] Confirmation individuelle des déclarations.
- [ ] Date butoir configurable.
- [ ] Suivi de l'état des confirmations.
- [ ] Distinction entre absence de déclaration,
      indisponibilité déclarée et confirmation individuelle.
- [ ] Facilitation de la vérification de concordance
      entre diSPo et NexSIS.
- [ ] Habilitations et notifications associées à définir.

Cadrage détaillé après la mission 06.

La confirmation ne bloque pas les modifications ultérieures
des disponibilités.

Une couverture satisfaisante ne dispense jamais un agent
de renseigner ses disponibilités.

### Accueil agent

- [ ] Finalisation de l'accueil PC et smartphone.
- [ ] Accès rapide à la déclaration.
- [ ] Accès au planning collectif.
- [ ] Situation personnelle et prochains créneaux.
- [ ] Informations utiles disponibles dans la v0.2.

L'accueil ne dépend plus des missions 08 et 09.

Aucun indicateur simulé de couverture ne doit être
présenté comme une capacité opérationnelle calculée.

### PWA et notifications push

Obligatoires pour la v0.2. La PWA est la solution mobile pérenne de diSPo
(décision de pilotage du 17 décembre 2026) : aucune application native
Android ou iOS n’est planifiée et aucune publication sur les stores n’est
prévue. Tous les futurs modules intègrent l’ergonomie mobile dès leur
conception.

- [ ] Aide à l’installation depuis la page de connexion, adaptée au
  système utilisé.
- [ ] Facultatif selon le temps disponible : générateur de QR code d’accès
  à l’instance, notamment pour l’affichage en caserne.

- [ ] Installation guidée sur Android et iOS.
- [ ] Icônes d'installation et favicon. Favicons SVG et ICO livrés en
  C6.5 ; icônes d'installation à produire au jalon PWA depuis les mêmes
  ressources.
- [ ] Navigation adaptée au mode autonome.
- [ ] Connexion persistante, sécurisée et révocable.
- [ ] Expiration après 30 jours d'inactivité.
- [ ] Renouvellement sur activité utilisateur réelle.
- [ ] Absence de renouvellement par le polling seul.
- [ ] Consentement volontaire aux notifications.
- [ ] Usages métier essentiels des notifications à définir.
- [ ] Gestion des abonnements et révocations.
- [ ] Recette des PWA réellement installées sur Android et iOS.

Aucune écriture métier hors ligne ne doit être mise
en attente silencieusement.

### Préparation de la première mise en service

- [ ] Revue générale des habilitations et de la sécurité.
- [ ] Politique de conservation des données et journaux.
- [ ] Validation des conditions d'hébergement.
- [ ] Protection des données personnelles.
- [ ] Validation des sauvegardes et restaurations.
- [ ] Tests de migration et d'installation neuve.
- [ ] Vérification de l'intégrité de la base.
- [ ] Documentation d'installation et de configuration.
- [ ] Guides agents, référents et administrateurs.
- [ ] Préparation du wiki.
- [ ] Recette finale sur ordinateur et smartphone.
- [ ] V02-UI-01 · Vérifier et finaliser la cohérence graphique de
      l’ensemble de diSPo avant la v0.2, y compris les onglets des
      référentiels, sur PC et smartphone, en clair et sombre. C6 établit
      la direction graphique commune et stabilise les composants
      partagés nécessaires aux prochains développements. Réaliser dès C6
      les corrections de composants communs retenues lors du cadrage.
- [ ] V02-REF-01 : étude du cycle de vie des statuts de disponibilité
      pendant la finalisation. Évaluer la suppression définitive d’un
      statut anciennement utilisé si aucune dépendance restante ne
      nécessite sa conservation. Examiner les références directes et
      indirectes, les journaux historiques, les reçus transactionnels,
      les protections SQLite, le rôle et la pertinence de `deja_utilise`
      et les conséquences d’une réutilisation du code. Préserver
      l’intégrité de l’historique et la protection d’IND.
- [ ] Validation de préproduction.
- [ ] Revue Git et intégration de la branche.
- [ ] Publication de la version v0.2.0.
- [ ] Autorisation explicite de la mise en service réelle.
- [ ] Installation et configuration à Noyant-d'Allier.
- [ ] Accompagnement des agents.

Le responsable a décidé de différer tout push vers GitHub jusqu’à la v0.2.

#### Jalon obligatoire · audit final avant publication de la v0.2

Ouvrir cette phase après l’achèvement des fonctionnalités et la terminer
avant la publication et la première mise en service réelle. Le périmètre
fonctionnel v0.2 déjà défini s’applique à l’ensemble du jalon.

- [ ] Traiter V02-UI-01 et V02-REF-01 au cours de la finalisation.
- [ ] Mener un audit interne technique, fonctionnel et de sécurité.
      Examiner notamment la maintenabilité, les performances,
      l’accessibilité et la reproductibilité des constructions Docker.
      Inclure C52D-O06 et les observations transversales rattachées
      à ce jalon. [Suivi dans la passation](docs/PASSATION_CODEX.md#suivi-de-la-contre-expertise-avant-v02)
- [ ] Mener un audit indépendant, envisagé avec Claude.
- [ ] Confronter les constats des audits et corriger les anomalies retenues.
- [ ] Exécuter la recette générale et les tests de non-régression,
      dont les deux configurations Django. [Validation globale](CONTRIBUTING.md#validation-globale)
- [ ] Valider le déploiement, les sauvegardes et la restauration.
- [ ] Vérifier les documentations et les licences.
- [ ] Obtenir l’autorisation humaine de publication.

Toutes les données de développement et de recette
restent fictives.

L'introduction de données réelles nécessite une
validation préalable explicite du responsable.

## Après la v0.2 — Programme d'évolutions

Les agents ont exprimé les priorités suivantes lors de la présentation
du 13 décembre 2026, dans cet ordre.

1. Indicateurs de couverture opérationnelle.
2. Agenda partagé du centre, notamment les manœuvres et les notifications
   associées.
3. Inventaire et gestion du matériel.

Le périmètre obligatoire de la v0.2 reste celui du 11 décembre 2026.
Les versions de livraison des futurs modules restent à fixer.
[Bilan de la présentation](docs/audits/mission-05-c6/ARBITRAGES.md#retours-de-la-présentation-du-13-décembre-2026)

### Missions 08 et 09 — Couverture opérationnelle

Report officiel après la v0.2, décidé le 11 décembre 2026.

- Moteur générique de couverture prévisionnelle.
- Référentiel des engins.
- Configurations d'armement.
- Capacités d'armement individuelles et simultanées.
- Profils et objectifs de couverture.
- Règles et périodes de surveillance avancées.
- Identification des lacunes humaines et matérielles.
- Indisponibilités, remplacements et renforts matériels.
- Administration et présentation des résultats.
- Alertes prévisionnelles.

[Document de conception](docs/CONCEPTION_COUVERTURE_OPERATIONNELLE.md)

### Agenda et événements

- Calendrier partagé du centre.
- Manœuvres, réunions, formations et stages.
- Invitations et suivi des réponses.
- Relances manuelles ou automatiques.
- Rappels et notifications.
- Consultation simultanée des disponibilités
  et des événements sur les calendriers.

Les événements peuvent chevaucher les disponibilités
et d'autres événements sans modifier les déclarations.

### Inventaires, matériel et parc

- Référentiel matériel commun.
- Engins, lots et emplacements.
- Dotations théoriques et inventaires réels.
- Suivi quantitatif et individualisé.
- QR codes.
- Affectations et mouvements.
- Maintenance et contrôles.
- Signalement et suivi des anomalies.

[Document de conception](docs/CONCEPTION_MATERIEL_INVENTAIRE.md)

### Stocks et pharmacie

- Déclaration des consommations et sorties de stock.
- Suivi des quantités et péremptions.
- Réapprovisionnement.
- Préparation des commandes et exports.
- Habilitations spécifiques des référents.

### Services et ressources utiles

- Annuaire configurable des services.
- Contacts utiles.
- Liens et ressources documentaires.
- Accès selon les habilitations.

### Disponibilités avancées

- Modèles réutilisables.
- Disponibilités récurrentes.
- Exceptions aux récurrences.
- Copie entre agents selon les droits.
- Déclarations rapides sur plusieurs semaines.
- Identification personnalisée des besoins de renfort.
- Rappels et relances ciblées.
- Statistiques prévisionnelles.

### Composants communs de médias

- Composant commun de gestion des images pour les logos de centre et les
  photos de profil (inscrit en C6.7) :
  - redimensionnement, recadrage et prévisualisation ;
  - sur mobile, prise de photo directe avec l'appareil photo ou sélection
    dans la galerie ;
  - pour les photos de profil, caméra frontale privilégiée.

### Complémentarité avec NexSIS

- Étude des exports disponibles et autorisés.
- Vue administrative de préparation du report.
- Suivi des disponibilités reportées.
- Détection des modifications et suppressions
  intervenues après report.
- Étude de l'interopérabilité autorisée.

Le report manuel reste le fonctionnement de référence
tant qu'aucune interface autorisée n'est disponible.

### Sécurité et mobilité avancées

- Authentification à deux facteurs.
- Étude des passkeys.
- Gestion avancée des appareils connectés.
- Politiques de sécurité complémentaires.
- API documentée selon les besoins.
- Étude éventuelle d’une solution hybride ou native, uniquement si un
  besoin métier concret justifie de dépasser les capacités de la PWA.
- Étude éventuelle d'une authentification commune
  entre instances indépendantes.

La gestion multi-centres dans une même instance
reste exclue de la conception.

## Principes de développement

Chaque évolution significative suit un cycle comprenant :

1. Définition et validation du besoin.
2. Conception et arbitrages.
3. Maquettes PC et mobiles pour les interfaces.
4. Développement et tests automatisés.
5. Revue technique.
6. Recette humaine.
7. Validation et commit.
8. Intégration et publication selon le cycle de version.
9. Déploiement après autorisation.

La sécurité, la confidentialité, l'accessibilité,
la documentation et la maintenabilité sont des
exigences transversales.

Privilégier la validation préalable des maquettes PC
et mobiles, complétées lorsque nécessaire par des
sources HTML/CSS/JS autonomes.

Comparer le rendu réel aux références avant livraison.

diSPo dispose d’une bibliothèque graphique et fonctionnelle commune,
unique, documentée et évolutive. Chaque module réutilise d’abord les
fondations, composants, gabarits et services existants.
[Principe de réutilisation](docs/ARCHITECTURE.md#bibliothèque-commune-et-réutilisation)
Un catalogue des composants applicatifs est prévu à terme, en s’appuyant
notamment sur les travaux de C6. Son calendrier reste à fixer par le
pilotage.

Les SHA cités avant le 18 décembre 2026 se lisent avec la
[table de correspondance](docs/CORRESPONDANCE_SHA_2026-12-18.md).

La priorité de la v0.2 est de fournir un outil fiable
et utile aux agents, sans étendre continuellement
son périmètre.

## Documents de référence

- [Vision du projet](docs/VISION.md)
- [Passation Codex](docs/PASSATION_CODEX.md)
- [Références opérationnelles](docs/design/mission-04-sexies-b/REFERENCES_OPERATIONNELLES.md)
- [Conception de la couverture](docs/CONCEPTION_COUVERTURE_OPERATIONNELLE.md)
- [Conception matériel et inventaires](docs/CONCEPTION_MATERIEL_INVENTAIRE.md)
