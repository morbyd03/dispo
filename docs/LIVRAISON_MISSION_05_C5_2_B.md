# Mission 05 C5.2-B · Structure et sélection de l’éditeur hebdomadaire PC

C5.2-B est terminé. La recette humaine du 11 décembre 2026 est
favorable, sans réserve bloquante, et le commit de clôture reste en
attente. Travaux réalisés avec la collaboration de ChatGPT (OpenAI)
et Codex.

## État initial vérifié

| Référence | État au départ |
| --- | --- |
| Branche | `fonctionnalite/profils-agents`, 27 commits devant la référence locale d’origin |
| HEAD | `3237e73127b24820357acd01b6e19f27f2c7f196` |
| C5.1 et C5.2-A | C5.1 clôturé. Raccordement HTTP C5.2-A validé techniquement et commité à `3237e73`. |
| Dernière migration | `0036_statut_systeme_ind` |
| Maquette V3 | SHA256 `1cf6fc8a6cb59d0815bfb493e9b542880ea66df1baf003767a8c9da7464984e4`, contrôlé au départ et à la livraison |
| Répertoire de travail | Aucun changement suivi ni indexé. Empreintes relevées pour les trois éléments hors suivi préexistants. |

## Audit ciblé et architecture

- `mes_disponibilites` fournit déjà l’agent effectif, l’ancre, le lundi ISO,
  le fuseau, les droits et les URL classiques. Son montage C1–C4 présente
  séparément la semaine horizontale, les frises mobiles et le mois.
  Le panneau est rendu pour la semaine et une cible active que l’auteur
  peut modifier, sous réserve d’accès au planning. Le navigateur
  active le panneau au point de rupture PC déjà utilisé par le calendrier.
- La géométrie reste celle de `projeter_frise`, sur un axe civil de 00 h
  à 24 h. Le saut horaire garde une zone hachurée et l’heure répétée
  garde deux niveaux. Une portion C1 peut comporter plusieurs rectangles
  graphiques. Chacun porte les bornes UTC complètes de la portion,
  distinctes de ses propres bornes de dessin. Les détails textuels
  subsistent quand la transition ne permet pas de dresser un axe.
- Le référentiel alimente les boutons de statut dans l’ordre configuré.
  Les statuts actifs figurent dans les choix et un statut archivé présent
  dans la projection apparaît quand sa portion est sélectionnée.
  Les choix portent leur identifiant chaîne, couleur, code, libellé,
  état d’activité et caractère mobilisable. Le modèle `est_systeme`
  identifie IND. Le contraste du texte réutilise le calcul du calendrier.
- Le module `editeur_hebdomadaire.mjs` distingue le chargement HTTP,
  le calcul de l’heure de pointage et le rendu de la sélection. Il
  ouvre la semaine une fois au montage PC en appelant
  `ouvrir_brouillon` (GET, même origine). L’ouverture automatique
  omet le signal d’activité. Seule la relance depuis le bouton de reprise
  après un clic réel envoie `X-Dispo-Activite: utilisateur`. La réponse
  est contrôlée avant usage. Le contexte signé reste en mémoire du
  module. L’URL et le HTML ne contiennent que les informations
  nécessaires à la navigation et à la projection.
- La sélection associe l’élément C1 à l’objet B03 entier par
  `source`, `jour`, `debut`, `fin` et `statut`, avec comparaison
  des chaînes exactes. L’heure de clic et l’affichage `HH:MM`
  sont des valeurs séparées. Une référence divergeant du HTML entre
  les deux lectures demande d’actualiser le calendrier. Le client
  n’écrit rien à partir de cette sélection.
- La sélection locale met à jour l’ancre de l’URL, les liens de déplacement
  et de formulaire ainsi que le sélecteur d’agent. Le mini-calendrier
  commun reçoit cette ancre et peut aussi sélectionner un jour de
  la semaine en place. Une date hors semaine utilise la navigation
  existante. Le passage de PC au format mobile après une sélection
  locale rouvre l’URL canonique à cette date, pour que le rendu mobile
  reparte de son propre contexte.
- Les erreurs réseau, réponses inattendues et refus de l’API ont un
  message accessible dans le panneau. Le formulaire de déclaration
  reste accessible. Les liens ordinaires des créneaux futurs restent
  utilisables quand la référence serveur n’a pas pu être chargée.

## Sélection et parcours intermédiaire

| Interaction ou état | Comportement livré |
| --- | --- |
| Nom ou date d’une journée | Sélection de la journée, surbrillance, URL et mini-calendrier synchronisés. Sélection au clavier via le bouton de date. |
| Zone libre de l’axe | Sélection de la journée et minute de clic sans arrondi au quart d’heure. Le repère indique la position. Une zone horaire inexistante sélectionne uniquement la journée. |
| Créneau existant | Ouverture directe du panneau, horaires civils, statut et surbrillance des rectangles de la référence. Le clic mémorise la minute et, le cas échéant, l’occurrence pour une future insertion. La sélection au clavier ouvre la portion sans fixer d’heure de clic. |
| Minuit et heure répétée | Le panneau affiche `24:00` à la fin de la journée et l’occurrence de la borne si elle s’applique. Les deux rectangles d’une même portion répétée restent liés à une seule référence. |
| Créneau passé ou entamé | Le passé autorisé reste consultable en lecture seule. Les poignées et le repère de déplacement sont représentés sur un créneau entièrement futur. Un créneau entamé conserve l’accès à l’édition de sa portion future via le formulaire classique. |
| Gestion d’autrui | L’avertissement du calendrier reste visible. Une simple habilitation de lecture historique laisse la semaine classique seule. La gestion d’autrui sans droit historique masque les journées antérieures selon C1 et B03. |
| Déclarer, modifier ou supprimer | Le bouton de déclaration existant et le lien classique du panneau restent utilisables. Le formulaire de modification propose la suppression de la portion éditable, avec le parcours de confirmation existant. |

Les champs sont en lecture seule. Curseurs, choix de statut et boutons
Ajouter, Insérer, Supprimer, Annuler l’action, Rétablir, Tout annuler
et Enregistrer sont désactivés. Les poignées, la zone centrale et le
compteur à zéro matérialisent la structure. Aucun historique, brouillon
local ou cycle d’écriture n’est initialisé.

## Comparaison avec V3

- L’ordre de lecture suit V3. Frise et mini-calendrier précèdent les
  commandes contextuelles, les champs Début et Fin, les curseurs,
  les statuts et la barre du brouillon. Le créneau sélectionné garde
  sa couleur et reçoit un contour indépendant, deux poignées si
  admissibles et un repère d’heure de clic. La frise mesurée fait
  445 px de haut sur les vues PC de recette, axe compris.
- L’en-tête, le menu, la légende, les icônes et les contrôles reprennent
  diSPo. Le contour utilise la couleur de focus réelle. Les sept lignes
  gardent la géométrie C2 et leur hauteur peut varier avec les mentions
  de date ou de transition. Les couleurs, les codes et leur nombre
  dépendent de la configuration du jeu testé.
- À 1 440 px, le mini-calendrier reste latéral. À 1 024 px il s’ouvre
  depuis le bouton d’ancre, selon C4. Le panneau se place sous la
  semaine et le bouton classique de déclaration conserve sa place.
  Quand les champs dépassent le bas de l’écran, choisir un créneau
  défile juste assez pour les rendre visibles. La barre du brouillon
  est dans le flux vertical pendant ce lot, au lieu de rester
  superposée au bas de l’écran comme dans V3. Elle reste accessible
  au défilement sans masquer les champs.
- Les hachures de brouillon et les gestes de transformation de V3
  appartiennent à la composition ultérieure. Le code de simulation,
  ses faux statuts et ses avertissements de démonstration restent
  propres à la maquette. La semaine mobile conserve sa disposition
  verticale et ses commandes communes C4.

## Captures Firefox

Firefox 162.0, instance Django de boucle locale avec base SQLite et
profil Firefox jetables, données fictives et horloge de recette au
10 décembre 2026 à 10 h, heure locale de Paris. Les thèmes ont été
appliqués par le réglage de diSPo. Les images sont des captures de la
fenêtre réelle du navigateur.

| Format | État | Capture |
| --- | --- | --- |
| 1 440 × 900 | Journée sélectionnée, clair | [Journée](captures/mission-05-c5-2-b/pc-1440-jour-clair.png) |
| 1 440 × 900 | Créneau sélectionné, clair | [Créneau clair](captures/mission-05-c5-2-b/pc-1440-creneau-clair.png) |
| 1 440 × 900 | Créneau sélectionné, sombre | [Créneau sombre](captures/mission-05-c5-2-b/pc-1440-creneau-sombre.png) |
| 1 024 × 800 | Champs visibles après sélection, clair | [Largeur intermédiaire](captures/mission-05-c5-2-b/pc-1024-creneau-clair.png) |
| 390 × 844 | Semaine mobile, clair | [Semaine mobile](captures/mission-05-c5-2-b/mobile-390-semaine-clair.png) |
| 1 440 × 900 | Barre du brouillon en bas de page | [Actions](captures/mission-05-c5-2-b/pc-1440-actions-clair.png) |
| 1 440 × 900 | Créneau dans le passé | [Lecture seule](captures/mission-05-c5-2-b/pc-1440-passe-clair.png) |
| 1 440 × 900 | Créneau au statut archivé | [Archive](captures/mission-05-c5-2-b/pc-1440-archive-clair.png) |
| 1 440 × 900 | Portion traversant l’heure répétée | [Heure répétée](captures/mission-05-c5-2-b/pc-1440-heure-repetee-clair.png) |

## Vérifications

| Vérification | Résultat |
| --- | --- |
| Node 22.23.4, toutes les suites sous `app/planning/tests_js` en isolation de fichier désactivée pour compter chaque scénario | 54 réussis, dont 4 scénarios C5.2-B. Aucun ignoré, aucun échec. |
| Django ciblé (`test_calendrier_personnel`, `test_brouillon_http`, `test_disponibilites`) | 60 réussis, aucun ignoré, aucun échec, 4,004 s. |
| Django standard `test planning --verbosity 2 --failfast` | 1 191 recensés, 1 152 réussis, 39 ignorés, aucun échec, 75,653 s. |
| `check`, `makemigrations --check --dry-run`, `collectstatic --noinput --verbosity 0` | Conformes. Migration de référence 0036. |
| `git diff --check` et `git diff --cached --check` | Conformes. |
| Firefox et données métier | Sélections souris et clavier, date et mini-calendrier en panneau et en menu, URL classique de modification et lien de suppression, lecture seule et archive, jours de 23 h et 25 h, formats, lecture d’autrui, réponse HTML inattendue et reprise. Une ouverture GET pour les sélections successives dans la même semaine, aucune ouverture en format mobile. Empreintes métier identiques avant et après le parcours. La base comptait 13 disponibilités, aucun journal métier et aucun reçu. |

Les 39 exclusions globales reprennent les conditions du dépôt.
38 cas demandent SQLite sur fichier ou une configuration dédiée
de concurrence et 1 cas relève des diagnostics historiques suspendus
pendant la refonte du planning et de la couverture. Ils ne sont pas
comptés parmi les réussites. Les suites utilisent Python 3.14.10,
Django 5.2.19 et SQLite 3.51.2, des réglages et des données temporaires.
La recette mobile a utilisé un viewport Firefox de 390 × 844 sur le
poste de développement. La validation sur smartphone physique relève
de la recette humaine.

## Composants principaux

- `app/planning/views.py` assemble le contexte et le catalogue du panneau.
- `app/planning/templates/planning/_editeur_hebdomadaire.html` monte
  les commandes et les champs. `_semaine_personnelle.html`,
  `_segment_frise_civile.html` et `_reference_editeur_hebdomadaire.html`
  relient la projection existante aux fragments HTTP.
- `app/planning/static/planning/js/editeur_hebdomadaire.mjs` raccorde
  l’ouverture et la sélection. `mini_calendrier.js` expose les échanges
  de date employés par la semaine PC.
- `app/planning/static/planning/css/editeur_hebdomadaire.css`
  définit le panneau et les états de sélection dans les thèmes existants.
- `app/planning/test_calendrier_personnel.py` et
  `app/planning/tests_js/editeur_hebdomadaire.test.mjs` couvrent
  le montage et les contrats de sélection.

## Reprise et recette humaine proposée

- **C5.2-C** réutilise l’état de sélection, les objets B03 exacts et
  l’ancre civile d’insertion. Raccorder les gestes, les six cas d’ajout,
  les bornes et les occurrences DST, puis l’historique des intentions.
  Les valeurs `HH:MM` affichées servent à la présentation. Le
  curseur de ce lot représente la valeur à la minute et le futur geste
  appliquera son propre pas selon le CDC.
- **C5.2-D** raccorde la préparation, la confirmation, l’UUID stable
  et la consultation des reçus. C52A-O02 sur les identifiants chaîne
  et les instants exacts reste applicable lors de la sérialisation
  des intentions. Prolonger la gestion des réponses inattendues au
  cas de la confirmation (C52A-O03) et prévoir la génération
  cryptographique des UUID (C52A-O04).
- L’ouverture est ponctuelle. En cas de mise à jour concurrente
  entre rendu HTML et ouverture, la comparaison exacte refuse la
  sélection de la référence divergente. La synchronisation avec les
  données distantes, la contention `IMMEDIATE` et les changements
  de fuseau restent les points de vigilance hérités de B03 et C5.2-A.
  [Contrat A et observations](LIVRAISON_MISSION_05_C5_2_A.md)
- Après autorisation, ouvrir en Firefox une semaine fictive avec au
  moins un créneau futur, un créneau passé, un statut archivé et IND.
  Sélectionner une journée par son nom, un espace vide, puis un
  créneau. Vérifier les valeurs, le repère de clic, le focus au clavier,
  la date dans l’URL et le mini-calendrier. Essayer à 1 440 px et à
  une largeur intermédiaire, en clair et en sombre.
- Vérifier sur la même installation qu’un créneau passé ouvre une
  lecture seule et qu’un créneau futur mène au formulaire classique,
  avec son action de suppression. Changer de cible et de semaine.
  Contrôler le rôle de consultation seule, la lecture restreinte
  d’autrui et l’avertissement de gestion. En smartphone, passer entre
  Jour, Semaine et Mois et vérifier le bouton de déclaration.
- Simuler une ouverture indisponible sur l’instance de recette et
  vérifier le message, la relance explicite et l’accès classique.
  Consigner la recette humaine et toute modification ultérieure
  séparément de cette livraison.

## État Git à la livraison initiale

Branche `fonctionnalite/profils-agents`, HEAD
`3237e73127b24820357acd01b6e19f27f2c7f196`, index vide.
La maquette et les trois éléments hors suivi préexistants conservent
leurs empreintes. C5.2-B reste dans le répertoire de travail, sans
commit, push ni merge. Le conteneur, les volumes et le tag de recette
n’ont fait l’objet d’aucune opération. Morbox n’a pas été sollicité.

## Correctif · harmonisation graphique avec V3 et fiabilisation technique

Le correctif reprend le candidat C5.2-B au HEAD
`3237e73127b24820357acd01b6e19f27f2c7f196`, avec ses modifications
hors index. La première activation de recette et la revue ergonomique
libre sont indiquées par le responsable du projet. Les essais du
correctif utilisent des instances séparées. La maquette et les captures
initiales ont conservé leurs empreintes.

### Comparaison et choix graphiques

La comparaison a porté sur le HTML et le CSS de V3, puis sur son rendu
réel dans Firefox. Sur la maquette, les créneaux, les guides horaires
et les tuiles de statut donnent des repères compacts. Le contour chaud
désigne le créneau sélectionné, le rouge désigne la journée et le
repère horaire. La barre permanente donne un emplacement stable aux
commandes globales.

| Élément | Livraison initiale | Correctif |
| --- | --- | --- |
| Créneaux et frise | Rectangles à arêtes vives, quadrillage subdivisé jusqu’au quart d’heure, contour bleu de sélection | Créneaux légèrement arrondis et bordés, guides horaires et repères de quatre heures plus discrets, contour chaud sur la sélection. Le focus clavier garde le bleu de diSPo. |
| Jour sélectionné | Mention d’ancre dans la ligne, susceptible d’en augmenter la hauteur | Aplat léger et contour arrondi, sans ajouter de contenu à la ligne. Le bouton annonce la sélection. Les mentions d’aujourd’hui et des transitions restent visibles. |
| Poignées et heure cliquée | Petites poignées intérieures et trait pointillé seul | Poignées plus visibles aux extrémités, double trait pointillé au centre et étiquette de minute sur le repère. L’étiquette reste dans la frise à l’approche de minuit. |
| Statuts | Boutons génériques avec espace réservé à une coche dans chaque bouton | Tuiles compactes avec bordure légère, fond configuré et texte contrasté. La tuile choisie porte à la fois un contour chaud et une coche en coin. L’archive sélectionnée garde son libellé et chaque tuile son nom accessible. |
| Panneau et heures | Blocs assez espacés et curseurs gris natifs | Panneau resserré, ligne de commandes séparée par un filet, champs lisibles à chiffres tabulaires et curseurs à piste fine avec repère de position. |
| Commandes de brouillon | Barre en bas du document et défilement de la page pour l’atteindre | Barre dans une ligne dédiée, sous la région défilante. Son emprise est réservée. Au dernier point du défilement, le lien classique reste visible au-dessus de la barre. |
| Déclarer | Ligne entière entre la frise et le panneau | Bouton classique en superposition à l’angle supérieur du panneau, au contact de la frise. Les créneaux restent en dehors de son emprise. |

Le choix de la tuile de statut ne dépend ni de sa couleur, ni de la
palette de recette. Les fonds des créneaux et des tuiles reprennent
les couleurs configurées, avec le contraste calculé par diSPo. Pour
isoler l’effet du CSS, une seconde base temporaire a utilisé notamment
le vert `#27884F`, le bleu `#356CA8` et le gris `#68717D` de V3.
Le référentiel et les valeurs par défaut de l’application restent
ceux du dépôt. Les parcours classiques restent opérationnels et les
commandes du brouillon restent désactivées.

### Densité et défilement

- **C52B-O01.** En semaine PC éditable, l’en-tête du calendrier et la
  barre d’actions encadrent une région défilante entre les deux. Le
  principe de disponibilité permanente de V3 est repris. La barre
  occupe sa propre ligne, ce qui évite de couvrir des contrôles dans
  le panneau ou dans le bas du calendrier.
- **C52B-O02.** La hauteur des lignes ordinaires dépend de la hauteur
  disponible et reste stable quand la sélection change. Les lignes
  peuvent accueillir les mentions des jours de 23 h et 25 h. Au
  premier choix d’un créneau, l’éditeur ne défile que si le début des
  champs est insuffisamment visible. Changer de créneau avec le
  panneau déjà ouvert conserve le défilement. La sélection referme
  l’infobulle de la portion pour dégager la grille et le panneau.
  Le survol et l’accès clavier aux détails restent disponibles.
- Dans Firefox, la frise avec son axe mesure 398 px à 1 440 × 900,
  contre 445 px dans les premières captures. La sélection d’un jour,
  puis d’un créneau, laisse cette hauteur et le défilement inchangés.
  À 1 024 × 800, la frise mesure 364 px et la première sélection
  défile de 16 px dans la région. La sélection du créneau suivant
  laisse la région à la même position. La barre occupe 52 px dans
  les deux formats testés et reste visible à 1 920 × 1 080.
- Par rapport à V3, diSPo garde son en-tête, son menu, son mini-calendrier
  commun et sa légende. L’axe garde la lecture réelle des sauts,
  occurrences, droits et statuts archivés. Le texte des créneaux
  peut être noir ou blanc selon la couleur configurée, alors que V3
  emploie du blanc sur sa palette fixe. À 1 024 px le mini-calendrier
  s’ouvre en menu et la partie supérieure de la frise peut sortir de
  la région lors du défilement vers les contrôles du panneau.

### Exactitude des instants

**C52B-O04.** Le module compare les instants ISO UTC canoniques sur
six chiffres de fraction. Une fraction omise est complétée par six
zéros pour la comparaison uniquement. Le contrôle de l’ordre des
bornes, le classement passé, entamé ou futur et le placement des
poignées utilisent ce comparateur. La clé de référence et les
objets reçus conservent leurs chaînes originales. Les tests incluent
l’égalité entre deux représentations, des instants séparés d’une
microseconde, le changement de seconde, les trois cas temporels
et le rejet des bornes égales ou inversées.

### Captures après correctif

Firefox 162.0, avec les contraintes réelles de largeur et de hauteur
du navigateur et le bandeau de préproduction. Les liens **Avant**
conservent le jeu de captures initial. Les deux vues à 1 920 px
utilisent la variante de palette temporaire.

| Format et scénario | Avant | Après |
| --- | --- | --- |
| 1 440 × 900, journée sélectionnée, clair | [Avant](captures/mission-05-c5-2-b/pc-1440-jour-clair.png) | [Après](captures/mission-05-c5-2-b-correctif/pc-1440-jour-clair.png) |
| 1 440 × 900, créneau futur, statuts et barre, clair | [Avant](captures/mission-05-c5-2-b/pc-1440-creneau-clair.png) | [Après](captures/mission-05-c5-2-b-correctif/pc-1440-creneau-clair.png) |
| 1 440 × 900, créneau futur, sombre | [Avant](captures/mission-05-c5-2-b/pc-1440-creneau-sombre.png) | [Après](captures/mission-05-c5-2-b-correctif/pc-1440-creneau-sombre.png) |
| 1 024 × 800, sélection et accès au panneau | [Avant](captures/mission-05-c5-2-b/pc-1024-creneau-clair.png) | [Sélection](captures/mission-05-c5-2-b-correctif/pc-1024-creneau-clair.png) · [Panneau défilé](captures/mission-05-c5-2-b-correctif/pc-1024-panneau-clair.png) |
| 1 440 × 900, passé consultable | [Avant](captures/mission-05-c5-2-b/pc-1440-passe-clair.png) | [Après](captures/mission-05-c5-2-b-correctif/pc-1440-passe-clair.png) |
| 1 440 × 900, statut archivé | [Avant](captures/mission-05-c5-2-b/pc-1440-archive-clair.png) | [Après](captures/mission-05-c5-2-b-correctif/pc-1440-archive-clair.png) |
| 1 440 × 900, heure répétée | [Avant](captures/mission-05-c5-2-b/pc-1440-heure-repetee-clair.png) | [Après](captures/mission-05-c5-2-b-correctif/pc-1440-heure-repetee-clair.png) |
| 1 920 × 1 080, palette temporaire proche de V3 | — | [Clair](captures/mission-05-c5-2-b-correctif/pc-1920-palette-v3-clair.png) · [Sombre](captures/mission-05-c5-2-b-correctif/pc-1920-palette-v3-sombre.png) |
| 390 × 844, semaine mobile | [Avant](captures/mission-05-c5-2-b/mobile-390-semaine-clair.png) | [Après](captures/mission-05-c5-2-b-correctif/mobile-390-semaine-clair.png) |

### Vérifications du correctif

| Vérification | Résultat |
| --- | --- |
| Tests Node 22.23.4, toutes les suites sous `app/planning/tests_js` | 57 réussis, dont 7 pour le module de l’éditeur, aucun ignoré ni échec. |
| Django ciblé (`test_calendrier_personnel`, `test_brouillon_http`, `test_disponibilites`) | 60 réussis, aucun ignoré ni échec, 3,959 s. |
| Django standard `test planning --verbosity 2 --failfast` | 1 191 recensés, 1 152 réussis, 39 ignorés, aucun échec, 76,756 s. |
| `check`, `makemigrations --check --dry-run`, `collectstatic --noinput --verbosity 0` | Conformes. Schéma de référence 0036. |
| `git diff --check` et `git diff --cached --check` | Conformes. |
| Parcours Firefox | Sélection de jours, zone libre et créneaux à la souris et au clavier, stabilité des lignes et du défilement, mini-calendrier, formulaire classique, archives, changement d’heure et erreurs d’ouverture. La sélection n’a émis aucune requête d’écriture. Les empreintes des disponibilités, du journal et des reçus sont identiques avant et après le parcours. |

Les 39 exclusions globales sont les exclusions existantes
(38 tests de concurrence nécessitant SQLite fichier ou sa configuration
dédiée, et un diagnostic historique suspendu). La vérification
mobile porte sur Firefox à 390 × 844. Les captures avant et après
de la semaine mobile sont identiques pixel par pixel. La recette
humaine sur appareil physique reste à faire.

### Reprise et état à la livraison du correctif graphique

- **C52B-O03** · L’édition graphique de la portion future des créneaux
  entamés relève de C5.2-C, conformément au CDC. La modification
  classique reste accessible pour cette portion.
- **C52B-O05** · La conservation des métadonnées des journées retournées
  par le serveur reste à intégrer en C5.2-C.
- **C52B-O06** · La vérification humaine de la synchronisation de la
  navigation reste à réaliser. Les contrôles automatisés Firefox
  couvrent la date ancre, le mini-calendrier et la bascule de largeur.
- Les observations B03-O01, B03-O02 et C52A-O01 à O04 restent dans
  leurs sous-lots respectifs. Le correctif ne monte aucune composition,
  persistance ni confirmation de brouillon.

Le HEAD reste `3237e73127b24820357acd01b6e19f27f2c7f196` sur
`fonctionnalite/profils-agents`, avec index vide. Le correctif et
ses captures sont livrés dans le répertoire de travail. Aucun
commit, push ni merge. L’instance de recette déjà active, ses volumes,
ses images et Morbox sont restés intacts. Revue technique et nouvelle
activation locale en attente.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Dernières finitions · C52B-O07 et longueur des codes

### Tuiles et captures

Les tuiles de statut ont toutes la même taille. Le code est centré
et le contour chaud est le repère visuel de sélection. Le HTML et le
CSS de la coche ont été retirés. Les couleurs configurées, le calcul
du contraste, le nom accessible, l’infobulle et `aria-pressed` sont
conservés. Un statut archivé figure dans une tuile de mêmes dimensions.
L’archivage se lit dans le détail, le nom accessible et l’infobulle.

Dans Firefox 162.0 à 1 440 × 900, une tuile mesure **93,6 × 28,8 px**.
Le code fictif `WWWWWW`, sélectionné en clair et en sombre, mesure
81,7 px et reste centré. Les captures proviennent d’une base SQLite
isolée, avec des données et un secret temporaires.

- [Six caractères larges, clair](captures/mission-05-c5-2-b-finitions/pc-1440-statuts-6-caracteres-clair.png)
- [Six caractères larges, sombre](captures/mission-05-c5-2-b-finitions/pc-1440-statuts-6-caracteres-sombre.png)
- [Statut archivé sélectionné, clair](captures/mission-05-c5-2-b-finitions/pc-1440-statut-archive-clair.png)

### Règle de longueur et migration

Le modèle limite le code à **six caractères**. Le formulaire de
création et de modification reprend la longueur du champ et affiche
l’aide de saisie. Le service utilise la validation du modèle. La
syntaxe, l’unicité indépendante de la casse, le libellé de 100
caractères et la description gardent leurs règles.

La seule nouvelle migration, `0037_longueur_code_statut_disponibilite`,
est un `AlterField` Django standard. Le backend SQLite du projet
reconstruit la table et réinstalle les déclencheurs existants d’IND
et des disponibilités. Le test d’évolution 0036 → 0037 conserve
les PK, les déclarations, les références et les valeurs stockées,
y compris un exemple long issu de l’ancien schéma. Avec SQLite,
`varchar(6)` déclare le type de colonne. La limite est appliquée
par les formulaires et la validation du modèle.

Pour les bases neuves, seul le littéral du peuplement initial 0024
change de `INDISPO` vers `INDISP`. Cette modification du peuplement
ne s’exécute pas sur une base où 0024 a déjà été appliquée. Les jeux
de test et le générateur B4 utilisent des codes conformes, dont
`B4-ARC` pour l’archive fictive. Le régénérateur C0 reconnaît aussi
le schéma 0037 avec les mêmes contrôles de protection d’IND.

Avant l’activation locale, le responsable recodera manuellement les
éventuels codes de plus de six caractères dans sa base de recette.
Il peut les repérer sur une copie en lecture seule avec
`SELECT id, code FROM planning_statutdisponibilite WHERE length(code) > 6;`.
Il n’y a ni migration de données ni troncature automatique.

### Audit ciblé de la suppression

La suppression définitive existe déjà. Avec l’habilitation
`planning.administrer_statuts`, ouvrir **Configuration → Référentiels
→ Statuts de disponibilité**, repérer la fiche du statut, puis choisir
**Supprimer**. Le bouton apparaît pour un statut ordinaire sans
déclaration et dont le catalogue sait qu’il n’a jamais été utilisé,
qu’il soit actif ou archivé. Sur la page de confirmation, cocher
**Je confirme cette opération**, puis cliquer sur **Confirmer**.
Le POST transmet la version du statut et bénéficie du contrôle CSRF.
Le service relit la version et les protections et journalise la
suppression dans la même transaction.

- Un statut actuellement utilisé reste protégé. L’indicateur durable
  `deja_utilise` interdit aussi la suppression après retrait de sa
  dernière déclaration.
- Un historique indéterminé (`deja_utilise = NULL`) ne permet pas de
  conclure à l’absence d’usage. Le catalogue ne propose pas le bouton
  et la page directe oriente vers l’archivage. Un POST forgé est refusé
  par le service.
- IND n’affiche aucune action de suppression, d’archivage ou de
  réactivation. La vue directe refuse ces opérations, le service
  protège le statut et les déclencheurs SQLite couvrent les écritures
  SQL directes.
- L’administration technique Django conserve la consultation seule
  pour les statuts. Le code du parcours de suppression et celui de
  Django Admin sont inchangés.

**V02-UI-01** est inscrit dans la feuille de route et la passation.
Les onglets des référentiels suivent partiellement les conventions
graphiques harmonisées de diSPo. Ils font partie de la vérification et
de la finalisation transversales de la cohérence graphique de diSPo
avant la v0.2, sur PC et smartphone en clair et sombre.
[Jalon de finalisation](PASSATION_CODEX.md#jalon-obligatoire-avant-publication-de-la-v02)

### Vérifications des dernières finitions

| Vérification | Résultat |
| --- | --- |
| JavaScript complet (Node 22.23.4) | 57 réussis, aucun ignoré, aucun échec. |
| Django ciblé sur SQLite fichier | 94 recensés, 93 réussis, 1 ignoré, aucun échec, 8,321 s. Le test d’évolution 0036 → 0037 a vérifié la colonne, les FK, l’intégrité SQLite, les déclencheurs IND et le refus des chevauchements. |
| Django ciblé après la dernière retouche du sélecteur | 27 réussis, aucun ignoré, aucun échec, 1,450 s. |
| Django standard | 1 193 recensés, 1 154 réussis, 39 ignorés, aucun échec, 76,339 s. |
| `check`, `makemigrations --check --dry-run`, `collectstatic`, `git diff --check` et `git diff --cached --check` | Conformes. |
| Firefox | Dimensions identiques, centrage de `WWWWWW`, contour chaud, état d’archive et thèmes clair/sombre vérifiés. |

Le test de concurrence du référentiel ignoré sur fichier exige
le chemin `/data/test_concurrence.sqlite3`. En suite standard,
38 exclusions concernent les tests sur fichier ou leurs réglages
dédiés et 1 les diagnostics historiques suspendus. Les protections
et la migration ont été vérifiées sur un SQLite fichier temporaire.

HEAD `3237e73127b24820357acd01b6e19f27f2c7f196`, index vide.
Migration candidate 0037. Les captures antérieures, la maquette
et les trois éléments hors suivi préexistants conservent leurs
empreintes. L’instance de recette active, ses volumes, ses images
et Morbox sont restés intacts. À ce stade, la livraison attendait
son activation locale.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Correction finale · C52B-O08

Le responsable confirme la construction, la sauvegarde et l’activation
de la candidate locale, avec la migration 0037 appliquée. Les
4 261 disponibilités, les statuts et leurs couleurs sont conservés.
Le contrôle Django est conforme. La recette humaine générale est
favorable sous réserve de l’infobulle persistante sous Firefox,
principalement lorsque le pointeur descend de la dernière journée vers
le panneau. Le 11 décembre 2026, le responsable a confirmé sur
l’instance locale corrigée que l’infobulle disparaît dès que le
pointeur quitte le créneau. C52B-O08 est validée humainement.

### Cause reproduite et correction

Deux situations ont été reproduites sous Firefox 162.0 sur des données
fictives. Au-dessus du panneau, l’infobulle de la dernière ligne
interceptait le pointeur et son entrée annulait la fermeture différée.
Le hit-test à la coordonnée du panneau désignait l’infobulle. Dans un
second cas, après sélection puis nouveau survol, le créneau gardait le
focus. La condition de fermeture protégeait ce focus et laissait la
bulle affichée après la sortie du pointeur.

Dans l’éditeur PC, l’infobulle laisse désormais le pointeur atteindre
la surface qu’elle recouvre. Quitter le créneau ou entrer dans le
panneau ferme la bulle, y compris si le créneau garde le focus après
un clic. L’ouverture au focus clavier, le libellé accessible et la
fermeture par Échap restent disponibles. Un défilement ferme une
bulle de survol. Pour une bulle ouverte au focus clavier, son
placement suit le créneau tant qu’il reste dans la zone défilante.
La sélection et le départ de la page ferment la bulle de l’éditeur.
Hors de l’éditeur PC, le fonctionnement survolable existant est
conservé.

Le correctif concerne `app/planning/static/planning/js/frise_civile.js`,
`app/planning/static/planning/css/editeur_hebdomadaire.css` et le nouveau
test `app/planning/tests_js/frise_civile.test.js`. ROADMAP et la passation
consignent V02-REF-01 et le jalon d’audit obligatoire avant publication
de la v0.2.

### Vérifications

| Vérification | Résultat |
| --- | --- |
| Firefox 162.0 sur instance isolée | Reproduction avant correction, puis fermeture confirmée dans les deux cas. Entrée dans le panneau, focus clavier et Échap, changement de sélection, défilement, changement de semaine et retour contrôlés. Un nouveau survol après le retour affiche et referme normalement la bulle. |
| JavaScript complet | 60 réussis, dont 3 régressions C52B-O08. Aucun ignoré ni échec. |
| Django ciblé (`test_calendrier_personnel`, `test_semaine_personnelle`, `test_brouillon_http`) | 48 réussis, aucun ignoré ni échec, 1,818 s. |
| Django standard | 1 193 recensés, 1 154 réussis, 39 ignorés, aucun échec, 77,285 s. Les exclusions restent celles documentées aux dernières finitions. |
| `collectstatic`, `check`, `makemigrations --check --dry-run`, `git diff --check` et `git diff --cached --check` | Conformes. Schéma de référence 0037. |

Livraison au HEAD `3237e73127b24820357acd01b6e19f27f2c7f196`,
index vide. Les captures et les références locales précédentes sont
préservées. L’instance de recette active et Morbox sont restés intacts.
C5.2-B est terminé et attend son commit de clôture.

## Clôture documentaire du 11 décembre 2026

La recette humaine générale est favorable, sans réserve bloquante.
C5.2-C est le prochain chantier, à ouvrir sur demande explicite.
Les observations et exigences ci-dessous restent inscrites au suivi.

| Lot | Reprise |
| --- | --- |
| C5.2-C | Interactions et composition. Édition de la portion future des créneaux entamés (C52B-O03), métadonnées des journées retournées par le serveur (C52B-O05), références exactes et signal d’activité réservé aux interactions réelles. |
| C5.2-D | Enregistrement et cycle de vie. Confirmation explicite, UUID aléatoires et stables, conservation de la commande et consultation des reçus en cas de réponse inattendue ou de résultat incertain. |
| C5.3 | Synchronisation et rafraîchissement. Surveiller la contention SQLite `IMMEDIATE` (B03-O02) et préserver la distinction entre activité utilisateur et rafraîchissement automatique. |
| C5.4 | Intégration et recette. Vérifier notamment le changement de fuseau entre ouverture et confirmation (B03-O01). La synchronisation de la navigation reste un point de vérification humaine (C52B-O06). |

La clôture porte uniquement sur la documentation. Les résultats des
suites précédentes restent la référence. `git diff --check` est
conforme et l’index est vide.

### Fichiers à inclure dans le commit C5.2-B

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

L’inventaire contient 55 fichiers, dont 23 captures. Les trois éléments hors suivi présents au départ restent hors du commit.

#### Application, migrations et tests

- `app/planning/management/commands/regenerer_disponibilites_fictives.py`
- `app/planning/migrations/0024_statuts_disponibilite.py`
- `app/planning/migrations/0037_longueur_code_statut_disponibilite.py`
- `app/planning/models.py`
- `app/planning/recette/jeu_disponibilites.py`
- `app/planning/referentiels.py`
- `app/planning/static/planning/css/editeur_hebdomadaire.css`
- `app/planning/static/planning/js/calendrier_personnel.js`
- `app/planning/static/planning/js/editeur_hebdomadaire.mjs`
- `app/planning/static/planning/js/frise_civile.js`
- `app/planning/static/planning/js/mini_calendrier.js`
- `app/planning/templates/planning/_actions_editeur_hebdomadaire.html`
- `app/planning/templates/planning/_commandes_calendrier_personnel.html`
- `app/planning/templates/planning/_editeur_hebdomadaire.html`
- `app/planning/templates/planning/_reference_editeur_hebdomadaire.html`
- `app/planning/templates/planning/_segment_frise_civile.html`
- `app/planning/templates/planning/_semaine_personnelle.html`
- `app/planning/templates/planning/mes_disponibilites.html`
- `app/planning/test_calendrier_personnel.py`
- `app/planning/test_confirmation_brouillon.py`
- `app/planning/test_ecritures_disponibilites.py`
- `app/planning/test_recette_disponibilites.py`
- `app/planning/test_statut_systeme_ind.py`
- `app/planning/test_statuts_disponibilite.py`
- `app/planning/tests_js/editeur_hebdomadaire.test.mjs`
- `app/planning/tests_js/frise_civile.test.js`
- `app/planning/views.py`

#### Documentation

- `ROADMAP.md`
- `docs/LIVRAISON_MISSION_05_C5_2_B.md`
- `docs/PASSATION_CODEX.md`
- `docs/STATUTS_DISPONIBILITE.md`
- `docs/design/mission-04-sexies-b/CONVENTIONS.md`

#### Captures Firefox

- `docs/captures/mission-05-c5-2-b-correctif/mobile-390-semaine-clair.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1024-creneau-clair.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1024-panneau-clair.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1440-archive-clair.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1440-creneau-clair.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1440-creneau-sombre.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1440-heure-repetee-clair.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1440-jour-clair.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1440-passe-clair.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1920-palette-v3-clair.png`
- `docs/captures/mission-05-c5-2-b-correctif/pc-1920-palette-v3-sombre.png`
- `docs/captures/mission-05-c5-2-b-finitions/pc-1440-statut-archive-clair.png`
- `docs/captures/mission-05-c5-2-b-finitions/pc-1440-statuts-6-caracteres-clair.png`
- `docs/captures/mission-05-c5-2-b-finitions/pc-1440-statuts-6-caracteres-sombre.png`
- `docs/captures/mission-05-c5-2-b/mobile-390-semaine-clair.png`
- `docs/captures/mission-05-c5-2-b/pc-1024-creneau-clair.png`
- `docs/captures/mission-05-c5-2-b/pc-1440-actions-clair.png`
- `docs/captures/mission-05-c5-2-b/pc-1440-archive-clair.png`
- `docs/captures/mission-05-c5-2-b/pc-1440-creneau-clair.png`
- `docs/captures/mission-05-c5-2-b/pc-1440-creneau-sombre.png`
- `docs/captures/mission-05-c5-2-b/pc-1440-heure-repetee-clair.png`
- `docs/captures/mission-05-c5-2-b/pc-1440-jour-clair.png`
- `docs/captures/mission-05-c5-2-b/pc-1440-passe-clair.png`
