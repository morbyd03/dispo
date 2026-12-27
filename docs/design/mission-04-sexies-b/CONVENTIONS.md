# Conventions ergonomiques B01 à B07

Ces conventions reprennent les arbitrages validés du cahier des charges du 8 décembre 2026, du correctif ergonomique B-R01 à B-R09 et de l’ajustement B-R10. Elles servent de référence pour l’intégration du socle commun en sexies C, son extension en sexies D et la recette en sexies E.

Le responsable retient la galerie B08 comme référence graphique
prioritaire pour la consolidation C6. L’analyse comparative portera sur
les sources de la galerie et de l’application. L’emblème et
ses variantes sont validés et intégrés en C6.5 (G13 b, G14 b, D1 à D4). [Galerie locale B08](index.html) ·
[Cadrage de C6](../../../ROADMAP.md#c6--consolidation-graphique-ergonomique-et-fonctionnelle)

Pour les prochains lots d’interface, privilégier la validation préalable
des maquettes PC et mobiles. Les transmettre à Codex sous forme de
captures et, lorsque pertinent, de sources HTML/CSS/JS autonomes.
Comparer le rendu réel aux références avant livraison.

## B01 · Identité et lisibilité

- Identité diSPo (C6.5). Graphie « diSPo » fixe. Emblème selon la taille réelle : bouclier plein à 16 px, traits épaissis de 24 à 32 px, emblème B08 à partir de 40 px, sans variante sombre. Le logo du centre remplace l’emblème principal avec la mention « diSPo » et son emblème de 16 px, garde ses proportions et repose sur une pastille claire en thème sombre. Favicons et icônes toujours diSPo. [Ressources de référence](../../ARCHITECTURE.md#évolution-mission-05--c65)

- C2. Identité opérationnelle moderne, composition sobre et densité équilibrée. Tableaux et matrices peuvent être plus denses que les écrans de consultation.
- P2. Rouge identitaire `#c52e3e`, anthracite `#252b34`, fond clair `#f4f5f7` et surfaces claires `#ffffff`, fond sombre `#181c22`, surfaces sombres `#252b34` et accent rouge clair `#fb7180`.
- Trois systèmes indépendants. Identité et sémantique de l’interface, statuts individuels configurés par le centre, indicateurs de couverture. Les libellés, icônes ou motifs rendent l’information lisible sans couleur.
- Inter locale et police système de secours. Texte courant 14–16 px, titre principal environ 24 px, titres secondaires 18–20 px, informations secondaires 13–14 px. Base d’espacement de 4 px, boutons autour de 6 px de rayon, cartes de 8 px, ombres discrètes. Boutons de 36–40 px sur PC et cibles de 44 px au minimum sur mobile. Les frises proportionnelles ont une liste d’horaires détaillés utilisable indépendamment de la taille des blocs.
- Thèmes clair, sombre et système. Animations courtes et désactivées ou fortement réduites si le système le demande.

## B02 · Navigation et compte

- N2 et I2. Menu latéral par familles Quotidien, Centre et Gestion, avec liens explicites et Lucide monochrome. Le raccourci Galerie est propre à B08. Un seul parcours actif par navigation visible. Le mode réduit conserve le logo, les infobulles, les noms accessibles et le signal d’attention. La préférence appartient à l’appareil.
- E2 et L2. Fil d’Ariane contextuel avec niveaux précédents accessibles, reprise de contexte, identité diSPo avec nom et logo du centre. Le logo garde ses proportions et dispose d’un remplacement générique. Palette commune à toutes les installations.
- M1, H2 et M1-B. Barre mobile **Accueil / Planning / Mes dispos / Couverture / Menu** (B-R08). Couverture figure aussi dans Quotidien sur PC. diSPo affichera cette destination quand la fonctionnalité sera disponible. Menu en page dédiée. Identité sur l’accueil, titre contextuel et retour sur les écrans secondaires. Destinations selon les habilitations effectives. La barre réserve sa place dans les pages et peut se masquer sous un dialogue. Safe areas, clavier et rotation font partie de la recette.
- Avatar, notifications et apparence accessibles depuis l’en-tête. Le compte donne accès au profil, aux demandes personnelles, à la sécurité, aux préférences de notifications, à l’apparence et à la déconnexion.
- Une demande actionnable non vue est signalée par un point orange associé à un libellé accessible. Le signal reste visible en menu réduit. Les futures destinations représentées portent une mention de simulation. Une instance représente un centre.

## B03 · Boutons et actions

- Six familles. Principal rouge identitaire, secondaire bordé, positif vert, négatif à bordure rouge sémantique et icône explicite, neutre discret et indisponible désactivé.
- Ajouter à droite du titre sur PC, sous le titre sur smartphone. Action fréquente directement accessible dans une ligne et secondaires dans le menu trois points. Les boutons à icône ont toujours un nom accessible. Une seule famille d’icônes.
- Verbes de référence. Ajouter, Modifier, Enregistrer, Envoyer la demande, Vérifier les modifications, Confirmer les modifications, Accepter, Refuser, Supprimer, Archiver, Annuler. **Déclarer** reste le verbe des disponibilités et le nom accessible du bouton flottant circulaire `+`. La mission 05 place ce bouton au-dessus de la navigation mobile et laisse Copier et Suppression collective dans les actions secondaires (B-R05). [Ancre et préremplissage validés](../../AUDIT_MISSION_05_A.md#comportements-de-parcours-validés)

- Dans la semaine PC éditable de la mission 05, le mini-calendrier
  reprend le panneau ancré de la vue mensuelle. Le **+** rouge de déclaration
  classique suit **Semaine** et **Mois**, avec la même hauteur et le même
  rayon. « Copier une journée » a quitté le panneau d’édition en C6.4b
  au profit de **Copie dates** dans la barre. [Décisions C52B-O09 à O11](../../LIVRAISON_MISSION_05_C5_2_C.md)
- Lot E (arbitrages du 27 décembre 2026) : deux commandes distinctes,
  **Copie dates** et **Supprimer dates**, côte à côte selon les droits
  d’écriture, sur un calendrier de sélection et un aperçu mutualisés.
  Aucune date n’est présélectionnée ; le calendrier source s’ouvre sur
  le mois du contexte. Sur PC, modale large sans onglets : calendriers
  des sources et des cibles côte à côte, navigations mensuelles
  indépendantes, puis prévisualisation dans la même modale (plusieurs
  mois si nécessaire) ; le retour à la sélection conserve les choix et
  seule la confirmation finale écrit. Sur mobile, parcours séquentiel.
  Pas de cadre « Dates sélectionnées » ni de liste exhaustive : les
  compteurs (total, hors du mois affiché, par mois) et les repères du
  calendrier suffisent.
  [CDC E §0](../../CDC_MISSION_05_E.md#0-arbitrages-du-27-décembre-2026)
- Repères des cibles de copie (EB) : l’ancre garde le cadre orange
  continu de la sélection (G11), les journées copiées automatiquement un
  cadre orange pointillé, les départs incompatibles les hachures des
  dates non sélectionnables. Une ancre devenue en collision après un
  changement de sources est encadrée en rouge et bloque la
  prévisualisation. Sur mobile, un indicateur à trois étapes (Sources,
  Cibles, Aperçu) accompagne le parcours. Sur mobile, cet indicateur et
  l’en-tête général portent le titre : les titres du contenu sont
  masqués visuellement mais conservés pour l’accessibilité (EB-O01).
  Vocabulaire visible : « début de copie » et « copie », jamais
  « ancre » (EB-O04). Les annonces de navigation ne restent pas affichées
  (EB-O03).
  [Livraison EB](../../LIVRAISON_MISSION_05_EB.md)
- Aperçu collectif (EC) : calendriers mensuels en mini-frises, état
  Après par défaut avec bascule Avant / Après. Les effets combinent
  couleur, bordure et symbole : ajout vert « + », remplacement orangé
  « ⇄ », effacement rouge « − », inchangée neutre tiretée « = ». Les
  conséquences sont regroupées en un seul bloc d’avertissement, jamais
  une bannière par journée. Commandes de confirmation dans l’ordre
  Annuler, Revenir à la sélection, Confirmer, dans une barre collante ;
  une commande indisponible est désactivée visuellement, le serveur
  restant seul juge. Sur PC, un mois est agrandi dans une modale
  resserrée, deux mois sont équilibrés, au-delà trois mois par ligne ;
  empilement sur mobile (EC-O01). Les avertissements se résument en une
  ligne « À vérifier : … » toujours visible, leur détail est dépliable
  (EC-O02).
  [Livraison EC](../../LIVRAISON_MISSION_05_EC.md)
- Sélection d’une plage de dates (composant commun, copie et
  suppression) : commande « Du… au… ». Pendant le choix seulement, la
  consigne affiche « Choisissez la date de début. » puis « Choisissez la
  date de fin. » ; aucune aide permanente (EC-O03).
- Copie, calendrier des cibles (EC bis) : « Du… au… », clic glissé,
  Maj + clic et appui long créent une période de répétition bornée. Les
  journées couvertes ont un cadre en tirets et une teinte d’attention,
  sans hachures ; un trait plein marque le début de chaque motif. Un
  appui sur une journée couverte ne retire pas la période. Les périodes
  figurent sous le calendrier dans une liste compacte (bouton « × »
  libellé « Retirer la période … »), précédée du rythme « Motif de N
  jours, répété tous les N jours ». Le dernier motif incomplet porte une
  étiquette. Les refus commencent par « Période refusée : » et nomment
  l’élément en cause, avec les dates en toutes lettres.
- Messages contextuels (composant commun, ECbis-O01) : un message
  devenu caduc après une modification de la sélection est effacé ; il
  n’est jamais laissé à côté d’une sélection qui le contredit.
- Avertissements d’aperçu (ECbis-O02) : repliés à l’ouverture, synthèse
  en mots brefs (« 1 remplacée · 4 vidées · jours de semaine décalés »),
  détail en une phrase par nature, dates courtes et listes limitées. La
  taille des caractères n’est jamais réduite pour gagner de la place ;
  le calendrier garde la priorité visuelle.
- « Supprimer dates » (ED) : commande distincte après « Copie dates »
  (icône corbeille), un seul calendrier dans une modale resserrée,
  aide d’une ligne, action principale « Prévisualiser » puis
  « Confirmer la suppression ». Seules les réserves réelles sont des
  avertissements ; l’effet demandé (journées vidées) figure dans la
  synthèse. [Livraison ED](../../LIVRAISON_MISSION_05_ED.md)
  [Livraison EC bis](../../LIVRAISON_MISSION_05_EC_BIS.md)

## B04 · Formulaires et confirmations

| Format | Usages |
| --- | --- |
| F1 · Panneau intégré | Formulaires simples de référentiel et de profil |
| F2 · Panneau latéral | Création ou édition simple d’un agent, en pleine largeur sur smartphone |
| F3 · Page dédiée | Opération multisections, demandes groupées, import CSV et aperçu collectif |
| F4 · Panneau remontant du bas | Déclaration de disponibilité et sélecteurs compacts sur smartphone |

Une confirmation simple est superposée. Une opération complexe présente un aperçu avant/après et les conséquences sur une page dédiée. Champs obligatoires identifiés, libellés au-dessus, aides utiles, erreur rattachée au champ, lecture seule explicite. La saisie est conservée après erreur. Protection contre le double envoi et l’abandon d’une saisie utile, retour au contexte précédent, focus et clavier pris en charge.

Pour le formulaire classique de disponibilité, la décision D-O01
prévoit une modale au-dessus du calendrier sur PC et un parcours plein
écran sur smartphone. Les aperçus et les conflits restent dans le
même parcours que la saisie. Comparer les états Avant et Après sur un
axe civil commun, avec les horaires exacts disponibles dans le détail.
[Livraison D](../../LIVRAISON_MISSION_05_D.md)

Décisions sur les demandes administratives (C6-O06, C6.6). Le dépôt
groupé reste une page dédiée (F3), avec une justification facultative
par élément. Le traitement présente une carte par agent, ses dossiers
distincts à l’intérieur et une ligne par élément indépendant.
**Accepter**, **Refuser** et, si la demande est devenue sans objet,
**Classer sans suite** ouvrent une confirmation sur la ligne, sans page
intermédiaire. Depuis la liste, la préparation, l’annulation et la
confirmation restent dans la liste, avec les filtres et la position de
défilement ; la page de détail sert aux accès directs. Un refus et un
classement demandent un motif ; celui du classement est prérempli avec
la cause connue. Aucune décision groupée, aucun commentaire global.
[Livraison C6.6](../../LIVRAISON_MISSION_05_C6_6.md#c66-d--c6-o06-demandes-administratives)

### Confirmations et prévisualisations · règle transversale (C6.6)

Arbitrage du responsable, applicable à toutes les fonctionnalités
actuelles et futures de diSPo :

1. Privilégier la confirmation intégrée dans la carte ou la ligne
   concernée.
2. Utiliser une modale pour les confirmations complexes, les
   prévisualisations et les opérations par lot.
3. Éviter les changements de page pour les confirmations et les
   prévisualisations.
4. Mutualiser les composants et harmoniser les interactions.
5. Préserver les contrôles métier et de sécurité côté serveur.

Les parcours existants qui confirment ou prévisualisent sur une page
dédiée (lots des fiches, matrices, habilitations, import) seront revus et
harmonisés dans un futur lot ergonomique. Cette règle prévaut sur la
mention « page dédiée » du tableau ci-dessus pour les nouveaux parcours.

## B05 · Listes, tableaux et matrices

- T01. Listes enrichies pour l’annuaire et les demandes. Le téléphone et l’adresse électronique accessibles apparaissent dans chaque résultat d’annuaire sous forme de liens directs. La fiche reste une destination distincte (B-R02).
- T02 et T02-B. Tableaux administratifs sur PC, cartes adaptées sur smartphone avec les informations et actions pertinentes, journal détaillable.
- Cartes par catégorie (O07, C6.6). La vue par ligne des matrices, et les onglets Fonctions, Qualifications et Habilitations de Mon profil et des fiches agents, utilisent le même composant : une carte par catégorie et des lignes compactes. Les colonnes suivent la largeur disponible, sans espace vide entre les cartes. Les cartes repliables portent un chevron explicite. États, couleurs, icônes et date (la fin, sinon le début) sont ceux des matrices. Il n’y a pas de recherche par carte hors des matrices collectives. Les traitements et les habilitations de chaque écran restent distincts. [Architecture](../../ARCHITECTURE.md#cartes-par-catégorie-c66)
- T03. Matrices tabulaires sur tous les formats, avec identification et en-têtes figés, défilement interne sur les deux axes et légende accessible. La barre de préparation apparaît avec un lot et reste au-dessus de la navigation mobile. États de qualification et validités, droits directs et hérités et protections restent visibles. Les symboles restent accompagnés de leurs libellés, sur PC et smartphone. Optimiser les espacements et la présentation des dates en conservant la commande Dates, les poignées, les protections et les cibles tactiles (B-R04). Les calendriers conservent leurs représentations graphiques.

## B06 · États et couleurs métier

- Succès, information, avertissement et erreur. Un succès simple utilise une notification temporaire refermable. Les conflits, erreurs importantes et avertissements qui demandent une action restent visibles.
- États de référence. Liste vide, aucun résultat, chargement, erreur de champ, conflit, accès interdit, page introuvable, erreur serveur, connexion indisponible.
- Codes, libellés, couleurs, ordre et caractère mobilisable des statuts relèvent de la configuration du centre. A1, A2, D1, D2, CONV et INDISPO sont des exemples fictifs. L’absence de déclaration a une surface unie, distincte de l’indisponibilité explicite, et un libellé accessible (G2, appliqué aux aperçus D en C6.6). L’ordre visuel n’indique aucune priorité opérationnelle. Le formulaire propose une sélection unique par rectangles colorés configurés et repère de sélection indépendant de la couleur, avec code visible et libellé complet accessible (B-R06).
- Le catalogue identifie le statut système `IND` — Indisponible. Sa commande **Modifier la couleur** ouvre le formulaire de couleur réservé aux personnes habilitées. Une déclaration IND conserve son propre repère dans les calendriers.
- Dans le panneau de l’éditeur hebdomadaire PC, les tuiles de statut ont des dimensions identiques et centrent les codes de six caractères au plus. Un contour chaud signale la sélection. Le nom accessible, l’infobulle et le détail identifient le statut et son éventuel archivage.
- Couverture illustrative. Satisfaisante, fragile, insuffisante ou non évaluée, chacune porte un libellé et un repère distinct. Les missions 08 et 09 définissent l’évaluation et la présentation détaillée. Aucun classement d’agent, seuil d’effectif ou calcul de couverture dans la galerie.

## B07 · Recherche, tris et préférences

- Recherche dynamique adaptée à la rubrique, insensible à la casse et aux accents, avec conservation des matricules comme chaînes et compteur de résultats.
- Filtres repliables, critères visibles à la fermeture, retrait individuel, retour aux valeurs par défaut et conservation du contexte au retour d’une fiche. Dans le planning mobile, la recherche, les critères et le tri s’ouvrent depuis une commande compacte, avec actualisation manuelle discrète et heure de dernière actualisation (B-R05).
- Tri en place par en-tête quand celui-ci existe. Sens inversé au second clic, colonne et sens visibles. Les grades suivent leur ordre configuré. Sélecteur de tri pour les listes et cartes sans en-tête.
- Les poignées déplacent la colonne entière dans sa catégorie ou la catégorie entière. L’identification reste fixe. Souris et tactile avec défilement automatique, flèches clavier sur poignée et panneau Réorganiser en alternative. L’ordre est enregistré automatiquement et peut être ramené à l’ordre officiel, sans incidence sur le lot préparé ni sur l’ordre de référence.
- Thème et menu réduit sont propres à l’appareil. Les ordres de matrices relèvent du compte dans la future application. Les nouveaux éléments sont ajoutés en fin de catégorie selon leur ordre officiel relatif. La galerie simule l’enregistrement par ensemble d’habilitations et par matrice dans le navigateur.

## Densité des interfaces · B-R03, B-R05, B-R07 et B-R10

Consulter d’abord, agir directement sur les informations, afficher les commandes secondaires à la demande.

L’accueil, les calendriers et la couverture donnent la priorité aux informations. Sur smartphone, les deux calendriers ouvrent directement sur leur zone de données. L’en-tête contextuel tient lieu de titre principal, la navigation temporelle occupe peu de place et la hauteur disponible entre les deux barres est réservée au calendrier. Le défilement interne reste nécessaire pour certaines heures ou lignes. Les commandes secondaires, la légende et les horaires détaillés se consultent à la demande.

Les surfaces non déclarées gardent un fond neutre uni avec graduations, sans hachures (G2). Les hachures sont réservées aux anomalies temporelles, comme l’heure inexistante, dans les calendriers comme dans les aperçus D. Le jour courant est signalé dans ses repères. Le passé est atténué sans changer la couleur des créneaux.

Sur PC, sexies C et D appliquent la largeur adaptative par défaut à toutes les interfaces. La page exploite la largeur disponible hors navigation latérale, y compris menu réduit. Juxtaposer les blocs autonomes quand la largeur le permet, et contenir les textes, les champs ou les groupes qui perdraient en lisibilité s’ils s’étiraient. Les fiches et formulaires individuels, fenêtres modales et autres parcours qui demandent une lecture centrée peuvent garder un plafond de largeur adapté.

Les grilles utilisent la hauteur disponible et conservent leurs repères figés. Les interfaces administratives conservent leur densité de gestion et leurs confirmations. Les dispositions de l’accueil et de la couverture en B08 illustrent la règle de largeur. Leur organisation fonctionnelle définitive relève des missions correspondantes.

## Calendriers personnels · Arbitrages C2

Sur ordinateur, la semaine place les jours en lignes sur un axe civil
commun. Le fond des périodes non renseignées est uni avec graduations.
Les hachures signalent une situation temporelle particulière, comme le
saut de printemps. Les créneaux sont centrés en hauteur et conservent
leurs proportions et leurs frontières temporelles. Le code est centré
au-dessus des horaires si les dimensions le permettent. Le détail reste
accessible au survol et au focus clavier. Les occurrences de l’heure
répétée occupent deux niveaux ordonnés.

Les calendriers personnels proposent Semaine et Mois sur ordinateur,
et Jour, Semaine et Mois sur smartphone. Un lien Jour en grand format
renvoie à la semaine de la date et de la cible consultées.

La consultation prime. Regrouper période, agent et représentation,
puis légende et actions secondaires. Signaler le contexte d’autrui par
un texte explicite et un ton d’alerte, avec retour à son calendrier.
Réserver le sélecteur aux gestionnaires habilités. Le bouton circulaire
de déclaration garde une place qui laisse les créneaux accessibles.

Le mini-calendrier commun présente des semaines du lundi au dimanche.
Son panneau latéral se replie dans la semaine PC et conserve cet état
localement. Dans Mois sur PC, un panneau flottant s’ouvre sous sa
commande. Sur smartphone, la grille s’ouvre à la demande. Parcourir
ses mois conserve la période principale
jusqu’au choix d’une journée. Sur smartphone, ouvrir la liste d’agents
laisse le clavier virtuel fermé jusqu’à l’appui dans la recherche.

Les calendriers personnels et collectifs gardent un axe commun
distinct des couches de données et de leurs interactions. La frise
personnelle regroupe déjà les disponibilités dans leur propre couche.
Une future couche d’événements du centre pourra partager l’axe et
avoir ses propres niveaux et interactions. Des événements pourront
chevaucher des disponibilités ou d’autres événements. Leurs règles ne
remplacent ni ne modifient automatiquement les disponibilités.
Le chevauchement entre disponibilités reste interdit.
[Arbitrages et réalisation C2](../../LIVRAISON_MISSION_05_C2.md)

## Calendriers personnels mobiles · C3

Jour et Semaine partagent un axe vertical civil. La semaine juxtapose
les sept jours et donne accès à Jour par les en-têtes de date. Dans la
frise, un appui donne accès à la déclaration, à l’édition ou au détail
en lecture seule selon la zone et les droits. En Europe/Paris,
l’heure inexistante est hachurée et les deux occurrences de l’heure
répétée se lisent de gauche à droite. Les détails conservent les bornes
exactes des portions.

Jour s’ouvre en détaillé près de l’heure courante et Semaine en compact
au premier accès. Le compact affiche toutes les heures sans défilement
lorsque la frise tient dans la hauteur utile, avec des libellés toutes
les deux heures. Une hauteur minimale préserve la lecture sur un écran
très bas ou à fort zoom. Le détaillé vise 12 heures visibles, avec des
libellés horaires et des demi-heures discrètes. Le quadrillage mobile
omet les quarts d’heure. Chaque vue mémorise sa densité. Le pincement et
l’écartement agissent dans la frise. Les options donnent une alternative
au geste. Les mini-frises du bandeau partagent des repères de taille
constante et restent une couche distincte des futurs indicateurs Agenda.

Le Jour sélectionné est signalé dans le bandeau. En Semaine, la colonne
sélectionnée reste repérable dans la frise. Le rendu reprend la palette
P2 et les cibles tactiles B08. Les créneaux conservent leurs couleurs métier.
Dans le mini-calendrier, le libellé combiné mois et année ouvre les
mois, dont l’en-tête donne accès aux années. Sur PC (G6, C6.4b), une
barre unique, collante et solidaire du haut de la carte, sert la
Semaine en lecture et en édition et le Mois : les flèches encadrent le
bouton de période, qui donne accès à une date. « Aujourd’hui » suit la
période. Viennent ensuite le contexte d’autrui et les onglets Semaine et
Mois. « Copie dates », « Supprimer dates » (lot E) et « + Déclarer » sont à droite, selon les droits.
La barre passe à la ligne plutôt que de chevaucher. Aucune légende
n’est affichée (G8). Le bouton de période replie aussi le panneau
latéral du mini-calendrier en grand format. La frise et le
mini-calendrier s’alignent en haut. Le quadrillage privilégie les repères de quatre heures et
atténue les subdivisions. Les créneaux restent centrés et leurs proportions
sont conservées.

C3, dont R17, est validé. En C6, préserver la pleine largeur et le `+`
flottant sur mobile. Harmoniser le `+` sur PC, idéalement en
superposition dans l’angle inférieur droit de la frise, et intégrer une
légende commandée par un seul bouton. Examiner les libellés tronqués en
mode détaillé et effectuer la recette humaine complète des deux
changements d’heure. [Livraison C3](../../LIVRAISON_MISSION_05_C3.md)

## Mois personnel et navigation mobile commune · C4

Sur PC et smartphone, Mois présente quatre à six semaines complètes
du lundi au dimanche. Une colonne de numéros ISO permet d’ouvrir
Semaine. Le lien garde l’ancre lorsqu’elle appartient à la ligne et
choisit son lundi dans les autres cas. Sur mobile, la colonne mesure
environ 22 px. Chaque numéro occupe toute la hauteur disponible et son
libellé accessible annonce l’année ISO. Les cellules de date ouvrent
Jour sur smartphone et Semaine sur PC.

Les mini-frises de 22 px sur PC et de 10 à 12 px sur smartphone
occupent le bas de la cellule sur l’axe civil de 00 h à 24 h. Le numéro
du jour reste en haut. Aujourd’hui et la sélection ont des repères
distincts. Les horaires exacts, les archives et les droits de lecture
restent identifiables au-delà des couleurs.

L’en-tête mobile associe l’identité du centre et les options du calendrier.
La barre temporelle est commune à Jour, Semaine et Mois. Elle présente
les flèches, le libellé de période ouvrant le sélecteur, et trois
indicateurs de vue à cibles tactiles de 44 px. Elle se trouve au-dessus
de la navigation principale. Les commandes secondaires, dont Aujourd’hui
et la légende, sont dans le menu. Le sélecteur d’agent ouvre sa liste
vers le haut, à gauche du bouton de déclaration sur la ligne habilitée.
En contexte d’autrui, le nom reste visible avec un avertissement orange
et le lien de retour à soi lorsqu’il est disponible.

Le balayage change la période dans la surface du calendrier, et la vue
dans les zones libres de l’en-tête ainsi que sur toute la barre
temporelle, commandes comprises. Un appui simple garde l’action de
la commande. Le panneau de sélection d’agent mobile s’adapte à la
hauteur visible avec le clavier logiciel. Le champ reste au-dessus
des résultats qui défilent. Le
défilement vertical et le pincement des frises horaires gardent leur
usage. Le bouton `+` du mois flotte dans la surface et dégage la dernière
mini-frise et ses repères. [Livraison C4](../../LIVRAISON_MISSION_05_C4.md)

## Calendriers mobiles · C6.4c

Ces règles remplacent celles de C4 sur la barre, le menu et le
sélecteur d’agent. Le balayage, les densités et le pincement sont
inchangés.

- **Barre (G7).** Barre basse fixe au-dessus de la navigation
  principale. Ligne 1 : `‹`, libellé de période ouvrant le
  mini-calendrier, `›`, « … ». Ligne 2 : sélecteur segmenté Jour ·
  Semaine · Mois en toutes lettres, 44 px. Une seule ligne en paysage.
- **Sélecteur masquable.** Il peut être masqué par une préférence du
  compte. Les trois vues passent alors dans le menu « … » et le
  balayage de la barre change toujours de vue.
- **Menu « … » (C6-O04).** Liste ancrée sur le composant
  `menu_secondaire`, qui ouvre vers le haut et défile si la hauteur
  manque. Il contient Aujourd’hui, Aller à une date, Affichage détaillé
  (case cochée), le réglage du sélecteur, « Toucher une journée ouvre »,
  Copie dates et Supprimer dates (lot E). Ni légende, ni détail général des créneaux (G8) : le
  détail reste individuel, au toucher d’un créneau et dans la vue Jour.
  Pas de « … » sur PC (R-04).
- **Déclarer.** Le `+` rond de 56 px flotte dans la surface, sous la
  barre et son menu.
- **Surface (G16).** Calendrier bord à bord. Créneaux en retrait de
  4 px avec un rayon de 4 px. Mini-frise de 24 h sous le numéro du jour
  dans le Mois.
- **Toucher d’une journée (C6-O03).** Il ouvre la vue choisie par
  l’agent pour la vue courante, à la date touchée. Valeurs par défaut :
  Jour → vue actuelle, Semaine → Jour, Mois → Jour. Ces réglages sont
  rattachés au compte, mobiles uniquement, et accessibles depuis le menu
  et depuis Mon profil. La densité reste mémorisée par le navigateur.
- **Agent consulté.** Une puce compacte de l’en-tête (nom, icône de
  mode, avertissement orange pour autrui) déplie la ligne du sélecteur,
  dont la liste s’ouvre vers le bas. Toucher ailleurs ou Échap la
  replie.
- **Saisie des bornes (G17).** Sur mobile, chaque borne présente Date
  et Heure. Elles ouvrent une feuille basse à trois roues
  indépendantes, au pas d’une minute, avec « Valider l’heure »
  explicite. Fermer annule sans modification. 24:00 n’existe qu’en fin.
  Les dates éloignées passent par le mini-calendrier. Heure inexistante
  barrée. Heure répétée en une entrée, avec une note sur la seconde
  occurrence retenue (VER-20 ouvert). La saisie au clavier reste
  accessible derrière « Saisir les horaires au clavier » (R-06). Le PC
  garde sa saisie.

[Livraison C6.4c](../../LIVRAISON_MISSION_05_C6_4C.md)


## Semaine personnelle PC · Arbitrages C5.2-D

Un créneau entamé conserve la commande de fin, le changement de statut
et la suppression de sa portion future. Le début est en lecture seule,
son curseur est désactivé et la frise masque la poignée de début et
la zone de déplacement. Une insertion reste possible sur une plage
future. Le serveur applique à la confirmation la prise d’effet
du changement de statut ou de la suppression instantanée.
Une heure fixe choisie est conservée et l’action est refusée si elle
touche ensuite le passé.

Le dialogue de départ propose de rester, d’abandonner ou d’enregistrer
et de quitter selon l’état du brouillon. Une saisie horaire en cours
reste conservée et bloque l’enregistrement jusqu’à sa projection ou
son abandon. Une confirmation incertaine garde sa référence et ses
commandes de vérification ou de rejeu.
