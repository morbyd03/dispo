# Mission 05 · C6.4c — Calendriers mobiles, commandes, navigation et préférences

Base `6b2bd86` sur `developpement` (C6.4b clôturé, CI verte). Travaux sur
`fonctionnalite/c6-4c`, avec la collaboration de ChatGPT
(OpenAI), de Codex et de Claude Code.

| Étape | Objet | État |
|---|---|---|
| 1 | Barre mobile (G7, VER-02), menu « … » (C6-O04, VER-19), légende et détail général (G8), « Déclarer » flottant, puce d’agent | Réalisée, mesurée |
| 2 | Vues Jour, Semaine, Mois sans marges latérales, créneaux G16, transitions atypiques | Réalisée, mesurée |
| 3 | Préférences du compte (C6-O03, VER-18) : destination par vue et masquage du sélecteur | Réalisée, testée |
| 4 | Sélecteur Date / Heure / Minute du formulaire mobile (G17, VER-20) | Réalisée, testée |
| — | Recette humaine sous Firefox en mode adaptatif, R-04, R-06, R-08 | **Validées par le responsable** |
| — | Validation technique finale | Premier passage : 5 échecs. Corrections C-01 et C-02 validées par le responsable. Second passage conforme |
| — | Recette physique Android et iPhone (VER-17) | Reportée à C6.7 |

## Périmètre

Arbitrages du [registre](audits/mission-05-c6/ARBITRAGES.md) et de
[T04, section C6.4c](audits/mission-05-c6/T04_SYNTHESE_DECOUPAGE.md),
avec les précisions du responsable lors de la validation du plan :

- migration `0039` autorisée, préférences rattachées au compte, clés et
  valeurs strictement validées par le serveur ;
- comportement mobile uniquement, densité conservée localement ;
- sélecteur de vues masqué : les trois vues restent accessibles par le
  menu « … » ;
- saisie manuelle mobile conservée en alternative repliée et accessible.
  Sa suppression éventuelle relève d’un arbitrage ultérieur ;
- aperçus D et hachures T04 reportés à C6.6, sans perte d’exigence ;
- précision à la minute, règles DST, gestes tactiles et protections
  existantes préservés.

Hors périmètre : C6.5, C6.6, C6.7. Le PC n’est pas modifié, sauf le
« … » du Mois PC (R-04).

## Réalisation

| Élément | Changement |
|---|---|
| `_barre_calendrier_mobile.html` | Barre basse fixe (G7). Ligne 1 : `‹`, période avec mini-calendrier, `›`, « … ». Ligne 2 : sélecteur segmenté Jour · Semaine · Mois en toutes lettres, cibles de 44 px. Une seule ligne en paysage. Classe `calendrier-barre-sans-vues` si le sélecteur est masqué. |
| `_commandes_calendrier_mobile.html`, `_menu_calendrier_mobile.html` (nouveau), `_icone_coche_menu.html` (nouveau) | Menu « … » en liste ancrée, sur le composant commun `menu_secondaire` (C6-O04) : titre de période, Aujourd’hui, Aller à une date, vues (si sélecteur masqué), Affichage détaillé (`aria-pressed`), Masquer / Afficher le sélecteur, « Toucher une journée ouvre » (trois choix cochés), Copie dates. Plus de légende ni de « Détail des créneaux » (G8). |
| `_puce_agent_calendrier.html` (nouveau), `_entete_navigation.html` | Puce compacte dans l’en-tête : nom de l’agent consulté, icône de mode (gestion, consultation, soi). Elle déplie la ligne du sélecteur d’agent, liste ouverte vers le bas. Toucher ailleurs ou Échap la replie. |
| `calendrier_personnel_mobile.css` | Calendrier bord à bord. Créneaux en retrait de 4 px, rayon de 4 px (G16). Mini-frise de 24 h sous le numéro du Mois. « + » flottant de 56 px au-dessus de la frise, sous la barre et son menu. Hauteur du menu bornée par l’espace au-dessus de la barre (`--hauteur-barre-calendrier`). |
| `calendrier_personnel.js`, `calendrier_personnel_mobile.js`, `selecteur_agent_calendrier.js` | Mesure de la barre. Puce d’agent (repli, focus, Échap en deux temps). Densité en case cochée. Liste d’agents toujours ouverte vers le bas. Fermeture du menu laissée au composant commun. |
| `_details_transition_atypique.html` (nouveau) | Détail « Transition atypique · horaires détaillés » commun à la Semaine PC (rendu inchangé) et à la frise mobile (variante compacte). |
| `PreferenceCalendrierMobile`, migration `0039`, `preferences_calendrier.py` (nouveaux) | Préférences du compte. Écriture groupée, tout ou rien, en transaction avec verrou. Retour reconstruit par le serveur (date, vue, agent validés). |
| `views.py` | `url_journee` par journée selon la destination de la vue. Contexte `selecteur_vues_masque` et `destinations_journee`. Liens du bandeau conservant la date. |
| `fiche_agent.html`, `_preferences_calendrier_profil.html` (nouveau), `fiches_agents.py`, `profil.py` | Rubrique Préférences de « Mon profil » : section « Calendrier sur smartphone », mêmes réglages que le menu. |
| `composants/selecteur_roues.html`, `selecteur_roues.mjs`, `selecteur_roues.css` (nouveaux) | Feuille basse G17 reprise de la galerie C6.2-D, sur `.dispo-dialogue`. |
| `formulaire_disponibilite.html`, `declaration_disponibilite.mjs`, `declaration_disponibilite.css`, `views.py` | Mobile : boutons Date et Heure par borne, sans champ de saisie. Bouton « Saisir les horaires au clavier » qui rétablit les champs d’origine. `data-fuseau` transmis à la page. PC inchangé. |

### Décisions de réalisation

- **R-01 · Préférences.** Rattachées au compte, sur un modèle dédié
  plutôt que sur `PreferenceOrdreMatrice`, propre aux matrices. Le
  mécanisme est le même : JSON avec `db_default`, liste blanche,
  révision, fusion partielle. Écriture par formulaire POST protégé par
  CSRF, sans JavaScript requis, depuis le menu ou le profil. Une entrée
  invalide fait refuser toute la requête (400).
- **R-02 · Valeurs par défaut C6-O03.** Jour → vue actuelle, Semaine →
  Jour, Mois → Jour. Sélecteur affiché.
- **R-03 · Sélecteur masqué.** Les vues passent dans le menu, avec
  coche sur la vue courante. Le balayage horizontal de la barre change
  toujours de vue. En portrait, la frise gagne 50 px (565 → 615 px à
  390 × 844). En paysage, la barre tient déjà sur une ligne : aucun gain.
- **R-04 · « … » du Mois PC retiré.** Sur PC, ce menu n’apparaissait
  que dans le Mois, via une règle CSS, et ne contenait que la légende et
  le détail général. G8 supprime la légende « mois compris ». La barre
  C6.4b porte déjà Copie dates et Déclarer. C’est la seule différence
  visible sur PC (comparaison au pixel près ci-dessous). **Validée.**
- **R-05 · Détail des créneaux.** Le détail général disparaît (G8). Le
  détail individuel reste : toucher d’un créneau, et vue Jour pour les
  horaires précis et les occurrences des changements d’heure. Dans le
  Mois, les transitions atypiques renvoient à Jour ou Semaine.
- **R-06 · G17 et saisie manuelle.** Sur mobile, chaque borne présente
  deux commandes, Date et Heure, qui ouvrent la feuille. Aucun clavier
  virtuel ne s’ouvre. La saisie au clavier reste disponible derrière
  « Saisir les horaires au clavier », bouton à bascule (`aria-pressed`).
  Les deux modes écrivent dans les mêmes champs, donc la soumission, la
  mesure de durée et les validations serveur sont inchangées. **Validée.**
- **R-07 · Feuille G17.** Roues indépendantes, sans retenue. Pas d’une
  minute. 24 seulement pour la fin, minute alors figée à 00. Fermer,
  Échap ou toucher hors de la feuille annulent sans rien modifier.
  « Valider l’heure » fige l’inertie avant d’écrire. Une date de début
  postérieure à la fin repousse la fin, comme avant. Le mini-calendrier
  de l’application sert aux dates éloignées. Clavier physique : flèches,
  pages, Début et Fin.
- **R-08 · Changements d’heure (VER-20).** Les heures civiles sont
  calculées dans le fuseau de l’installation. Heure inexistante : barrée,
  sautée, report signalé. Heure répétée : une seule entrée, avec une note
  « la seconde occurrence est retenue », conforme à la règle actuelle du
  formulaire classique. Choisir explicitement la première occurrence
  demanderait de transmettre l’occurrence au serveur : c’est une évolution
  de règle, **hors de ce lot**, à arbitrer (VER-20 reste ouvert).
  **Validée.**

## Vérifications ciblées

Instance de recette isolée, conteneur dédié, base en mémoire (`tmpfs`),
port local uniquement. Centre et agents fictifs : MARTIN Léa (soi),
BERNARD Hugo (gestion d’autrui), PETIT Inès (consultation),
ROUX-DELACROIX-MONTAGNE Karim (nom long). L’instance active et sa base
n’ont pas été touchées. Firefox sans interface, piloté par WebDriver BiDi.

### Mesures

90 cas : 3 comptes × 3 vues × 7 formats (320 × 568, 320 × 740,
360 × 780, 390 × 844, 430 × 932, paysage 950 × 540 et 844 × 390),
clair et sombre à 320 et 390 px.

| Contrôle | Résultat |
|---|---|
| Défilement horizontal, défilement vertical de la page | Aucun |
| Libellé de période tronqué | Aucun |
| Cibles de la barre sous 44 px (VER-02) | Aucune, 320 px compris |
| Hauteur de la barre | 107 px en portrait, 59 px en paysage, 57 px sans sélecteur |
| « + » flottant sous la barre ou sous le menu | Jamais |
| Menu « … » hors de l’écran (VER-19) | Jamais. 333 px défilants à 320 × 568, 203 px en paysage 844 × 390. Le débordement de 8 px de l’ancien menu à 390 px n’existe plus |
| Puce d’agent | 160 × 44 px en gestion à 320 px |

Le premier passage a relevé un débordement du menu de 32 px à
320 × 568 et le « + » dessiné au-dessus du menu : corrigés, puis mesurés
à nouveau.

### Parcours tactiles

20 scénarios, réussis à 320 × 568, 390 × 844, 950 × 540 et 844 × 390 :

- toucher d’une heure libre en Jour : déclaration préremplie à la
  minute de l’endroit touché ;
- toucher d’un créneau : modification ;
- bandeau de la Semaine → Jour, puis → Mois après réglage, date
  conservée. Case du Mois → Jour ;
- réglage depuis le menu : retour sur la même période, coche à jour ;
- balayage de la surface : période voisine. Balayage de la barre : vue
  voisine, sélecteur affiché ou masqué ;
- sélecteur masqué : vue Jour depuis le menu ;
- densité basculée depuis le menu, menu refermé, focus rendu ;
- « Aller à une date » : mini-calendrier ;
- puce : ligne d’agent dépliée, liste vers le bas. Le choix d’un agent
  conserve vue et date. Toucher ailleurs replie. Échap en deux temps.

### Sélecteur G17

17 contrôles à 390 × 844, plus 320 × 568 : feuille ouverte sur la roue
touchée, récapitulatif vivant, validation (date, heure, focus rendu),
annulation sans effet, fin repoussée par le début, 24:00 en fin
seulement, Échap. 28 mars 2027 : 02 barré, report sur 03 signalé.
31 octobre 2027 : 24 entrées, seconde occurrence annoncée. Date éloignée
par le mini-calendrier, alternative au clavier, durée vérifiée par le
serveur. À 320 × 568 : trois rangs, « Valider l’heure » visible.

### Non-régression PC

Image de base construite depuis `6b2bd86` (`git archive`), mêmes
données. Comparaison au pixel près à 1440 × 900, 1366 × 768,
1280 × 800 et 1024 × 768 : Semaine (soi, gestion d’autrui), Mois (soi,
consultation), formulaire de déclaration.

| Page | Résultat |
|---|---|
| Semaine, soi et gestion d’autrui | Identique |
| Formulaire de déclaration | Identique |
| Mois, soi et consultation | Identique, sauf le bouton « … » retiré (220 px, R-04) |

L’image `c6-4b-reference` disponible localement est antérieure à la
version finale de C6.4b. Elle n’a donc pas servi de référence.

## Tests

| Suite | Résultat |
|---|---|
| Django ciblé : `test_preferences_calendrier` (nouveau), `test_calendrier_personnel`, `test_semaine_personnelle`, `test_navigation`, `test_declaration_disponibilite`, `test_profil_personnel`, `test_annuaire_fiches`, `test_interfaces_agents` | 111 tests OK |
| `makemigrations --check` | Aucun changement |
| JavaScript (`node --test`, tous les fichiers) | 128 réussis, 0 échec (122 avant le lot) |
| Suite globale `planning` | **Non exécutée**, réservée à la consolidation |

Tests adaptés, sans assouplissement :

- `test_calendrier_personnel` : le détail général du Mois est retiré
  (G8). Les assertions de détail individuel et d’occurrence DST portent
  désormais sur la vue Jour. « Copie dates » est compté deux fois, barre
  PC et menu mobile.
- `test_semaine_personnelle` : le détail général ne duplique plus les
  liens de modification.
- Maquettes JavaScript : barre, menu et liste d’agents ouverte vers le
  bas.

Nouveaux tests :

- préférences : défauts, destinations par vue, PC inchangé, masquage,
  validation stricte, CSRF, anonyme, GET, isolation entre comptes,
  écriture groupée tout ou rien, retour reconstruit, menu compact, puce ;
- formulaire : sélecteur G17 présent, champs envoyés inchangés ;
- JavaScript : heures civiles (été, hiver, autres fuseaux), libellés,
  bornes de dates, densité en case cochée.

## Captures sur les mêmes données fictives

| Situation | Avant | Après |
|---|---|---|
| Semaine, clair, 390 × 844 | [Avant](captures/mission-05-c6-4c/semaine-390-clair-avant.png) | [Après](captures/mission-05-c6-4c/semaine-390-clair-apres.png) |
| Menu « … » ouvert, 390 × 844 | [Avant](captures/mission-05-c6-4c/menu-390-clair-avant.png) | [Après](captures/mission-05-c6-4c/menu-390-clair-apres.png) |
| Gestion d’autrui, 390 × 844 | [Avant](captures/mission-05-c6-4c/gestion-390-clair-avant.png) | [Après](captures/mission-05-c6-4c/gestion-390-clair-apres.png) |
| Mois, sombre, 390 × 844 | [Avant](captures/mission-05-c6-4c/mois-390-sombre-avant.png) | [Après](captures/mission-05-c6-4c/mois-390-sombre-apres.png) |
| Jour, 320 × 568 | [Avant](captures/mission-05-c6-4c/jour-320x568-clair-avant.png) | [Après](captures/mission-05-c6-4c/jour-320x568-clair-apres.png) |
| Paysage, 844 × 390 | [Avant](captures/mission-05-c6-4c/paysage-844x390-clair-avant.png) | [Après](captures/mission-05-c6-4c/paysage-844x390-clair-apres.png) |
| Formulaire mobile | — | [Après](captures/mission-05-c6-4c/formulaire-390-clair-apres.png) |
| Sélecteur G17 | — | [Après](captures/mission-05-c6-4c/roues-390-clair-apres.png) |
| G17, heure répétée, sombre | — | [Après](captures/mission-05-c6-4c/roues-heure-repetee-390-sombre-apres.png) |
| Mon profil, préférences | — | [Après](captures/mission-05-c6-4c/profil-preferences-390-clair-apres.png) |

## Recette humaine · environ 8 minutes

Smartphone ou mode adaptatif du navigateur à 390 × 844, puis 320 × 568,
données fictives, semaine du 21 au 27 décembre 2026.

1. **Barre et menu, 2 min.** Vérifier la barre à deux lignes, le « + »
   flottant et l’absence de légende. Ouvrir « … » : liste ancrée,
   au-dessus du « + », sans débordement. Basculer « Affichage
   détaillé ». À 320 × 568, faire défiler le menu.
2. **Navigation, 2 min.** Toucher un jour du bandeau de la Semaine
   (→ Jour). Dans « … », choisir « Toucher une journée ouvre : Vue
   Mois », retoucher le bandeau (→ Mois). Balayer la surface, puis la
   barre. Masquer le sélecteur, passer en Jour par le menu, le
   réafficher (R-03, VER-18).
3. **Gestion d’autrui, 1 min.** Compte BERNARD : toucher la puce
   d’agent, choisir un autre agent (vue et date conservées), toucher
   ailleurs pour replier.
4. **Déclaration G17, 2 min.** Toucher « + ». Ouvrir l’heure de début,
   faire tourner les roues, valider. Rouvrir et fermer sans valider :
   rien ne change. Fin à 24 : minute figée. Ouvrir « Saisir les horaires
   au clavier », puis revenir. Sur le 31 octobre 2027, lire la note de
   l’heure répétée (R-08).
5. **Profil et PC, 1 min.** « Mon profil », Préférences : modifier un
   réglage et enregistrer. Au PC, Mois : vérifier que le « … » retiré ne
   manque pas (R-04).

## Recette humaine

Le responsable a validé la recette humaine sous Firefox en mode
adaptatif, ainsi que R-04, R-06 et R-08. La recette physique Android et
iPhone est reportée à C6.7 : VER-17 reste ouvert, comme VER-20.
`android-tools` n’est pas installé. Les aperçus D et les hachures T04
restent reportés à C6.6.

## Validation technique finale

### Premier passage · interrompu

Image `sha256:5efe67e962078109b556e488dc04957de1dbf60d63acb7f59ed488ff14fe20b9`.
Les suites Django standard et concurrence (1 276 tests) échouent chacune
sur cinq tests, les mêmes, tous dus à ce lot et absents des suites
ciblées. La suite JavaScript (128 tests), `check`, `makemigrations`,
`collectstatic` et `git diff --check` sont conformes.

1. **`test_requetes_habilitations.test_lectures_bornees_independamment_du_nombre_d_agents`**,
   4 sous-tests : `mes_disponibilites` (11 requêtes pour un plafond de
   10) et `mon_profil` (13 pour 12), à 15 comme à 100 agents. La lecture
   des préférences ajoutait une requête constante par page.
2. **`test_recette_disponibilites.test_c0_preserve_la_source_et_invalide_les_anciennes_confirmations`** :
   `regenerer_disponibilites_fictives` n’acceptait qu’une sauvegarde à la
   migration 0035 à 0038.

La consolidation a été arrêtée, sans correction, en attente d’arbitrage.

### Corrections validées par le responsable

- **C-01 · Commande de régénération.** `0039_preference_calendrier_mobile`
  rejoint `MIGRATIONS_AVEC_IND`, la liste des versions acceptées, qui
  devient une constante. Le message d’erreur est mis à jour. 0035 garde
  son traitement d’ancienne version, et 0036 à 0038 restent acceptées.
  La table ajoutée ne contient aucune disponibilité. Le test C0 vérifie
  déjà que toutes les tables non régénérées, celle-ci comprise, sont
  préservées à l’identique. Même situation que l’ajout de 0038 en C6.3b.
  Nouveau test : contrôle de version pour 0036 à 0039, refus de 0034 et
  d’une version future.
- **C-02 · Préférences lues avec le compte (voie B).** Les deux pages
  chargeaient déjà le profil du compte avec `select_related("utilisateur")`.
  La jointure inverse `utilisateur__preference_calendrier_mobile`
  (`JOINTURE_PREFERENCES`, `LEFT OUTER JOIN`) y est ajoutée.
  `lire_preferences` lit la relation jointe si elle est en cache, et ne
  fait sinon que sa requête dédiée. Ce dernier cas ne couvre que le
  calendrier d’autrui et les comptes sans profil, hors des plafonds
  mesurés. Aucun cache, aucune duplication, aucun plafond modifié.
  Habilitations inchangées : la jointure ne porte que sur le compte
  connecté. Nouveau test : préférences enregistrées puis relues sur
  Mes disponibilités et Mon profil, sans requête sur la table des
  préférences ; préférences du compte connecté conservées sur le
  calendrier d’autrui.

### Second passage · conforme

Suites exécutées sur l’image candidate, dans un conteneur éphémère sans
réseau, avec une base de test et un espace `/data` en mémoire. La suite
JavaScript couvre les 21 fichiers de `tests_js`.

| Vérification | Réussis | Ignorés | Échecs |
|---|---:|---:|---:|
| Tests des échecs, puis préférences (22 tests, deux configurations) | 22 | 0 | 0 |
| Django standard (1 278 tests) | 1 237 | 41 | 0 |
| Django avec `config.settings_concurrence` (1 278 tests) | 1 277 | 1 | 0 |
| JavaScript (128 tests) | 128 | 0 | 0 |

Les ignorés sont ceux des lots précédents : 40 tests requièrent une base
SQLite sur disque et s’exécutent dans la configuration concurrence. Le
test `test_indicateurs_visuels_ssuap_et_inc` reste suspendu.

`check` est conforme. `makemigrations --check --dry-run --noinput` ne
détecte aucun changement. `0039` s’applique, se défait vers 0038 puis se
réapplique. `collectstatic --clear` copie 206 fichiers et en post-traite
618. `git diff --check` et `git diff --cached --check` sont conformes.

Le comportement validé en recette reste inchangé. Sur l’image
corrigée, les parcours tactiles réussissent (20/20 à 390 × 844 et à
320 × 568), de même que le sélecteur G17 (17/17).

## Image candidate

| Élément | Valeur |
|---|---|
| Image Docker | `dispo-local-web:mission-05-c6-4c-candidate`, étiquetée `mission-05-c6-4c-final` sans reconstruction |
| Identifiant retourné par `docker image inspect` | `sha256:8e0c69d05185680765950352773d5632f5f669cd182e9aa59099cc7c2b1d7f0a` |
| SHA-256 du manifeste des sources | `265ed27b3644fb89f6d280450d79279899f28f1c1082eb4acf916f3ef227fcd9` |
| Branche et base | `fonctionnalite/c6-4c`, sur `6b2bd86` |

L’image est construite depuis l’arbre de travail de `app/`. Les empreintes
des 511 fichiers suivis ou ajoutés correspondent entre l’arbre de travail
et le contenu du conteneur.

## Limites et suivis

- **Recette physique Android et iPhone reportée à C6.7** (VER-17).
- **VER-20 ouvert.** Le choix de la première occurrence d’une heure
  répétée demande un arbitrage de règle (R-08).
- Navigateur de mesure unique : Firefox. L’inertie et l’aimantation des
  roues relèvent de la recette physique.
- Aperçus D et convention commune des hachures (T04, C6.4c) reportés à
  C6.6, sans perte d’exigence. Report confirmé par le responsable.
- Le menu personnel fermé de l’en-tête contient un bouton hors écran,
  sans effet visible. Antérieur à ce lot, hors périmètre.
- Retrait définitif de la saisie manuelle mobile : arbitrage ultérieur,
  conditionné à VER-17.

## État Git et point de reprise

- Les instances de recette temporaires sont arrêtées et supprimées.
  L’image de comparaison `dispo-local-web:c6-4c-base` est conservée
  localement. Le conteneur actif de Dispo garde le même identifiant et sa
  base n’a pas été touchée. Les sept fichiers non suivis préexistants et
  les anciennes branches sont inchangés.
- Commit de clôture `Mission 05 C6.4c : calendriers mobiles, commandes
  et préférences`, sur `fonctionnalite/c6-4c`, intégré en avance rapide
  dans `developpement`.
- **Reprise** : C6.5, identité visuelle, sur demande explicite du
  responsable. Restent ouverts VER-17 (C6.7) et VER-20.
