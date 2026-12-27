# Architecture de Dispo

## Principes directeurs

- Stabilité avant rapidité de développement.
- Simplicité avant complexité technique.
- Séparation des responsabilités.
- Normalisation des données relationnelles.
- Référentiels configurables.
- Intégrité des données garantie par la base.
- Permissions indépendantes des fonctions opérationnelles.
- Migrations sans perte de données.
- Tests automatisés adaptés à chaque domaine.

## Domaines fonctionnels

- Comptes et authentification.
- Agents, grades et fonctions.
- Compétences et qualifications.
- Disponibilités.
- Couverture opérationnelle.
- Communications internes.
- Logistique et inventaires.
- Pharmacie.

## Organisation technique

Dispo privilégie une architecture monolithique modulaire.

Les domaines métier sont séparés dans le code, tout en
partageant une application et une base relationnelle.

Les interfaces utilisent des services métier dédiés.

L’annuaire et les fiches utilisent le périmètre de consultation défini
dans `planning.autorisations`. La fiche et **Mon profil** partagent un
gabarit, des composants et les présentations des qualifications et des
habilitations. Les formulaires individuels réutilisent les services
d’identité, d’attribution et de confirmation. Les onglets et accordéons
affichent un seul jeu de champs dans le navigateur. Les formulaires
personnels et les anciennes routes adressant le profil de l’auteur
utilisent les mêmes services et retournent vers `/profil/`. La cible
et les habilitations effectives déterminent les opérations accessibles.

Le fragment d’annuaire et la page complète utilisent une même sélection
SQL autorisée. La requête partielle indique `X-Dispo-Resultats: 1`. Les
deux variantes utilisent `Vary: X-Dispo-Resultats` et les en-têtes
interdisant la mise en cache. Le navigateur temporise la recherche et
ignore les réponses des requêtes annulées.

Gunicorn 23 utilise un worker gthread avec quatre threads HTTP. Django
ouvre ses connexions SQLite dans le thread propriétaire et les ferme à
la fin de la requête selon sa configuration par défaut. Les écritures
continuent de se sérialiser avec les transactions SQLite `IMMEDIATE` et
un délai d’attente de verrou de 20 secondes. Le superviseur maintient
purges et courriels dans des processus distincts. La configuration et
ses limites de charge sont détaillées dans le guide.
[Configuration](CONFIGURATION.md#serveur-http)

Les calculs de couverture ne modifient pas les référentiels
et ne déterminent pas la structure des agents.

## Bibliothèque commune et réutilisation

Principe validé par le pilotage le 18 décembre 2026.

diSPo doit disposer d’une bibliothèque graphique et fonctionnelle
commune, unique, documentée et évolutive. Tous les modules réutilisent
prioritairement les fondations, composants, gabarits et services
existants.

- Réutiliser avant de créer.
- Étendre avant de dupliquer.
- Différencier uniquement lorsque le besoin métier le justifie.
- Mutualiser progressivement les fonctionnalités réellement communes.
- Préserver les particularités métier et les habilitations spécifiques
  de chaque module.
- Vérifier les composants existants avant toute création.
- Documenter les nouveaux composants réutilisables.
- Vérifier leurs consommateurs existants lors d’une évolution.
- Maintenir une cohérence graphique et ergonomique entre tous les
  modules, sur PC et smartphone.
- Éviter la généralisation prématurée et la surarchitecture.

Exemple : les modules Inventaire et Pharmacie doivent pouvoir partager
les mêmes gabarits, composants et services de gestion des stocks, sauf
différence métier justifiée.

Les fondations actuelles sont décrites ci-dessous
([Fondations des interfaces](#fondations-des-interfaces)) et dans les
travaux de C6. Un catalogue des composants applicatifs est prévu à
terme, en s’appuyant notamment sur ces travaux. Ce principe est une
règle de conception : il n’engage aucun développement de bibliothèque
à ce stade.
[Galerie C6](design/mission-05-c6/README.md) ·
[Conventions ergonomiques](design/mission-04-sexies-b/CONVENTIONS.md)

### Cartes par catégorie (C6.6)

Composant commun de `planning/css/composants.css` (arbitrage A-1, référence
C6.3b-6-O07) : une carte par catégorie, ses éléments en lignes compactes,
intitulé complet à gauche, état, dates et commandes à droite.

- **Disposition (C6.6-O01)** : colonnes en flux (`columns`). Leur nombre
  suit la largeur réellement disponible. Chaque carte se place sous la
  précédente sans rangée imposée, donc sans espace vide sous les cartes
  courtes ; une seule colonne sur smartphone. La largeur minimale d'une
  colonne suit la longueur habituelle des lignes : `--cartes-categories-largeur`
  (20 rem), `cartes-categories-etroites` (15 rem, fonctions) et
  `cartes-categories-larges` (26 rem, droits effectifs). Un intitulé trop
  long fait passer l'état et les dates sous lui au lieu d'être comprimé.
- **Cartes repliables** : `details` avec un chevron explicite, vers le bas
  quand la carte est fermée, vers le haut quand elle est ouverte. Les
  catégories qui contiennent un élément détenu s'ouvrent d'emblée.
- **États et dates** : ceux des matrices (`composants/etat_cellule_matrice.html`),
  en lecture comme en édition : icône, libellé et couleur identiques.
  Une seule date au format des cellules, la fin si elle existe, sinon le
  début (`_dates_fiche_qualification.html`). Les droits effectifs
  reprennent les états des matrices d'habilitations (« ✓ Effective »,
  « – Sans effet »), avec leurs origines sous le libellé.
- Pas de recherche par carte dans Mon profil ni dans les fiches agents ;
  les recherches restent dans les matrices collectives.
- Classes : `cartes-categories` (conteneur), `cartes-categories-grille`,
  `carte-categorie` (`section`, `details` ou `fieldset`),
  `carte-categorie-titre` (`h3`, `summary` ou `legend`),
  `carte-categorie-lignes`, `ligne-carte`, `ligne-carte-intitule`,
  `ligne-carte-details`, `ligne-carte-complement` (pleine largeur sous la
  ligne) et `carte-categorie-vide`.
- Jetons : `--carte-categorie-bordure`, `--carte-categorie-rayon`,
  `--carte-categorie-titre-marge`, `--ligne-carte-marge`,
  `--ligne-carte-separateur`, `--cartes-categories-ecart`,
  `--cartes-categories-largeur`.
- Consommateurs :
  - la vue par ligne des cinq matrices, qui reprend les jetons mais garde
    sa grille, car ses cellules de tableau sont replacées par
    `disposerFiche` ;
  - les onglets Fonctions, Qualifications et Habilitations de Mon profil
    et des fiches agents, en lecture comme en édition ;
  - les demandes administratives, qui gardent des rangées (`demandes-grille`)
    pour qu'une confirmation ouverte ne déplace pas les autres cartes.
- Seule la présentation est commune. Formulaires, jetons de révision et
  d'empreinte, demandes et contrôles d'habilitation restent propres à
  chaque écran.

## Fondations des interfaces

Les gabarits diSPo partagent la feuille `planning/css/theme.css`, le
thème par appareil et les ressources tierces locales. Les classes des
listes et formulaires existants s’appuient sur les mêmes primitives.
Les pages de gestion denses conservent leurs conteneurs à défilement
interne. [Conventions de réutilisation et recette C1](LIVRAISON_MISSION_04_SEXIES_C1.md)

Les composants C3 réutilisent les formulaires et URL Django pour les
panneaux, les confirmations et la consultation dynamique. Les matrices
réorganisent leurs cellules sans intervenir dans les lots métier.
La préférence d’ordre appartient au compte et à la matrice. Une
révision compare les écritures concurrentes. Le thème et le menu
latéral restent propres à l’appareil.
[Composants et contrats C3](LIVRAISON_MISSION_04_SEXIES_C3.md)

Les parcours publics d’accès et de récupération partagent
`registration/base_compte.html`. Les champs Django des pages de
compte, des référentiels et du CSV utilisent les composants C3.
Le journal garde un seul rendu de ses événements, présenté en
tableau sur ordinateur et en cartes sur mobile. Les aperçus F3
restent des pages dédiées avec les formulaires de confirmation
des vues existantes.
[Inventaire et réutilisation en sexies D](LIVRAISON_MISSION_04_SEXIES_D.md)

### Évolution Mission 05 · C6.3a

Le socle reste en CSS natif. `planning/css/theme.css` définit le thème clair,
sombre ou système et les primitives d’interface. `--contour-focus` réutilise
`--focus` pour les éléments focalisés. `--bordure-controle` identifie les
champs et `--border` sert aux séparateurs décoratifs. `--taille-champ` impose
un plancher de 16 px aux champs de saisie, listes déroulantes et zones de
texte jusqu’à 800 px, en paysage jusqu’à 950 × 540 et avec un pointeur
grossier. Ces conditions couvrent la navigation mobile et les formats tactiles
qui conservent une disposition PC. Les recherches et filtres de l’annuaire
reprennent `--cible-tactile` (44 px à la taille racine usuelle).

| Feuille | Rôle et consommateur |
|---|---|
| `composants.css` | `--selection-statut` dessine le trait persistant d’une tuile de D ou de l’éditeur. Le focus est un contour distinct. |
| Frises civiles | `--repere-heure-inexistante` et `--repere-heure-repetee` alimentent les pistes, mini-frises et aperçus. Les contours pointillés du saut et la séparation en tirets des occurrences restent visibles en contraste forcé. |
| Éditeur hebdomadaire | `--selection-creneau`, `--repere-conflit` et `--repere-heure-courante` portent les repères affichés par l’éditeur. Le trait de sélection reste visible en même temps que le focus. |
| Feuilles de parcours | Les corrections de focus, de bordures ou de contraste forcé sont placées auprès des contrôles ou repères concernés. Les gabarits continuent de fournir les libellés, états et détails horaires. |

Les segments gardent les couleurs configurées au centre, via
`--couleur-statut` et `--texte-statut`. Les cellules, créneaux, poignées et
commandes temporelles gardent leurs propres contraintes de densité et
d’interaction. Le déplacement animé des colonnes respecte
`prefers-reduced-motion` dans `ordre_matrices.js`.
Le réglage de mouvement laisse utilisables le défilement et le recalage
fonctionnel des roues.

Les dimensions validées sont consignées avec leur premier consommateur.
C6.3b applique G9/G11/G12 aux composants administratifs et G10/G15 à la
navigation générale, avec un en-tête de 64 px sur PC et de 56 px sur mobile
plus la zone de sécurité (voir ci-dessous). C6.4a intègre les valeurs
52/42/5/4 px et la colonne de 100 px dans la frise PC, avec le cadre G11
et le fond uni G2. C6.4b intègre la barre de commandes PC (G6) et
supprime la légende PC (G8).
Ce complément C6 s’appuie sur le registre pour la consolidation DEC-02.
[Arbitrages](audits/mission-05-c6/ARBITRAGES.md) ·
[Synthèse C6.2](design/mission-05-c6/SYNTHESE_C6_2.md)

### Évolution Mission 05 · C6.4a

`frise_civile.css` porte la présentation commune des segments, des
anomalies civiles et des infobulles. Le calendrier personnel, le
formulaire de déclaration et ses aperçus chargent cette feuille.
La variante `.frise-horizontale` fournit l’axe, la grille des jours,
le quadrillage des pistes et les repères de la frise PC. La vue
Semaine partage `_semaine_personnelle.html` entre lecture et édition.
Le panneau, les poignées, les commandes et les états de brouillon
relèvent de l’éditeur hebdomadaire.

Le conteneur expose les dimensions `--frise-date`, `--frise-ligne`,
`--frise-creneau`, `--frise-espace-creneau`, `--frise-arrondi` et
`--frise-axe-hauteur`. La hauteur des lignes suit le contenu et l’heure
répétée laisse deux niveaux distincts dans la piste. Chaque segment
utilise les positions civiles `--gauche` et `--largeur`, les couleurs
`--couleur-statut` et `--texte-statut` et, si nécessaire, sa classe
d’occurrence. Sa bordure n’intervient pas dans le calcul de sa largeur.
`frise_civile.js` adapte les libellés à la place disponible, les remesure
après une projection et affiche le détail accessible au survol ou au
focus. Le serveur positionne le repère courant à partir de sa référence
temporelle. L’horloge existante de l’éditeur prend ensuite le relais.

En mission 06, le planning collectif pourra charger cette feuille,
réutiliser les classes d’axe, de piste et de segment, ainsi que la mesure
des libellés, et composer ses propres lignes et couches d’événements.
La frise civile rend les portions déjà autorisées. La disposition par
agent, les habilitations, la sélection et les actions seront celles du
planning collectif. Les dimensions du calendrier personnel servent de
référence et peuvent être adaptées aux contraintes de la vue collective.
[Livraison C6.4a](LIVRAISON_MISSION_05_C6_4A.md)

### Évolution Mission 05 · C6.4b

`_commandes_calendrier_personnel.html` porte la barre unique des
calendriers PC. Elle sert la Semaine, en lecture et en édition, et le
Mois. Ses éléments réutilisables :
- `_periode_calendrier.html` : libellé de période commun au bouton du
  mini-calendrier et à son repli sans JavaScript ;
- `_bouton_declarer_calendrier.html` : variante `libelle` pour le bouton
  « + Déclarer » de la barre. Le `+` rond reste celui du mobile ;
- `.calendrier-actions-secondaires` : groupe des actions de droite. Le
  brouillon de l’éditeur actualise les dates de ses liens et contrôle le
  départ.

Le bouton de période est la commande unique du mini-calendrier : menu
ancré, ou panneau latéral en grand format.
La barre est collante et solidaire de la carte. En édition, elle reprend
la gouttière de défilement mesurée (`--gouttiere-editeur`). Les couches
d’une carte qui ont leur propre `z-index` doivent rester isolées pour ne
pas recouvrir les menus de la barre : la carte du Mois porte `isolation:
isolate` (C6.4b-O01). Les commandes mobiles relèvent de C6.4c.
[Livraison C6.4b](LIVRAISON_MISSION_05_C6_4B.md)

### Évolution Mission 05 · C6.4c

Commandes mobiles du calendrier personnel (G7, G8, G16, C6-O03, C6-O04).
Composants réutilisables :
- `_barre_calendrier_mobile.html` : barre basse fixe à deux lignes,
  période et « … », puis sélecteur segmenté Jour · Semaine · Mois. Une
  seule ligne en paysage ;
- `_menu_calendrier_mobile.html` : contenu du menu secondaire commun
  (`composants/menu_secondaire.html`), en liste ancrée. Les réglages
  sont des boutons d’envoi du formulaire caché de
  `_commandes_calendrier_mobile.html` ;
- `_puce_agent_calendrier.html` : puce compacte de l’en-tête qui déplie
  la ligne du sélecteur d’agent, en gestion ou consultation d’autrui ;
- `_details_transition_atypique.html` : détail d’une transition
  atypique, commun à la Semaine PC et à la frise mobile ;
- `composants/selecteur_roues.html`, `selecteur_roues.mjs`,
  `selecteur_roues.css` : feuille basse Date / Heure / Minute (G17) du
  formulaire de déclaration mobile. Elle calcule les heures civiles dans
  le fuseau de l’installation (`data-fuseau`) et n’écrit que dans les
  champs classiques, envoyés inchangés.

`preferences_calendrier.py` lit et valide les préférences mobiles du
compte et porte la vue d’écriture groupée, utilisée par le menu « … » et
par la rubrique Préférences de « Mon profil ». Les deux pages lisent les
préférences avec le profil du compte (`JOINTURE_PREFERENCES`, jointure
externe), sans requête supplémentaire. `lire_preferences` ne fait sa
propre requête que si la relation n’a pas été jointe. La vue Mes disponibilités
calcule `url_journee` pour chaque journée selon la vue de destination.
Le PC est inchangé, à l’exception du « … » du Mois PC, retiré avec la
légende (G8).
[Livraison C6.4c](LIVRAISON_MISSION_05_C6_4C.md)

### Évolution Mission 05 · lot E, EA

Calendrier de sélection de dates commun aux parcours « Copie dates » et
« Supprimer dates » du lot E.
[CDC E](CDC_MISSION_05_E.md) · [Livraison EA](LIVRAISON_MISSION_05_EA.md)
- `selection_dates.py` : `projeter_mois_selection` réutilise
  `projeter_calendrier` et `projeter_frise` sur un seul mois (six
  semaines ISO au plus) et applique `bornes_selection` par usage
  (`source`, `cible`, `suppression`). Aucun identifiant de créneau ni
  borne horaire exacte n’est exposé. `resumer_jour_mois`
  (`calendrier_personnel.py`) est partagé avec le calendrier mensuel.
- `GET api/disponibilites/selection/mois/?usage=…&mois=AAAA-MM[&agent=…]`
  (`selection_dates_mois`) : droits d’écriture vérifiés par `_cible`
  (gestion d’autrui, agent actif), historique d’autrui selon
  `HISTORIQUE_DISPONIBILITES`, réponse non mise en cache, 400 pour un
  usage ou un mois invalide.
- `selection_dates.mjs` et `selection_dates.css` : montage automatique sur
  `[data-selection-dates]` (`data-url`, `data-usage`, `data-mois`,
  `data-agent`, `data-semaine="basculer|evenement"`). Sélection
  conservée entre les mois, clic, clic glissé, Maj + clic, semaine ISO,
  appui long puis glissement, mode « Du… au… » (ex-« Période », EC-O03) par deux appuis, clavier
  (flèches, Début/Fin, Page précédente/suivante, Espace, Maj + flèche).
  Sur mobile, le balayage horizontal change de mois avec les règles du
  calendrier personnel (`axeDuGeste`, `pasDuBalayage`, `BALAYAGE`).
  L’appui long prime sur le balayage, et le défilement vertical reste
  natif (EA-O01).
  Événements `selection-dates:changement` et `selection-dates:semaine` ;
  interface `racine.selectionDates` (`dates`, `definir`, `effacer`,
  `mois`). Les fonctions de sélection sont pures et testées.
  L’en-tête et le choix des mois reprennent les classes de
  `mini_calendrier.css`, les cases les mini-frises de
  `calendrier_personnel.css`. `mini_calendrier.js` n’est pas réutilisé :
  il est lié à son panneau et à la navigation par lien.
- Le support de recette temporaire de EA (`selection_dates_recette`) a
  été retiré en EB.

### Évolution Mission 05 · lot E, EB

Parcours « Copie dates » sur la route conservée `copier-journee/`
(`copier_journee`, Q5).
[CDC E](CDC_MISSION_05_E.md) · [Livraison EB](LIVRAISON_MISSION_05_EB.md)
- `copier_dates.html` : contenu `[data-copie-dates]`, page autonome sur
  mobile et contenu de la modale sur PC. Deux instances EA à montage
  différé (`#copie-sources`, `#copie-cibles`,
  `data-semaine="evenement"` pour les cibles). Le formulaire porte
  `sources` et `ancres` (ISO séparées par des virgules) et les
  `substitution_<id>` demandées par le serveur. La vue
  `copier_journee_disponibilites` borne et dédoublonne les dates, puis
  passe par `_preparer_apercu` : aucune écriture avant la confirmation.
- `copie_dates.mjs` : motif (`decalagesMotif`), écarts interdits entre
  ancres (`ecartsInterdits`, `ancreEnConflit`, `ancresEnCollision`) et
  journées calculées (`joursCibles`), en fonctions pures et testées.
  Étapes mobiles (`data-etape`), aperçu dans la même surface, et
  confirmation selon le contrat classique (`confirmation_classique.mjs`,
  409, 403, incertitude, rejeu). Retourne `{peutFermer, terminer}` à la
  modale.
- `modale_disponibilite.mjs` ouvre `[data-declaration]` ou
  `[data-copie-dates]`, cette dernière en `dialog.copie-dates-modale`
  large. Un `dialog[open]` neutralise le balayage du calendrier personnel
  et les raccourcis de l’éditeur hebdomadaire.
- Extension de `monterSelectionDates(racine, options)` :
  - `contrainte(iso, selection)` renvoie la raison d’un refus. Une date
    non choisie est alors désactivée (`data-incompatible`), une date déjà
    choisie est signalée (`data-collision`). Les ajouts par période sont
    évalués progressivement ; les retraits ne dépendent que des bornes.
  - `decorer(cellule, iso, selection)` ajoute les repères du parcours.
  - `libelleNombre(n)` remplace le libellé du compteur.
  - Méthodes `basculer(iso)` et `actualiser()`. Le montage automatique
    ignore `[data-montage-differe]`.
- Q4 : `confirmer_disponibilites(..., accuse_decalage=False)`. Pour une
  copie dont le plan recalculé contient `decalage_jour_semaine`,
  `_confirmer` lève `AccuseDecalageRequis` sans accusé. La vue répond 400
  (JSON `accuse_decalage_requis` en parcours classique). L’aperçu fournit
  la case obligatoire `accuse_decalage`.

### Évolution Mission 05 · lot E, EC

Aperçu collectif mensuel Avant / Après, commun à la copie (EB) et à la
suppression (ED) de dates.
[CDC E §10](CDC_MISSION_05_E.md#10-prévisualisation-collective) ·
[Livraison EC](LIVRAISON_MISSION_05_EC.md)
- `apercu_collectif.py` : `projeter_apercu_collectif(auteur, droits,
  profil, plan, statuts, reference, fuseau, operation=)`. Pour chaque
  mois contenant une journée de `plan.apercus_jours`, grille ISO lue par
  `projeter_calendrier` (droits et bornes de lecture inchangés). Les
  journées concernées reçoivent l’effet du calculateur, les mini-frises
  et plages Avant / Après issues de `ApercuJour`, et la source. Retourne
  aussi les semaines ISO, la synthèse par effet, les effacements et les
  changements d’heure.
- `_apercu(..., operation=)` ajoute `collectif` au contexte lorsque
  l’opération appartient à `OPERATIONS_COLLECTIVES` ; la préparation et
  le conflit 409 transmettent l’opération. Le gabarit d’aperçu commun
  inclut alors `composants/apercu_collectif.html` à la place de la liste
  classique.
- `apercu_collectif.mjs` : `monterApercuCollectif(racine)` (bascule
  `data-etat`, `data-masquer-inchangees`, détail cloné depuis
  `[data-detail]`) et synchronisation de la commande de confirmation sur
  les champs obligatoires (`conditionsRemplies`). Montage automatique
  sur la page autonome, explicite dans `copie_dates.mjs`.
- `apercu_collectif.css` : effets `data-effet` (couleur, bordure,
  symbole), barre de commandes collante `.apercu-actions-collectives`.
- EB-O03 et EC-O03 : `selection_dates.mjs` distingue
  `annoncer(texte, {discret, visible})` : le texte peut être annoncé dans
  une région vivante masquée tandis que la consigne visible est effacée
  ou remplacée (« Choisissez la date de début. », « Choisissez la date
  de fin. »).
- EC-O01 et EC-O02 : `data-nombre-mois` règle la disposition des mois ;
  `collectif.alertes` fournit la synthèse des avertissements, affichée
  dans le résumé d’un `details`.

### Évolution Mission 05 · lot E, EC bis

Répétition bornée des motifs sur les cibles de copie.
[CDC E §6](CDC_MISSION_05_E.md#répétition-bornée-ec-bis-arbitrage-du-27-décembre-2026) ·
[Livraison EC bis](LIVRAISON_MISSION_05_EC_BIS.md)
- Commande `copier` : champ facultatif `periodes` (`[[debut, fin], …]`),
  absent des commandes sans période, dont l’empreinte est inchangée.
  La vue lit `periodes=debut/fin,…` (`_periodes_copie` : format, bornes
  inversées et chevauchements refusés, longueur bornée).
- `services/disponibilites.py` : `rythme_motif`, `periodes_disjointes`,
  `nombre_journees_cibles` (plafond compté sur les journées réelles) et
  `motif_copie(sources, ancres, periodes=())`. Chaque période répète le
  motif depuis son début tous les `rythme` jours et s’arrête à sa fin ;
  les collisions passent par le contrôle existant des destinations en
  double (`collision_ancres`) ; toute journée hors période lève
  `hors_periode`. `copier(..., periodes=())` ajoute l’avertissement
  `motif_incomplet(ancre, avant=ancre, apres=dernière journée)`.
- L’aperçu collectif ajoute `collectif.motifs_incomplets` à la synthèse
  « À vérifier » et au détail (`li[data-motifs-incomplets]`). La liste
  des décalages de jour de semaine est limitée à quatre dates (ECbis-O02 :
  synthèse et détail raccourcis, avertissements repliés au montage).
- `selection_dates.mjs` : options `plage(debut, fin, origine)` et
  `complement {nombre, effacer}`. Sans elles (sources, ED), le
  comportement est inchangé. Avec elles, tout ajout par plage est confié
  au parcours, qui renvoie le message à afficher. ECbis-O01 : `changer`
  sans message efface le message caduc ; `effacerMessage()` fait de même
  pour les changements tenus par le parcours.
- `copie_dates.mjs` : état `periodes`, fonctions pures `rythmeMotif`,
  `joursPeriode`, `couverturePeriodes`, `motifsIncomplets` et
  `refusPeriode`, identiques au calcul serveur ; liste
  `[data-periodes-copie]` avec retrait individuel ; journées couvertes
  `data-cible="periode"` et `data-debut-occurrence`, non retirables au
  clic.

### Évolution Mission 05 · lot E, ED

Parcours « Supprimer dates ».
[CDC E §11](CDC_MISSION_05_E.md#11-suppression-collective) ·
[Livraison ED](LIVRAISON_MISSION_05_ED.md)
- Route `supprimer-dates/` (nom `supprimer_dates`), vue
  `supprimer_dates_disponibilites` : page ou contenu de modale (GET),
  préparation de la commande existante `supprimer_jours` (POST, `jours`
  ISO, plafond de 1 500, aucune écriture). `navigation.py` la rattache à
  « Mes dispos ». Commande « Supprimer dates » après « Copie dates »
  (`url_supprimer_dates`, barre PC et menu « … » mobile).
- `parcours_collectif.mjs` : `monterConfirmationCollective(page, …)`,
  extrait de `copie_dates.mjs` sans changement de comportement (aperçu
  serveur, confirmation chiffrée dans l’onglet, 200, 409, 400, 403,
  incertain, reprise). Utilisé par la copie et la suppression ;
  paramètres `nom`, `etapeSelection`, `selecteurAnnuler`, `apresErreur`.
- `supprimer_dates.mjs` : `monterSupprimerDates(page, {fermer, succes})`,
  un calendrier EA `data-usage="suppression"` sans option (sélection
  date par date), compteur « N dates à vider ».
  `modale_disponibilite.mjs` l’ouvre dans la modale
  (`supprimer-dates-modale`, 48 rem).
- Aperçu collectif : pour une suppression, synthèse « journées
  sélectionnées » et « non renseignées, sans statut d’indisponibilité » ;
  effet `remplacement` libellé « Suppression partielle » ; seule alerte
  « aujourd’hui : heures passées conservées ». Le résultat enregistré
  porte `operation`, d’où le retour « Dates supprimées. ».

### Évolution Mission 05 · C6.5

Identité visuelle de diSPo et du centre (G13 b, G14 b, D1, D3).
Ressources graphiques de référence, dans `static/planning/identite/` :

| Ressource | Taille d’emploi | Usage |
|---|---|---|
| `embleme.svg` | 40 px et plus | Emblème B08 : marque du menu latéral, menu réduit, connexion sans logo (56 px), future icône PWA standard |
| `embleme-petit.svg` | 24 à 32 px | Traits épaissis : en-tête mobile (32 px), logotype secondaire de la connexion (28 px), favicon 32 px |
| `embleme-16.svg` | 16 px | Bouclier plein : mention « diSPo » à côté d’un logo de centre, favicon SVG et 16 px |
| `favicon.ico` | 16, 32, 48 | `/favicon.ico` (redirection) et `<link rel="icon">` ; produit à partir des trois SVG |

Règles de réutilisation :
- l’emblème n’a pas de variante sombre (aplat rouge lisible sur les
  deux thèmes) ; choisir la ressource selon la taille réelle affichée ;
- graphie fixe « diSPo » (`DISPO_MARQUE`, exposé en `dispo_name` aux
  gabarits) ; `DISPO_NAME` est obsolète et sans effet ;
- un logo de centre remplace l’emblème principal, jamais le favicon ni
  les icônes ; il porte la classe `dispo-logo-centre` (ou
  `dispo-marque-logo` dans la marque) : transparence d’origine respectée
  dans les deux thèmes, sans fond imposé (arbitrage C6.7),
  `object-fit: contain`, proportions d’origine conservées ;
- sa forme (`carre` ou `horizontal`, au-delà de 3:2) est déduite des
  proportions au démarrage (`config/identite.py`), sans réglage. Les
  gabarits la lisent dans `dispo_logo_forme` (`data-forme`) ;
- le nom du centre est tronqué (deux lignes dans le menu, une ligne
  dans l’en-tête mobile) et reste complet dans l’`aria-label`,
  l’infobulle et la page Menu.

Gabarits : `_marque.html` (menu latéral et en-tête mobile, `<picture>`
pour l’emblème mobile), `registration/_identite_compte.html` (en-tête
des pages de compte ; logotype en titre sur la connexion),
`menu_mobile.html` (nom complet et logo facultatif), `_theme_head.html`
(favicons). Styles : `navigation.css` (marque, page Menu) et
`theme.css` (règle commune des logos de centre).
[Livraison C6.5](LIVRAISON_MISSION_05_C6_5.md) ·
[Décisions C6.2-G](design/mission-05-c6/IDENTITE_VISUELLE.md)

### Évolution Mission 05 · C6.3b

**Navigation générale.** `navigation.css` porte G10. `--dispo-hauteur-entete`
vaut 4 rem sur PC et 3,5 rem plus la zone de sécurité sur mobile ; le
calendrier mobile n’a plus de surcharge propre. Sans choix manuel mémorisé
(`dispo-navigation-compacte`), `navigation_init.js` replie la barre sous
1 100 px avant le premier affichage. `navigation.js` la déploie en
superposition au survol d’un pointeur fin ou au focus, et la referme après
350 ms. Un appareil tactile ne la déploie jamais au survol.

**Portée administrative.** `composants.css` redéfinit `--taille-texte`,
`--taille-titre`, `--taille-section` (14 / 20 / 16 px) et `--bordure-bouton`
sur `.interface-agents` et `.dispo-administratif`. Les écrans opérationnels
gardent les valeurs de `theme.css` jusqu’à C6.4. La sélection neutre utilise
`--selection-fond` et `--selection-barre`. Le menu secondaire « … »
(`composants/menu_secondaire.html`, `menus_secondaires.js`) repose sur
`<details>` et reste utilisable sans JavaScript.

**Matrices.** Les cinq matrices partagent une présentation ; les lots restent
propres à chaque famille.

| Élément | Rôle |
|---|---|
| `matrices.css` | Grille sur la hauteur disponible, mode étendu, colonnes et largeurs, vue par ligne en cartes par catégorie. Les feuilles de famille gardent les états métier des cellules. |
| `matrices_affichage.js` | Hauteur, en-tête figé, panneaux et archives (C6.3b-5). |
| `matrices_colonnes.js` | Colonnes visibles à trois états, largeurs, compactage, commandes adaptatives, mode étendu, vue Par agent / Par profil (C6.3b-6). |
| `matrices_reglages.js` | Règles sans DOM : bornes de largeur, compact et développé selon le support. |
| `preferences_matrices.js` | Client sans DOM de l’API de préférences : état, révision, file d’écritures, reprise unique après 409. |
| `identites_matrices.py`, gabarits `_identite_matrice.html`, `_colonnes_matrice.html`, `_archives_matrice.html`, `composants/*_matrice.html` | Colonne « Agent » commune, `<colgroup>` par catégorie, archives en compteur, dialogues et commandes. |

- **Masquer n’est pas retirer** : une colonne masquée par préférence reste
  dans le DOM (`hidden`) ; ses opérations restent dans le lot, signalées et
  envoyables. Une ligne écartée par un filtre reste bloquante. Un
  `<colgroup>` sans colonne visible est lui-même masqué, sinon il compterait
  comme une colonne et décalerait les largeurs.
- **Préférences** : `PreferenceOrdreMatrice.affichage` (migration `0038`,
  JSON, `db_default` à `{}`) contient `visibilite`, `largeurs` (40 à 380 px,
  `"compacte"` ou `"developpee"`), `commandes` et `presentation`. L’API
  fusionne les changements partiels et refuse les identifiants non autorisés
  (400), les droits retirés (403) et les révisions périmées (409). Une
  largeur non enregistrée vaut l’affichage compact.
- **Vue par ligne** : les cellules restent dans leur ligne ; la ligne devient
  une grille à pistes de 1 px, et `disposerFiche()` y place les cartes de
  catégorie selon leur hauteur mesurée. Deux à quatre cartes par rangée sur
  PC (requêtes de conteneur), une sur mobile.

**Protection des saisies.** `protection_saisie.js` ne compte pas comme une
saisie une valeur placée par le navigateur (`:autofill`). Il relit l’état
juste après les événements, car Firefox pose cet état après eux.

[Rapport C6.3b](LIVRAISON_MISSION_05_C6_3B.md) ·
[Arbitrages](audits/mission-05-c6/ARBITRAGES.md#livraison-c63b)

## Configuration

Les référentiels et les futures règles de couverture
doivent être configurables sans modification du code source.

Les contraintes de sécurité et d'intégrité restent imposées
par l'application.

## Stratégie de refonte

La version v0.1.0 reste la référence stable en production.

Les anciens traitements de couverture seront temporairement
neutralisés durant la construction du nouveau socle.

Le code historique et les tests restent accessibles dans Git.

Aucune version intermédiaire incomplète ne sera déployée
en production.

## Ordre de développement

1. Structure et intégrité des données.
2. Référentiels et importation.
3. Gestion des agents et des compétences.
4. Authentification et sécurité.
5. Gestion des disponibilités.
6. Règles et calculs de couverture.
7. Validation complète et mise en production.
