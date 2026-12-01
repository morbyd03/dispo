# Livraison de la mission 04 quinquies B

Le lot ajoute le référentiel des catégories de qualifications à diSPo.
Il part du lot A validé au commit `e2d5e2c3c54c1b0bf58f09a75276e0cd5ed4bea7`
sur la branche `fonctionnalite/profils-agents`.

| Élément | Livraison |
| --- | --- |
| Migration | `planning.0029_categories_qualifications` |
| Image Docker | `dispo-local-web:mission-04-quinquies-b` |
| Identifiant de l’image | `sha256:f06f002d0746823c60749829c369087a22d0469e05b4d2416cb7499e53fd60dc` |
| Environnement Docker | Python 3.13.18, Django 5.2.19 |
| Périmètre des essais | AsthePC, conteneur hors réseau, stockage temporaire et données fictives |

## Référentiel et habilitation

`CategorieQualification` possède une clé primaire stable, un nom, une
description facultative, un ordre, un état et une version. `Competence`
porte une clé étrangère facultative et protégée par `PROTECT`. La clé SQL
du nom empêche les doublons normalisés, même lorsque deux créations
se présentent simultanément.

**Configuration → Référentiels → Catégories de qualifications** indique
le nombre de qualifications associées, y compris les qualifications
archivées. Le parcours réutilise le service des référentiels, les formulaires
de confirmation, les révisions et le journal transactionnel. Le serveur
autorise la suppression définitive quand la catégorie est à la fois
archivée et inutilisée. Le catalogue et la confirmation indiquent le
motif d’un refus.

Le formulaire d’une qualification propose les catégories actives et
**Sans catégorie**. Il affiche aussi la catégorie archivée déjà attachée,
avec son état. Le service vérifie l’association courante dans la transaction.
L’utilisateur peut conserver ce lien, choisir une catégorie active ou
retirer l’association.

Le droit sensible `planning.administrer_categories_qualifications` est
la 25e habilitation du catalogue. Les administrateurs diSPo en disposent
automatiquement. Les délégués peuvent recevoir ce droit indépendamment
de l’administration des qualifications et de leur attribution aux agents.
Les profils existants conservent leurs droits attribués. La politique de
protection des comptes, la révocation des sessions et la lecture groupée
des habilitations s’appliquent au nouveau droit.

## Migration et décisions de réalisation

- La migration lit les qualifications par identifiant croissant. Elle
  réduit les suites d’espaces Unicode à un espace et supprime les espaces
  aux extrémités. Le repli de casse Unicode donne la clé de regroupement.
  Le premier libellé normalisé par identifiant donne le nom affiché.
  Les accents restent distinctifs. Par exemple, `Équipe mobile` et
  `éQUIPE MOBILE` se regroupent, tandis qu’`Equipe mobile` et
  `Équipe mobile terrain` conservent leur propre catégorie.
- Les catégories reprises commencent actives à l’ordre zéro. Les écrans
  groupés classent par ordre croissant, nom et identifiant, puis affichent
  **Sans catégorie** en dernier. Les autres tris gardent leurs critères.
  Le filtre de la matrice utilise l’identifiant de catégorie et une valeur
  dédiée pour les qualifications sans catégorie.
- L’inventaire porte sur les migrations existantes et sur des données
  fictives. La migration historique 0007 installe huit qualifications.
  La migration 0029 en déduit quatre catégories sur une base neuve.

| Catégorie reprise | Codes historiques |
| --- | --- |
| Conduite | `permis_pl`, `cod1` |
| Feux de forêt | `fdf1`, `fdf2` |
| Incendie | `chef_inc`, `equipier_inc` |
| SSUAP | `chef_ssuap`, `equipier_ssuap` |

Les modifications d’une catégorie déjà utilisée demandent la confirmation
des conséquences sur les qualifications associées. Les demandes de
modification gardent leur libellé historique et affichent séparément la
catégorie actuelle quand la qualification existe encore. Les nouvelles
entrées de journal des modifications de qualification enregistrent
l’identifiant de la catégorie. Les journaux existants gardent leurs
valeurs historiques.

## Effets de bord vérifiés

- **Attributions et couverture.** L’archivage conserve les états et les
  identifiants des qualifications, les relations d’attribution et leurs
  dates. Les essais SSUAP et INC donnent les mêmes résultats avant et
  après l’archivage. Une demande de qualification peut encore être traitée
  selon les droits et l’état de la qualification.
- **Confirmations.** L’empreinte des qualifications utilise l’identifiant
  et la révision de la catégorie. Une ancienne prévisualisation collective,
  un ancien formulaire individuel ou un ancien import contenant des
  colonnes de qualifications doit être préparé à nouveau. Un import sans
  colonne de qualification conserve son contrôle habituel. Les formats du
  CSV, ses codes stables et les confirmations de retrait sont conservés.
- **Autorisations.** Les tests vérifient les accès directs, le CSRF,
  l’absence de délégation automatique aux profils ordinaires et la
  révocation après un gain ou un retrait effectif du droit.
- **SQLite.** Les neuf définitions de déclencheurs et l’index
  `dispo_unique_email` ont été comparés entre les bases 0028 et 0029.
  Les contrôles d’intégrité et de clés étrangères passent. Les migrations
  0001 à 0028 gardent leur contenu. Les identifiants, dates, demandes,
  journaux et droits présents dans la base fictive sont conservés.

## Validation

| Contrôle | Résultat |
| --- | --- |
| Suite Django standard | 902 réussis, 32 ignorés, 0 échec ni erreur sur 934 tests, en 54,646 s |
| Suite Django sur fichier SQLite | 933 réussis, 1 ignoré, 0 échec ni erreur sur 934 tests, en 77,582 s |
| Suites JavaScript | 9 réussites, dont 7 pour la matrice et 2 pour les filtres |
| Sauvegarde et restauration | 2 réussites avec les scripts existants sur données fictives |
| Collecte statique, contrôle Django avec la base, `makemigrations --check --dry-run` | Réussis. Django ne signale aucune anomalie ni migration manquante |
| Installation neuve | Réussie. 8 qualifications historiques, 4 catégories et 25 habilitations |
| Montée d’une base créée en 0028 vers 0029 | Réussie. Regroupement, dates, demande, journal, index et déclencheurs vérifiés |
| `git diff --check` | Réussi |
| Firefox 160, thèmes clair et sombre | Liste à 1 440 × 900 et 390 × 844. À 390 × 844, contrôle de l’édition, de la confirmation d’archivage et de la sélection d’une catégorie archivée existante |

Les 31 tests nécessitant SQLite sur fichier réussissent dans cette
configuration, y compris la course de création de deux variantes d’un
même nom. Le diagnostic historique de couverture reste ignoré. Les tests
du lot B couvrent aussi le renommage, les états, les références bloquant
la suppression, les conflits de révision, les anciennes confirmations et
la conservation des données lors de la migration.

### Requêtes SQL

Les tests de budget du lot A restent actifs, avec 15 et 100 agents
fictifs et leurs plafonds d’origine. Les attributions et les catégories
sont chargées en bloc. Le référentiel calcule les compteurs dans la
requête de liste. Le tableau dénombre les requêtes complètes
de chaque page, avec des attributions et des demandes dans le jeu d’essai.
Les incréments ci-dessous ajoutent chacun une catégorie, une qualification
et un agent fictif par unité, en plus de la base initiale.

| Page | 3 ajouts | 18 ajouts |
| --- | ---: | ---: |
| Référentiel des catégories | 8 | 8 |
| Référentiel des qualifications | 8 | 8 |
| Matrice des qualifications | 14 | 14 |
| Gestion des agents | 12 | 12 |
| Fiche des qualifications | 15 | 15 |
| Mon profil | 11 | 11 |
| Demandes à traiter | 10 | 10 |

La présentation CSV utilise deux requêtes pour 100 lignes sans opération
de qualification et trois lorsque les qualifications et catégories sont
affichées.

## Recette humaine recommandée

Utiliser l’image livrée sur une instance isolée. Vérifier la montée depuis
une copie fictive 0028 avant toute décision d’application sur la recette
active.

1. Se connecter successivement comme administrateur diSPo, délégué aux
   catégories, délégué aux qualifications et agent. Vérifier les menus,
   les accès directs et la révocation après le retrait du droit dédié.
2. Créer une catégorie avec des espaces superflus. Essayer de la créer
   à nouveau avec une casse différente. Créer deux catégories de même
   ordre et vérifier leur classement, puis vérifier **Sans catégorie**.
3. Associer une qualification active et une archivée à la même catégorie.
   Vérifier le compteur. Dans deux onglets, renommer la catégorie et
   vérifier le refus de la seconde confirmation.
4. Archiver la catégorie. Vérifier ses qualifications, leurs états,
   les dates et la couverture. Modifier une qualification en conservant
   son lien, puis la déplacer ou la rendre sans catégorie. Essayer de
   créer un nouveau lien vers la catégorie archivée. Vérifier le filtre
   de matrice après renommage.
5. Contrôler le refus de supprimer une catégorie référencée. Réactiver
   la catégorie, refaire une association et vérifier qu’une catégorie
   archivée vide peut être supprimée après confirmation.
6. Préparer un lot de qualifications et un import CSV. Modifier la
   catégorie concernée puis confirmer les anciens aperçus. Vérifier le
   refus et préparer de nouveaux aperçus. Refaire le parcours sur
   smartphone physique, dans les deux thèmes.

## Limites et validation restante

La recette tactile et la décision d’appliquer la migration à la recette
active relèvent de la validation humaine. Les captures Firefox utilisent
des pages rendues par Django avec données fictives. La reprise sur une
base neuve dépend des qualifications historiques de la migration 0007.
La sortie de cette dépendance relève des missions 08 et 09 et de la
préparation finale de la v0.2.0.

Un retour à 0028 convertit les associations en libellés courants. La
restitution des variantes textuelles d’origine et des données exactes
d’avant migration passe par la sauvegarde correspondante.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.
