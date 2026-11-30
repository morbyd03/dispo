# Statuts de disponibilité

Un créneau déclaré a un statut. Un statut mobilisable rend l’agent
disponible pour les calculs SSUAP et INC pendant ce créneau. Un statut non
mobilisable indique une indisponibilité déclarée. Les périodes sans
déclaration restent vides.

## Déclarer et copier

Sélectionner un statut dans le formulaire de déclaration. Dans le calendrier
personnel, le fond et la bordure du créneau reprennent la couleur du statut,
avec un texte noir ou blanc selon le contraste. Le planning collectif affiche
un repère de la même couleur. Le calendrier s’ouvre par défaut en vue Semaine
sur ordinateur et smartphone. Les vues Jour, Semaine et Mois restent
accessibles. En vue Semaine sur écran étroit, le créneau affiche le code.
Les détails sont accessibles en ouvrant le créneau.

En modifiant un créneau existant, on peut conserver son statut archivé ou
choisir un statut actif. Les libellés indiquent les statuts archivés et non
mobilisables.

La copie de journée conserve les statuts de chaque portion source et des
portions de destination situées hors des jours remplacés. Elle est
annulée en entier si elle devrait créer un créneau au statut archivé.
Une portion archivée de destination peut être raccourcie en conservant
son statut. Si deux portions séparées doivent subsister, la copie
est refusée car elle devrait créer un deuxième créneau archivé.

Les priorités ne changent pas le calcul. Un agent ayant plusieurs créneaux
mobilisables au même instant est compté une seule fois. Une déclaration
mobilisable reste prise en compte après archivage de son statut.
Le planning affiche les déclarations même quand la couverture est désactivée.

## Gérer le catalogue

Dans **Configuration → Référentiels → Statuts de disponibilité**, ouvrir le
catalogue des statuts. La recherche et le filtre d’état affinent la liste.
La liste est ordonnée par priorité croissante, puis code. Les statuts
sans priorité sont affichés à la fin. Les codes acceptent des lettres
ASCII, des chiffres, des tirets et des tirets bas et commencent par une
lettre ou un chiffre. La casse ne distingue pas deux codes. Fournir un
libellé et une couleur hexadécimale RGB `#RRGGBB`. La priorité, si
renseignée, est un entier positif.

Les modifications d’un statut utilisé nécessitent une confirmation. Le
code, le libellé et la couleur changent aussi pour les créneaux déjà
déclarés. Changer le caractère mobilisable change rétroactivement leur
prise en compte dans les calculs. Le formulaire refuse les modifications
concurrentes à partir d’une version périmée. Rouvrir le catalogue avant
de ressaisir les changements.

Archiver retire le statut des choix lors d’une nouvelle déclaration.
Il conserve son aspect et sa signification pour les déclarations
existantes. Une réactivation le remet dans les choix. Seuls les statuts
inutilisés peuvent être supprimés. Les trois opérations demandent une
confirmation. Les changements effectifs sont journalisés.

## Installation et mise à niveau

La migration 0024 crée les statuts initiaux ci-dessous et rattache chaque
créneau historique à A1. Les libellés de départ des codes mobilisables
sont leurs codes respectifs. Le catalogue peut ensuite être adapté
depuis diSPo. Le démarrage et la commande `initialiser_dispo` mettent à
jour les permissions sans réinitialiser le catalogue.

| Code | Couleur | Mobilisable | Priorité |
| --- | --- | --- | --- |
| A1 | `#008000` | Oui | 1 |
| A2 | `#90EE90` | Oui | 2 |
| D1 | `#007BFF` | Oui | 3 |
| D2 | `#87CEFA` | Oui | 4 |
| CONV | `#FFA500` | Oui | 5 |
| INDISPO | `#808080` | Non | Aucune |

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
   suppression et le refus de copier ce créneau. Réactiver le statut
   et refaire la copie vers une journée traversée par un créneau existant.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.
