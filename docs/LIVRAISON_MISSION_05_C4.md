# Mission 05 C4 · Calendrier mensuel personnel

C4 et C4-01 sont validés sur PC et smartphone Android physique.
Le bilan définitif est de **19/19 scénarios fonctionnels validés
et 4/4 contrôles correctifs réussis**. Le lot est clos sur le plan
fonctionnel et attend l’autorisation de commit. Le chantier part du commit C3
`59f93394429b1143626bd27111425495b6df64f3` sur
`fonctionnalite/profils-agents`, à 21 commits devant la référence locale
d’`origin`. L’arbre suivi et l’index étaient propres au départ. Les deux
empreintes de `mission5C4-SHA256SUMS.txt` sont conformes. L’empreinte de
`mission5.txt` est
`4544f1c9d6dce04756d09fe19bcfc7238f191c1bf02fe29ab534ea3a347c1076`.
L’image locale de référence `dispo-local-web:mission-05-c3-r17` a été
identifiée par
`sha256:04313b132853db7f820dd19c24791fb0ca18aaab246aa3e98fcfbeb73781ae66`.
Ce relevé porte sur le tag, indépendamment de l’image du service actif.

## Parcours livrés

- **Mois sur ordinateur et smartphone.** Quatre à six semaines complètes
  de lundi à dimanche. La colonne ISO conserve l’ancre lorsqu’elle
  appartient à la ligne et prend le lundi de la ligne dans les autres cas.
  L’année ISO figure dans le nom accessible. C4-01 utilise une colonne de
  22 px sur mobile avec une cible sur toute la hauteur de la ligne.
  Les dates ouvrent Semaine sur PC et Jour sur mobile. Les numéros ISO
  ouvrent Semaine sur les deux formats. Tous ces liens conservent l’agent.
- **Mini-frises.** Les portions autorisées de C1 alimentent le même axe
  civil que les frises horaires. Les interruptions, les portions
  contiguës, la position des transitions et les deux niveaux d’automne
  conservent leurs proportions. Une trame légère distingue un statut
  archivé. Le nom accessible de la date distingue un jour vide, partiel,
  entier ou interdit, ainsi que l’ancre, aujourd’hui et les états
  présents. Le menu donne accès aux horaires et occurrences précis.
  « Entièrement renseigné » mesure la durée civile réelle couverte par
  les déclarations, quel que soit le statut.
- **Commandes mobiles.** Le calendrier conserve l’identité du centre et
  le menu personnel. Les flèches, le sélecteur commun et les trois
  indicateurs de vue se trouvent au-dessus de Planning, Mes dispos et
  Menu. Les indicateurs et flèches ont des cibles de 44 px. Les options
  regroupent Aujourd’hui, les vues, le choix de date, la légende, la
  densité selon la vue et la copie ponctuelle existante. Le formulaire de
  saut de date et les liens de navigation fonctionnent aussi sans JavaScript.
- **Gestes.** Le balayage horizontal change la période dans le calendrier
  et la vue dans les zones libres de l’en-tête et sur toute la barre
  temporelle, commandes comprises depuis R02.
  Le déplacement doit atteindre 45 px et dominer le mouvement vertical
  d’au moins 1,5. Le geste respecte les bords réservés au système, les
  menus ouverts, le pincement des frises horaires et les commandes
  interactives. Un nouvel appui garde son comportement normal.
- **Cible et retour.** Le sélecteur mobile s’ouvre vers le haut et attend
  une action sur le champ pour demander le clavier. La cible d’autrui
  figure par son nom sur la ligne orange. Le matricule reste dans la
  liste et dans sa recherche. Le retour à soi conserve date et vue.
  Le retour du formulaire et le changement d’agent peuvent reprendre la
  position du calendrier avec une proportion de défilement à usage
  unique dans l’onglet. L’historique du navigateur garde aussi cette
  position pour ses propres retours. Ces valeurs sont des réglages
  d’affichage et ne contiennent aucune donnée de créneau ou d’agent.
- **Déclaration.** Le bouton circulaire ouvre le formulaire existant
  à partir de l’ancre. Sur Mois il flotte au-dessus des mini-frises
  dans l’angle droit de la surface. La ligne agent l’accueille sur
  mobile pour les comptes habilités, en regard du sélecteur. La semaine
  PC conserve son emplacement C3 pour laisser accessibles les dernières
  heures du dimanche. Sa superposition reste à traiter en C6.

Les liens ordinaires et les retours du formulaire continuent d’utiliser
l’ancre C1. La nouvelle entrée depuis une rubrique de l’application
reprend la dernière date personnelle. Les droits de gestion d’autrui
et de consultation historique restent indépendants. La lecture borne
aussi les jours adjacents. Une lecture interdite affiche un fond pointillé
et un libellé distinct, avec zéro segment transmis. La séparation entre
moteur, calendrier et formulaire garde en place les contrôles d’écriture,
les protections du passé et la journalisation. Le rendu HTML du calendrier
remplace le bloc JSON de la transition FullCalendar. Les contrôles
d’échappement couvrent les libellés de statut sur la semaine et le mois.

## Arbitrages de réalisation et comparaison V3

- La V3 et le rendu Django ont été ouverts dans le même Firefox à 390 ×
  844 et 1440 × 900. C4 reprend la composition de la maquette avec la
  coque, la palette, les icônes et les commandes propres à diSPo. Le
  véritable bandeau occupe 40 px lors de la recette. Le menu personnel
  conserve son propre accès.
- La colonne ISO sur PC et mobile intègre les arbitrages postérieurs à
  V3. Les mini-frises mesurent 22 px sur PC, 12 px à 390 px et 10 px à
  320 px. Les repères sobres 00h, 12h et 24h restent visibles sur PC.
  Aujourd’hui utilise un repère autour du numéro, la sélection un
  contour autour de la cellule. À faible hauteur, le mois défile à
  l’intérieur de sa surface sous les en-têtes.
- Le bouton `+` du mois a été remonté par rapport à V3 pour dégager les
  mini-frises et les repères horaires de la dernière cellule. Les
  cellules comportent des zones distinctes pour le lien et le contenu,
  avec un espace central naturel utilisable lors d’un futur chantier
  Agenda.
- Sur mobile, les trois ronds sont en deuxième rangée comme dans V3.
  En paysage, ils rejoignent la rangée temporelle pour préserver la
  hauteur de lecture. Les axes et les deux densités indépendantes de
  Jour et Semaine reprennent le rendu effectif de C3.

## Vérifications du candidat initial

Les suites Django ont été lancées avec Python 3.14.11, Django 5.2.19
et SQLite 3.46.1 dans un conteneur jetable sans réseau, sans montage
de l’instance active, avec les sources C4 et le tag C3 de référence.
Les bases de test étaient temporaires. La revue Firefox a utilisé le
rendu Django sur une base fictive dédiée, avec deux serveurs sur la
boucle locale pour comparer C3 et C4. Les captures n’incluent aucune
donnée personnelle.

| Vérification | Résultat |
| --- | --- |
| Django standard | 74 tests recensés, 73 réussis, 1 ignoré car il exige un fichier SQLite, 0 échec. |
| Django SQLite fichier | 74 tests réussis, 0 ignoré, 0 échec. |
| JavaScript ciblé, Node 22.23.4 | 15 tests réussis, 0 ignoré, 0 échec. |
| Collecte statique, `check`, `makemigrations --check --dry-run` | 188 fichiers collectés, 564 post-traités, aucun problème signalé ni migration à créer. |
| Intégrité de la mission et Git | Empreintes conformes et contrôles `git diff --check` et `git diff --cached --check` conformes. |
| Firefox 162.0 | Comparaison V3, cohérence des thèmes, revue à 1440 × 900, 390 × 844 et 320 × 740, gestion d’autrui, 390 × 500 et 740 × 390. Contrôles de navigation, de défilement, de gestuelle injectée et de ciblage du formulaire exécutés. |

Commandes Django dans le conteneur isolé, depuis le répertoire des sources.
La suite sur fichier ajoute `--settings=config.settings_concurrence`
à la commande de tests.

```sh
python manage.py collectstatic --noinput
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test planning.test_calendrier_personnel planning.test_semaine_personnelle \
    planning.test_disponibilites planning.test_statuts_disponibilite planning.test_navigation --verbosity 1
```

Commande JavaScript depuis la racine du dépôt.

```sh
node --test --experimental-test-isolation=none \
    app/planning/tests_js/calendrier_personnel.test.js \
    app/planning/tests_js/calendrier_personnel_mobile.test.js \
    app/planning/tests_js/selecteur_agent_calendrier.test.js
```

À 15 comme à 100 agents fictifs, la lecture mensuelle courante d’un
agent ordinaire utilise **8 requêtes Django**, dont **une requête
bornée** sur les disponibilités. Le premier accès à une nouvelle ancre
utilise 11 requêtes, écriture de session C1 incluse. Le relevé
comparatif C3 à 100 agents donne 8 et 11 requêtes dans les mêmes
conditions.

### Hauteur utile mesurée

Comparaison du même jeu, à la même date et avec le même bandeau de
préproduction de 40 px. Mesure de la fenêtre de défilement de l’axe
dans Jour et Semaine, et du calendrier seul pour Mois. Pour C3,
Mois est la grille transitoire FullCalendar. Le relevé est arrondi au
pixel.

| Format | Vue | C3 | C4 | Gain |
| --- | --- | ---: | ---: | ---: |
| 390 × 844 | Jour | 528 px | 541 px | 13 px |
| 390 × 844 | Semaine | 528 px | 541 px | 13 px |
| 390 × 844 | Mois | 423 px | 589 px | 166 px |
| 320 × 740 | Jour | 424 px | 437 px | 13 px |
| 320 × 740 | Semaine | 424 px | 437 px | 13 px |
| 320 × 740 | Mois | 423 px | 485 px | 62 px |

### Captures de référence

| Format | Mois | Jour et Semaine |
| --- | --- | --- |
| PC 1440 × 900 | [Clair](captures/mission-05-c4/mois-1440-clair.png) · [Sombre](captures/mission-05-c4/mois-1440-sombre.png) | Semaine [clair](captures/mission-05-c4/semaine-1440-clair.png) · [sombre](captures/mission-05-c4/semaine-1440-sombre.png) |
| Mobile 390 × 844 | [Clair](captures/mission-05-c4/mois-390-clair.png) · [Sombre](captures/mission-05-c4/mois-390-sombre.png) | Jour [clair](captures/mission-05-c4/jour-390-clair.png) · [sombre](captures/mission-05-c4/jour-390-sombre.png). Semaine [clair](captures/mission-05-c4/semaine-390-clair.png) · [sombre](captures/mission-05-c4/semaine-390-sombre.png) |
| Mobile 320 × 740 | [Clair](captures/mission-05-c4/mois-320-clair.png) · [Sombre](captures/mission-05-c4/mois-320-sombre.png) | Jour [clair](captures/mission-05-c4/jour-320-clair.png) · [sombre](captures/mission-05-c4/jour-320-sombre.png). Semaine [clair](captures/mission-05-c4/semaine-320-clair.png) · [sombre](captures/mission-05-c4/semaine-320-sombre.png) |

- C4-01 et gestion d’autrui. [Semaine 53 à 320 px](captures/mission-05-c4/mois-iso53-autrui-320.png), [Mois à 390 px](captures/mission-05-c4/mois-autrui-390.png), [Jour à 390 px](captures/mission-05-c4/jour-autrui-390.png) et [sélecteur d’agent](captures/mission-05-c4/selecteur-agent-320.png).
- Écrans bas. [Mois à 390 × 500](captures/mission-05-c4/mois-autrui-hauteur-reduite.png), [Mois en paysage](captures/mission-05-c4/mois-autrui-paysage.png), [Semaine en paysage](captures/mission-05-c4/semaine-autrui-paysage.png) et [sélecteur commun, années](captures/mission-05-c4/selecteur-annees-320.png).
- Europe/Paris. [25 octobre 2026](captures/mission-05-c4/mois-automne-2026.png), [28 mars 2027](captures/mission-05-c4/mois-printemps-2027.png) et [31 octobre 2027](captures/mission-05-c4/mois-automne-2027.png).

## Recette humaine initiale

Le responsable a exécuté les 19 scénarios sur PC et smartphone physique.
H01–H12 et H14–H19 sont OK. H13 est OK avec observation sur la
navigation de vue. Les trois ronds répondaient à l’appui et le balayage
fonctionnait dans la partie supérieure. La barre du bas ne reconnaissait
pas le balayage engagé sur ses commandes. Aucun scénario n’est KO.
Le responsable a également demandé de rapprocher le mini-calendrier du
bouton qui l’ouvre dans Mois PC et a signalé qu’Android masquait une
partie du champ de recherche d’agent lors de l’ouverture du clavier.

| Nº | Scénario | Résultat attendu |
| --- | --- | --- |
| H01 | Ouvrir Mois sur PC, tester février 2021, février 2028 et août 2026. | 4, 5 et 6 lignes, sept jours égaux, frontières de mois lisibles. |
| H02 | À partir du 31 janvier, avancer d’un mois en 2027 et 2028. | Le 28 puis le 29 février selon l’année, avec une sélection cohérente. |
| H03 | Janvier 2027, sélectionner le 3 puis ouvrir la ligne 53 sur PC et mobile. | Semaine ISO 53 de 2026, ancre au dimanche 3. Ouvrir une autre ligne prend son lundi. |
| H04 | Contrôler C4-01 à 320 px et en paysage, avec et sans habilitation. | Numéros lisibles centrés sur toute la hauteur, sept colonnes égales, aucun débordement horizontal. Un appui ouvre Semaine et garde l’agent. |
| H05 | Activer une date et une semaine par clic, toucher et clavier, y compris les derniers jours, puis revenir à Mois. | Jour sur mobile, Semaine sur PC et pour tout numéro ISO, date exacte et ancre conservées. |
| H06 | Comparer le jour courant, une autre date sélectionnée, les week-ends et des dates hors mois. | Repères distincts, passé lisible, focus visible et états compréhensibles. |
| H07 | Examiner des journées fictives vides, partielles, pleines et avec archive. | Couleurs configurées, frontières visibles, archive identifiable. Une journée pleine peut contenir une indisponibilité. |
| H08 | Parcourir les dates DST du rapport avec des déclarations fictives. | Hachures au printemps, deux niveaux à l’automne et occurrences exactes dans le détail. |
| H09 | Depuis les trois vues mobiles, utiliser les flèches, les ronds, Aujourd’hui et le menu. | Barre stable, vue active annoncée, date conservée aux bascules et flèches cohérentes. |
| H10 | Sur PC et mobile, ouvrir le sélecteur de date. Parcourir jours, mois, années et groupes d’années. Tester le saut direct sans JS. | Seul le choix de la date déplace le calendrier. Vue et cible sont préservées. |
| H11 | Ouvrir le sélecteur agent au toucher, puis rechercher par nom sans accent et par matricule à zéros. | Clavier fermé au premier appui. Liste vers le haut, résultats pertinents, comptes inactifs absents. |
| H12 | Consulter autrui avec le droit de gestion, puis avec l’historique seul. Essayer un lien direct sans droit et examiner un jour hors mois passé. | Cible orange visible, retour à soi, lecture et édition selon les droits effectifs, aucune donnée passée masquée transmise. |
| H13 | Balayer sur la grille puis dans les zones libres de l’en-tête et de la barre basse. | Changement de période ou de vue selon le départ, sans boucle entre Jour et Mois. |
| H14 | Balayer au voisinage d’un numéro ISO, faire défiler verticalement puis réessayer un appui simple. | Aucun clic parasite. Défilement normal. Le nouvel appui ouvre la semaine. |
| H15 | Essayer verticale, diagonale, multitouch, annulation et gestes aux bords, sur un menu et dans le formulaire. | Aucune navigation inopinée et aucun brouillon perdu. Le zoom du navigateur reste utilisable hors frise. |
| H16 | Pincer dans Jour et Semaine, changer leur densité et revenir à chacune. | Préférences distinctes, repères continus et possibilité de défiler jusqu’aux deux extrémités. |
| H17 | Utiliser le `+` sur Mois et les vues horaires. Revenir après ouverture du formulaire. | Formulaire existant, agent et date corrects, position utile retrouvée, dernières cellules et mini-frises accessibles. |
| H18 | Ouvrir la recherche agent et le sélecteur de date à faible hauteur, changer l’orientation puis revenir. | Commandes de fermeture et navigation accessibles, panneau défilable et contexte conservé. |
| H19 | Depuis autrui, passer à Planning puis revenir à Mes dispos. | Retour à son calendrier et reprise de la dernière date mémorisée, conformément à C1. |

## Correctifs R01 à R03

- **R01** · Le mini-calendrier de Mois sur PC flotte sous son bouton.
  Le panneau reste dans la fenêtre et passe au premier plan devant
  l’en-tête du mois. La grille garde sa largeur. Un clic extérieur ou
  une sortie au clavier ferme le panneau. Échap remonte les niveaux de
  choix puis rend le focus au bouton. Le mini-calendrier latéral de
  Semaine conserve son fonctionnement et son état mémorisé.
- **R02** · Le balayage de vue prend son départ sur toute la barre
  temporelle basse, y compris les ronds, le libellé et les flèches.
  Un balayage reconnu neutralise l’action du contrôle d’origine,
  même en bout de parcours. Un appui simple garde le comportement du
  contrôle. Planning, Mes dispos et Menu restent en dehors de cette zone.
  La date et l’agent restent dans les liens de changement de vue.
- **R03** · Le sélecteur d’agent mobile se positionne dans ce que le
  navigateur signale comme visible, en tenant compte de l’en-tête
  et de la barre principale. Quand l’espace près du bouton se réduit,
  il utilise la hauteur visible disponible. Seuls les résultats défilent
  dans le panneau. Le champ reste en haut, conserve sa saisie quand la
  hauteur change et reçoit le focus à la demande. Sur PC, la recherche
  reste dans la barre de commandes.

### Vérifications ciblées des correctifs

| Vérification | Résultat |
| --- | --- |
| Django sur une base de test isolée | 4 réussites sur les tests du mini-calendrier et de son secours, du contexte URL et session, des liens du mois et des droits du sélecteur. |
| JavaScript, Node 22.23.4 | 19 réussites sur les trois fichiers ciblés du calendrier personnel, des frises mobiles et du sélecteur d’agent. Les tests couvrent les départs sur chaque famille de commande basse, les appuis simples, les protections gestuelles et les changements de hauteur et de décalage du viewport. |
| Firefox 162.0 · R01 | Placement sous le bouton et largeur de grille stable à 1440 × 900 et 801 × 541. Clavier, Échap, clic extérieur, jours, mois, années, groupes d’années et contexte vérifiés. Panneau latéral de Semaine ouvert puis replié. |
| Firefox 162.0 · R02 | Pointeurs tactiles WebDriver à 320 et 390 px, en partant des ronds, des flèches et du libellé. Vérification des appuis simples, de l’absence de boucle, de la navigation principale exclue et du balayage de période sur le mois. |
| Firefox 162.0 · R03 | Champ de 44 px intégralement visible à 390 × 332 et 320 × 270. Résultats défilables, recherche conservée après retour à la hauteur normale et choix avec conservation de la date et de la vue. Ouverture initiale sans focus forcé et sélecteur PC vérifiés. |
| Contrôles de livraison | Collecte statique, `manage.py check`, `git diff --check` et `git diff --cached --check` conformes. |

Les contrôles Firefox ont utilisé une base fictive locale isolée. La
réduction de hauteur reproduit l’espace que laisse le clavier, sans
simuler le clavier logiciel Android. Les suites complètes du
candidat initial n’ont pas été rejouées.

[Mini-calendrier à 1440 × 900](captures/mission-05-c4/r01-mois-1440.png) ·
[Mini-calendrier à 801 × 541](captures/mission-05-c4/r01-mois-801.png) ·
[Sélecteur d’agent à 320 × 270](captures/mission-05-c4/r03-selecteur-320-hauteur-reduite.png)

### Recette humaine finale validée

Le responsable a validé **R01, R02, R02-B et R03**, tous OK lors de
la recette corrective sur PC et smartphone Android physique. H13
est validé à l’issue des correctifs. La revue des captures du smartphone
confirme le comportement du sélecteur d’agent avec le clavier virtuel
sur son propre calendrier et en gestion d’autrui.

| Contrôle | Manipulation | Résultat attendu |
| --- | --- | --- |
| R01 | Sur PC, ouvrir le mini-calendrier de Mois par clic et clavier, réduire la fenêtre, parcourir jours, mois, années et groupes d’années, puis essayer Échap et un clic extérieur. Ouvrir le panneau de Semaine. | Panneau à proximité immédiate du bouton, grille mensuelle pleine largeur, fermeture et focus cohérents, ancre et cible préservées, panneau latéral de Semaine inchangé. |
| R02 · reprise H13 | Sur smartphone, balayer depuis chacun des trois ronds, le libellé et chaque flèche, puis les utiliser par appui. Essayer aussi le balayage à la première et à la dernière vue, les gestes verticaux, diagonaux, multitouch et de bord, ainsi que le pincement des frises et le balayage de période. | Le contrôle d’origine ne s’active pas pendant un balayage reconnu. Chaque appui simple fonctionne. La date et l’agent suivent le changement de vue. Planning, Mes dispos et Menu ainsi que les autres gestes conservent leur usage. |
| R03 · Android | Ouvrir le sélecteur d’agent, activer la recherche, ouvrir et fermer le clavier Android, essayer en paysage ou à faible hauteur. Défiler dans les résultats, rechercher un nom sans accent et un matricule, puis choisir un agent. | Clavier fermé au premier appui. Champ intégralement visible pendant la saisie et au retour, liste défilable, filtre et saisie conservés au redimensionnement, agent choisi dans la même vue et à la même date. |

## Observations reportées et reprise locale

- **C5** · Édition graphique intégrée sur PC après validation d’une
  maquette interactive. Interactions sur zone libre, rafraîchissement
  automatique et renouvellement de session sur activité utilisateur réelle.
- **C6** · Optimiser davantage la hauteur de la barre temporelle mobile
  et rapprocher les trois ronds du libellé de période en préservant les
  cibles tactiles. Superposer le bouton `+` sur la semaine PC, unifier
  la légende, affiner les libellés horaires et approfondir la recette
  des changements d’heure.
- **Futur module Agenda** · Événements nommés sur PC, indicateurs
  visibles sur mobile et interactions distinctes dans les cellules
  mensuelles.

Après autorisation séparée du responsable, la préparation locale peut
suivre ces étapes.

1. Relever l’image réellement utilisée par le service `web` et le
   montage `/data` avec une inspection limitée à ces champs. Conserver
   le tag de retour C3 et les deux volumes. Préparer et vérifier la
   sauvegarde SQLite avec les photos, selon la procédure du projet.
   [Sauvegarde couplée](SAUVEGARDES.md#sauvegarde-couplée-avec-les-photos-de-profil)
2. Construire depuis l’arbre candidat avec
   `docker compose -p dispo-local build --quiet web`.
   Conserver l’image sous un tag de recette, par exemple
   `dispo-local-web:mission-05-c4-candidate`. Vérifier l’image sans
   montage du volume actif avant de recréer le service.
3. Après autorisation d’activation, recréer uniquement le service
   `web` avec `docker compose -p dispo-local up -d --no-deps --no-build web`.
   Contrôler l’image, le volume, la réponse HTTP locale, les migrations
   en attente et les accès de recette à `http://localhost:18000`.
4. Si un retour est validé, restaurer le tag du service sur l’image C3
   relevée à l’étape 1 et recréer le seul service `web`. Aucune migration
   C4 ne nécessite de restauration automatique des données.

## Fichiers et état Git

- Lecture et présentation · `app/planning/views.py`,
  `mes_disponibilites.html`, `_mois_personnel.html`, les commandes
  personnelles, la barre temporelle commune et les composants de date,
  agent, mini-frise et déclaration.
- Interaction et styles · `calendrier_personnel.css`,
  `calendrier_personnel_mobile.css`, `calendrier_personnel.js`,
  `calendrier_personnel_mobile.js`, `mini_calendrier.js` et
  `selecteur_agent_calendrier.js`.
- Tests · `test_calendrier_personnel.py`, `test_semaine_personnelle.py`,
  `test_statuts_disponibilite.py` et les trois suites JavaScript ciblées
  ci-dessus.
- Documentation · ce rapport, `ROADMAP.md`, `docs/PASSATION_CODEX.md`,
  les conventions et références B08, 27 captures initiales et trois
  captures de correctifs sous
  `docs/captures/mission-05-c4/`.

### Inventaire exact du futur commit

L’inventaire contient 63 fichiers, dont 28 fichiers applicatifs et
tests, 30 captures et 5 fichiers de documentation. Le HEAD reste celui
de C3 et l’index est vide. Le commit reste soumis à l’autorisation du
responsable.

```text
ROADMAP.md
app/planning/static/planning/css/calendrier_personnel.css
app/planning/static/planning/css/calendrier_personnel_mobile.css
app/planning/static/planning/css/mini_calendrier.css
app/planning/static/planning/js/calendrier_personnel.js
app/planning/static/planning/js/calendrier_personnel_mobile.js
app/planning/static/planning/js/mini_calendrier.js
app/planning/static/planning/js/selecteur_agent_calendrier.js
app/planning/templates/planning/_barre_calendrier_mobile.html
app/planning/templates/planning/_bouton_declarer_calendrier.html
app/planning/templates/planning/_commandes_calendrier_mobile.html
app/planning/templates/planning/_commandes_calendrier_personnel.html
app/planning/templates/planning/_entete_navigation.html
app/planning/templates/planning/_frise_personnelle_mobile.html
app/planning/templates/planning/_legende_semaine_personnelle.html
app/planning/templates/planning/_libelle_periode_mobile.html
app/planning/templates/planning/_mini_frise_personnelle.html
app/planning/templates/planning/_mois_personnel.html
app/planning/templates/planning/_saut_date_calendrier.html
app/planning/templates/planning/_selecteur_agent_calendrier.html
app/planning/templates/planning/base.html
app/planning/templates/planning/mes_disponibilites.html
app/planning/test_calendrier_personnel.py
app/planning/test_semaine_personnelle.py
app/planning/test_statuts_disponibilite.py
app/planning/tests_js/calendrier_personnel.test.js
app/planning/tests_js/calendrier_personnel_mobile.test.js
app/planning/tests_js/selecteur_agent_calendrier.test.js
app/planning/views.py
docs/LIVRAISON_MISSION_05_C4.md
docs/PASSATION_CODEX.md
docs/captures/mission-05-c4/jour-320-clair.png
docs/captures/mission-05-c4/jour-320-sombre.png
docs/captures/mission-05-c4/jour-390-clair.png
docs/captures/mission-05-c4/jour-390-sombre.png
docs/captures/mission-05-c4/jour-autrui-390.png
docs/captures/mission-05-c4/mois-1440-clair.png
docs/captures/mission-05-c4/mois-1440-sombre.png
docs/captures/mission-05-c4/mois-320-clair.png
docs/captures/mission-05-c4/mois-320-sombre.png
docs/captures/mission-05-c4/mois-390-clair.png
docs/captures/mission-05-c4/mois-390-sombre.png
docs/captures/mission-05-c4/mois-automne-2026.png
docs/captures/mission-05-c4/mois-automne-2027.png
docs/captures/mission-05-c4/mois-autrui-390.png
docs/captures/mission-05-c4/mois-autrui-hauteur-reduite.png
docs/captures/mission-05-c4/mois-autrui-paysage.png
docs/captures/mission-05-c4/mois-iso53-autrui-320.png
docs/captures/mission-05-c4/mois-printemps-2027.png
docs/captures/mission-05-c4/r01-mois-1440.png
docs/captures/mission-05-c4/r01-mois-801.png
docs/captures/mission-05-c4/r03-selecteur-320-hauteur-reduite.png
docs/captures/mission-05-c4/selecteur-agent-320.png
docs/captures/mission-05-c4/selecteur-annees-320.png
docs/captures/mission-05-c4/semaine-1440-clair.png
docs/captures/mission-05-c4/semaine-1440-sombre.png
docs/captures/mission-05-c4/semaine-320-clair.png
docs/captures/mission-05-c4/semaine-320-sombre.png
docs/captures/mission-05-c4/semaine-390-clair.png
docs/captures/mission-05-c4/semaine-390-sombre.png
docs/captures/mission-05-c4/semaine-autrui-paysage.png
docs/design/mission-04-sexies-b/CONVENTIONS.md
docs/design/mission-04-sexies-b/REFERENCES_OPERATIONNELLES.md
```

Hors inventaire, conserver les références locales préexistantes
`Capture d'écran_20261210_222915.png`, tout le dossier
`maquettes-c3-pc/` et
`docs/captures/mission-05-c2/selecteur-mois-1440-sombre.png`.
Conserver également les fichiers de mission locaux
`mission5C4.txt`, `mission5C4-maquette-v3.html`,
`mission5C4-SHA256SUMS.txt` et `mission5.txt`.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
