# Feuille de route de Dispo

Dispo — Déclarer simplement, anticiper collectivement.

Cette feuille de route présente les orientations du projet.
Les versions et leur contenu sont prévisionnels et peuvent
évoluer selon les besoins et les retours des utilisateurs.

Pour les prochains lots d’interface, privilégier la validation préalable
des maquettes PC et mobiles. Les transmettre en captures, complétées si
utile par des sources HTML/CSS/JS autonomes, et comparer le rendu réel aux
références avant livraison.

## v0.1.0 — Socle initial

Statut : terminée et déployée en production.

- [x] Gestion individuelle des disponibilités.
- [x] Planning collectif hebdomadaire.
- [x] Analyse de la couverture SSUAP et incendie.
- [x] Gestion des agents et des qualifications.
- [x] Activation et réinitialisation des comptes.
- [x] Installation autonome avec Docker Compose.
- [x] Sauvegarde et restauration.
- [x] Documentation et tests automatisés.
- [x] Environnement de préproduction.

## v0.2.0 — Mise en service réelle

Priorité : permettre l'intégration des agents d'un centre.

- [ ] Matricule ou identifiant de connexion.
- [ ] Catalogue des grades et abréviations.
- [ ] Représentations graphiques des galons.
- [ ] Fiches agents enrichies.
- [ ] Annuaire accessible aux agents connectés.
- [ ] Parcours de modification des coordonnées selon le champ et les
      habilitations, avec vérification personnelle de l’adresse e-mail.
- [ ] Définition et documentation du format d'import CSV.
- [ ] Import et export des agents.
- [ ] Import et export des qualifications.
- [ ] Prévisualisation et validation des imports.
- [ ] Activation des comptes en masse.
- [ ] Désactivation des comptes.
- [ ] Limitation des tentatives de connexion.
- [ ] Contrôle des accès aux données personnelles.
- [ ] Journalisation des opérations administratives sensibles.
- [ ] Protection des comptes administrateurs et révocation des accès lors
      des changements d’habilitation.

Les imports ne doivent jamais écraser les mots de passe,
modifier implicitement les droits administratifs ou supprimer
automatiquement les agents absents du fichier.

L'utilisation de données réelles nécessite une validation
préalable des conditions d'hébergement, de sécurité et
de protection des données.

### Harmonisation des interfaces

- [x] Sexies A · audit ergonomique réalisé. Rapports et données d’audit
      préparés pour Git, captures conservées dans l’archive externe.
- [x] Sexies B · direction P2/C2, conventions et galerie réalisées.
      Correctifs B-R01 à B-R10 intégrés aux références validées.
- [x] Sexies C1 · fondations graphiques intégrées à l’application.
      Recette humaine du 8 décembre 2026 validée sur PC et smartphone
      physique, 15/15. Mise en recette locale effectuée.
      Aucun correctif nécessaire. [Rapport C1](docs/LIVRAISON_MISSION_04_SEXIES_C1.md)
- [x] Sexies C2 · navigation et structure commune intégrées.
      Recette humaine du 8 décembre 2026 validée sur PC et smartphone
      physique, 19/19. Image standard active en recette locale.
      Aucun correctif nécessaire. [Rapport C2](docs/LIVRAISON_MISSION_04_SEXIES_C2.md)
- [x] Sexies C3 · composants interactifs et ordres personnels des
      matrices intégrés. C3 et le correctif R01 sont acceptés.
      Recette humaine cumulée de 67 contrôles conformes sur 68 prévus,
      aucun échec ni remarque restante. Le contrôle de réduction des
      animations a été validé automatiquement dans Firefox. L’image
      standard finale est active en recette locale.
      [Rapport C3](docs/LIVRAISON_MISSION_04_SEXIES_C3.md)
- [x] Sexies D · harmonisation générale des interfaces existantes,
      validée et active en recette locale. Retour initial favorable.
      D-R01 lève l’unique réserve et obtient 18/18 en recette humaine,
      sans remarque ni anomalie restante. OBS-030 est validée.
      [Rapport D](docs/LIVRAISON_MISSION_04_SEXIES_D.md)
- [x] Sexies E · mission 04 sexies intégralement terminée et validée,
      toutes phases et tous correctifs inclus. Recette humaine E
      conforme à 6/6 et 2/2, E-R01 conforme à 4/4. OBS-028 est traitée.
      E finale était active au relevé de recette locale. Clôture au
      commit `2b236fe`.
      [Grille E](docs/RECETTE_MISSION_04_SEXIES_E.md) ·
      [Clôture définitive](docs/LIVRAISON_MISSION_04_SEXIES_E.md)

[Conventions ergonomiques](docs/design/mission-04-sexies-b/CONVENTIONS.md) ·
[Conservation de l’audit](docs/audit/CONSERVATION_SEXIES_A.md)

### Missions opérationnelles et adoption mobile

- [ ] Mission 05 · disponibilités personnelles, déclaration unifiée,
      sélection graphique des statuts, Jour vertical par défaut
      et semaine personnelle en colonnes sur smartphone.
  - [x] Lot A · audit et arbitrages A01 à A10 validés.
        [Rapport consolidé](docs/AUDIT_MISSION_05_A.md)
  - [ ] Lot B · moteur serveur et générateur fictif réutilisable.
    - [x] B1 · calcul temporel, plans d’opération et correctifs B1-R01
          et B1-R02 validés. Recette indépendante conforme, dont 42 tests
          ciblés, 1 027 réussites Django standard, 1 061 sur SQLite
          fichier et 31/31 en JavaScript. B1 commité dans `b1e6a50`.
          [Livraison B1](docs/LIVRAISON_MISSION_05_B1.md#recette-indépendante-finale)
    - [x] B2 et B3 · service transactionnel, migration 0035 et
          habilitations. Clôture définitive validée et commitée dans `a4835d5`.
          [Livraison B2/B3](docs/LIVRAISON_MISSION_05_B2_B3.md)
          La gestion complète des changements d’heure Europe/Paris est
          obligatoire pour la cible française, principalement Noyant-d’Allier.
          Les cas exceptionnels des autres fuseaux peuvent faire l’objet
          de refus explicites et documentés, avec protection de l’intégrité
          des données.
          [Proposition B1–B4](docs/AUDIT_MISSION_05_A.md#proposition-de-réalisation-du-lot-b)
    - [x] Correctif transversal B2B3-O02 · arbitrages S01 à S05 validés
          définitivement, recette humaine 4/4. Commit indépendant `da30a94`.
          [Livraison O02](docs/LIVRAISON_MISSION_05_B2B3_O02.md)
    - [x] B4 · générateur reproductible et mesures SQLite sur jeux de 15 et
          100 agents. Validé et commité dans `3aff342`.
          [Livraison B4](docs/LIVRAISON_MISSION_05_B4.md)
  - [ ] Lot C · calendriers personnels. Réserver le sélecteur d’agent aux
        titulaires du droit de gérer les disponibilités d’autrui. Afficher
        son propre calendrier par défaut, conserver autant que possible le
        contexte temporel au changement d’agent et signaler la consultation
        ou la gestion d’autrui. Appliquer séparément le droit de consulter
        l’historique d’autrui.
    - [x] C0 · disponibilités fictives sur copie de sauvegarde, avec conservation
          des comptes et des référentiels. Validation définitive et recette
          humaine 4/4. Volume local de référence `dispo-local-recette-c0`,
          volume original conservé. Clôture commitée dans `aa8cc24`.
          [Livraison C0](docs/LIVRAISON_MISSION_05_C0.md)
    - [x] C1 · socle commun, lectures bornées, navigation temporelle et
          sélecteur d’agent. Validation définitive et recette humaine 9/9
          sur le rendu transitoire FullCalendar. Commit `235a145`.
          Les contrats C1 servent de référence à C2, C3 et C4.
          [Livraison C1](docs/LIVRAISON_MISSION_05_C1.md)
    - [x] C2 · calendrier hebdomadaire horizontal sur ordinateur.
          Recette humaine finale validée, correctifs R01 à R10 compris.
          Clôture commitée dans `bc12742`.
          [Livraison C2](docs/LIVRAISON_MISSION_05_C2.md)
    - [x] C3 · calendriers journalier et hebdomadaire verticaux sur smartphone,
          deux densités par vue et bandeau à mini-frises proportionnelles.
          Mini-calendrier commun avec sélection du mois et de l’année.
          Validation définitive des correctifs R01 à R17, avec huit
          contrôles humains finaux réussis. Clôture commitée dans `59f9339`.
          [Livraison C3](docs/LIVRAISON_MISSION_05_C3.md)
    - [x] C4 · calendrier mensuel sur PC et smartphone, semaines ISO
          cliquables (C4-01) et navigation mobile commune. Recette définitive
          à 19/19, et 4/4 pour R01, R02, R02-B et R03. Commit `e4c1e40`.
          [Livraison et inventaire C4](docs/LIVRAISON_MISSION_05_C4.md)
    - [ ] C5 · édition graphique intégrée PC après validation d’une
          maquette interactive, interactions sur zone libre, rafraîchissement
          automatique et renouvellement de session sur activité utilisateur réelle.
      - [x] C5.1-B01 · statut système IND, migration 0036 et protections.
            [Rapport B01 et recette ciblée](docs/LIVRAISON_MISSION_05_C5_1_B01.md)
      - [x] C5.1-B02 · composition du brouillon hebdomadaire en mémoire,
            validée et commitée dans `acfd43f`.
            [Rapport B02](docs/LIVRAISON_MISSION_05_C5_1_B02.md)
      - [ ] C5.1-B03 · contexte signé, confirmation transactionnelle du
            brouillon, application des cycles et consultation des reçus.
            Livraison technique en attente de validation humaine.
            [Rapport B03](docs/LIVRAISON_MISSION_05_C5_1_B03.md)
    - [ ] C6 · optimiser la hauteur de la barre temporelle mobile et
          rapprocher les trois ronds du libellé de période en préservant
          les cibles tactiles. Superposer le bouton `+` sur la semaine PC,
          unifier la légende, affiner les libellés horaires et approfondir
          la recette des changements d’heure.
- [x] Python 3.14 adopté dans le Dockerfile après validation sur image
      expérimentale. Commit distinct `280d281`.
      [Recette et image de retour arrière](docs/PASSATION_CODEX.md#recette-de-b1-et-image-de-retour-arrière)
- [ ] Mission 06 · planning général en jour, semaine et mois. Consultation
      visible dès l’ouverture sur mobile, action directe sur les créneaux
      et commandes secondaires à la demande. Collectif futur et
      journée courante accessibles aux agents ordinaires. Droit
      historique requis pour les journées passées d’autrui selon la règle
      en vigueur. Étudier une fenêtre collective récente ouverte à tous
      les agents, avec une piste de 14 jours civils glissants. Durée et
      configurabilité à arbitrer. Le droit historique couvre tout
      l’historique conservé. Chacun conserve l’accès intégral à son
      historique personnel. Le passé reste en lecture seule.
- [ ] Mission 07 · confirmation individuelle et fin de déclaration des
      disponibilités, réintégrées au périmètre obligatoire de la v0.2.
      Cadrage détaillé après la mission 06, avant la mission 08.
      [Décision produit](docs/PASSATION_CODEX.md#mission-07-réintégrée-à-la-v02)
- [ ] Mission 08 · moteur générique de couverture à partir des exigences
      configurées, des qualifications valides et des statuts mobilisables.
- [ ] Mission 09 · configuration des règles et périodes de surveillance,
      présentation des capacités, lacunes et alertes. Activer l’onglet
      Couverture quand le parcours est disponible.
- [ ] Finaliser la définition de l’accueil agent après les missions
      opérationnelles nécessaires, notamment la mission 09.
- [ ] Livrer la PWA et les notifications push dans la v0.2. Prévoir
      l’installation guidée Android et iOS, le consentement aux
      notifications et une connexion persistante, sécurisée et révocable,
      avec expiration après 30 jours d’inactivité. Dans les calendriers
      dynamiques et la PWA, vérifier que les interactions utilisateur
      prolongent la session et que les rafraîchissements automatiques
      ne modifient pas l’échéance. Tester la reprise de session dans
      la PWA installée sur Android et iOS.
      Inclure l’icône du navigateur (favicon, report E-A02) avec les
      icônes d’installation.

[Références opérationnelles des missions 05, 06, 08 et 09](docs/design/mission-04-sexies-b/REFERENCES_OPERATIONNELLES.md)

Aucune échéance calendaire impérative n’est fixée pour la mise en service.

Une couverture satisfaisante ne dispense jamais
un agent de renseigner ses disponibilités.

## Priorités après la v0.2

La livraison de la v0.2 reste la priorité immédiate. Rapidement après
sa livraison, **Agenda et événements**, **Pharmacie** et **Inventaire**
seront des chantiers prioritaires d’importance comparable. Ils pourront
avancer en parallèle. Leurs modalités fonctionnelles seront définies
ultérieurement.

### Agenda et événements

- Calendrier partagé de la caserne pour les manœuvres, réunions,
  formations et autres activités.
- Affichage des événements et des disponibilités dans les calendriers
  personnels et collectifs, avec des couches et des interactions
  distinctes sur un axe temporel commun. Dans les cellules mensuelles,
  prévoir des événements nommés sur PC et des indicateurs visibles sur mobile,
  avec des interactions distinctes de celles des disponibilités.
- Invitations individuelles et collectives, suivi des réponses et
  des participants, relances manuelles ou automatiques.
- Inscription dans l’agenda des stages pour lesquels des agents
  ont été retenus.
- Rappels et notifications.

Réutiliser le mini-calendrier pour consulter les événements et choisir
une date de création. Un événement peut chevaucher une disponibilité
ou un autre événement. Les déclarations restent indépendantes et le
chevauchement entre disponibilités reste interdit.
[Orientation dans la passation](docs/PASSATION_CODEX.md#priorités-après-la-v02)

## v0.3.0 — Clients mobiles Android et iOS

Priorité : favoriser durablement l'adoption.

- [ ] API REST sécurisée et documentée.
- [ ] Authentification adaptée aux clients mobiles.
- [ ] Application Android.
- [ ] Application iOS.
- [ ] Configuration de l'adresse du serveur.
- [ ] Étude des modalités de distribution.
- [ ] Authentification à deux facteurs des agents.
- [ ] Étudier les passkeys, la gestion avancée des appareils connectés et
      les politiques de sécurité avancées après la v0.2.

## v0.3.1 — Faciliter les déclarations

- [ ] Disponibilités récurrentes.
- [ ] Gestion des exceptions aux récurrences.
- [ ] Déclaration rapide sur plusieurs semaines.
- [ ] Identification personnalisée des besoins de renfort.
- [ ] Rappels mensuels configurables.
- [ ] Relances individuelles ciblées.

Les relances doivent encourager la participation
sans culpabiliser les agents.

## v0.4.0 — Préparation NEXSIS

- [ ] Vue administrative dédiée au report des disponibilités.
- [ ] Filtres par période et par agent.
- [ ] Export des créneaux prévisionnels.
- [ ] Suivi des disponibilités déjà reportées.
- [ ] Détection des modifications après report.
- [ ] Détection des suppressions après report.
- [ ] Historique des modifications.

Dispo ne remplace pas NEXSIS.
Le report manuel reste le fonctionnement de référence.

## v0.5.0 — Personnalisation opérationnelle

- [ ] Étude de jeux d’exemples de statuts pour les installations.
- [ ] Analyse de la couverture FDF.
- [ ] Statistiques prévisionnelles.
- [ ] Suivi des échéances des qualifications.
- [ ] Étude des possibilités d'interopérabilité avec NEXSIS.

## Sujets métier restant à étudier

- Signification et incidence opérationnelle des différents
  types de disponibilité selon les SDIS.
- Modalités concrètes de report des disponibilités dans NEXSIS.
- Formats d'export éventuellement disponibles ou autorisés.
- Définition précise des marges de couverture.
- Modalités de distribution des applications mobiles.

## Principes de développement

Chaque évolution significative suit un cycle comprenant :

1. Définition du besoin.
2. Développement sur une branche dédiée.
3. Tests automatisés.
4. Recette ergonomique sur PC et smartphone pour les interfaces,
   puis validation en préproduction.
5. Pull Request et revue.
6. Publication d'une version.
7. Déploiement en production.

La sécurité, la confidentialité, l'accessibilité,
la documentation et la maintenabilité sont des
exigences transversales à toutes les versions.

Consulter également [la vision du projet](docs/VISION.md).

### Validation C5.1-B01 — 11 décembre 2026

- [x] Statut système IND et migration 0036.
- [x] Protections applicatives et SQLite.
- [x] Recette humaine 12/12.
- [x] Adaptation du générateur C0 et tests 4/4.
- [x] Régénération des disponibilités fictives.
- [x] Recette complémentaire 4/4.
- [x] Commit B01 `c6dad7f`.

### Clôture technique C5.1 — 11 décembre 2026

- [x] C5.1-A : audit technique.
- [x] C5.1-B01 : statut système IND.
- [x] C5.1-B02 : composition en mémoire.
- [x] C5.1-B03 : confirmation transactionnelle.
- [ ] C5.2 : raccordement HTTP et éditeur graphique PC.
- [ ] C5.3 : rafraîchissement et synchronisation.
- [ ] C5.4 : intégration et recette finale.
