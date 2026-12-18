# C6.2-B · Comparaison interactive des frises PC

L’espace **01 · Frises et calendriers PC** compare la semaine personnelle
dans l’application actuelle, B08 et la proposition C6. Les trois rendus
sont des pages statiques et partagent les mêmes créneaux fictifs à
l’ouverture d’un scénario. Le responsable retient la proposition C6 selon
les arbitrages G1 à G5 et G11. Les réglages de comparaison restent
modifiables dans la galerie.
[Décisions sur les frises PC](../../audits/mission-05-c6/ARBITRAGES.md#décisions-sur-les-frises-pc)

## Rendus et fidélité

Les comparaisons chiffrées ci-dessous datent de la validation de C6.2.
Le rendu « Application actuelle » charge les feuilles applicatives
courantes. Les captures applicatives prises de part et d’autre de
l’intégration sont consignées dans le
[rapport C6.4a](../../LIVRAISON_MISSION_05_C6_4A.md).

| Rendu | Référence chargée | Adaptations de la maquette |
|---|---|---|
| Application actuelle | Styles du thème, de la navigation, du calendrier personnel et de l’éditeur. Gabarits et classes de semaine PC repris. Script original `frise_civile.js` pour l’ajustement des libellés et les infobulles. | En-tête et menu témoins. Commandes de calendrier figurées, mini-calendrier replié. Panneau et barre d’actions reconstitués. Le moteur de C5, ses requêtes et ses brouillons ne sont pas chargés. |
| B08 | Feuille `galerie.css`, police locale, structure `.personal-week`, `.personal-row`, `.frise` et `.creneau`. Axe de 21 px et piste ordinaire de 52 px avec créneau de 42 px et arrondi de 4 px. | Encombrement des commandes reproduit sans navigation de calendrier. Les annotations de conflit, de provisoire et les repères 23 h / 25 h sont des ajouts de démonstration. La sélection, le trait d’heure actuelle et le panneau C5 restent propres aux deux autres rendus. |
| Proposition C6 | Structure et script de libellés du calendrier actuel. Feuille `frises.css` pour les variations graphiques. | Légende et bouton Légende supprimés selon G8 depuis C6.2-C. Référence validée à 52/42 px, marge minimale de 5 px, arrondi de 4 px, fond uni, grille C5 à deux niveaux et dates au format intermédiaire sur 100 px. Le jour courant porte deux repères rouges et la journée sélectionnée un cadre orange. Poignées, repère de clic, provisoire, conflit, panneau et barre d’actions restent visibles dans les scénarios d’édition. |

Le rendu actuel conserve le calcul CSS du calendrier en lecture
(`min(46 %, 42 px)` pour les créneaux ordinaires) et de C5 en édition
(`min(28 px, 66 %)`, avec une hauteur de ligne adaptative de 44,8 à
56,8 px). Les barres et le menu latéral témoins donnent une largeur et
une hauteur de travail proches des écrans d’origine. La maquette ne
reproduit pas les en-têtes dynamiques, les sélecteurs complets ni les
permissions d’une instance. Les comparaisons portent sur la frise et
l’encombrement du panneau dans ce cadre statique. La conception des
commandes et de la navigation relève de l’espace suivant.
[Styles de la semaine](../../../app/planning/static/planning/css/calendrier_personnel.css) ·
[Styles de C5](../../../app/planning/static/planning/css/editeur_hebdomadaire.css) ·
[Styles de B08](../mission-04-sexies-b/galerie.css)

## Scénarios fictifs

| Scénario | Contenu |
|---|---|
| Lecture seule | Semaine du 14 au 20 décembre 2026. Lundi vide, mardi complet, plusieurs créneaux partiels, courts, longs et contigus, ainsi que des périodes IND. Horloge fictive mercredi à 10:37. |
| Édition C5 | Même semaine, avec la sélection du jeudi et un créneau disponible déjà sélectionné. |
| Modifications provisoires | Le créneau du jeudi se termine à 17:15 au lieu de 16:30 et porte la bordure en tirets. |
| Conflit de synchronisation | Vendredi signalé en conflit. Le panneau indique l’état simulé. |
| Passage à l’heure d’été | Semaine du 23 au 29 mars 2026. Le dimanche de 23 h a une zone inexistante entre 02:00 et 03:00. Un même créneau de 60 minutes réelles est dessiné en deux parties de part et d’autre du saut. |
| Passage à l’heure d’hiver | Semaine du 19 au 25 octobre 2026. Le dimanche de 25 h présente deux niveaux sur 02:00–03:00. Deux créneaux de même heure civile occupent les deux occurrences distinctes, UTC+02 et UTC+01. |

Les deux dimanches utilisent des bornes UTC explicites pour Europe/Paris.
Leur géométrie est projetée sur un axe civil commun à sept jours, de
00:00 à 24:00. À l’automne, la proposition prévoit une hauteur minimale
pour les deux niveaux au-delà de la hauteur ordinaire, selon l’épaisseur
et les marges choisies. IND conserve son aplat et son libellé. Dans la
proposition, le fond de référence est uni. Si l’option comparative de
hachures est activée, elles couvrent uniquement les intervalles libres
hors de la zone de changement d’heure.

Dans Application actuelle et Proposition C6, cliquer ou naviguer au
clavier vers un créneau pour lire ses horaires et le sélectionner. Un
clic en zone libre place un repère à la minute dans la piste. Ce repère
distingue les deux occurrences à l’automne et ne s’affiche pas dans
l’heure inexistante au printemps. Les jours ordinaires permettent de
modifier le créneau fictif sélectionné en glissant ses poignées ou sa zone
centrale, ou en utilisant les champs Début et Fin, les curseurs et les
tuiles de statut. Les créneaux à cheval sur
une transition sont consultables ici avec leurs détails d’occurrence.
Les boutons d’enregistrement, d’ajout et d’annulation métier sont
figurés. **Réinitialiser l’essai** rétablit le scénario initial. Les
modifications de la frise restent en mémoire dans le rendu concerné et
sont réinitialisées si ce rendu est rechargé.

## Réglages et décisions

Ouvrir **Réglages et avis par arbitrage**, avec **Proposition C6** dans
l’un des deux cadres. Les valeurs sont modifiables indépendamment et
s’appliquent immédiatement à ce cadre. Elles restent mémorisées après
actualisation, de même que le scénario, les dimensions et les préférences
provisoires. L’export Markdown liste les valeurs et la préférence de
chaque arbitrage avec le scénario, le thème et le format sélectionnés.
Il rappelle séparément la préférence validée pour la proposition C6,
consignée dans le registre après l’export provisoire qui indiquait
« Application actuelle ».

| Arbitrage | Commandes disponibles |
|---|---|
| G1 · Proportions | Hauteur fixe ou adaptative, référence de ligne 44–112 px, épaisseur 20–64 px, marge verticale minimale 0–16 px et arrondi 0–12 px. Préréglages B08 (52/42), lecture actuelle (adaptative, plafond 42 px) et C5 à 900 px (51/28). Les deux derniers sont des points de départ pour la proposition. Les formules exactes restent dans le rendu Application actuelle. |
| G2 · Fond | Uni, teinté, ou teinté avec hachures discrètes dans les intervalles non déclarés. |
| G3 · Quadrillage | Horaire B08, deux niveaux C5 ou quatre niveaux de la lecture actuelle. |
| G4 · Jour courant | Réglage validé avec barre rouge au début de la ligne, trait rouge à l’heure actuelle et fond ordinaire. Les variantes libellé seul, libellé avec trait et ligne teintée avec trait restent disponibles pour comparaison. |
| G5 · Jours | Format court 90 px, intermédiaire 100 px, ou format actuel sur deux lignes à 100/104 px selon le mode. Les mentions de transition peuvent prendre plusieurs lignes. |
| G11 · Sélection | La sélection de la journée se voit seulement par un cadre complet, orange dans le réglage validé. Le libellé, la ligne, la piste et les créneaux conservent leurs couleurs ordinaires. Les deux repères de G4 restent visibles si le jour courant est sélectionné. Les contours rouge et neutre restent disponibles pour comparaison et le focus bleu garde un contour propre. |

**Restaurer les réglages C6 validés** réapplique la proposition retenue,+y compris dans un navigateur qui a mémorisé une combinaison d’essai.
**Réinitialiser la galerie** efface aussi les préférences
provisoires et restaure le scénario et les dimensions de départ. Le
choix de la galerie reste provisoire jusqu’à validation par le
responsable.

## Application de G8

Depuis C6.2-C, la proposition C6 ne comporte plus de légende ni de bouton
Légende, sans accès de substitution. Les libellés des créneaux et le détail
des créneaux courts au survol ou au focus restent disponibles. Les rendus
Application actuelle et B08 gardent leur légende. Un instantané avant et
après a été comparé dans Firefox. Il couvre 144 rendus : 3 rendus × 6
scénarios × 2 thèmes × 4 formats. Les rendus actuel et B08 sont
identiques. La proposition ne diffère que par la ligne de légende retirée.
L’axe reste à 21 px, la carte garde sa hauteur et remonte de 32 px.
[Commandes et navigation PC](COMMANDES_NAVIGATION.md)

## Correction du cadre de sélection

**C6.2-B-O01.** Le contour hérité de `.frise-selectionnee` était un
`outline` de 1 px avec un retrait intérieur de `-1px`. La piste
positionnée et ses couches graphiques recouvraient ce contour sur la
partie horaire. Dans Firefox sur fond teinté, aucune des deux lignes
horizontales orange n’était visible sur une portion de 1 060 px de la
piste. Le masquage de `.frise-piste` dans la même page les rétablissait
sur toute cette portion.

La proposition utilise un état dédié à la sélection du jour. Une bordure
de 2 px superposée à la rangée entière recouvre le libellé et la piste,
sans intercepter les clics. L’état ne reprend plus les fonds et couleurs
de libellé de `.frise-selectionnee`. Les deux repères rouges du jour
courant restent visibles à l’intérieur du cadre.

La contre-recette humaine a confirmé les rendus G4 et G11. L’observation
C6.2-B-O01 est clôturée.

## Correction de la hauteur de l’axe horaire

**C6.2-B-O02.** En lecture seule à 1440 × 900 avec les réglages C6
validés, Firefox mesurait un axe de **197,1 px** et environ **176 px de
vide sous les journées**, dans la carte. La règle `auto 1fr` de la page
hebdomadaire héritait d’une hauteur minimale liée à la fenêtre. La
rangée `1fr` donnait alors **740 px** à la carte, via les deux grilles
de disposition et de contenu. Dans la carte, le CSS Grid étirait les
deux rangées `auto`, celle de l’axe et celle du groupe des jours. Leurs
hauteurs minimales n’empêchaient pas cet étirement.

La proposition C6 en lecture seule utilise désormais deux rangées
`auto` alignées en haut dans la page. La carte prend ainsi exactement
la hauteur de son contenu, avec un axe de **21 px** accolé aux journées
et sans vide sous la dernière. La hauteur de la carte passe d’environ
740 à 388 px à 1440 × 900. Les hauteurs des journées mesurées avant et
après restent identiques. Les créneaux gardent leurs 42 px et les réglages
validés restent en vigueur.

La recette ciblée dans Firefox confirme un axe de 21 px et l’absence
d’espace vide dans la carte à **1440 × 900**, **1280 × 800**, **1280 × 600**
et **1024 × 768**, en clair et sombre. Une vérification associée en
édition à 1280 × 600 confirme les deux niveaux de l’heure répétée à
42 px chacun, le défilement du panneau et la barre d’actions visible.
Le responsable a validé la dernière contre-recette humaine. L’observation
C6.2-B-O02 est clôturée.

## Validation humaine finale

Le responsable a validé la contre-recette finale de C6.2-B. Le cadre de
sélection et l’axe horaire compact en lecture seule sont conformes. Les
deux observations de recette sont clôturées. Les résultats des
vérifications automatisées consignés ci-dessous proviennent des campagnes
déjà exécutées.

## Procédure de recette humaine

1. Lancer la galerie selon le guide et ouvrir **01 · Frises et calendriers
   PC**. Garder Firefox à 100 % et sélectionner, tour à tour,
   **1440 × 900**, **1280 × 800**, **1280 × 600** et **1024 × 768**.
   Les dimensions sont celles du cadre comparé. Alterner A et B quand
   la largeur disponible ne permet pas de juxtaposer. Le cadre se
   parcourt horizontalement lorsqu’il dépasse la zone visible.
2. Comparer les trois rendus en clair et sombre en lecture et en édition.
   Vérifier les lignes ordinaires, statuts, créneaux courts et contigus,
   jour passé, jour courant, libellés et heure actuelle. Pour C6.2-B-O02,
   vérifier avec les réglages C6 validés que l’axe en lecture seule est
   compact et que la carte s’arrête à la dernière journée. À 1280 × 600 et
   1024 × 768, vérifier l’accès au panneau par défilement et la place de
   la barre d’actions. Vérifier la lisibilité du panneau avec l’éditeur
   affiché.
3. Dans les deux rendus avec C5, sélectionner le créneau du jeudi,
   placer un repère, modifier une borne à la souris puis au clavier et
   vérifier le contour de sélection, le focus et la bordure provisoire.
   Dans la proposition, vérifier les quatre côtés du cadre orange sur
   fond uni et teinté. Sélectionner aussi le jour courant et vérifier
   que les deux repères rouges restent visibles et que la sélection ne
   teinte ni le libellé ni la piste.
   Passer à l’autre rendu et vérifier que l’essai y est indépendant.
   Rejouer les scénarios Provisoire et Conflit séparément.
4. Examiner le dimanche du 29 mars et celui du 25 octobre. Vérifier le
   saut, les deux niveaux, les détails d’occurrence et la place des
   mentions dans les trois formats de colonne. Essayer une ligne de
   référence basse. Les détails des créneaux courts restent consultables
   au focus ou au survol.
5. Modifier une combinaison de réglages G1 à G5 et G11, consigner une
   préférence provisoire pour plusieurs arbitrages, actualiser la page et
   comparer le contenu de la synthèse Markdown aux valeurs affichées.
   Vérifier la restauration graphique, puis la réinitialisation complète.

La revue humaine porte notamment sur le confort de lecture des libellés,
la discrimination des repères en clair et sombre et la manipulation
des poignées à petite hauteur. La recette automatisée vérifie leurs
états et leurs dimensions, sans se substituer à cette appréciation.
[Guide d’ouverture locale](README.md#ouvrir-la-galerie)

## Vérifications réalisées

- Firefox local a vérifié les trois rendus, les six scénarios, les
  épaisseurs de référence, les réglages indépendants, le déplacement
  d’une poignée, les champs, les tuiles et le repère à la minute. Pour
  les transitions, le repère est absent dans l’heure sautée et distingue
  les deux occurrences. Les bornes UTC et les durées des deux dates ont
  été contrôlées avec les données de fuseau Europe/Paris.
- Les formats 1440 × 900, 1280 × 800, 1280 × 600 et 1024 × 768 ont été
  vérifiés dans la galerie et dans le cadre. La comparaison passe en
  bascule quand deux cadres ne tiennent pas. Aucun débordement horizontal
  global, aucune erreur JavaScript ni requête externe de la galerie n’a
  été observé. Les trois formats de date ont été contrôlés à 1024 × 768
  dans le scénario de l’heure répétée.
- La recette a vérifié les thèmes, la persistance après actualisation,
  l’export Markdown et les deux restaurations. La tabulation jusqu’au
  créneau sélectionné et les règles distinctes de contour ont été
  contrôlées. L’appréciation visuelle du focus dans une fenêtre active
  reste à faire lors de la recette humaine.
- Après la correction C6.2-B-O01, Firefox a vérifié 13 états de sélection
  en clair et sombre, sur les fonds uni, teinté et hachuré, avec le cas
  de l’heure répétée. Les captures montrent les quatre côtés du cadre,
  du libellé jusqu’à la fin de la piste. La comparaison des couleurs
  calculées avant et après sélection confirme que la ligne, le libellé,
  la piste et les créneaux gardent leurs couleurs. Les deux repères
  rouges restent visibles quand le jour courant est sélectionné.
