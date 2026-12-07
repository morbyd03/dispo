# Matrices de fonctions et de qualifications

Dans l’administration, **Fonctions et qualifications** ouvre les
onglets autorisés. La matrice et la fiche individuelle appliquent
les mêmes règles d’habilitation pour chaque agent.

## Consultation et tri

La matrice présente une ligne par agent et une colonne par compétence active.
Les colonnes sont regroupées selon l’ordre des catégories du référentiel,
puis par nom et identifiant de catégorie. Le groupe **Sans catégorie**
arrive en dernier. La dernière colonne signale les qualifications archivées
attribuées et leurs dates éventuelles. Une qualification active reste dans
ses colonnes habituelles lorsque sa catégorie est archivée. Le filtre cible
l’identifiant stable de la catégorie et s’applique aux colonnes actives et
aux archives.

Rechercher un agent par nom, prénom, matricule ou nom complet dans les deux
ordres. La recherche et les filtres s’appliquent automatiquement avec
JavaScript. Le bouton **Filtrer** reste disponible sans JavaScript.
La matrice masque les agents désactivés par défaut. L’option
**Inclure les agents désactivés** permet de les afficher. Leur modification
reste soumise aux mêmes contrôles que dans la fiche individuelle.

La liste de gestion et la matrice se trient par nom, prénom, matricule,
grade ou statut, dans les deux sens. Par défaut, les noms sont triés dans
l’ordre croissant. La recherche et le tri des noms et prénoms ignorent la
casse et les accents. Le tri de grade utilise la valeur hiérarchique configurée.
Les agents sans grade figurent à la fin dans les deux sens. Le matricule
est traité comme du texte. Les filtres sont conservés lors d’un changement
de tri et au retour de la prévisualisation.

Cliquer sur un en-tête trie la colonne correspondante. Un second clic
inverse le sens. Les en-têtes restent visibles pendant le défilement, y
compris les deux lignes de la matrice des qualifications. La sélection,
le nom et le prénom restent visibles pendant le défilement horizontal.
Le nom ou le prénom mène à la rubrique correspondante de la fiche.
**Retour à la matrice** restaure les critères et rejoint la ligne.

La légende associe un symbole et un libellé à chaque état. Une date de
fin est inclusive. L’avertissement apparaît d’aujourd’hui jusqu’à 30 jours
inclus pour une qualification actuellement valide. Les dates et le
référentiel déterminent l’état réel affiché.

## Préparer un lot

- Cliquer dans une cellule modifiable pour préparer une attribution ou
  un retrait selon l’état réel et les droits. Recliquez pour annuler
  l’opération correspondante. Une coche verte signale une attribution
  prévue, une croix rouge un retrait et une coche orange accompagnée
  d’une horloge une modification de dates. Le triangle orange signale
  une expiration proche enregistrée.
- Utiliser l’icône de calendrier **Dates** pour consulter les dates ou
  préparer leur modification. Le calendrier ouvre une commande indépendante
  du clic sur la cellule.
  Une nouvelle attribution est sans date par défaut. Pour une qualification
  existante, le formulaire reprend ses dates. Vider un champ de cette
  boîte de dialogue prépare explicitement l’effacement de la date.
- Pour agir sur plusieurs agents, les cocher, ouvrir **Action sur la
  sélection**, choisir la compétence et
  utiliser **Appliquer à la sélection**. Pour une attribution, les dates
  déjà enregistrées ou préparées sont conservées. Pour une modification
  de dates, un champ laissé vide conserve la date de chaque agent, sauf
  si **Effacer les dates laissées vides** est coché. Le repli de ce bloc
  conserve les agents cochés et le lot en préparation. La case d’en-tête
  sélectionne les agents modifiables affichés et le compteur précise
  combien d’agents sont cochés.
- La barre au bas de la matrice compte les attributions, modifications
  de dates et retraits préparés. Elle permet d’effacer le lot ou de le
  prévisualiser. La barre reste sous le tableau pendant son défilement.
  La prévisualisation est disponible à partir d’une
  modification et accepte jusqu’à 5 000 couples agent et compétence.

Chaque matrice garde son lot dans l’onglet du navigateur pour la session
connectée. Les filtres, le tri, le passage par l’autre matrice et la
consultation d’une fiche conservent les opérations préparées. Pour
prévisualiser un lot partiellement masqué, cliquer sur **Afficher toutes
les lignes et colonnes**. Une cellule qui a changé doit être préparée à
nouveau. La prévisualisation enregistre un brouillon temporaire côté serveur.

Sans JavaScript, le formulaire collectif permet de prévisualiser une
action sur une compétence. Lors d’une modification de dates dans ce mode,
les champs laissés vides effacent les dates correspondantes.

Dans une fiche, ouvrir une catégorie de **Qualifications** pour préparer
directement les changements autorisés et accéder aux dates. Les
qualifications actives non détenues sont signalées par un tiret et le
libellé **Non attribuée**. Les catégories peuvent être ouvertes ou
repliées pendant la préparation. **Prévisualiser le lot** ouvre la
confirmation et **Annuler** revient à l’état enregistré. En lecture
seule, seules les qualifications détenues apparaissent.

## Prévisualiser et confirmer

La prévisualisation affiche le nombre d’agents et de modifications, un
compteur par type de changement et les valeurs avant et après pour chaque
couple agent et compétence. **Revenir à la matrice pour corriger le lot**
restitue les modifications de l’aperçu valide et invalide cet aperçu.
**Annuler la prévisualisation** abandonne le lot. À l’enregistrement,
cocher la confirmation générale et, pour un lot qui contient au moins
un retrait, la confirmation spécifique. Avec JavaScript, le bouton
**Enregistrer le lot** s’active lorsque toutes les confirmations requises
sont cochées. Elles restent obligatoires côté serveur.

Le brouillon expire au bout de 30 minutes. Une nouvelle prévisualisation
remplace celle du même auteur. Le serveur calcule le bilan et vérifie
les droits et les états pour chaque cellule. Une cellule protégée, un
doublon, une opération interdite ou un conflit sur une seule cellule
bloque le lot entier. Les écritures et leurs journaux sont atomiques.
Un brouillon 02 au format précédent demande une nouvelle prévisualisation.

Le superviseur utilise la commande périodique existante
`purger_imports_temporaires` pour supprimer aussi les prévisualisations
de qualifications expirées. L’expiration est vérifiée lors de la reprise
et de la confirmation, même entre deux passages de purge. La préparation
d’un nouvel aperçu purge également les brouillons de qualifications expirés.

## Recette manuelle

Utiliser une installation de test et des profils fictifs.

1. Créer deux agents actifs, un agent désactivé, des grades et des fonctions,
   ainsi que plusieurs compétences de catégories différentes. Ajouter
   une attribution archivée et des dates couvrant les états de validité.
2. Dans la liste, cliquer deux fois sur **Matricule** puis sur **Grade**.
   Vérifier le sens indiqué par la flèche, la conservation des filtres
   et des zéros initiaux. Vérifier aussi le tri dans la matrice.
   Préparer une modification et changer de filtre ou de tri. Refuser
   l’abandon pour vérifier que le lot reste visible, puis accepter pour
   vérifier que le nouveau filtre démarre sans lot.
3. Sur plusieurs lignes et colonnes, cliquer près du bord d’une cellule
   modifiable pour préparer une attribution ou un retrait. Ouvrir le
   calendrier et contrôler que l’opération ne bascule pas. Préparer une
   modification de dates, puis annuler un changement par un nouveau clic.
   Cocher plusieurs agents, ajouter une action collective, replier le bloc
   et vérifier que la sélection et les compteurs restent stables. Vérifier
   l’avertissement sur rechargement ou navigation.
4. Prévisualiser un lot mixte et vérifier les compteurs, le repérage des
   retraits et les dates avant et après. Vérifier que le bouton
   d’enregistrement reste grisé tant qu’il manque une confirmation.
   Revenir à la matrice, vérifier le lot repris, le modifier puis le
   prévisualiser à nouveau. Confirmer, consulter le bilan et les fiches
   individuelles. Refaire un lot en choisissant l’annulation.
5. Modifier en parallèle une cellule du lot dans une fiche individuelle.
   Vérifier que la confirmation du lot demande une nouvelle prévisualisation.
   Vérifier aussi avec une délégation limitée à l’attribution.
6. Comparer les trois écrans sur PC en thèmes clair et sombre. Sur un
   écran étroit, vérifier le défilement horizontal, l’en-tête, la colonne
   Agent et la barre située sous le tableau. Vérifier au clavier l’accès
   aux en-têtes, au repli, aux cellules, au calendrier et aux confirmations.
7. Désactiver JavaScript, ouvrir le bloc d’action et prévisualiser une
   opération collective sur une compétence. Vérifier la validation des
   confirmations et la possibilité de revenir ou d’annuler.

La commande suivante exécute les tests JavaScript avec Node et sa bibliothèque standard.

```sh
node app/planning/tests_js/qualifications_collectives.test.js
```

Les missions 02, 02 bis et 02 ter ont été réalisées avec la collaboration de
ChatGPT (OpenAI) et Codex.

## Mode Fonctions

La page **Fonctions et qualifications** propose les deux modes selon les
autorisations de l’utilisateur. L’attribution et le retrait des fonctions
exigent chacun leur habilitation. Une délégation de qualifications conserve
le mode Qualifications. Les fonctions se gèrent également depuis la fiche
de l’agent. Une opération sur ses propres qualifications demande un accord
supplémentaire et laisse une mention dans le journal.
[Autorisations](AUTORISATIONS.md)

Le mode Fonctions réutilise la sélection de cellules, les filtres et tris,
les actions sur les agents sélectionnés, l’aperçu et les confirmations.
Une cellule peut préparer une attribution ou un retrait. Une fonction
archivée attribuée reste visible et retirable. Chaque écriture concerne
uniquement le couple de profil et de fonction visé. Les deux modes vérifient
la révision de sécurité de l’auteur, la sélection, la version des références
et l’état constaté pour chaque cellule. Le brouillon appartient à l’auteur,
expire en 30 minutes, et sa consommation, les écritures et le journal
partagent une transaction. La purge périodique traite aussi les brouillons
de fonctions expirés.

Pratiquer une recette avec une attribution et un retrait d’une fonction
archivée, revenir à la matrice, confirmer puis comparer les fiches. Rejouer
la confirmation et provoquer un conflit depuis un deuxième onglet.
Vérifier le refus du lot entier. Sans JavaScript, l’action sur les agents
cochés reste disponible. Sur écran tactile, vérifier le défilement dans la
zone de matrice et la barre d’action sous le tableau.

## Propositions de profils depuis les fonctions

Depuis C3, le référentiel des fonctions permet de choisir un profil
d’habilitations proposé. Dans la matrice Fonctions et sur la fiche,
la prévisualisation peut présenter une proposition par agent aux personnes
autorisées à administrer les droits. Les cases sont initialement vides.
Le parcours habituel confirme les seules fonctions. Pour inclure des
profils, sélectionner les propositions et ouvrir l’aperçu commun. Il
détaille les conséquences avant de confirmer l’ensemble.

Dans les matrices Fonctions et Qualifications, le symbole préparé
remplace visuellement le symbole enregistré. L’annulation le rétablit.
