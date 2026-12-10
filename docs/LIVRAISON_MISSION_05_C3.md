# Mission 05 · C3 · Calendriers personnels mobiles

C3 et ses correctifs R01 à R17 sont définitivement validés par le
responsable. Les huit derniers contrôles humains ont réussi. Le point
de départ est `bc12742caec408c0faa0b291279da67db7f32c1c` sur
`fonctionnalite/profils-agents`. Le lot C2 et ses correctifs sont validés
et commités. [Livraison C2](LIVRAISON_MISSION_05_C2.md)

## Parcours livrés

- **Jour** est la vue initiale sur smartphone. Sa frise verticale affiche
  les créneaux à l’échelle de l’axe civil de minuit à minuit. Aujourd’hui
  s’ouvre près de l’heure courante en mode détaillé. Les graduations restent
  visibles et les couleurs configurées sont conservées. Les créneaux
  contigus restent distincts et les plus courts conservent leurs proportions.
- **Semaine** présente sept colonnes du lundi au dimanche sur le même axe.
  Les en-têtes ouvrent Jour et conservent l’agent. Dans la frise, une
  plage libre future ouvre le formulaire prérempli lorsque les droits le
  permettent. Un créneau modifiable ouvre le formulaire d’édition et un
  créneau passé présente son détail en lecture seule. Les périodes non
  autorisées restent distinctes.
- Les densités **compacte** et **détaillée** sont enregistrées séparément
  sur l’appareil. Jour s’ouvre en détaillé et Semaine en compact au premier
  accès. La grille détaillée mesure deux fois la hauteur visible quand
  l’espace utile le permet. La hauteur minimale de l’axe garde les repères
  lisibles sur un écran bas. Le pincement et l’écartement changent la
  densité autour du point du geste lorsque le défilement le permet. Le
  menu propose les mêmes choix au clavier. Le gestionnaire de geste
  empêche le clic qui suit un déplacement ou un pincement sur la frise.
- Le bandeau Jour utilise sept mini-frises proportionnelles alignées.
  Le jour courant, la date sélectionnée, une journée vide et une journée
  dont la lecture est interdite ont des repères distincts. Les mini-frises
  reçoivent uniquement la géométrie civile et les couleurs autorisées
  des jours voisins. Elles constituent un composant réutilisable en C4.
- Les commandes mobiles regroupent la copie, la légende, les créneaux
  détaillés et la densité dans un menu. Le bouton circulaire de déclaration
  ouvre le formulaire existant au-dessus de la barre de navigation.
  Le sélecteur conserve le comportement R07. Le contexte d’autrui est
  affiché sur la ligne orange de la cible, avec retour direct à soi.
- Dans le mini-calendrier commun, le bouton **mois et année** ouvre les
  douze mois. Cliquer sur l’année de cet écran ouvre les années. Les
  flèches parcourent les mois, les années ou les groupes d’années selon
  l’écran choisi. Seul le choix d’un jour déplace la période principale.

## Projection et comportements conservés

La lecture C1 reste bornée et applique les habilitations côté serveur.
La projection C2 découpe les intervalles en bandes à offset constant.
Sur smartphone, les mêmes positions civiles sont portées sur l’axe
vertical. Au printemps, la zone inexistante est hachurée. En automne,
la première occurrence est à gauche et la seconde à droite. Les
détails affichent les bornes, occurrences et offsets, et constituent
le repli si une transition atypique ne peut être placée sur l’axe.
[Contrat C1](LIVRAISON_MISSION_05_C1.md#contrat-réutilisable) ·
[Projection C2](LIVRAISON_MISSION_05_C2.md#contrats-calcul-graphique-et-limites)

Les créneaux éditables de Jour et de Semaine ouvrent le formulaire transitoire.
L’appui dans une plage ordinaire libre préremplit la date et l’heure
à la minute. Pour une heure locale répétée ou inexistante, la
déclaration reste accessible par le bouton flottant et le formulaire.
Les interactions de sélection de plage et le choix graphique d’une
occurrence relèvent de C5. Le formulaire conserve la période et la cible
en retour. Le serveur vérifie les droits et la possibilité d’agir.

Les deux orientations de la semaine partagent la projection et sont
sélectionnées par la mise en page. Jour et Semaine utilisent le rendu
natif sur smartphone. Mois conserve le rendu FullCalendar en attendant
C4. L’axe, le fond et la couche de disponibilités restent distincts.
Le bandeau réserve un alignement fixe aux mini-frises et pourra
recevoir des indicateurs événementiels indépendants. Le nouveau code
mobile mémorise uniquement la préférence de densité de chaque vue.

## Correctifs C3-R01 à R10

La première recette sur smartphone physique a validé 13 scénarios sur
15, dont les gestes, les préférences, le zoom hors frise, le sélecteur,
le mini-calendrier et les mini-frises. Les écarts concernaient la
lisibilité et la hauteur utile de Jour et Semaine.

| Correctifs | Réalisation |
| --- | --- |
| R01 | Les onglets Semaine et Mois se placent près du sélecteur PC. Les actions secondaires et le mini-calendrier restent à droite. |
| R02 | En Semaine mobile, les en-têtes ouvrent Jour. La frise donne accès à la déclaration, à l’édition ou au détail en lecture seule selon la zone et les droits. Les gestes neutralisent l’appui consécutif. |
| R03 | Le compact étiquette deux heures sur deux et ne trace que les heures. Le détaillé étiquette chaque heure et ajoute des demi-heures discrètes. Le préremplissage reste précis à la minute. |
| R04–R05 | La frise utilise la hauteur disponible entre les commandes et la barre du bas, en tenant compte de la hauteur utile du navigateur. Elle conserve autant que possible l’heure centrale au redimensionnement. Le bouton `+` flotte sur la frise. Un court défilement dégage les dernières heures si le bouton les recouvre. |
| R06–R08, R10 | Les trois vues occupent la première ligne aux côtés du menu secondaire. La ligne suivante réunit Aujourd’hui, la date encadrée de flèches et l’accès au mini-calendrier. Le sélecteur garde sa pleine ligne. |
| R09 | Le mini-calendrier conserve le bouton mois et année et la transition jours → mois → années. Son en-tête mobile utilise les cibles et la typographie du socle. |

La comparaison graphique utilise la capture fournie par le responsable
le 10 décembre 2026 à la racine du dépôt. Les captures Firefox montrent
la grille allégée, les libellés de l’axe agrandis, le regroupement des
commandes et le bouton sur la frise. La palette P2 de B08 fournit les
fonds, les surfaces et le rouge identitaire. Les créneaux emploient
leurs couleurs configurées. Les captures comparatives utilisent des
données fictives sans bandeau de préproduction, comme la maquette.
L’application conserve ce bandeau quand l’environnement le demande.

## Harmonisation graphique C3-R11 à R16

| Correctifs | Réalisation |
| --- | --- |
| R11–R12 | La frise arrive à 24 h sans espace de défilement ajouté. Déclarer occupe une cible de 44 px à droite et au bas de la frise, hors des zones horaires. Cette position garde l’accès au dimanche et aux dernières minutes dans les deux densités. Elle prend 48 px de largeur avec le jeu entre les deux éléments. Le bandeau à mini-frises en Jour conserve sa largeur. En consultation seule, la frise occupe toute la largeur. |
| R13–R14 | Les commandes mobiles utilisent des bordures moins marquées et des cibles de 44 px. L’axe de Jour est plus étroit et les libellés de créneau conservent leur adaptation à l’espace disponible. La date active est indiquée dans le bandeau en Jour et dans l’en-tête et la colonne en Semaine. |
| R15 | Sur PC, les flèches encadrent la période. Les vues restent près du sélecteur. Les actions sont à droite sur la même ligne et la légende est en dessous. La frise est en une seule surface avec une colonne de dates resserrée, des repères principaux toutes les quatre heures et des créneaux centrés. Le panneau de 240 px s’aligne avec elle et la frise récupère sa largeur à la fermeture. |
| R16 | Les deux formats conservent la palette P2 et les composants diSPo. Les couleurs de disponibilité restent celles des statuts réels. |

Les trois captures PC et la source HTML/CSS/JS de `maquettes-c3-pc/`,
ainsi que la maquette mobile à la racine, ont servi de références.
Sur PC, le cadre, la position des commandes et le rapport de largeur
entre frise et panneau reprennent la composition de la maquette. La
navigation réelle, les indications de droits et le choix d’agent
restent ceux de diSPo. Aujourd’hui reste accessible dans les commandes
principales. Le mini-calendrier suit le nombre de semaines du mois.
Sur mobile, le bouton est décalé à droite de la frise pour que les
dernières heures restent accessibles en compact. À 320 px, une date
longue peut tenir sur deux lignes entre les flèches sans augmenter la
hauteur de la commande. Les en-têtes de Semaine restent alignés sur
leurs pistes, avec moins de largeur pour les libellés des créneaux.

## C3-R17 · Pleine largeur et bouton flottant

La recette sur smartphone a écarté la colonne de 48 px réservée au
bouton Déclarer en R11–R16. Jour et Semaine récupèrent cette largeur.
Le bouton de 44 px recouvre une petite zone dans l’angle inférieur
droit de la frise. Cet arbitrage conserve la pleine largeur et supprime
le besoin d’un espace supplémentaire sous 24 h. Le comportement des
densités, des gestes et des appuis hors du bouton est conservé. Les
onglets Jour, Semaine et Mois ont un cadre visuel plus bas et conservent
une cible tactile de 44 px.

Sur PC, le bouton garde sa hauteur et s’aligne sur le bord droit de
la frise principale. Il suit sa largeur au repli du mini-calendrier.

## Vérifications et recette humaine

### Livraison initiale C3

Les suites ciblées couvrent le calendrier personnel, les actions de
disponibilité, les habilitations, les statuts et la navigation. Les
suites exhaustives restent prévues en C6 et F.

| Vérification | Réussis | Ignorés | Échecs | Durée |
| --- | ---: | ---: | ---: | ---: |
| Django standard | 72 | 1 | 0 | 5,707 s |
| Django sur fichier SQLite | 73 | 0 | 0 | 5,770 s |
| JavaScript | 40 | 0 | 0 | |

Les sources C3 ont été testées sur l’image C1 dans des conteneurs
jetables, sous Python 3.14.11, Django 5.2.19 et SQLite 3.46.1.
Le test ignoré dans la suite standard requiert un fichier SQLite et
réussit avec `config.settings_concurrence`. Le contrôle Django est
conforme, `makemigrations --check --dry-run` ne détecte aucun changement
et `collectstatic` a collecté 188 fichiers et post-traité 564 fichiers.

Firefox 162 a vérifié Jour et Semaine à 390 × 844 et 320 × 740, les
deux thèmes et densités, les proportions des créneaux d’une et de
cinq minutes, les frontières contiguës, la navigation et la portée
des lectures. La recette couvre le calendrier personnel, la gestion
d’autrui et le cas de la consultation historique seule. Elle a confirmé
l’absence de débordement horizontal aux formats mobiles vérifiés,
les deux transitions Europe/Paris et le comportement de la semaine
C2 à 1440 × 900. Le rendu Mois transitoire reste accessible sur les
deux formats. Les événements tactiles simulés ont confirmé le
changement de densité et l’annulation du clic consécutif au geste.

### Validation des correctifs

- 50 tests Django ciblés sur fichier SQLite, tous réussis en 3,430 s
  avec `config.settings_concurrence`. La recette couvre les calendriers,
  les anciens formulaires et les autorisations côté serveur.
- 15 tests JavaScript ciblés réussis. Aucun test ignoré ou en échec.
  Contrôle Django et collecte statique conformes. Aucune migration
  détectée par `makemigrations --check --dry-run`.
- Firefox 162 a vérifié la disposition et les thèmes, les interactions
  de Semaine, le détail en lecture seule, l’annulation de l’appui après
  un geste simulé, le dégagement de la dernière heure sous le bouton et
  le mini-calendrier. Vérification PC à 1440 × 900.

| Format Firefox | Hauteur utile mesurée | Mode compact | Mode détaillé |
| --- | ---: | --- | --- |
| 390 × 844 | 514 px | 00h–24h visibles | 12 h visibles |
| 320 × 740 | 410 px | 00h–24h visibles | 12 h visibles |
| 390 × 700 | 370 px | 00h–24h visibles | 12 h visibles |
| 320 × 600 | 270 px | 00h–24h visibles | 12 h visibles |

À 390 × 844, la comparaison des captures Jour compact avant et après
montre un gain de 48 pixels pour la frise. Les deux formats réduits
simulent l’espace occupé par des barres du navigateur. Sur un écran très
bas ou à fort zoom, un minimum de lisibilité laisse la frise défiler.

### Captures des correctifs sur données fictives

- Même écran Jour à 390 × 844 · [compact sombre](captures/mission-05-c3/correctifs/jour-compact-390-sombre.png) et [détaillé sombre](captures/mission-05-c3/correctifs/jour-detaille-390-sombre.png).
- Semaine d’autrui · [320 × 740 en sombre](captures/mission-05-c3/correctifs/semaine-320-sombre.png) et [390 × 844 en clair](captures/mission-05-c3/correctifs/semaine-390-clair.png).
- Ordinateur · [semaine avec sélecteur et panneau à 1440 × 900](captures/mission-05-c3/correctifs/semaine-pc-1440-clair.png).

### Captures de la livraison initiale

- Jour à 390 × 844 · [détaillé clair](captures/mission-05-c3/jour-detaille-390-clair.png) et [compact sombre](captures/mission-05-c3/jour-compact-390-sombre.png).
- Semaine d’autrui à 320 × 740 · [compacte sombre](captures/mission-05-c3/semaine-autrui-320-sombre.png) et [détaillée claire](captures/mission-05-c3/semaine-autrui-detaillee-320-clair.png).
- Changements d’heure · [printemps à 320 × 740](captures/mission-05-c3/jour-printemps-320-clair.png) et [automne à 390 × 844](captures/mission-05-c3/jour-automne-390-sombre.png).
- Navigation · [sélecteur d’agent à 320 × 740](captures/mission-05-c3/selecteur-autrui-320-clair.png) et [semaine C2 à 1440 × 900](captures/mission-05-c3/semaine-pc-1440-clair.png).

### Validation de l’harmonisation R11 à R16

- 50 tests Django ciblés sur fichier SQLite, tous réussis en 3,429 s.
  Les contrôles Django, migrations et collecte statique sont conformes.
- 15 tests JavaScript ciblés réussis. Aucun échec ni test ignoré dans
  les suites ciblées.
- Firefox a vérifié Jour et Semaine dans les deux thèmes, à 390 × 844
  et 320 × 740, ainsi qu’à 390 × 700 et 320 × 600 pour simuler les
  barres du navigateur. Les hauteurs utiles mesurées sont de 518, 414,
  374 et 274 px. En compact, le défilement maximal est de zéro à ces
  formats, même après pincement. À 320 × 500, la frise a un défilement
  de secours. En détaillé, la grille se termine à 24 h.
- Firefox a aussi vérifié l’accès à une plage libre du dimanche à
  23 h passées à côté du bouton, l’accès à un créneau, l’annulation du
  clic après geste simulé et les deux changements d’heure. Sur PC à
  1440 × 900, la frise passe de 930 à 1 182 px lorsque le panneau se
  ferme. Elle conserve une hauteur de 688 px et les commandes gardent
  leur position. L’état du panneau est mémorisé.

### Captures finales sur données fictives

- Ordinateur à 1440 × 900 · [sombre ouvert](captures/mission-05-c3/harmonisation/pc-sombre-ouvert.png), [sombre fermé](captures/mission-05-c3/harmonisation/pc-sombre-ferme.png) et [clair ouvert](captures/mission-05-c3/harmonisation/pc-clair-ouvert.png).
- Mobile Jour · [compact sombre](captures/mission-05-c3/harmonisation/jour-compact-390-sombre.png), [détaillé sombre](captures/mission-05-c3/harmonisation/jour-detaille-390-sombre.png) et [compact clair à 320 px](captures/mission-05-c3/harmonisation/jour-compact-320-clair.png).
- Mobile Semaine · [compact sombre à 320 px](captures/mission-05-c3/harmonisation/semaine-compacte-320-sombre.png), [compact clair à 390 px](captures/mission-05-c3/harmonisation/semaine-compacte-390-clair.png) et [détaillé clair à 320 px](captures/mission-05-c3/harmonisation/semaine-detaillee-320-clair.png).

### Vérifications et simulations R17

Les suites ciblées totalisent 50 réussites Django sur fichier SQLite
et 15 réussites JavaScript, sans échec ni test ignoré. Le contrôle
Django, la collecte statique et la vérification des migrations sont
conformes. Firefox a vérifié la pleine largeur de Jour et Semaine,
les deux densités à 390 et 320 px, l’absence de défilement superflu
et la neutralisation du clic après un geste simulé. Le bouton a été
activé dans sa nouvelle position. Sur PC, sa hauteur reste stable et
son bord suit celui de la frise avec le panneau ouvert ou fermé.

Les trois captures utilisent la même semaine de recette et des données
fictives. La hauteur utile de la frise est respectivement de 394, 434 et
518 px. Les 24 heures sont visibles en compact dans les trois cas.
Le cas autonome simule un écran sans l’espace occupé par les barres du
navigateur. Les réglages de l’instance restent inchangés.

- [Navigateur avec bandeau · 390 × 760](captures/mission-05-c3/r17/mobile-preproduction.png)
- [Navigateur sans bandeau · 390 × 760](captures/mission-05-c3/r17/mobile-production.png)
- [Hauteur autonome simulée · 390 × 844](captures/mission-05-c3/r17/mobile-pwa-simulee.png)

### Recette humaine finale

Les dernières captures sur smartphone physique confirment la conformité
graphique des vues Jour et Semaine dans les deux densités. Les huit
contrôles finaux ont réussi.

1. Affichage simultané des 24 heures en mode compact.
2. Pincement et écartement dans les deux vues.
3. Défilement en mode détaillé jusqu’à 00 h et 24 h.
4. Ouverture du formulaire approprié par appui dans la grille Semaine.
5. Ouverture de Jour par appui sur l’en-tête du jour.
6. Conservation de la date et de l’agent par le bouton `+`.
7. Conservation de la date au changement de vue.
8. Retour à la date courante par Aujourd’hui.

Les simulations sans bandeau de préproduction et à hauteur de PWA
autonome sont validées sur le plan graphique. La validation de la PWA
réelle relève de son lot de réalisation.

## Points non bloquants reportés à C6

- Harmoniser le bouton `+` sur PC, idéalement en superposition dans
  l’angle inférieur droit du calendrier principal.
- Remplacer les légendes redondantes par une légende intégrée au
  calendrier, affichée ou masquée par un bouton unique.
- Examiner les repères horaires et les libellés de créneau
  partiellement tronqués pendant le défilement en mode détaillé.
- Effectuer la recette humaine complète des passages à l’heure d’été
  et à l’heure d’hiver.
- Préserver la pleine largeur des calendriers mobiles et le bouton
  flottant validés en R17.

## Cadrage des prochains lots

La mission 06 étudiera l’ouverture à tous les agents d’une fenêtre
récente du planning collectif, avec une piste de 14 jours civils glissants.
La durée exacte et sa configurabilité restent à arbitrer. Le droit
historique continuera de donner accès à tout l’historique conservé. Chaque
agent pourra continuer à consulter l’intégralité de son historique
personnel. Le passé reste en lecture seule. La règle en vigueur reste
applicable jusqu’à la réalisation de cet arbitrage en mission 06.

Pour les prochains lots d’interface, privilégier la validation des
maquettes PC et mobiles en amont et leur transmission à Codex sous
forme de captures, complétées lorsque pertinent par des sources
HTML/CSS/JS autonomes. Comparer le rendu réel aux maquettes avant livraison.

## Périmètre Git

| Répertoire | Fichiers |
| --- | --- |
| `app/planning` | `calendrier_personnel.py`, `frise_civile.py`, `views.py`, `test_calendrier_personnel.py`, `test_semaine_personnelle.py` |
| `app/planning/templates/planning` | `mes_disponibilites.html`, `_commandes_calendrier_personnel.html`, `_segment_frise_civile.html`, `_selecteur_agent_calendrier.html`, `_semaine_personnelle.html`, `_legende_semaine_personnelle.html`, `composants/mini_calendrier.html`, `_bandeau_semaine_personnelle.html`, `_commandes_calendrier_mobile.html`, `_frise_personnelle_mobile.html`, `_mini_frise_personnelle.html` |
| `app/planning/static/planning/css` | `calendrier_personnel.css`, `calendrier_personnel_mobile.css`, `mini_calendrier.css` |
| `app/planning/static/planning/js` | `calendrier_personnel.js`, `calendrier_personnel_mobile.js`, `frise_civile.js`, `mini_calendrier.js` |
| `app/planning/tests_js` | `calendrier_personnel.test.js`, `calendrier_personnel_mobile.test.js` |
| Documentation | `ROADMAP.md`, `docs/PASSATION_CODEX.md`, `docs/LIVRAISON_MISSION_05_C3.md`, `docs/design/mission-04-sexies-b/CONVENTIONS.md`, `docs/design/mission-04-sexies-b/REFERENCES_OPERATIONNELLES.md` |
| Captures | Les 25 PNG liés dans ce rapport sous `docs/captures/mission-05-c3/` · 8 de la livraison initiale, 5 des premiers correctifs, 9 de l’harmonisation, 3 de R17 |

Le futur commit comprend les 55 fichiers recensés ci-dessus. La maquette
`Capture d'écran_20261210_222915.png`, le dossier `maquettes-c3-pc/` et
la capture intermédiaire `docs/captures/mission-05-c2/selecteur-mois-1440-sombre.png`
restent hors commit et sont conservés localement. Le HEAD et l’empreinte
de `mission5.txt` sont inchangés. La clôture documentaire reprend les
résultats acquis avant cette consolidation.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
