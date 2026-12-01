# Référentiels de diSPo

Dans le menu **Configuration**, déplier **Référentiels** pour accéder aux
statuts de disponibilité, aux grades, aux fonctions, aux qualifications et
aux catégories de qualifications.
Le navigateur mémorise le dépliage. Le catalogue courant s’ouvre
automatiquement. Les filtres combinent l’état avec une recherche sur les
champs textuels du catalogue.

## Droits et confirmations

Chaque référentiel a une habilitation fonctionnelle qui couvre sa consultation
et ses opérations. Les administrateurs Dispo et les superutilisateurs actifs
les possèdent toutes. Une délégation peut couvrir un seul référentiel.
Django Admin affiche les référentiels en lecture seule. La gestion des
attributions individuelles ou collectives suit ses propres habilitations.
[Autorisations](AUTORISATIONS.md)

La modification d’un élément utilisé demande une confirmation. L’archivage,
la réactivation et la suppression demandent aussi une confirmation. Une
modification concurrente impose de rouvrir le catalogue. Chaque opération
effective et son entrée de journal sont enregistrées dans la même
transaction. Les codes des grades et des qualifications sont immuables.

## Données conservées

- Un grade archivé reste affiché pour les agents qui le possèdent. L’édition
  d’une fiche peut conserver ce grade et l’ajout d’un agent exige un grade actif.
- Les associations avec les fonctions archivées sont conservées lors de
  l’archivage. Une fonction attribuée reste protégée contre la suppression,
  même si le compte est inactif. Les fonctions décrivent l’organisation du
  centre. Elles sont indépendantes des groupes et permissions Django.
- Les qualifications archivées conservent leurs attributions et leurs dates.
  Elles figurent dans l’historique et sont retirées des choix pour une
  nouvelle attribution. Elles cessent de compter dans les calculs historiques
  SSUAP et INC. Après réactivation, les attributions encore valides peuvent
  de nouveau compter selon leurs dates.
- Les six codes `chef_ssuap`, `equipier_ssuap`, `permis_pl`, `chef_inc`,
  `equipier_inc` et `cod1` sont protégés contre la suppression pendant la vie
  des moteurs historiques. Cette protection devra être retirée avec ces
  moteurs après validation de leur remplacement.

La migration 0025 ajoute les versions de concurrence et associe les premiers
galons aux champs vides. La migration 0026 complète l’association de SAP2
lorsque son champ galon est vide. La migration 0028 introduit le catalogue
des habilitations. Les données personnalisées sont conservées.
[Galons](GALONS.md) · [Statuts de disponibilité](STATUTS_DISPONIBILITE.md)

## Catégories de qualifications

Le référentiel **Catégories de qualifications** indique l’ordre, le nom,
l’état et le nombre de qualifications associées, actives ou archivées.
Dans le référentiel **Qualifications**, choisir une catégorie existante
ou **Sans catégorie**. La gestion de chaque référentiel relève d’une
habilitation distincte.

L’archivage d’une catégorie conserve les qualifications, leurs attributions,
leurs dates et leur contribution à la couverture. Une catégorie archivée
reste visible là où ses qualifications sont consultables. Seules les
qualifications qui lui sont déjà associées peuvent la conserver.
L’édition permet aussi de les déplacer vers une catégorie active ou de
supprimer l’association. Réactiver une catégorie la rend de nouveau
sélectionnable. La suppression exige une catégorie archivée et sans
qualification associée.

La matrice et les listes consolidées par catégorie appliquent l’ordre
croissant, puis le nom et l’identifiant. **Sans catégorie** arrive en
dernier. Le filtre de la matrice repose sur l’identifiant et continue de
fonctionner après un renommage.

La migration 0029 crée les catégories issues des données existantes.
Sur une installation neuve, la migration historique 0007 crée huit
qualifications qui entraînent la reprise de **Conduite**, **Feux de
forêt**, **Incendie** et **SSUAP**. Chaque centre peut modifier son
référentiel. Les missions 08 et 09 puis la préparation de la v0.2.0
traiteront les dépendances historiques.
[Données et migration](MODELE_DONNEES.md) · [Recette du lot B](LIVRAISON_MISSION_04_QUINQUIES_B.md)

## Imports et qualifications collectives

L’import CSV peut conserver le grade et les fonctions archivés déjà attribués.
Il préserve les fonctions archivées existantes même si une cellule nomme
d’autres fonctions. Une qualification archivée explicitement renseignée à
`1` exige une attribution existante. Les retraits suivent le parcours de
confirmation habituel. Le format CSV reste identique.
[Import et export des agents](IMPORT_EXPORT_AGENTS.md)

Les confirmations d’import et de qualifications collectives relisent l’état
des référentiels utilisés et vérifient son empreinte dans la transaction.
Un changement de catégorie peut rendre obsolètes les confirmations
qui concernent ses qualifications. Un brouillon devenu obsolète doit
être préparé à nouveau.

## Recette humaine

1. Vérifier le menu avec un agent, un délégué, un administrateur Dispo et un
   superutilisateur. Déplier et replier les référentiels, puis ouvrir un
   formulaire et vérifier son lien actif. Contrôler le menu sur smartphone.
2. Modifier un élément utilisé dans deux onglets. Confirmer le premier
   changement et vérifier le refus du second. Vérifier les lignes du journal.
3. Archiver un grade, une fonction et une qualification déjà attribués.
   Vérifier les fiches et les dates existantes, puis essayer une nouvelle
   attribution et la suppression de ces éléments. Réactiver les trois.
4. Préparer un import et un lot de qualifications, puis modifier le
   référentiel concerné. Vérifier le refus des deux confirmations et
   l’absence d’écriture partielle.
5. Avec des libellés longs, comparer l’alignement des cartes avec et sans
   action **Supprimer**. Choisir le thème depuis la connexion, se connecter,
   se déconnecter et recharger la page. Contrôler le thème et le focus clavier.
6. Choisir un galon dans le catalogue, vérifier son affichage sur les
   écrans agents, puis retirer le galon. Comparer les dessins sur écran
   physique avec les références citées.
   [Galons](GALONS.md)

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Sélections dans le profil et les fiches

Les listes reprennent les référentiels configurés. Le grade se choisit seul,
tandis que les fonctions et qualifications peuvent être sélectionnées ensemble
pour déposer plusieurs demandes. Les filtres de recherche conservent les
choix cochés. Les références archivées apparaissent dans le profil lorsqu’elles
sont attribuées. Une fonction archivée déjà attribuée est retirable depuis la
fiche et depuis la matrice des fonctions. Une nouvelle attribution exige une
référence active. [Profil](PROFIL_PERSONNEL.md) · [Matrice](QUALIFICATIONS_COLLECTIVES.md)
