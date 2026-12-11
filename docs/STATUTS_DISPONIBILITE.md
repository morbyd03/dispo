# Statuts de disponibilité

Un créneau déclaré a un statut. Son indicateur mobilisable est destiné
aux calculs prévisionnels de couverture. Un statut non mobilisable
indique une indisponibilité déclarée. Les périodes sans déclaration
restent vides.

## Statut système IND

`IND` — Indisponible est présent dans chaque installation à partir de la
migration planning 0036. Il est actif et non mobilisable. Sa couleur initiale
est `#808080`. Le catalogue propose **Modifier la couleur** aux personnes
habilitées, avec confirmation si des déclarations utilisent ce statut.
Le formulaire classique propose IND parmi les choix actifs et conserve
son choix initial vide. Une plage IND correspond à une indisponibilité
déclarée. Une période sans ligne reste non renseignée.

## Déclarer et copier

Sélectionner un statut dans le formulaire de déclaration. Dans le calendrier
personnel, le fond et la bordure du créneau reprennent la couleur du statut,
avec un texte noir ou blanc selon le contraste. Le planning collectif affiche
un repère de la même couleur. Le calendrier s’ouvre par défaut en vue Semaine
sur ordinateur et smartphone. Les vues Jour, Semaine et Mois restent
accessibles. En vue Semaine sur écran étroit, le créneau affiche le code.
Les détails sont accessibles en ouvrant le créneau.

Une déclaration archivée peut être réduite, supprimée ou remplacée par
un statut actif. La partie passée reste en lecture seule. La copie
demande un statut actif de substitution pour chaque statut source archivé.
Les portions de destination situées hors des jours remplacés sont
préservées, y compris les portions qui utilisent un statut archivé.

L’ordre du catalogue sert à l’affichage. Le caractère mobilisable reste
attaché au statut, même après archivage. Le planning affiche les
déclarations lorsque la couverture est désactivée.

## Gérer le catalogue

Dans **Configuration → Référentiels → Statuts de disponibilité**, ouvrir le
catalogue des statuts. La recherche et le filtre d’état affinent la liste.
La liste est ordonnée par ordre croissant, puis code. Les statuts
sans ordre sont affichés à la fin. Les codes acceptent jusqu’à six
caractères parmi les lettres ASCII, les chiffres, les tirets et les
tirets bas. Ils commencent par une lettre ou un chiffre. La casse
ne distingue pas deux codes. Fournir un libellé de 100 caractères
au plus et une couleur hexadécimale RGB `#RRGGBB`. La description
est facultative. L’ordre, si renseigné, est un entier positif.

Les modifications d’un statut utilisé nécessitent une confirmation. Le
code, le libellé et la couleur changent aussi pour les créneaux déjà
déclarés. Changer le caractère mobilisable change rétroactivement leur
prise en compte dans les calculs. Le formulaire refuse les modifications
concurrentes à partir d’une version périmée. Rouvrir le catalogue avant
de ressaisir les changements.

Archiver retire le statut des choix lors d’une nouvelle déclaration.
Il conserve son aspect et sa signification pour les déclarations
existantes. Une réactivation le remet dans les choix. Seuls les statuts
dont l’absence d’usage antérieur est établie peuvent être supprimés.
L’usage constaté est durable, y compris après suppression de la dernière
déclaration. La migration 0035 relève les usages actuels. Sans preuve
pour un statut hérité, l’usage historique est indéterminé et
l’archivage reste possible. Les opérations demandent confirmation et
les changements effectifs sont journalisés.

## Installation et mise à niveau

La migration 0024 crée les statuts initiaux ci-dessous et rattache chaque
créneau historique à A1. Les libellés de départ des codes mobilisables
sont leurs codes respectifs. Le catalogue peut ensuite être adapté
depuis diSPo avec l’habilitation `planning.administrer_statuts`. Le catalogue
personnalisé est conservé au démarrage.

| Code | Couleur | Mobilisable | Priorité |
| --- | --- | --- | --- |
| A1 | `#008000` | Oui | 1 |
| A2 | `#90EE90` | Oui | 2 |
| D1 | `#007BFF` | Oui | 3 |
| D2 | `#87CEFA` | Oui | 4 |
| CONV | `#FFA500` | Oui | 5 |
| INDISP | `#808080` | Non | Aucune |

La migration 0036 ajoute IND en conservant les statuts historiques, leurs
identifiants et leurs déclarations. Si le code est occupé, même sous une
autre casse, elle s’arrête avant toute modification. La procédure de
résolution figure dans le [rapport B01](LIVRAISON_MISSION_05_C5_1_B01.md#reprise-et-collision).

La migration 0037 ramène la longueur maximale du champ Code à six
caractères. Le peuplement initial utilise `INDISP` dans les nouvelles
bases. Dans une base déjà peuplée, vérifier le catalogue avant
l’activation et raccourcir manuellement les codes au-delà de six
caractères, par exemple l’ancien `INDISPO`. La migration du schéma
conserve les codes stockés et leurs références.

## Recette humaine

1. Sur une base jetable, contrôler le rattachement à A1 d’un créneau
   historique traversant minuit. Avec un administrateur Dispo, créer un
   statut fictif et vérifier le refus d’un code équivalent en minuscules.
   Vérifier le refus d’accès avec un compte délégué aux qualifications.
2. Déclarer un créneau mobilisable et un créneau non mobilisable. Laisser
   une autre journée vide. Contrôler les libellés, les repères de couleur
   et les formulaires sur ordinateur et smartphone, en clair et en sombre.
3. Ouvrir la fiche du même statut dans deux onglets. Modifier le premier
   et confirmer, puis vérifier le refus dans le second. Contrôler le
   changement sur les déclarations existantes et l’entrée du journal.
4. Archiver un statut utilisé. Vérifier la disparition du choix pour
   l’ajout, son affichage sur le créneau historique, le refus de sa
   suppression et la demande de substitution active lors de la copie.
   Réactiver le statut et refaire la copie vers une journée traversée
   par un créneau existant.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.
