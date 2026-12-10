# Mission 05 · C2 · Calendrier hebdomadaire personnel sur ordinateur

Le responsable valide la recette humaine finale de C2 et des
correctifs R01 à R10. Les dernières captures confirment la conformité
de la surbrillance, de la grille des années et du positionnement
du bouton du mini-calendrier. La clôture est prête pour commit.

Après R01 à R05, huit scénarios sur neuf avaient été validés,
sans anomalie fonctionnelle. H07 avait été testé en partie.
La zone de l’heure répétée du 25 octobre 2026 avait été jugée
satisfaisante. La validation humaine complète des représentations
aux passages à l’heure d’été et à l’heure d’hiver est reportée à C6.

La réalisation part de
`235a145e8a9787b2b00098972487f9e92b55a7db` sur
`fonctionnalite/profils-agents`, 19 commits devant la référence locale
d’origin. L’inspection en lecture seule du conteneur web a confirmé
l’image locale C1 et le montage de `dispo-local-recette-c0` sur `/data`.
La recette de développement a utilisé des conteneurs temporaires sans
réseau et sans montage des volumes de l’instance active. Le cahier
`mission5.txt` conserve son empreinte de référence.
[Rapport C1](LIVRAISON_MISSION_05_C1.md)

## Arbitrages appliqués

| Décision | Réalisation |
| --- | --- |
| C2-01 · Hauteur adaptative (B) | Les sept lignes se partagent la hauteur utile après les commandes et la réserve du bouton `+`. La hauteur minimale des repères laisse la page défiler si nécessaire. La largeur suit la navigation latérale. |
| C2-02 · Libellés adaptatifs (C) | Mesure de la largeur réelle du créneau et du texte rendu. Affichage du code et des heures à la minute, du code seul ou du rectangle sans texte. L’infobulle et le libellé accessible fournissent le détail complet au survol et au focus clavier. Le texte noir ou blanc est choisi selon le contraste mesuré sur la couleur configurée. |
| C2-03 · Repères chronologiques (B) | Jour actuel teinté et signalé dans le repère, ancre identifiée séparément, week-end discret et environnement du passé atténué. Les couleurs de statut restent identiques. Une journée interdite porte un message distinct. |
| C2-04 · Axe et graduations (C) | Axe civil commun 00:00–24:00. Traits horaires, demi-heures et quarts d’heure hiérarchisés. Les libellés s’espacent progressivement à 2 h ou 4 h selon la largeur de la grille. |
| C2-05 · Contigus (B) | Trait fin à la frontière exacte de deux créneaux contigus sur le même niveau. La largeur temporelle et le PK C1 sont conservés, y compris pour un créneau d’une minute. |
| C2-06 · Commandes (B) | Barre compacte avec Aujourd’hui, précédent/suivant, période ISO, saut de date, cible et représentation. Légende et copie existante sur la deuxième ligne. Un seul bouton circulaire `+` dans une bande dégagée des créneaux, avec accès au formulaire existant. |
| C2-07 · Sélecteur | Combobox filtrable avec noms et matricules en clair pour les seules cibles actives accessibles au gestionnaire. Recherche locale sans distinction de casse ou d’accents, matricules sous forme de chaînes. Liste complète au clic, flèches et Entrée, fermeture par Échap, perte du focus ou clic extérieur. Le formulaire de secours propose la même liste sans JavaScript. Le contexte d’autrui indique gestion ou consultation et offre un retour à soi où il existe. |
| C2-08 · Changements d’heure (A) | Axe civil fixe. L’heure inexistante forme une bande hachurée distincte sur 23 h. Les deux occurrences de l’heure répétée sont disposées sur deux niveaux explicites sur 25 h, dans l’ordre UTC. L’infobulle précise les occurrences, offsets et horaires de la portion et du segment. |

La légende reprend les seuls statuts présents sur la période autorisée,
dans l’ordre configuré, avec leurs propriétés et la mention d’archive.
Le panneau complet explicite le statut mobilisable, le statut non
mobilisable, l’absence de déclaration, l’interdiction de consultation
et l’heure inexistante lorsqu’elle s’applique.

## Correctifs C2-R01 à C2-R05

| Correctif | Réalisation |
| --- | --- |
| C2-R01 · Fond | Fond uni avec graduations sur les périodes non renseignées. Les hachures signalent l’heure inexistante ou une autre particularité temporelle. Le jour actuel, le passé, les week-ends et le refus de consultation gardent des repères distincts. |
| C2-R02 · Centrage | Code accentué au-dessus des horaires, centré dans le rectangle. Selon la largeur et la hauteur mesurées, le rendu passe sur une seule ligne, au code seul ou au rectangle coloré. Le détail reste accessible au survol et au focus clavier. |
| C2-R03 · Lisibilité | Taille Inter légèrement augmentée pour les codes, les horaires, l’axe et les repères des jours. Les commandes gardent leur densité et le contraste du texte reste calculé selon la couleur du statut. |
| C2-R04 · Rectangles | Les rectangles ordinaires occupent 52 % de la hauteur utile de leur piste, contre 66 % lors de la première recette. Les deux niveaux de l’heure répétée sont également allégés. Les sept lignes se répartissent toujours la hauteur utile. Les positions, largeurs et frontières temporelles sont conservées. |
| C2-R05 · Vues proposées | Semaine par défaut et Mois sur ordinateur. Jour par défaut, Semaine et Mois sur smartphone. Une URL Jour ou l’agrandissement de la fenêtre depuis Jour bascule sur la semaine de la date sélectionnée. |

Le navigateur utilise le point de bascule responsive du calendrier.
Django prépare le lien de semaine avec la date et l’agent déjà
autorisés. Le navigateur remplace l’adresse Jour une seule fois
lorsque le grand format s’applique. La nouvelle lecture passe par
les contrôles serveur habituels. Le retour depuis un formulaire
Jour suit le même chemin. Sans JavaScript, l’URL Jour sur ordinateur
affiche un lien vers la semaine correspondante. Le contrat journalier
C1 continue de servir la vue Jour sur smartphone.

## Correctifs C2-R06 et C2-R07

**R06.** Le mini-calendrier s’ouvre par défaut dans un panneau de
240 px à droite lorsque la zone de contenu atteint 65 rem. L’icône
calendrier replie ou rouvre le panneau. Le choix reste mémorisé sur
l’appareil. Sur une zone plus étroite, l’icône ouvre directement le
mini-calendrier à la demande, sans prendre de largeur à la frise.
La sélection d’une date ferme ce panneau à la demande et ouvre la
période correspondante.

La grille commence le lundi. Elle signale la semaine affichée,
aujourd’hui et la date sélectionnée. Les flèches et le saut à un
mois ou une année éloignée parcourent la grille sans déplacer le
calendrier principal. Le choix d’un jour suit un lien GET en
conservant la vue et l’agent. Au retour de la navigation principale,
le mini-calendrier se recale sur la nouvelle ancre. Les flèches du
clavier parcourent les jours, Début et Fin rejoignent les bornes de
la semaine et Échap ferme l’affichage à la demande. Le champ de date
natif reste disponible sans JavaScript.

Le composant commun reçoit les dates civiles de repère et un
formulaire GET de destination. Il ne consulte aucune disponibilité.
Le serveur continue à revalider la cible et la portée de lecture.
La seule donnée mémorisée localement par le composant est l’état
du panneau latéral.

**R07.** Sur smartphone, le bouton d’agent ouvre la liste complète
et laisse le focus hors du champ de recherche. L’utilisateur peut
sélectionner un agent dans la liste ou toucher le champ pour afficher
le clavier. La sélection ferme la liste et conserve le contexte.
Sur ordinateur, le champ garde le focus direct.

## Correctifs C2-R08 à C2-R10

- **R08 · Mini-calendrier.** Le libellé de l’année ouvre une grille
  de douze années sur trois colonnes et quatre lignes. Les flèches
  parcourent les groupes et l’année sélectionnée est mise en évidence.
  Choisir une année ouvre directement les douze mois, puis choisir un
  mois ouvre les jours. Seul le choix d’un jour change la période
  principale, en conservant la vue et l’agent.
- **R09 · Commande du panneau.** En grand format, le mini-calendrier
  occupe un panneau permanent à droite, ouvert par défaut. La
  commande est alignée au-dessus du panneau et présente uniquement
  l’icône calendrier. L’infobulle, le libellé accessible et l’état
  ouvert ou replié suivent le panneau. Le repli
  volontaire conserve la préférence R06. En petit format, l’icône
  continue d’ouvrir la grille à la demande depuis les commandes
  temporelles.
- **R10 · Date sélectionnée.** En semaine, la ligne entière reçoit
  le rouge atténué de diSPo et un contour d’accent dans les deux thèmes,
  avec un repère distinct pour aujourd’hui.
  Les créneaux gardent leurs couleurs et les zones non renseignées
  leurs graduations. Dans le bandeau mobile, le fond rouge et le
  texte blanc identifient le jour actif en clair et sombre.

### Vérification ciblée R08 à R10

La recette humaine finale a validé la grille d’années, le bouton
à droite du mini-calendrier et la surbrillance rouge de la ligne.

**Contrôles finaux.** 24 tests Django ciblés et 7 tests JavaScript
réussis. Firefox a vérifié la grille 3 × 4, les sauts de douze ans,
la sélection directe année, mois puis jour et la conservation de
l’agent et de la vue. L’icône donne le nom et l’état du panneau.
L’accent rouge de la ligne sélectionnée a été vérifié en clair et
sombre, avec aujourd’hui affiché sur une autre ligne. Le repli et
les parcours mobiles R06 et R07 sont également passés dans Firefox.

- Sur ordinateur, parcourir deux groupes d’années avec les flèches,
  choisir une année, un mois puis un jour.
  Vérifier que la semaine principale change au choix du jour et que
  toute sa ligne est surlignée, distinctement d’aujourd’hui.
- Replier puis rouvrir le mini-calendrier depuis la commande au-dessus
  du panneau. Sur un petit écran, retrouver l’accès par l’icône.
- Sur smartphone, vérifier le jour actif en clair et sombre et ouvrir
  le sélecteur d’agent. La recherche doit rester sans focus jusqu’à
  l’appui dans son champ.

[Semaine en clair](captures/mission-05-c2/semaine-selection-1440-clair.png) ·
[Semaine en sombre](captures/mission-05-c2/semaine-selection-1440-sombre.png) ·
[Choix de l’année en clair](captures/mission-05-c2/choix-annees-1440-clair.png) ·
[Choix de l’année en sombre](captures/mission-05-c2/choix-annees-1440-sombre.png) ·
[Bandeau mobile](captures/mission-05-c2/bandeau-jour-390-sombre.png)

### Évolution des calendriers

Le mini-calendrier pourra servir à consulter ou à créer un événement
du centre à une date choisie. La semaine personnelle sépare déjà
les repères horaires et la couche graphique des disponibilités.
Les calendriers personnels et collectifs pourront partager l’axe
civil entre plusieurs couches ou niveaux. Chaque couche pourra
associer ses propres actions à ses éléments. Les événements
(manœuvres, réunions, formations et autres activités) pourront
chevaucher des disponibilités et d’autres événements.
Leur présence ne modifie ni ne remplace automatiquement une
disponibilité. L’interdiction de chevauchement entre disponibilités
reste applicable. L’intégration graphique et les règles fonctionnelles
des événements seront définies dans un chantier ultérieur.

## Contrats, calcul graphique et limites

Le serveur appelle une fois la projection bornée C1. Il dérive la frise
de ces seules portions, puis reprend les liens d’édition déjà contrôlés
et leur contexte `ancre`, `vue`, `agent` et `jour`. Une déclaration
multijour peut partager le même PK sur plusieurs lignes. Les horaires
originaux ne sont transmis que selon la règle C1. Le sélecteur conserve
les paramètres `date` et `vue`. Une URL directe et le formulaire
continuent de revalider la cible et les droits. Les données restent
en mémoire de page. [Contrats C1](LIVRAISON_MISSION_05_C1.md#contrat-réutilisable)

`frise_civile.py` est une projection de présentation. À partir des
bornes et transitions C1, elle construit des bandes à offset constant.
Pour chaque intersection avec une portion UTC semi-ouverte, le début
civil est la différence avec minuit local, dans la bande concernée.
La fin graphique est ce début augmenté de la durée UTC réelle de
l’intersection. La position et la largeur sont les valeurs civiles
divisées par 86 400 secondes. Les instants exacts du segment sont
conservés. Le détail de la portion emploie les bornes C1, avec leurs
occurrences et offsets.

En automne, avec une transition à l’instant UTC **T** et une répétition
de durée **δ**, le niveau haut couvre **[T − δ, T)** et le niveau bas
**[T, T + δ)**. À une même abscisse, le niveau identifie donc le bon
intervalle UTC. En dehors de la répétition, un seul niveau est
nécessaire. En été, l’intervalle civil absent est déduit du saut
positif et ne contient aucun segment. C5 devra inverser ce mapping
avec l’occurrence et les transitions C1, puis passer par les
validations serveur B1/B2/B3.

Les bascules Europe/Paris sont couvertes. Un saut non entier et un
saut à l’ouverture du jour ont aussi été testés. Pour les autres
fuseaux, la frise affiche le détail textuel lorsque la projection C1
signale plusieurs transitions ou que l’axe ne peut contenir leurs
bandes ou frontières. Les historiques rares avec plusieurs bascules
intrajournalières de même offset initial et final restent soumis à
la limite du détecteur C1, qui compare les offsets aux bornes.

La semaine sur ordinateur est rendue en HTML, avec ses heures
accessibles sans bibliothèque graphique. Le JavaScript de frise
mesure les textes et présente les infobulles. FullCalendar rend
Mois et les vues Jour et Semaine sur petit écran. Pour Jour et
Semaine, la bibliothèque se charge au petit format. Le précédent paramètre de
recherche serveur du sélecteur transitoire a été remplacé par le filtre
intégré. Le tri d’annuaire et les contrôles d’autorisation demeurent
côté serveur.

Le bouton `+` de la semaine utilise l’ancre C1. Le formulaire
transitoire propose l’heure actuelle sur aujourd’hui, 00:00 sur une
date future et aujourd’hui à l’heure actuelle avec un message sur une
date passée. La fin et le statut restent vides. Les clics sur les
créneaux autorisés réutilisent l’édition de portion. La sélection sur
une zone libre, le choix graphique d’une occurrence, la suppression
collective et l’actualisation relèvent des futurs lots. Le formulaire
transitoire conserve les règles B1 pour une nouvelle borne ambiguë.

## Décisions validées pour C3 et C4

### C3 · Vue Jour et Semaine sur smartphone

Dans la grille des jours du mini-calendrier, regrouper le mois et
l’année dans un seul bouton. Ce bouton ouvrira la grille des mois.
Son en-tête affichera l’année et donnera accès à la grille des années.

La première recette sur smartphone physique a relevé des commandes
trop hautes, un sélecteur qui utilise mal la largeur, des répétitions de
titres et de dates, une frise qui commence trop bas, des dates
hebdomadaires serrées et une vue Jour qui ne se positionne pas
initialement près de l’heure actuelle. Ces observations seront
traitées lors de la réalisation et de la recette C3.

La recette R10 valide le contraste du jour actif. Lors de la
reconstruction du bandeau en C3, revoir la taille et la typographie
Inter des jours, garantir leur alignement vertical indépendamment des
disponibilités et réserver la même hauteur aux indicateurs de chaque
jour. Les mini-frises proportionnelles remplaceront alors les points.

- Jour vertical par défaut. Semaine verticale à sept colonnes et un
  axe commun. L’appui sur une journée ouvre directement la vue Jour.
- Deux densités prédéfinies dans les deux vues. Le mode compact affiche
  autant que possible la journée entière. Le mode détaillé montre
  environ douze heures avec défilement. Le pincement passe au compact
  et l’écartement au détaillé. Les préférences sont locales, conservées
  entre sessions et indépendantes. Au premier affichage, Jour est
  détaillé et Semaine est compacte.
- Conserver date, agent et proportions. Éviter les actions sur
  créneau pendant le geste. Prévoir une alternative accessible discrète,
  préserver le zoom du navigateur, notamment hors frise, et éprouver
  le geste et la densité détaillée hebdomadaire sur smartphone physique.
- En vue Jour, le bandeau utilise des mini-frises proportionnelles
  avec périodes déclarées et non renseignées. Étendre la projection
  C1 aux seules données utiles des jours voisins, sans détails de
  créneaux superflus ni élargissement de la portée de lecture.
- Jour, Semaine et Mois directement accessibles, navigation temporelle
  compacte, commandes secondaires dans un menu, bouton flottant et
  navigation inférieure permanente. Sélecteur habilité sur une ligne
  sous l’en-tête. Le sélecteur porte lui-même le contexte orange
  explicite d’autrui, son retour à soi et la visibilité au défilement.

### C4 · Vue Mois sur ordinateur et smartphone

- Grille civile de sept colonnes en semaines. Mini-frise horizontale
  partagée avec le bandeau C3, à proportions et statuts configurés,
  identifiant jours vides, partiels et entièrement renseignés et
  distinguant silence et indisponibilité déclarée.
- Navigation par mois avec date ancre et sélecteur communs. Un appui
  ouvre directement Jour sur smartphone. Sur ordinateur, il ouvre
  directement Semaine avec le jour identifiable. Le retour en Mois
  retrouve le mois de l’ancre. La modification graphique complexe
  relève des vues détaillées.

C3, C4 et la mission 06 peuvent réutiliser la projection civile et ses
segments de présentation, le sélecteur et les repères visuels. C3
adaptera l’orientation et le bandeau. C4 réutilisera la miniature et
les limites de lecture de C1. Lors du chantier C5, l’activité réelle
et les rafraîchissements automatiques restent distincts pour le
renouvellement des sessions O02.

## Vérifications de la première livraison

Les suites Django ont utilisé l’image C1 avec les sources C2 sous
Python 3.14.11, Django 5.2.19 et SQLite 3.46.1. La première archive de
recette globale omettait `superviser_web.py`. Les suites complètes ont
été relancées avec ce module. Le test C1 du sélecteur attend désormais
la liste complète pour le délégué, conformément à C2-07. Il couvre
toujours l’exclusion des comptes inactifs et le retrait des droits.

| Vérification | Résultat |
| --- | --- |
| Django standard | 1 114 recensés, 1 077 réussis, 37 ignorés, aucun échec, 91,081 s. |
| Django SQLite fichier, `config.settings_concurrence` | 1 114 recensés, 1 113 réussis, 1 ignoré, aucun échec, 114,446 s. |
| Django ciblé C1/C2, après l’ajout de l’identification de la cible dans la liste ouverte | 22 réussis, aucun ignoré ni échec, 0,489 s. |
| JavaScript, Node.js 22.23.4 | 35 réussis, aucun ignoré ni échec. |
| Contrôles Django et collecte statique | `check` conforme. `makemigrations --check --dry-run` sans changement. 184 fichiers collectés et 552 post-traités. |

Firefox 162.0 a vérifié huit configurations à 1 440 × 900,
1 920 × 1 080, 1 366 × 768 et 1 280 × 720, en clair et sombre,
avec la barre latérale ouverte ou repliée. Les sept lignes étaient
visibles sans défilement horizontal global. À 1 440 × 900, la
grille occupait 1 182 px avec le menu ouvert et 1 344 px une fois
replié. Un créneau d’une minute apparaissait sur environ 0,68 px
sur la semaine testée à menu ouvert, et un créneau de cinq minutes
sur environ 3,45 px. Les libellés de ces créneaux restaient dans
leur détail au clavier. Le bouton `+` restait dans la bande
située sous la grille.

Les vérifications incluent le focus et la fermeture du détail,
la recherche composée du sélecteur et ses options au clavier,
la séparation des contigus, les créneaux multijours, les profils
personnel et délégué, la consultation historique seule, la protection des
périodes non autorisées et les deux changements d’heure Europe/Paris.
Les rendus transitoires Jour, Semaine et Mois ont été vérifiés à
390 × 844 et Mois aussi sur ordinateur. Firefox a confirmé l’absence
de chargement FullCalendar pour la semaine sur ordinateur.

## Vérifications des correctifs

R01 à R04 relèvent du rendu. R05 touche le choix de représentation
et le retour vers le calendrier. Les suites ciblées couvrent les
contrats C1, la projection C2, les habilitations, les opérations
existantes et les confirmations depuis Jour et Mois. Firefox
vérifie la présentation et la transition effective du navigateur.
Ce périmètre couvre les chemins modifiés. Les deux suites exhaustives
de la première livraison n’ont pas été relancées.

| Vérification | Résultat |
| --- | --- |
| Django standard ciblé | 51 réussis, aucun échec ni ignoré, 4,135 s. |
| Django ciblé sur fichier SQLite | 51 réussis, aucun échec ni ignoré, 4,134 s. |
| JavaScript | 37 réussis, aucun échec ni ignoré. |
| Django et fichiers statiques | `check` conforme. `makemigrations --check --dry-run` sans changement. 184 fichiers collectés et 552 post-traités. |
| Git | `git diff --check` et `git diff --cached --check` conformes. HEAD et empreinte de `mission5.txt` vérifiés. |

Firefox 162.0 a repris les huit configurations d’ordinateur de la
première livraison, sur les quatre dimensions et dans les deux
thèmes. Les contrôles ont vérifié le fond uni avec graduations,
le centrage sur une et deux lignes, les créneaux d’une et cinq minutes,
les contigus, les journées de 23 h et 25 h et les périodes interdites.
Les trois représentations restent accessibles à 390 × 844. Les
deux modes d’arrivée sur Jour au grand format mènent à la même
semaine, avec une seule navigation pour chacun. Les captures
ci-dessous montrent l’état après correctifs.

### Captures et recette humaine

| Capture sur données fictives | Points à vérifier |
| --- | --- |
| [Semaine chargée, 1 440 × 900 clair](captures/mission-05-c2/semaine-1440-clair.png) | Jour actuel distinct de l’ancre, contigus, très petits créneaux, plages multijours et statuts variés. |
| [Gestion d’autrui, 1 440 × 900 sombre](captures/mission-05-c2/gestion-1440-sombre.png) | Cible explicite, accès historique limité, menu latéral replié. |
| [Sélecteur ouvert, 1 440 × 900 sombre](captures/mission-05-c2/selecteur-1440-sombre.png) | Recherche, option active et identification de la cible affichée. |
| [Passage à l’heure d’hiver, 1 920 × 1 080 sombre](captures/mission-05-c2/automne-1920-sombre.png) | 25 h et deux niveaux sur l’heure répétée. |
| [Passage à l’heure d’été, 1 366 × 768 clair](captures/mission-05-c2/printemps-1366-clair.png) | 23 h, heure inexistante et créneau traversant la transition. |
| [Historique seul, 1 366 × 768 sombre](captures/mission-05-c2/historique-1366-sombre.png) | Consultation d’autrui sans sélecteur ni commande d’écriture. |
| [Semaine vide, 1 280 × 720 clair](captures/mission-05-c2/vide-1280-clair.png) | Sept jours visibles et périodes non renseignées. |

## Recette ciblée R06 et R07

Les tests ciblent la lecture bornée, la navigation et le contexte
C1/C2, les habilitations, les opérations et les retours existants.
Firefox vérifie le panneau, la navigation et le focus. Les suites
exhaustives restent celles de la première livraison.

| Vérification | Résultat |
| --- | --- |
| Django standard ciblé sur image C1 isolée | 52 réussis en 4,253 s, aucun ignoré ni échec. |
| Django ciblé sur fichier SQLite | 52 réussis en 4,266 s, aucun ignoré ni échec. |
| JavaScript | 38 réussis, aucun ignoré ni échec. |
| Django et fichiers statiques | `check` conforme. `makemigrations --check --dry-run` sans changement. 186 fichiers collectés et 558 post-traités. |

Firefox 162.0 a vérifié les formats 1 440 × 900, 1 366 × 768,
1 280 × 720 et 390 × 844. À 1 440 px, le panneau de 240 px replié
rend 248 px à la grille, espacement compris. La préférence est
retrouvée à la page suivante. Les contrôles couvrent décembre vers
janvier, le saut à février 2028 et la sélection du 29 février, les
repères Aujourd’hui, date sélectionnée et semaine, la synchronisation
avec la navigation principale, le choix direct sur mobile et la
conservation du contexte. Dans le sélecteur d’agent, Firefox vérifie
le focus sur le bouton au premier appui et l’entrée en recherche
uniquement lorsqu’on donne le focus au champ.

- [Panneau clair, semaine et repères](captures/mission-05-c2/mini-calendrier-1440-clair.png)
- [Panneau sombre et gestion d’autrui](captures/mission-05-c2/mini-calendrier-autrui-1440-sombre.png)
- [Mini-calendrier ouvert sur smartphone](captures/mission-05-c2/mini-calendrier-390-sombre.png)
- [Liste d’agents ouverte, focus sur le bouton](captures/mission-05-c2/selecteur-sans-clavier-390-sombre.png)

Après vérification du volume réellement monté sur `/data` du
conteneur local, le responsable peut construire et activer la recette
en une commande, depuis la racine du dépôt. Les tests de développement
utilisent des conteneurs temporaires sans réseau ni montage du volume
actif.

```bash
docker compose -p dispo-local up -d --no-deps --build web
```

La recette ciblée portait sur le panneau, sa mémorisation, le saut
de mois et le maintien de la cible après sélection d’une date. Sur
smartphone, elle visait le mini-calendrier à la demande, la sélection
directe d’un agent et l’ouverture volontaire du clavier dans la
recherche. Les correctifs R06 et R07 sont validés avec le lot C2.
L’ouverture de C3 attend l’accord du responsable.

## Fichiers

- Projection et raccordement · `app/planning/frise_civile.py` et `views.py`.
- Templates · `mes_disponibilites.html`, `formulaire_disponibilite.html`,
  `_commandes_calendrier_personnel.html`, `_selecteur_agent_calendrier.html`,
  `_semaine_personnelle.html`, `_segment_frise_civile.html` et
  `_legende_semaine_personnelle.html`.
- Styles et scripts · `calendrier_personnel.css`, `calendrier_personnel.js`,
  `frise_civile.js`, `selecteur_agent_calendrier.js`,
  `mini_calendrier.css` et `mini_calendrier.js`.
- Composant commun · `templates/planning/composants/mini_calendrier.html`.
- Tests · `test_semaine_personnelle.py`, adaptation de
  `test_calendrier_personnel.py` au nouveau sélecteur et au repli Jour,
  `tests_js/selecteur_agent_calendrier.test.js` et
  `tests_js/calendrier_personnel.test.js`.
- Documentation · ce rapport et ses captures, la feuille de route,
  la passation et les conventions ergonomiques et opérationnelles.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
