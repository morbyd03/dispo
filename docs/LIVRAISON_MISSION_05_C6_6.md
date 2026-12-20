# Mission 05 · C6.6 · Harmonisation résiduelle, cartes par catégorie, C6-O06 et tactile

Réalisé avec la collaboration de ChatGPT (OpenAI), Codex et Claude Code.
Branche `fonctionnalite/c6-6`, créée depuis `780b3f6` (`developpement`
synchronisé). Aucun commit, aucun push. C6.7 n'est pas commencé.

## Avancement

| Sous-étape | Objet | État |
|---|---|---|
| C6.6-0 | Branche, recensement, instance de recette isolée | Fait |
| C6.6-A | Aperçus D et convention des hachures (G2, T04 reporté de C6.4c) | Réalisé, recette humaine à faire |
| C6.6-B | Composant commun « cartes par catégorie » | Réalisé |
| C6.6-C | Mon profil et fiches agents en cartes (lecture et édition) | Réalisé, recette humaine à faire |
| C6.6-D | C6-O06, demandes administratives | Maquette validée, réalisé (migration 0040), recette humaine à faire |
| C6.6-E | Résidus tactiles | Réalisé : 44 px sur mobile et pointeur tactile, aucun écart dans le périmètre |
| Recette humaine | Neuf étapes | Satisfaisante (20 décembre 2026), arbitrages validés, corrections O01 à O03 demandées |
| C6.6-O01 | Cartes de Mon profil et des fiches agents | Clos, contre-recette validée |
| C6.6-O02 | Décisions depuis la liste, une carte par agent | Clos, contre-recette validée |
| C6.6-O03 | Retrait de « Mes responsabilités » | Clos, contre-recette validée |
| Clôture | Suites complètes, image finale, consolidation | Faite : suites conformes après le correctif de l'outil de données fictives |

## Arbitrages du responsable (20 décembre 2026)

- **A-1** : la référence définitive est O07, soit une carte par catégorie
  avec des lignes compactes, commune aux matrices et aux fiches.
- **A-2** : une ligne par élément de demande indépendant. Les éléments
  indissociables restent ensemble, la structure métier et la traçabilité
  sont préservées. Aucune migration n'est prévue.
- **A-3** : les commentaires globaux sont supprimés des nouvelles demandes
  et des nouvelles décisions. Les commentaires historiques restent lisibles
  et les motifs par élément sont conservés. L'agent doit garder un moyen de
  justifier sa demande.
- **A-4** : les compteurs comptent les éléments restant à traiter. Le
  journal enregistre chaque élément, rattaché à sa demande. Les
  notifications restent regroupées quand c'est pertinent.

Validation de la maquette C6-O06, avec compléments (20 décembre 2026) :

- **J2** : justification facultative par élément, avec migration
  autorisée. Les commentaires globaux historiques sont conservés, sans
  recopie artificielle dans les éléments. Cette décision lève la réserve
  « aucune migration » d'A-2 pour ce seul champ.
- **Traitement indépendant** : chaque élément est accepté, refusé ou
  classé séparément. Les éléments indissociables restent ensemble. Le
  motif est obligatoire pour un refus. La demande reste en attente
  jusqu'au traitement de son dernier élément.
- **Classer sans suite**, troisième décision :
  - réservée aux demandes devenues sans objet ou dont la situation a
    changé depuis le dépôt ;
  - confirmation explicite et motif obligatoire, prérempli avec la cause
    connue et modifiable ;
  - aucun classement automatique et aucune modification des données
    métier ;
  - l'élément sort du compteur, et l'historique conserve le motif, la date
    et le gestionnaire. La décision est visible dans Mes demandes ;
  - un classement n'est assimilé ni à un refus ni à une acceptation.
- **Garanties** : contrôle des habilitations côté serveur, atomicité,
  protection contre les traitements concurrents et les doubles
  soumissions, journal par élément. Les anciennes demandes restent
  traçables.

## Recensement des points affectés à C6.6

| Point | Source | Traitement |
|---|---|---|
| Cartes par catégorie mutualisées | Pilotage du 17/12, étude C6.3b-6 | C6.6-B et C |
| C6-O06 | ARBITRAGES, rapport C6.3b | C6.6-D |
| Aperçus D et hachures (T04, I4) | Report de C6.4c | C6.6-A |
| D-O07, A1 (T01) | T04, section C6.6 | Déjà réalisé par G17 en C6.4c ; recette physique VER-17 en C6.7 |
| Cibles tactiles du formulaire D | T04, section C6.6 | 44 px confirmés en C6.6-E (mobile et pointeur tactile) |
| VER-21, part C6.6 | ARBITRAGES | Émulation tactile Chromium : matrices et demandes sans écart ; parts physiques en C6.7 |

## C6.6-A · Aperçus D et hachures

G2 s'applique désormais aussi aux aperçus D. Le non déclaré a un fond uni
avec graduations et ne porte aucune hachure ; il reste distinct de IND,
représenté en aplat avec son libellé. Les hachures sont réservées aux
anomalies temporelles : l'heure inexistante est hachurée, l'heure répétée
est tracée en tirets.

- `frise_civile.css` : la graduation des pistes lisibles est partagée par
  la frise horizontale et les aperçus. Le nombre de graduations majeures
  est réglable par `--frise-graduations`, à 6 par défaut et à 4 dans
  l'aperçu, pour suivre ses repères 00, 06, 12, 18 et 24 h.
- `declaration_disponibilite.css` : piste et légende unies ;
  `position: relative` ajouté à la piste.
- `composants/comparaison_disponibilites.html` : `frise-saut` et
  `frise-vide` sont exclusives, comme dans les autres frises.
- `CONVENTIONS.md` mis à jour : deux phrases décrivaient encore le non
  déclaré hachuré.

**Anomalie corrigée.** Dans le banc de comparaison (image C6.5, aperçu
chargé par requête), les créneaux de l'aperçu sortaient de leur piste,
faute de conteneur positionné. Le nouvel ajout de `position: relative`
les y replace. À confirmer en recette humaine sur le parcours réel.

Précision des horaires, transitions DST et règles de déclaration : rien
ne change. Les horaires détaillés, à la minute avec leur décalage UTC,
sont identiques avant et après. Captures :
`docs/captures/mission-05-c6-6/apercu-d-*`.

## C6.6-B et C · Cartes par catégorie

Le composant commun est décrit dans
[ARCHITECTURE](ARCHITECTURE.md#cartes-par-catégorie-c66).

- **Matrices** : `matrices.css` reprend les jetons communs. La vue par
  ligne est **identique au pixel près** avant et après, sur les matrices
  des qualifications et des fonctions, à 1 366 et 390 px, en clair et en
  sombre (8 captures sur 8).
- **Qualifications** : en lecture, une carte par catégorie. L'état
  réutilise `etat_cellule_matrice.html`, comme dans les matrices, et seules
  les dates renseignées s'affichent. En édition, les cartes sont repliables
  (`details`). Les catégories qui contiennent une qualification détenue ou
  modifiée s'ouvrent d'emblée : c'est le seul changement côté Python,
  limité à la présentation, dans `formulaires_agents.py`. La recherche par
  catégorie tient sur une ligne compacte.
- **Fonctions** : la carte « Fonctions attribuées » remplace les pastilles ;
  « Archivée » devient un état. En édition, les cartes « Fonctions à
  attribuer » et « Fonctions à retirer » présentent une ligne de 44 px par
  case à cocher. Le filtre de choix est conservé.
- **Habilitations** : la carte « Profils attribués » est suivie d'une carte
  par domaine de droits effectifs, avec leurs origines. En édition, cartes
  des profils et des domaines individuels ; provenance « Hérité » ;
  projection inchangée.
- Formulaires, champs, jetons `empreinte` et `revision_fiche`, attributs
  `data-*` des scripts et contrôles d'habilitation : **inchangés**. Les
  anciennes règles CSS des listes de fiches ont été retirées.

## C6.6-D · C6-O06, demandes administratives

Maquette validée : `docs/design/mission-05-c6/demandes.html`. Captures
de la réalisation : `docs/captures/mission-05-c6-6/demandes-*` et
`mes-demandes-*` ; l'état antérieur reste dans
`demandes-actuel-1440-clair.png`.

### Modèle et migration `0040_demandes_par_element`

Migration additive, sans reprise de données :
- `ElementDemandeProfil` : `justification` (texte facultatif de
  1 000 caractères au plus, vide pour les éléments existants),
  `traite_le` et `validateur` (nullables). Les éléments décidés avant
  C6.6 gardent ces champs vides : l'affichage reprend alors la date et le
  gestionnaire de la demande ;
- nouveau choix de décision `classe` (« Classé sans suite ») ;
- nouveaux états de demande : `classee`, quand tous les éléments sont
  classés, et `cloturee`, quand des refus et des classements se mêlent
  sans acceptation.

Les commentaires globaux (`commentaire` et `commentaire_decision`)
restent en base et s'affichent en lecture (« Commentaire du dépôt »,
« Commentaire de la décision ») pour les anciens dossiers. Ils ne sont plus
saisis. Le service n'écrase jamais un `commentaire_decision` existant.

### Décision par élément

- `decider_element` remplace `decider_demande` et s'exécute dans une
  transaction. Il vérifie dans l'ordre :
  - la visibilité de la demande selon les habilitations de l'auteur
    (`demandes_visibles`) et son état « en attente » ;
  - l'élément non décidé ;
  - la révision de la situation officielle (preuve signée de l'élément) ;
  - le motif, obligatoire pour un refus ou un classement ;
  - la confirmation explicite de sa propre demande.
- L'acceptation applique la modification par `appliquer_proposition`,
  inchangé, sauf si la situation est déjà satisfaite. Le refus et le
  classement **n'écrivent aucune donnée métier**.
- L'élément est écrit par une mise à jour conditionnelle (`decision` vide
  et demande en attente), qui libère `reserve_pour`. Une seconde décision,
  qu'elle vienne d'un rejeu, d'un double clic ou d'un autre gestionnaire,
  est refusée (« Cet élément a déjà été traité ») et toute la transaction
  est annulée.
- Journal : `demande_profil.element.accepte`, `.refuse` ou `.classe`, avec
  `element_demande_id`, rattaché à la demande (`objet_id`). Les écritures
  métier gardent leur propre entrée, avec `element_demande_id`.
- Clôture au dernier élément, par `etat_cloture` (`terminer`, entrée
  existante `demande_profil.<état>`). Le classement est neutre :

| Décisions des éléments | État de la demande |
|---|---|
| Toutes acceptées | Acceptée |
| Au moins une acceptation, et des refus ou des classements | Partiellement acceptée |
| Tous refusés | Refusée |
| Tous classés sans suite | Classée sans suite |
| Refus et classements, sans acceptation | Clôturée |

- **Classer sans suite** n'est proposé (et accepté par le serveur) que si
  une cause est connue : situation demandée déjà officielle, référence
  archivée ou inactive, situation changée depuis le dépôt, blocage. Le
  motif est prérempli avec cette cause et reste modifiable. Rien n'est
  classé automatiquement.

### Parcours du gestionnaire

- Compteur « N éléments à traiter · M agents ». La pastille de navigation
  compte les éléments restant à traiter (`compter_demandes`) et se met à
  jour dès la décision ; elle reste unique pour tous les dossiers.
- Une carte par dossier et une ligne par élément : opération, situation
  compacte « actuelle → demandée », justification de l'agent, alerte
  éventuelle, puis **Accepter**, **Refuser** et, si une cause existe,
  **Classer sans suite**.
- La confirmation s'ouvre sur la ligne : rappel de la décision, motif
  (obligatoire pour un refus ou un classement), case « Je confirme la
  décision sur ma propre demande » le cas échéant, puis Confirmer et
  Annuler. Une preuve de préparation, puis une preuve de confirmation
  signées, liées à la session, à l'élément, à la révision et à la décision,
  remplacent la page intermédiaire. Une situation modifiée entre-temps
  impose un nouvel aperçu (409).
- Les éléments déjà décidés d'un dossier encore ouvert restent visibles
  avec leur décision ; leur situation est celle du dépôt.
- Historique : une ligne par élément décidé, avec la décision, la date, le
  gestionnaire, la justification et le motif. Les commentaires historiques
  du dossier apparaissent sous la première ligne.
- Supprimés : « Aller à la décision », la page de confirmation globale,
  « Tout accepter / Tout refuser » et les commentaires globaux.

### Parcours de l'agent

- Dépôt : justification facultative par ligne et pour le grade ; le
  commentaire global disparaît.
- Mes demandes : une ligne par élément, dans l'ordre situation, votre
  justification, motif, effet (« Modification appliquée », « Situation
  officielle conservée », « Aucune modification de vos données » pour un
  classement), avec la décision, la date et le gestionnaire.

### Fichiers

- `models.py`, `migrations/0040_demandes_par_element.py` ;
- `services/demandes_profil.py` : `contexte_element`, `cause_classement`,
  `verifier_decision_element`, `etat_cloture`, `decider_element`,
  `compter_demandes` ;
- `demandes_profil.py` (vues), `formulaires_profil.py`
  (`DecisionProfilForm` supprimé, `champ_justification`) ;
- gabarits : `_resultats_demandes.html` (réécrit), `_ligne_demande.html`,
  `_situation_element_demande.html`, `_decision_element_demande.html`,
  `_motif_element_demande.html`, `_historique_demande.html`,
  `_commentaires_historiques.html` (nouveaux), `_detail_demande.html` et
  `_formulaire_demande.html` (adaptés). Supprimés :
  `confirmation_demande.html`, `_decision_demande.html`,
  `_element_demande.html` et `_resume_demande.html` ;
- `demandes_groupees.js` : suppression du choix groupé, focus sur la
  confirmation ouverte ; `profil.css` : bloc C6-O06.

## C6.6-E · Résidus tactiles

La règle commune (`theme.css`) porte les commandes à 44 px sous 800 px
**ou** avec un pointeur grossier (`pointer: coarse`). Mesures dans Chromium
avec émulation tactile, en clair et en sombre, sur Demandes à traiter, le
formulaire D, Mes demandes et les deux formulaires de demande :
- à 390 px : aucune commande ni case sous 44 px, aucun débordement ;
- à 1 440 px avec pointeur tactile forcé (tablette) : aucune commande sous
  44 px ;
- à 1 440 px à la souris : commandes de 38 px, densité PC prévue.

Aucune correction n'a été nécessaire dans le périmètre de C6.6. Hors
périmètre : le bouton « Réduire le menu » de la navigation PC mesure
38 px. Il n'est visible qu'au-dessus de 800 px et suit la même règle ; il
relève de la coque C6.4b et n'a pas été modifié.

## Recette humaine et corrections (20 décembre 2026)

La recette est globalement satisfaisante. Le responsable valide :
- le style d'action principale du bouton « Confirmer le classement » ;
- « Partiellement acceptée » pour un mélange d'acceptations et de
  classements ;
- la conservation des justifications et des motifs ;
- les hachures et les aperçus D.

Il demande trois corrections avant consolidation et fixe une règle
transversale.

### C6.6-O01 · Cartes de Mon profil et des fiches agents

- **Disposition** : les rangées de la grille laissaient un grand espace
  sous les cartes courtes. Les cartes sont désormais en colonnes en flux
  (`columns`) : chacune se place sous la précédente et le nombre de
  colonnes suit la largeur réellement disponible. La largeur minimale
  d'une colonne s'adapte au contenu : 20 rem par défaut, 15 rem pour les
  fonctions (`cartes-categories-etroites`), 26 rem pour les droits
  effectifs (`cartes-categories-larges`). À 1 440 px, cela donne quatre
  colonnes de fonctions, trois de qualifications et deux de droits ; une
  seule sur smartphone. Un intitulé long garde toute la largeur, et son
  état et ses dates passent dessous.
- **Chevron explicite** sur chaque catégorie repliable, orienté selon
  l'état (fermé, ouvert) ; zone de clic de 44 px.
- **États, couleurs, icônes et dates des matrices**, en lecture comme en
  édition (`composants/etat_cellule_matrice.html`) : « ✓ Valide »,
  « Expire bientôt », « Expirée », « Archivée », « Non attribuée ». Une
  seule date, la fin si elle existe, sinon le début, au format des
  cellules. Les fonctions affichent « Attribuée » ou « Attribuée
  (archivée) » comme la matrice des fonctions. Les droits effectifs
  affichent « ✓ Effective » ou « – Sans effet », comme la matrice des
  habilitations. Leurs origines (profils, attribution individuelle,
  prérequis manquant) restent sous le libellé.
- **Recherche par carte supprimée** dans Mon profil et les fiches agents,
  en lecture comme en édition. Les recherches des matrices collectives
  sont conservées. `filtres_choix.js` et `composants/widget.html` restent
  utilisés par l'ajout et la gestion des agents ; seuls leur chargement
  dans ces pages et les règles CSS du champ de recherche en carte sont
  retirés.
- Retirés : `_etat_qualification.html` (glyphe redondant), le symbole
  local `.symbole-qualification`, les container queries 2/3/4 cartes.
- Les matrices ne changent pas : leur vue par ligne garde sa grille.

### C6.6-O02 · Décisions depuis la liste

- **Une carte par agent** : tous ses dossiers en attente, même de natures
  différentes, y figurent, chacun avec un en-tête « Nature · déposé
  le… » et ses lignes. Les dossiers et les éléments restent distincts
  dans les données, le compteur et le journal. La pagination porte sur
  les agents (25 par page), triés par leur plus ancien dépôt.
- **Accepter, Refuser, Classer sans suite depuis la liste** : le
  formulaire de la ligne poste vers la liste (`demandes_a_traiter`, champ
  `demande`) et non plus vers la page de détail. Préparation, annulation
  et confirmation remplacent seulement la zone des résultats (en-tête
  `X-Dispo-Resultats`). Filtres, page et position de défilement sont
  conservés. L'annonce de la décision, le compteur, l'historique et la
  pastille de navigation sont actualisés sur place. Le focus va à la
  confirmation, puis à l'annonce.
- **Sans script** : la préparation réaffiche la liste filtrée ; la
  confirmation redirige vers la liste, à la carte de l'agent
  (`#agent-N`), ou vers « En attente » si l'agent n'a plus rien à traiter.
- **Garanties inchangées** : même vue de décision (`decider_sur_ligne`),
  mêmes preuves signées, mêmes contrôles et transactions. La demande
  postée doit appartenir au périmètre de l'utilisateur (404 sinon).
  L'élément doit appartenir à la demande (409). Le rejeu et la
  concurrence donnent 409 sans seconde écriture, et le CSRF reste exigé.
- **La page de détail est conservée** pour les accès directs (liens,
  notifications) : ses formulaires postent vers elle-même et y reviennent.

### C6.6-O03 · Retrait de « Mes responsabilités »

Vérification préalable : chaque lien de l'onglet (annuaire et ajout
d'agent, fonctions et qualifications collectives, import et export,
planning, journal, référentiels, demandes à traiter, habilitations) est
proposé par la navigation PC et par le menu mobile, selon la même règle
de droits. Pour un gestionnaire délégué, les droits « Personnel »,
« Assistance », « CSV » et « Fonctions » dépendent tous de la
consultation de l'annuaire, et ceux des qualifications de leur
consultation : la navigation affiche donc toujours l'entrée qui mène à
l'outil.
- Supprimés : la rubrique, `responsabilites()` (`fiches_agents.py`), la
  branche de `fiche_agent.html` et `_action_fiche.html`, son seul
  consommateur. Les classes `fiche-action*` restent utilisées par les
  onglets Compte et Demandes.
- Aucun droit, aucune règle ni migration modifiés.

### Règle transversale des confirmations

Consignée dans les
[conventions](design/mission-04-sexies-b/CONVENTIONS.md#confirmations-et-prévisualisations--règle-transversale-c66)
et la [feuille de route](../ROADMAP.md) :
- confirmation dans la carte ou la ligne ;
- modale pour les confirmations complexes, les prévisualisations et les
  lots ;
- aucun changement de page ;
- composants mutualisés ;
- contrôles côté serveur.

La revue des parcours existants est prévue dans un futur lot ergonomique.
La refonte de Mes demandes et du formulaire de dépôt côté agent est
reportée et consignée dans la feuille de route.

## Tests

| Ensemble | Résultat |
|---|---|
| Django ciblés après O01 à O03 (image `mission-05-c6-6`, réseau coupé) : 44 modules qui touchent le profil, les fiches, les droits, les qualifications ou les demandes | 613 réussis, 0 échec, 13 ignorés (scénarios qui exigent la base de concurrence sur disque) |
| Concurrence (`config.settings_concurrence`) : concurrence_profil, categories_qualifications, complement_quinquies_a | 34 réussis |
| `makemigrations --check` et `check` | Aucun changement en attente, aucun problème |
| JavaScript (`node --test`, tous les fichiers) | 128 réussis, 0 échec |
| Suites globales | Non exécutées, réservées à la consolidation |

Tests adaptés ou ajoutés pour C6-O06 (`test_demandes_groupees.py`) :
- traitement partiel : la demande reste en attente, l'élément restant
  reste réservé, le compteur diminue ;
- clôture, motif de refus obligatoire, rejeu refusé (409) sans seconde
  écriture, journal par élément ;
- classement sans suite : refusé sans cause, même forgé ; motif prérempli
  puis obligatoire ; aucune écriture métier ; affichage dans Mes demandes ;
- tous les éléments classés donnent une demande classée ; table complète
  de `etat_cloture` ;
- justification par élément au dépôt, sans commentaire global ;
  commentaires historiques lus et non dupliqués ;
- preuves forgées, transférées entre éléments, d'une autre demande, d'une
  autre session ou expirées ; perte de droit (403) et CSRF ; délégation
  hors périmètre (404, compteur nul) ; échec d'écriture entièrement
  annulé ;
- situation au dépôt affichée pour un élément décidé d'un dossier encore
  ouvert ;
- `test_concurrence_profil` : le helper suit `decider_element`, plus un
  scénario de deux gestionnaires décidant chacun un élément en parallèle
  (une seule clôture, chaque gestionnaire tracé sur son élément).

Tests ajoutés ou adaptés pour O01 à O03 :
- `test_decisions_depuis_la_liste_sans_page_de_detail` couvre :
  - la préparation, l'annulation et la confirmation depuis la liste
    filtrée ;
  - la redirection vers `#agent-N` sans script ;
  - la réponse partielle, avec l'annonce, le compteur, la pastille
    (`data-total-demandes`) et l'historique ;
  - le rejeu (409), sans seconde écriture ;
- `test_liste_refuse_demande_invalide_ou_hors_perimetre` : identifiant
  invalide (409), inexistant ou hors périmètre délégué (404), CSRF (403) ;
- `test_une_carte_par_agent_et_dossiers_distincts` : deux natures dans
  une carte ; décision rattachée au bon dossier, dans les données comme
  dans le journal ; un élément n'est jamais traité par un autre dossier ;
- `test_page_de_detail_conservee_pour_les_acces_directs` ;
- `test_annuaire_fiches` : plus d'onglet « Mes responsabilités », outils
  délégués présents dans la navigation ;
- `test_mission_04_quinquies_c4` : réécrit sur le parcours par élément
  depuis la liste. Il n'avait pas été adapté à C6-O06, faute de figurer
  parmi les 21 modules ciblés ;
- `test_correctif_c4bis` et le fragment de dépôt de C4 : justification
  par élément (A-3) à la place du commentaire global ;
- helpers et accès au contexte : `cartes_agents` remplace `demandes`.

Les modules qui décidaient par `decision_unitaire` (quater, quinquies_a,
categories_qualifications) passent sans modification de leurs assertions :
le helper décide désormais chaque élément par le service. Dans
`test_migration_demandes_groupees`, la lecture à l'état 0032 se limite aux
colonnes de cette migration, puisque 0040 n'y est pas encore appliquée.

## Recette isolée et mesures

L'instance `dispo-recette-c6-6` tourne sur un port local dédié, avec une
base en mémoire (`tmpfs`) et des données fictives : MARTIN Léa
(administratrice), BERNARD Hugo (profil « Gestion des qualifications
fictive ») et ROUX-DELACROIX-MONTAGNE Karim (nom long). Une seconde
instance, sur l'image C6.5 et avec le même jeu de données, sert de
référence « avant ». L'instance active et sa base n'ont pas été touchées.

Firefox sans interface (WebDriver BiDi) et Chromium sans interface (CDP,
avec émulation tactile sur mobile), clair et sombre :
- fiches et Mon profil à 1 440, 390 et 320 px : aucun défilement
  horizontal, aucun débordement de ligne ou de carte. Trois cartes par
  rangée à 1 440 px, une sur mobile ;
- les cases des cartes font au moins 44 px. Les seules cibles sous 44 px
  relevées sont des boutons préexistants de l'en-tête PC ;
- maquette C6-O06 : aucun débordement à 1 440 et 390 px, dans les deux
  navigateurs ;
- Demandes à traiter et Mes demandes réalisées, à 1 440 et 390 px, dans
  les deux navigateurs : aucun défilement horizontal ni débordement. Le
  jeu fictif couvre un élément devenu sans objet (classement proposé), une
  justification, une demande close par un classement et un refus
  (« Clôturée ») et une demande partiellement traitée.

### Mesures après O01 à O03

Firefox (BiDi) et Chromium (CDP, tactile sur mobile), à 1 440 et 390 px,
clair et sombre, zoom 100 % : Demandes à traiter, qualifications en
édition, fonctions et habilitations d'une fiche, Mon profil.
- Aucun défilement horizontal, aucun débordement.
- Cibles de 44 px au moins sur mobile. À 1 440 px, une ou deux commandes
  de 38 px pour la densité PC prévue, uniquement au pointeur fin.
- Parcours sur place, mesuré dans le navigateur à 1 440 et 390 px :
  - préparer un refus : l'URL ne change pas, l'écart de défilement reste
    sous 2 px et le focus va au motif ;
  - annuler : la confirmation se referme sur place ;
  - confirmer : l'annonce s'affiche, et le compteur passe de 5 à 4
    éléments.

Captures : `docs/captures/mission-05-c6-6/` (`demandes-carte-agent-*`,
`fiche-*-edition-*`, `fiche-habilitations-cartes-*`,
`profil-qualifications-cartes-*`).

## Validation technique finale

Image candidate `dispo-local-web:mission-05-c6-6-candidate`, construite
depuis l'arbre de travail. Suites lancées dans des conteneurs éphémères,
sans réseau, avec `/data` en mémoire.

| Vérification | Réussis | Ignorés | Échecs |
|---|---:|---:|---:|
| Django standard (1 299 tests) | 1 257 | 42 | 0 |
| Django avec `config.settings_concurrence` (1 299 tests) | 1 298 | 1 | 0 |
| JavaScript (`node --test`, 128 tests) | 128 | 0 | 0 |

Les ignorés sont ceux des lots précédents :
- 41 tests exigent une base SQLite sur disque et s'exécutent dans la
  configuration concurrence ;
- un test reste suspendu (`test_indicateurs_visuels_ssuap_et_inc`) ;
- ajouts de C6.6 : 9 tests, soit 1 290 → 1 299.

`check` est conforme. `makemigrations --check --dry-run --noinput` ne
détecte aucun changement. `collectstatic --clear` copie 210 fichiers et en
post-traite 630. `git diff --check` et `git diff --cached --check` sont
conformes.

### Correctif de l'outil de données fictives

La première exécution des suites complètes a échoué sur
`test_recette_disponibilites…test_c0_preserve_la_source_et_invalide_les_anciennes_confirmations`,
dans les deux configurations. Cause : la commande de développement
`regenerer_disponibilites_fictives` refusait les sauvegardes fictives à la
migration 0040.

Correctif autorisé le 20 décembre 2026 :
- `0040_demandes_par_element` est ajoutée à `MIGRATIONS_AVEC_IND`, et le
  message d'erreur est adapté ;
- le test vérifie que 0040 franchit le contrôle de version, et
  `0041_inconnue` sert désormais de migration inconnue.

La migration 0040 ne touche aucune table régénérée. Le module concerné
(5 tests), puis les deux suites complètes réussissent. Aucune nouvelle
recette humaine n'est requise pour cet outil de données fictives.

### Migration 0040

Vérifiée dans une base éphémère, de 0039 à 0040 puis retour :
- dossiers et éléments historiques identiques (états, commentaires,
  motifs, décisions, réservations, validateurs) ;
- nouveaux champs vides ;
- 21 déclencheurs SQLite conservés, un seul index ajouté (clé étrangère
  `validateur`) ;
- retour à 0039 sans perte.

### Tests réécrits

Les garanties initiales sont conservées :
- motif de refus obligatoire ;
- saisie conservée et aucune écriture après un échec d'écriture ;
- rejeu refusé (409) ;
- double droit et confirmation explicite pour traiter sa propre demande,
  avec la trace `auto_traitement` au journal ;
- CSRF ;
- brouillon de dépôt conservé, désormais par la justification de
  l'élément (A-3).

Dans l'historique du gestionnaire, le contrôle de l'état par dossier
devient un contrôle de l'état par élément, conformément à C6-O06. Les
trois états par dossier restent vérifiés côté agent.

## Image finale

| Élément | Valeur |
|---|---|
| Image Docker | `dispo-local-web:mission-05-c6-6-candidate`, étiquetée `mission-05-c6-6-final` sans reconstruction |
| Identifiant retourné par `docker image inspect` | `sha256:b4c5e89db7872b8f1fd47eee1ebea441c6050d8d5d17aff93a4311d11f168438` |
| SHA-256 du manifeste des sources | `dc5e8398beaef83200b33ab86f376cceee634831328a29d1c53efb8339000b17` |
| Branche et base | `fonctionnalite/c6-6`, sur `780b3f6` |

L'image est construite depuis l'arbre de travail de `app/`.
- Les empreintes des 518 fichiers suivis ou ajoutés sont identiques dans
  l'arbre de travail et dans le conteneur.
- Les six gabarits supprimés par le lot sont absents de l'image.
- Les instances temporaires de recette sont arrêtées ; l'instance active
  n'a pas été touchée.

## Limites et points ouverts

- **C6.7** :
  - VER-21 : appareils tactiles réels, zoom à 200 %, lecteurs d'écran ;
  - VER-17 : recette physique Android et iPhone ;
  - VER-22 : favicons et logos réels ;
  - VER-20 reste suivi.
- **Futur lot ergonomique** : revue et harmonisation des parcours qui
  confirment ou prévisualisent encore sur une page dédiée (règle
  transversale) ; refonte de Mes demandes et du formulaire de dépôt côté
  agent.
- La mise en page mobile en paysage n'a pas été capturée.

## Validations humaines

1. Plan, arbitrages A-1 à A-4 et maquette C6-O06 (J2, traitement
   indépendant, classement sans suite) : validés le 20 décembre 2026.
2. Recette humaine groupée : satisfaisante, arbitrages validés et
   corrections O01 à O03 demandées, le 20 décembre 2026.
3. Contre-recette O01 à O03 : validée le 20 décembre 2026.
4. Correctif de l'outil de données fictives, consolidation, commit, push
   et intégration dans `developpement` par avance rapide : autorisés le
   20 décembre 2026.

## Points de reprise

C6.6 est clôturé. Le prochain lot est C6.7 (consolidation et recette), à
ne commencer que sur demande explicite du responsable.

Relance d'une recette isolée : `relancer.sh`, `peupler.py`, `decider.py`,
`captures.mjs`, `chromium.mjs`, `decision.js` et `apercu.js`, dans le
dossier de travail de la séance (hors dépôt).

## Points soumis à la recette

- Le bouton « Confirmer le classement » prend le style d'action
  principale. Il se distingue ainsi de l'acceptation (vert) et du refus
  (style de danger).
- Une demande mêlant acceptations et classements, sans refus, est
  « Partiellement acceptée », comme avec des refus.

## Contre-recette courte (environ 8 minutes)

Instance candidate isolée, données fictives. Karim a deux dossiers en
attente, une qualification et une fonction ; Hugo a un dossier de
fonctions avec un élément sans objet.

1. Mon profil de Karim, puis la fiche de Hugo, onglets Fonctions,
   Qualifications et Habilitations, sur PC puis sur smartphone :
   - cartes compactes, sans espace vide entre elles, et chevrons ;
   - états et dates identiques à ceux des matrices ;
   - origines des droits visibles ;
   - aucun champ « Rechercher dans cette catégorie ».
2. Même vérification en édition (bouton crayon des fonctions, page des
   qualifications de la fiche).
3. Mon profil d'un gestionnaire : plus d'onglet « Mes responsabilités ».
   Chaque outil reste dans la navigation et le menu mobile.
4. Demandes à traiter :
   - une seule carte pour Karim, avec ses deux dossiers distincts ;
   - filtrer, faire défiler, puis Refuser sur une ligne : la confirmation
     s'ouvre dans la carte, sans changer de page ni perdre la position ;
   - Annuler, puis Refuser et confirmer avec un motif : annonce, compteur
     et historique actualisés sur place ;
   - la pastille disparaît après la dernière décision.
5. Ouvrir directement la page de détail d'une demande (lien de
   l'historique ou de Mes demandes) : décision possible, retour sur cette
   page.

## Recette humaine groupée (réalisée le 20 décembre 2026)

1. Aperçu D d'une déclaration qui recouvre une autre, puis d'une
   déclaration le jour du saut de printemps : fond uni, créneaux dans la
   piste, zone hachurée limitée à l'heure inexistante.
2. Mon profil d'un agent, onglet Qualifications : cartes, états et dates,
   sur PC et sur smartphone.
3. Fiche agent, onglets Fonctions, Qualifications et Habilitations, en
   gestionnaire : préparer un lot puis l'annuler. Les cartes contenant des
   qualifications détenues sont ouvertes.
4. Matrice des qualifications, vue « Par agent » : inchangée.
5. En agent : déposer une demande de deux fonctions, avec une
   justification sur une seule ligne.
6. En gestionnaire, dans Demandes à traiter : accepter le premier élément
   et vérifier que la demande reste en attente et que le compteur passe à
   1. Refuser le second sans motif (refusé), puis avec un motif.
7. Rendre un élément sans objet (attribuer la fonction depuis la fiche),
   puis « Classer sans suite » : motif prérempli, Annuler, puis Confirmer.
   La fiche de l'agent reste inchangée.
8. En agent, Mes demandes : décision, date, gestionnaire, motif et effet
   de chaque élément, sur PC et sur smartphone.
9. Deux onglets sur le même élément : confirmer dans l'un, puis dans
   l'autre. Message « déjà traité », aucune double écriture.
