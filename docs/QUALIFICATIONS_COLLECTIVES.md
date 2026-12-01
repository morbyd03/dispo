# Gestion collective des qualifications

Le bouton **Matrice des qualifications** de la barre d’actions de **Gestion
des agents** ouvre la matrice aux utilisateurs
qui peuvent attribuer, modifier ou retirer des qualifications. Elle reprend
les droits de la fiche individuelle pour chaque agent sélectionné.

## Consultation et tri

La matrice présente une ligne par agent et une colonne par compétence active.
Les colonnes sont regroupées selon l’ordre des catégories du référentiel,
puis par nom et identifiant de catégorie. Le groupe **Sans catégorie**
arrive en dernier. La dernière colonne signale les qualifications archivées
attribuées et leurs dates éventuelles. Une qualification active reste dans
ses colonnes habituelles lorsque sa catégorie est archivée. Le filtre cible
l’identifiant stable de la catégorie et s’applique aux colonnes actives et
aux archives.

Rechercher un agent par nom, prénom ou matricule, puis affiner par grade ou
fonction. La matrice masque les agents désactivés par défaut. L’option
**Inclure les agents désactivés** permet de les afficher. Leur modification
reste soumise aux mêmes contrôles que dans la fiche individuelle.

La liste de gestion et la matrice se trient par nom, prénom, matricule,
grade ou statut, dans les deux sens. Par défaut, les noms sont triés dans
l’ordre croissant. La recherche et le tri des noms et prénoms ignorent la
casse et les accents. Le tri de grade utilise la valeur hiérarchique configurée.
Les agents sans grade figurent à la fin dans les deux sens. Le matricule
est traité comme du texte. Les filtres sont conservés lors d’un changement
de tri et au retour de la prévisualisation.

Dans la liste de gestion, cliquer sur un en-tête trie la colonne
correspondante. Un second clic inverse le sens. La flèche indique le
sens courant et le lien est accessible au clavier. La matrice conserve
ses menus de tri et d’ordre.

La légende associe un symbole et un libellé à chaque état. Une date de
fin est inclusive. L’avertissement apparaît d’aujourd’hui jusqu’à 30 jours
inclus pour une qualification actuellement valide. Les dates et le
référentiel déterminent l’état réel affiché.

## Préparer un lot

- Cliquer dans une cellule modifiable pour préparer une attribution ou
  un retrait selon l’état réel et les droits. Recliquez pour annuler
  l’opération correspondante. Les symboles **+**, **−** et **↔** distinguent
  les modifications préparées des états enregistrés.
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
  conserve les agents cochés et le lot en préparation.
- La barre au bas de la matrice compte les attributions, modifications
  de dates et retraits préparés. Elle permet d’effacer le lot ou de le
  prévisualiser. La barre reste sous le tableau pendant son défilement.
  La prévisualisation est disponible à partir d’une
  modification et accepte jusqu’à 5 000 couples agent et compétence.

Le lot en préparation est conservé en mémoire dans l’onglet. Un changement
de filtre ou de tri demande confirmation avant abandon. Le navigateur
peut aussi avertir avant un rechargement ou un départ, selon ses règles
de navigation. Utiliser la prévisualisation pour conserver un brouillon
temporaire côté serveur. Sans JavaScript, le formulaire collectif permet
toujours de prévisualiser une action sur une compétence. Dans ce mode,
le formulaire indique que les champs de date laissés vides effacent les
dates lors d’une modification.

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

## Ameliorations ergonomiques reportees apres la v0.2.0

Decision du responsable du projet du 29 novembre 2026.

La matrice interactive est fonctionnellement satisfaisante.
La presentation de la previsualisation est validee.

Une amelioration ulterieure de la presentation des cellules
est souhaitee :

- Supprimer les fonds colores des modifications en attente.
- Supprimer la juxtaposition des symboles additionnels.
- Privilegier une coche verte pour une attribution.
- Privilegier une croix rouge pour un retrait prevu.
- Privilegier une coche orange pour une modification de dates.
- Conserver une distinction explicite entre les etats reels
  et les modifications en attente.
- Ne pas dependre uniquement des couleurs.
- Conserver les protections et confirmations existantes.

Cette evolution est exclusivement ergonomique et ne bloque
pas la mise en service de la version v0.2.0.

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

Le changement de mode avertit si un lot est préparé dans l’onglet.
Pratiquer une recette avec une attribution et un retrait d’une fonction
archivée, revenir à la matrice, confirmer puis comparer les fiches. Rejouer
la confirmation et provoquer un conflit depuis un deuxième onglet.
Vérifier le refus du lot entier. Sans JavaScript, l’action sur les agents
cochés reste disponible. Sur écran tactile, vérifier le défilement dans la
zone de matrice et la barre d’action sous le tableau.
