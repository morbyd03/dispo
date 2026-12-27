# Livraison mission 05 · lot E, EC — Aperçu collectif mensuel Avant / Après

Réalisé le 27 décembre 2026 sur `fonctionnalite/lot-e`, après le commit
de EB (`98ad39a`, CI « Tests Dispo » réussie).

**EC est clos.** Validation visuelle acquise le 27 décembre 2026, y
compris la vérification du défilement mobile (dernière semaine et détail
par semaine ISO consultables au-dessus du bandeau de confirmation, 8/8
contrôles à 390 et 360 px). Commit et push sur `fonctionnalite/lot-e`
autorisés. Le sous-lot **EC bis — Répétition bornée des motifs** est
engagé avant ED pour supprimer le dépassement de période constaté sur
les cibles (voir « Limites »). Conformément à la méthode de
validation du 27 décembre 2026, EC est validé par des tests automatisés
ciblés, des contrôles visuels automatisés sur PC et mobile émulé, et des
captures de l’interface réellement intégrée. Aucune recette humaine
intermédiaire : la recette humaine est commune à EB, EC et ED, au début
de EE.

## Revue visuelle et arbitrages du 27 décembre 2026

Revue visuelle des 20 premières captures : corrections EB-O01 à EB-O04
validées. Trois observations corrigées :

- **EC-O01 — Occupation de l’espace PC.** Un mois : calendrier agrandi
  (cellules d’environ 6 rem sur 4,4 rem, mini-frises de 14 px) et modale
  resserrée à 54 rem. Deux mois : deux colonnes égales. Trois mois et
  plus : jusqu’à trois mois par ligne. Empilement conservé sur mobile.
  Repère : `data-nombre-mois` (`1`, `2`, `3`, `3+`) sur la liste des
  mois.
- **EC-O02 — Avertissements.** Le bloc devient un `details` fermé par
  défaut. Son résumé, toujours visible, est une synthèse explicite
  calculée par le serveur (`collectif.alertes`), par exemple « À
  vérifier : 1 remplacement intégral · 3 journées vidées (source vide) ·
  autre jour de semaine, accord requis ». « Détails » déplie les
  explications complètes. Protections serveur et accusé obligatoire
  inchangés.
- **EC-O03 — Sélection.** Dans le composant commun EA (PC et mobile), la
  commande « Période » devient « Du… au… ». Pendant le choix seulement,
  la consigne affiche « Choisissez la date de début. », puis
  « Choisissez la date de fin. ». La consigne disparaît quand la
  commande est désactivée ; aucune aide permanente n’est ajoutée. Le
  résultat (« Du … au … : sélectionnés. ») est annoncé aux technologies
  d’assistance. La convention s’appliquera telle quelle à ED.

Arbitrages validés :

- affichage simultané des mois concernés, sans navigation mensuelle
  supplémentaire dans l’aperçu ;
- pas d’optimisation prématurée du cas des 1 500 journées ;
- pas de mutualisation supplémentaire du mécanisme de confirmation ;
- recette humaine commune à EB, EC et ED au début de EE, suivie des
  éventuelles corrections et de l’harmonisation finale du lot E.

Conception et pilotage : responsable du projet, avec ChatGPT (OpenAI) et
Codex pour le cadrage du lot E. Réalisation de EC avec Claude.

[Cahier des charges du lot E](CDC_MISSION_05_E.md#10-prévisualisation-collective) ·
[Livraison EB](LIVRAISON_MISSION_05_EB.md) ·
[Architecture](ARCHITECTURE.md#évolution-mission-05--lot-e-ec)

## Réalisations

### Aperçu collectif (CDC E §10)

L’aperçu classique provisoire de EB est remplacé par un composant
commun, calculé entièrement par le serveur.

- **Calendriers mensuels en mini-frises.** Seuls les mois contenant une
  journée cible sont affichés. Sur PC, ils sont disposés côte à côte
  dans la modale large. Sur mobile, ils sont empilés à l’étape 3. Les
  journées non concernées restent visibles, atténuées, avec leur
  mini-frise réelle.
- **État Après par défaut, bascule Avant / Après.** Deux boutons
  pressables. Chaque journée concernée porte les deux mini-frises,
  calculées par le serveur à partir du plan.
- **Effets distincts.** Ajout, remplacement, effacement et inchangée
  sont distingués par trois repères redondants :
  - une couleur : succès, avertissement, danger, neutre ;
  - une bordure : continue pour les journées modifiées, tiretée pour
    les inchangées ;
  - un symbole : +, ⇄, −, =.
  Les couleurs forcées sont prises en charge.
- **Détail d’une journée au clic.** Le détail présente l’Avant et
  l’Après avec les horaires civils exacts, les statuts (archivés
  signalés) et la journée source. Le décalage UTC et l’occurrence ne
  sont ajoutés que les jours de changement d’heure.
- **Semaines ISO repliables.** La section « Détail par semaine ISO »
  donne, pour chaque semaine, le nombre de journées modifiées et le
  détail de chaque journée.
- **Option « Masquer les journées inchangées ».** Elle n’apparaît que
  s’il en existe. Elle atténue ces journées dans les calendriers et les
  retire du détail par semaine.
- **Synthèse compacte.** Elle indique le nombre de journées modifiées,
  le nombre de journées cibles et, s’il y en a plusieurs, le nombre de
  mois. Elle détaille aussi chaque effet.
- **Conséquences regroupées en un seul bloc**, et non plus une bannière
  par journée :
  - les remplacements intégraux ;
  - les effacements, en indiquant explicitement que la source est vide
    et que la journée devient non renseignée, sans statut
    d’indisponibilité ;
  - le décalage des jours de semaine (Q4), avec chaque début de copie
    et la date équivalente ;
  - les changements d’heure.

### Intégration et confirmation

- **Sur PC**, l’aperçu s’affiche dans la même modale large que la
  sélection. **Sur mobile**, il s’affiche à l’étape 3, avec l’indicateur
  d’étapes. « Revenir à la sélection » conserve les choix.
- **Commandes harmonisées**, de gauche à droite :
  - « Annuler » ;
  - « Revenir à la sélection » ;
  - « Confirmer la copie ».
  L’accusé éventuel occupe sa propre ligne au-dessus. La barre reste
  fixée en bas de l’aperçu. Sur mobile, elle est placée au-dessus de la
  navigation, donc toujours accessible, et Annuler y laisse la place au
  retour, comme à l’étape Cibles.
- **Actions indisponibles désactivées visuellement.**
  - « Confirmer la copie » reste désactivé tant que l’accusé de décalage
    n’est pas coché.
  - « Prévisualiser » reste désactivé tant qu’une substitution de statut
    archivé n’est pas choisie.
  - Les contrôles serveur sont inchangés : refus 400
    `accuse_decalage_requis` et substitution obligatoire.
- **Mécanismes conservés.** Les transactions, conflits (409 avec nouvel
  aperçu collectif), droits, réponses incertaines, renouvellement de la
  preuve et rejeu idempotent passent toujours par le contrat classique
  existant. Aucune mutualisation supplémentaire n’a été jugée utile :
  la boucle de confirmation de `copie_dates.mjs` est réutilisable telle
  quelle par ED.
- **Réutilisation par ED.** `projeter_apercu_collectif` et le gabarit
  `composants/apercu_collectif.html` reçoivent l’opération (`copier` ou
  `supprimer_jours`). Les libellés propres à la suppression sont déjà
  prévus : titre, commande et conséquences. ED n’aura qu’à appeler
  `_preparer_apercu` avec `supprimer_jours`.

### Observations EB-O01 à EB-O04

- **EB-O01.** Sur mobile, les titres « Copie dates », « Dates sources »,
  « Dates cibles » et « Aperçu de la copie » sont masqués visuellement
  mais conservés pour les technologies d’assistance. L’en-tête général
  et les trois indicateurs d’étape restent visibles.
- **EB-O02.** Les titres, aides et calendriers des deux volets PC
  partagent les mêmes lignes grâce à une sous-grille CSS. Les messages
  de restriction passent sous la grille des jours. Les deux grilles
  restent alignées, contrôle à moins de 2 px, sans espace réservé.
- **EB-O03.** Les annonces de navigation (« Mois suivant. », « Mois
  précédent. », « Période annulée. », « Mode période désactivé. »)
  passent par une région vivante masquée et effacent la consigne
  visible devenue caduque. Les consignes utiles restent affichées.
- **EB-O04.** Le vocabulaire visible devient :
  - « Aucune copie », « 2 copies · 6 journées cibles » ;
  - « chevauche la copie commençant le … » ;
  - « début de copie » dans les libellés accessibles et les
    conséquences.
  Les identifiants internes (`ancres`) restent inchangés.

## Fichiers principaux

Créés :

- `app/planning/apercu_collectif.py` : `projeter_apercu_collectif`.
- `app/planning/templates/planning/composants/apercu_collectif.html`.
- `app/planning/static/planning/css/apercu_collectif.css`.
- `app/planning/static/planning/js/apercu_collectif.mjs`.
- `app/planning/test_apercu_collectif.py` (8 tests).
- `app/planning/tests_js/apercu_collectif.test.mjs` (3 tests).
- `docs/captures/mission-05-ec/` (20 captures).

Modifiés :

- `views.py` : `_apercu(..., operation=)`, `OPERATIONS_COLLECTIVES` ;
  l’opération est transmise à la préparation et au conflit.
- `_apercu_classique_disponibilites.html` : inclusion du composant,
  titre et commande propres à l’opération ; le bloc de décalage de EB
  est retiré, car il est désormais regroupé dans les conséquences.
- `apercu_disponibilites.html`, `copier_dates.html`,
  `mes_disponibilites.html` : chargement du style et du module.
- `copie_dates.mjs` : montage de l’aperçu, substitutions obligatoires,
  vocabulaire EB-O04.
- `copie_dates.css` : EB-O01 et EB-O02.
- `selection_dates.mjs` : annonces discrètes (EB-O03).
- `tests_js/copie_dates.test.mjs` : libellés EB-O04.

## Tests

| Contrôle | Résultat |
| --- | --- |
| Tests Django ciblés : aperçu collectif, copie, sélection, disponibilités, statuts, navigation, préférences, écritures, déclaration, calendrier personnel, recette des disponibilités, semaine personnelle | 165 réussis, 3 ignorés |
| Mêmes écritures sous `config.settings_concurrence` : aperçu collectif, copie, écritures, statuts | 60 réussis, 0 ignoré |
| Tests JavaScript, tous les fichiers | 142 réussis sur 142 |
| Contrôles visuels automatisés (Chromium, CDP) : PC 1440 px, mobile 390 px, clair et sombre | 74 conformes sur 74, aucune erreur JavaScript |
| Après EC-O01 à EC-O03 : tests Django de l’aperçu collectif, de la copie et de la sélection | 32 réussis |
| Après EC-O01 à EC-O03 : tests JavaScript | 142 réussis sur 142 |
| Après EC-O01 à EC-O03 : contrôles visuels automatisés (dont disposition 1, 2 et 3 mois, avertissements repliés, Du… au… sur PC et mobile) | 99 conformes sur 99, aucune erreur JavaScript |
| `git diff --check` | propre |

Les 3 tests ignorés de la passe standard sont les tests de concurrence
qui exigent SQLite sur fichier ; ils sont réussis dans la seconde passe.
Les suites globales ne sont pas exécutées : elles sont réservées à EE.

Les 8 tests Django de EC couvrent :

- les effets par journée, y compris l’effacement par une source vide ;
- la synthèse et les conséquences regroupées ;
- les mini-frises Avant / Après calculées par le serveur ;
- plusieurs mois, sans les mois non concernés, et les semaines ISO ;
- le décalage et le changement d’heure ;
- la lecture bornée pour autrui sans droit d’historique ;
- le conflit 409, qui réaffiche l’aperçu collectif ;
- l’absence d’aperçu collectif hors copie.

Mesure indicative au plafond, sur l’image candidate : 1 500 journées
cibles réparties sur 51 mois. L’aperçu est calculé en 0,6 s, pour une
page de 3,8 Mo.

## Captures

Elles se trouvent dans `docs/captures/mission-05-ec/`, sur le jeu fictif
B4 : PC 1440 px et mobile 390 px, en thème clair et sombre.

- Aperçu d’un mois, calendrier agrandi (EC-O01) : `pc-un-mois-apres-*`
  et `pc-un-mois-avant-*`.
- Deux mois équilibrés et trois mois par ligne, avec décalage et
  confirmation désactivée (EC-O01) : `pc-deux-mois-clair`,
  `pc-trois-mois-sombre`.
- Avertissements dépliés (EC-O02) : `pc-avertissements-deplies-clair`.
- « Du… au… » et consigne de fin (EC-O03) : `pc-du-au-fin-clair`,
  `mobile-du-au-fin-*`.
- Effacement par une source vide, avec son détail : `pc-effacement-*`.
- Détail d’une journée : `pc-detail-*` et `mobile-detail-*`.
- Semaines ISO dépliées et journées inchangées masquées :
  `pc-semaines-clair`.
- Mobile :
  - cibles : `mobile-cibles-*` ;
  - aperçu Après : `mobile-apercu-apres-*` ;
  - aperçu Avant : `mobile-apercu-avant-clair`.

## Décisions techniques

- **Les mois sont tous affichés ensemble, sans navigation** (arbitrage
  validé) : l’affichage simultané permet de lire l’opération entière sans
  commande supplémentaire. Sur mobile, les mois sont empilés.
- **Mini-frises « Avant » tirées du plan.** Pour les journées
  concernées, elles proviennent de `ApercuJour.avant`, la lecture du
  calculateur, et non d’une seconde lecture. Ainsi Avant et Après
  restent cohérents avec la preuve.
- **Gabarit commun.** Le composant est inclus par le gabarit d’aperçu
  commun. La page autonome, l’aperçu en conflit et la modale affichent
  donc le même contenu.
- **Désactivation visuelle des commandes** : l’attribut `disabled` est
  synchronisé par le module. Sans JavaScript, la case reste `required`
  et le serveur refuse toujours une confirmation sans accusé.

## Limites et points ouverts

- **Taille de la page au plafond.** Au plafond de 1 500 journées
  réparties sur plus de 4 ans, la page d’aperçu atteint 3,8 Mo. Une
  copie courante (quelques semaines) reste de l’ordre de quelques
  dizaines de kilo-octets. Arbitrage : pas d’optimisation prématurée.
- **Aperçu de ED.** La présentation des effets propres à la suppression
  (portions passées conservées aujourd’hui) est prévue dans le gabarit.
  Elle sera vérifiée en ED.
- **Périodes sur les cibles.** « Du… au… », clic glissé, Maj + clic et
  appui long créent aujourd’hui une suite d’ancres espacées de
  l’étendue du motif ; la dernière copie, complète, peut dépasser la
  date de fin. Ce dépassement est exclu par arbitrage et traité en
  EC bis (répétition strictement bornée, garantie serveur) :
  [Livraison EC bis](LIVRAISON_MISSION_05_EC_BIS.md).
- **Recette humaine.** Le ressenti tactile et la lisibilité sur un
  smartphone réel restent à vérifier, lors de la recette commune de EE.

## Scénarios pour la recette humaine commune (début de EE)

Aucune instance de recette intermédiaire n’est maintenue : l’instance
préparée avant la décision du 27 décembre 2026 a été retirée. La recette
humaine portera sur EB, EC et ED ensemble au début de EE, sans répéter
les vérifications du composant de sélection validées en EA. Scénarios
proposés pour la partie copie :

1. **PC, copie simple.** Copier une semaine type sur deux semaines
   suivantes avec le numéro de semaine. Contrôler les journées
   calculées, l’aperçu Après, la bascule Avant et le détail d’un
   remplacement, puis confirmer. Le calendrier est actualisé.
2. **PC, plusieurs mois et décalage.** Ajouter un début de copie un
   autre jour de semaine et un autre dans un mois éloigné. Contrôler
   plusieurs mois côte à côte, la confirmation désactivée, puis active
   après l’accusé.
3. **Effacement.** Copier une journée source vide sur une journée
   renseignée. Le message est compréhensible et le détail montre « Aucune
   disponibilité déclarée » après l’opération.
4. **Smartphone réel.** Parcours Sources, Cibles puis Aperçu. Contrôler
   la lisibilité des mini-frises et des effets, le détail au toucher,
   le retour à la sélection sans perte et la confirmation accessible
   au-dessus de la barre de navigation.
5. **Gestionnaire pour autrui** (compte disposant des droits autrui et
   historique). Copier pour un autre agent, avec une source passée,
   puis vérifier la mention « Agent concerné ».
6. **Statut archivé** (facultatif si le temps manque). Une source
   contenant un statut archivé exige une substitution avant l’aperçu.

## Validation humaine requise

Aucune : EC est validé. EC bis puis ED feront l’objet de leurs propres
validations.
