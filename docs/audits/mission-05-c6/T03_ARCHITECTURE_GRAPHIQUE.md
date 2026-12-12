# Rapport C6.1-T03 · Architecture graphique et identité visuelle

## Identification

- **Auteur de l'analyse** : Claude Code, Opus 5.5.
- **Date de l'analyse** : nuit du 12 au 13 décembre 2026.
- **Commit de référence** : `a8ced73c12af4a1e19d2edb51e7ce933281eb736`.
- **Branche** : `fonctionnalite/profils-agents`.
- **Méthode** : analyse statique en lecture seule.
- **Statut** : rapport d'expertise, non contractuel.
- Les recommandations ne constituent pas des décisions métier ou techniques
  définitivement validées.

[Index de l'expertise](README.md) · [Registre des arbitrages](ARBITRAGES.md)

> **Note d'archivage.** Texte reproduit sans modification à partir du rapport
> remis pendant la session. Les « 4 éléments non suivis » correspondent à sept
> fichiers. Voir le [registre des arbitrages](ARBITRAGES.md#corrections-et-errata).

---

Analyse statique, sans aucune modification. Le dépôt est inchangé : HEAD `a8ced73`, aucun diff, et seuls les 4 éléments non suivis déjà présents.

**[V]** signale un constat vérifié dans les sources. **[H]** signale une hypothèse ou un point à confirmer en recette.

---

## 1. Cartographie de l'architecture actuelle

### Ordre de chargement [V]

1. `_theme_head.html` charge `theme.js` (thème appliqué avant l'affichage), puis **`theme.css`**.
2. `base.html` charge ensuite **`navigation.css`**, puis **`composants.css`**.
3. Chaque gabarit ajoute ses feuilles dans le bloc `extra_head`.

Variantes :
- **Pages de compte** (`registration/base_compte.html`) : `theme.css` et `composants.css`, plus un **bloc `<style>` intégré** de 30 lignes (l.11-40). `navigation.css` n'est pas chargé.
- **Calendrier** (`mes_disponibilites.html` l.8-29) : `calendrier_personnel.css`, puis `calendrier_personnel_mobile.css`, puis `mini_calendrier.css`, puis `editeur_hebdomadaire.css` (si l'éditeur est actif), puis `declaration_disponibilite.css` (si l'agent peut modifier).
- **Formulaire autonome et aperçu** : `mini_calendrier.css`, `calendrier_personnel.css`, `declaration_disponibilite.css`.
- **Administration** : `gestion_agents.css` sert de **socle implicite**, combiné selon la page à `annuaire`, `qualifications_collectives`, `habilitations`, `profil`, `fiche_agent` ou `referentiels`.

### Responsabilités et mesures

| Fichier | Lignes | Responsabilité | Variables définies | Couleurs codées | Remarques |
|---|---:|---|---:|---:|---|
| `theme.css` | 360 | Variables, socle (Inter, titres, liens, focus, champs), boutons, surface, messages, étiquette, mise en page, bandeau de préproduction, étiquette de statut, galon | 68 | 60 (dont 23 `light-dark()`) | Seul fichier de variables. Contient aussi des composants. |
| `navigation.css` | 234 | Barre latérale, en-tête, compte, barre mobile, onglets des référentiels | 9 | 0 | Rupture mobile à 800 px et 950 × 540. |
| `composants.css` | 88 | Panneau, actions, dialogue, onglets, liste vide, grille de panneaux, tuiles de statut | 0 | 0 | Léger. Rupture « 800 px ou pointeur grossier ». |
| `gestion_agents.css` | 192 | Pages d'administration (`.interface-agents`, en-tête et actions, cartes, champs) | 0 | 0 | Socle d'administration parallèle au socle commun. |
| `annuaire.css`, `profil.css`, `fiche_agent.css`, `habilitations.css`, `qualifications_collectives.css`, `referentiels.css` | 89 à 506 | Écrans spécialisés | 0 à 6 | 0 à 1 | 3 `!important`. Ruptures variées (480 à 1 200 px). |
| `calendrier_personnel.css` | 668 | Barre de commandes, semaine PC, piste et créneau, infobulle, légende, `+`, mois, mini-frises, menu mobile | 11 | 2 | Mélange composants et vues. |
| `calendrier_personnel_mobile.css` | 361 | Mise en page mobile, barre temporelle, sélecteur d'agent, frises verticales, bandeau, mois mobile | 15 | 0 | Tout le fichier est sous la rupture mobile. |
| `mini_calendrier.css` | 84 | Mini-calendrier (panneau, ancré, menu) | 0 | 0 | Composant propre. |
| `editeur_hebdomadaire.css` | 310 | Surcharges de la semaine en mode éditeur, panneau, poignées, repères, barre d'actions | 3 | 2 | Redéfinit la hauteur, le quadrillage et l'épaisseur des créneaux (T02). |
| `declaration_disponibilite.css` | 179 | Formulaire D, roues, statuts, modale, aperçu (frise propre), confirmation | 1 | 0 | Quatrième implémentation de frise. |

**Ruptures responsive [V]** : 19 requêtes distinctes. Le couple principal est cohérent :
- mobile : `(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (landscape)` ;
- PC : `(min-width: 951px), (min-width: 801px) and (min-height: 541px)`.

`theme.css` et `composants.css` utilisent en revanche `(max-width: 800px), (pointer: coarse)`. Une tablette de 1 024 px a donc des contrôles de 44 px avec une mise en page PC, ce qui est volontaire et acceptable. Les écrans d'administration emploient en plus 480, 520, 600, 700, 950, 1 000, 1 001 et 1 200 px. Les variables CSS ne pouvant pas servir dans une requête média, aucune rupture n'est nommée.

**Thèmes [V]** : `color-scheme: light dark` avec `light-dark()` dans les variables, et forçage par `data-theme`. Le thème sombre est donc **porté presque entièrement par les variables**, ce qui est sain. Exceptions : le bandeau de préproduction (dégradé codé en dur), `--action-positive` et `--primary` sans variante sombre (choix P2), et les échantillons `#fff5`.

---

## 2. Incohérences et dettes identifiées

| # | Constat | Références | Effet |
|---|---|---|---|
| I1 | **Deux familles de composants en parallèle** : `dispo-bouton` (41 gabarits) et `bouton-agents` (34) ; `dispo-surface` (20), `carte-interface-agents` (21) et `profil-card` (5) ; `dispo-message` (10) et `profil-message` (4) ; `dispo-page` (7), `interface-agents` (34) et `profil-container` (5). Les alias sont fusionnés dans `theme.css` (l.142-224) avec `:is(...)` et `:where(...)`. | `theme.css` ; `gestion_agents.css` | Spécificité difficile à prévoir, deux vocabulaires, marges divergentes : 16 px pour `dispo-surface`, `.65rem .8rem` pour `carte-interface-agents`. |
| I2 | **Pas de composant « titre de page avec actions » commun** : `.entete-interface-agents` (12 gabarits) et `.dispo-entete-creation` coexistent. Le calendrier masque son h1. La marge des h1 n'est pas remise à zéro au niveau global. | `gestion_agents.css` l.10-17 ; `composants.css` l.44 ; `theme.css` l.93 | Espacements variables d'une page à l'autre. |
| I3 | **Quatre implémentations de frise** : semaine PC (`.calendrier-semaine .frise-piste`), mobile (`.frise-mobile-*`), mini-frise (`.mini-frise-*`), aperçu D (`.apercu-frise`). L'ajustement des libellés se fait en JS (`frise_civile.js`) dans un cas, par requêtes de conteneur dans l'aperçu. | CP l.271-376 ; mobile l.250-346 ; CP l.621-650 ; décl. l.132-170 | Écarts de proportions et de conventions (T02). |
| I4 | **Hachures à double sens** : changement d'heure dans les calendriers, « non déclaré » dans l'aperçu D. | CP l.295-298 ; décl. l.145, 167 | Ambiguïté pour l'utilisateur. |
| I5 | **Épaisseur des créneaux définie à trois endroits** (CP l.327-341, EH l.86-89, mobile l.319-323), et deux largeurs de colonne des jours (`6.25rem`, `6.5rem`). | | Cumul de correctifs. |
| I6 | **Focus non uniforme** : `--focus` en bleu (socle), mais `--accent` (décl. l.87), `--primary` (`profil.css`), `--primary-text` (annuaire, fiche, qualifications), `--signal-attention` (tuile sélectionnée) et `--contour-editeur`. | | Le focus clavier et la sélection se confondent par endroits. |
| I7 | **Sélection exprimée de quatre façons** : contour orange (éditeur et tuiles, C52B-O07), rose pâle et contour rouge (jour sélectionné), rose pâle seul (onglets et vues), fond rouge plein (bandeau mobile `aria-current="date"`). | CP l.45-50, 248-252 ; EH l.205-210 ; composants l.87-88 | Pas de règle « sélection » unique. |
| I8 | **Bordures des contrôles** : `--bordure-controle` `#818d9e` au niveau global, surchargé en `--border` dans la seule barre du calendrier (CP l.447). | | Exception locale (voir T02). |
| I9 | **Variables et règles probablement inutilisées** : `--sidebar-bg`, `--sidebar-text`, `--sidebar-muted`, `--sidebar-border`, `--focus-inverse` et `--espace-5` n'apparaissent dans aucun CSS, gabarit ou JS. `.dispo-logo .dispo-centre` (`theme.css` l.262-269) n'a aucun usage de `.dispo-logo`. `.dispo-etiquette` n'est utilisée dans aucun gabarit, JS ou Python. `.modal-overlay` n'existe que comme sélecteur (`navigation.css` l.232 ; `calendrier_personnel.js` l.127) sans aucun générateur trouvé. | | Probablement mortes [H] : à confirmer par une recherche dans les commits et les chaînes Python avant tout retrait. |
| I10 | **Règles d'accessibilité absentes** : ni `prefers-reduced-motion` (B08 en a une, l.292), ni `forced-colors`. Une seule transition ou animation existe (mobile). Aucune règle ne fixe les champs mobiles à 16 px (zoom iOS). | | Faible aujourd'hui, à prévoir. |
| I11 | **Style intégré sur les pages de compte** (`base_compte.html`), hors du système de feuilles. | | Mineur. |
| I12 | **Socle d'administration implicite** : `gestion_agents.css` est rechargé par 12 gabarits environ comme « socle ». | | Responsabilité mal nommée. |

**Cas dynamiques pris en compte (à ne pas retirer)** : `frise-{{ zone.type }}` produit `.frise-saut` et `.frise-repetition` ; on trouve aussi `etat-{{ code }}`, `journal-resultat-*` et `journal-categorie-*`. Les états `data-affichage`, `data-editeur-*` et `data-densite` sont posés par le JS.

---

## 3. Mutualisation des composants

| Composant | Existant | Décision proposée |
|---|---|---|
| Boutons | `dispo-bouton` et ses variantes (principal, positif, danger, neutre, icône) | **Conserver** comme référence. Faire migrer progressivement `bouton-agents` vers `dispo-bouton`, les alias assurant la transition. Ajouter une variante secondaire à bordure claire (`--border`) et une variante compacte (32 px sur PC). |
| Titre de page avec actions | `.entete-interface-agents`, `.dispo-entete-creation` | **Composant manquant** `dispo-entete-page` (titre, sous-titre, actions à droite sur PC, en dessous sur mobile, règle B03). Il absorbera les deux. Variante opérationnelle sans titre visible. |
| Formulaires | `.dispo-champ`, `.dispo-formulaire-vertical`, `champs-interface-agents`, `declaration-*` | **Faire évoluer** : un seul composant de champ. Contraste des bordures de champ conservé. 16 px sur mobile. |
| Cartes et panneaux | `dispo-surface`, `dispo-panneau`, `carte-interface-agents`, `profil-card` | **Faire évoluer** : une carte (marge 14 à 18 px, rayon 8, ombre à deux couches de B08) et une variante « carte opérationnelle » sans bord sur mobile (B08 l.649). |
| Navigation temporelle | `_commandes_calendrier_personnel.html`, `_barre_calendrier_mobile.html` | **Faire évoluer** vers la barre unique PC (D1, T02) et la barre mobile sur une ligne (A5/A6). Réutilisable par la mission 06 (planning collectif). |
| Légende | `_legende_semaine_personnelle.html`, `.apercu-legende`, légende du menu mobile | **Composant manquant** `dispo-legende` repliable (statuts configurés, non déclaré, consultation refusée, heure inexistante), partagé par les calendriers, les aperçus, la mission 06 et le lot E. |
| Frise et créneau | 4 implémentations (I3) | **Composant à extraire** : piste et créneau communs (variables de dimension, repères, états), avec des variantes d'orientation (horizontale, verticale) et de taille (normale, compacte, mini). L'éditeur n'ajoute **que** des comportements (poignées, repères, sélection). |
| Modales | `dispo-dialogue` (variante panneau), `declaration-modale` | **Conserver** `dispo-dialogue`. Préciser les variantes centrée, latérale et feuille mobile (F2/F4 des conventions). |
| Messages | `dispo-message` avec ses tons, `profil-message`, `.calendrier-cible` | **Conserver** ; résorber l'alias. `.calendrier-cible` (agent d'autrui) devient un ton « attention » documenté. |
| Tableaux et onglets | `dispo-onglets`, `dispo-onglets-referentiels`, tableaux par écran | **Faire évoluer** : un seul composant d'onglets, à l'image des onglets et de la commutation de B08 (l.337-339), qui couvre les référentiels (V02-UI-01). Tableau d'administration commun avec bascule en cartes sur mobile (B08 l.523-530), déjà partiellement fait pour le journal. |

### Responsabilités proposées

- **Socle commun** : variables, éléments de base, boutons, champs, cartes, messages, dialogues, titre de page, onglets, légende, état vide.
- **Calendriers** : barre temporelle, piste et créneau, axe, conventions temporelles, mini-calendrier, mois, bandeau. Partagés par Jour, Semaine, Mois, l'aperçu D et la future mission 06.
- **Éditeur** : uniquement ce qui sert à l'interaction (poignées, zone de déplacement, repère de clic, heure actuelle, état provisoire, panneau, barre d'actions). **Plus aucune redéfinition** de hauteur, d'épaisseur ou de quadrillage.
- **Écrans spécialisés** : mise en page propre (matrices, fiche, journal), sans redéfinir les composants.

---

## 4. Conventions graphiques proposées

### Organisation des variables (dans `theme.css`, ou dans un futur fichier de variables, voir §6)

| Famille | Existant | À ajouter ou harmoniser |
|---|---|---|
| Couleurs | P2 complète en `light-dark()` | Rôles sémantiques explicites : `--selection`, `--courant`, `--conflit`, `--provisoire`, `--non-declare` |
| Typographie | `--taille-texte` 15 px, secondaire 13 px, titre 24 px, section 18 px | Échelle complète (11 / 12 / 13 / 14 / 15 / 18 / 24 px), graisses 560 / 650 / 740, espacement des titres. Arbitrage 14 ou 15 px (T02). |
| Espacements | `--espace-1` à `--espace-6` | Conserver ; retirer `--espace-5` s'il reste inutilisé |
| Arrondis | `--rayon-controle` 6 px, `--radius` 8 px | `--rayon-creneau` 4 px, `--rayon-dialogue` 11 px |
| Bordures | `--border`, `--bordure-controle` | Règle d'usage : champs en `--bordure-controle` (contraste 3:1), boutons secondaires et cartes en `--border` |
| Contrôles | `--hauteur-controle` 38/44 px, `--cible-tactile` 44 px | `--hauteur-compacte` 32 px (PC uniquement) |
| Frises | dispersées (I5) | `--frise-ligne` 52 px, `--frise-creneau` 42 px, `--frise-marge` 5 px, `--frise-libelle` 90 px, `--frise-axe` 21 px, `--frise-mini` 22/12 px |
| États | locaux | survol en `--surface-hover` ; actif et `aria-current` en `--primary-soft` avec `--primary-text` ; sélection selon le tableau ci-dessous ; désactivé : texte atténué, fond de survol, bordure `--border` |
| Focus | `--focus` bleu, 2 px | **Une seule règle** : `--focus` partout (I6), jamais confondu avec la sélection |

### Convention commune des repères temporels

À valider. Certains points reviennent sur C2-R01 et C52B-O07.

| Repère | Proposition | Justification |
|---|---|---|
| Absence de déclaration | Piste `--surface-alt` **hachurée** à 135° (B08), avec le libellé « Non déclaré » dans la légende | Respecte la règle « ne pas confondre absence et indisponibilité » ; s'aligne sur D-O04 et B08 ; supprime I4 |
| Indisponibilité explicite | Couleur configurée du statut (IND `#808080` par défaut, migration 0036 l.15), en aplat plein | La couleur vient de la configuration ; aucune hachure |
| Heure inexistante | Motif orangé dense (`--warning-bg` et `--warning`) avec mention texte | Déjà distinct (CP l.295-298). Il doit se distinguer visuellement des hachures « non déclaré » [H, à recetter] |
| Heure répétée | Zone `--info-bg` à bord pointillé, deux niveaux | Conserver (CP l.307-316) |
| Jour courant | Étiquette du jour en `--primary-soft` et `--primary-text` ; **piste neutre** ; trait de l'heure actuelle dans la piste | B08 (T02) ; évite de teinter toute la ligne |
| Sélection | **Contour** (couleur à arbitrer : orange de C52B-O07 ou rouge `--accent` de B08), sans changer le fond des créneaux | Une seule règle (I7) ; les couleurs métier restent intactes |
| Conflit | Barre latérale de 3 px `--signal-attention`, mention texte et icône | Existant (EH l.7), à documenter |
| Modification provisoire | Bordure en tirets (existant, EH l.293) et coche dans la légende de l'éditeur | Indépendant de la couleur |
| Passé | Voile `--secondaire` à 14 % sur la portion écoulée (B08) | Déjà en partie dans le mobile (l.300-303) |

**Contraintes d'accessibilité.** Aucun repère ne doit reposer uniquement sur la couleur : il faut une mention, un motif ou une forme. Contraste de 3:1 pour les contours de sélection et de focus. Le texte des créneaux garde son contraste calculé. Le focus reste visible au-dessus de la sélection.

---

## 5. Identité visuelle et branding

### État actuel [V]

- **Identité générique** : `static/planning/logo_dispo.svg`, un pictogramme « calendrier coché » blanc sur `#b91c1c` (rayon 26/128). Ce rouge **n'est pas celui de la palette P2** (`#c52e3e`).
- **Un seul emplacement de logo** : le réglage `DISPO_LOGO` (PNG, JPEG ou WebP dans `/branding`, monté en lecture seule par `docker-compose.yml` l.17), contrôlé dans `settings.py` l.288-318. Le fichier est copié par `entrypoint.sh` l.9-40 dans `/tmp/dispo-branding`, puis servi en fichier statique `branding/<fichier>`. **Le logo du centre remplace celui de diSPo** dans la barre latérale (`_marque.html`) et sur la connexion (`base_compte.html` l.47-48).
- **Textes** : `DISPO_NAME` vaut par défaut « Dispo » (et non « diSPo »). `DISPO_CENTRE` est affiché sous le nom. Sur la connexion, `.dispo-centre` est utilisé.
- **Favicon** : **absent** (aucune balise `rel="icon"`, aucun `.ico`), ce qui explique les 404 relevés en quinquies C1 ter.
- **B08** : le même mélange existe, puisque `ressources/embleme.svg` (« Emblème fictif diSPo ») ne s'affiche que lorsque « logo fictif du centre » est coché, et l'emblème générique est une icône de bouclier (`galerie.mjs` l.106-110).
- **Branche `fonctionnalite/pwa`** (`5ea0be8`, non fusionnée, historique) :
  - un réglage `DISPO_LOGO_VARIANT` (or, bleu-acier, historique) ;
  - des logos SVG et des icônes PNG 180/192/512 avec version « maskable » ;
  - un manifeste dynamique et un `apple-touch-icon` ;
  - `_pwa_head.html`, qui utilise `dispo_logo` comme favicon et `theme-color` `#b91c1c` ;
  - `docs/PWA.md` y décrit un « dragon héraldique ».

  Ce sont des **orientations antérieures, non validées** pour C6.

### Problèmes

1. L'identité diSPo et celle du centre sont confondues dans un seul emplacement.
2. Le rouge du logo et le futur `theme-color` sont hors palette.
3. Il n'y a ni favicon ni ressource d'icône.
4. Le mécanisme de variantes de la branche PWA est lié aux environnements (production, préproduction), ce qui fait doublon avec le bandeau de préproduction et mêle l'identité au déploiement.

### Organisation proposée

Aucune ressource n'est inventée ; l'emblème sera fourni par le responsable.

1. **Deux identités distinctes.**
   - **diSPo**, l'application : emblème, logotype (emblème et nom), favicon, icônes PWA. Livrée avec l'application dans un dossier dédié, par exemple `static/planning/identite/`.
   - **Le centre**, l'instance : logo facultatif dans `/branding` et nom `DISPO_CENTRE`. Le mécanisme sécurisé actuel (extension, nom, absence de lien symbolique, copie à l'entrée) est **conservé**.
2. **Règles d'affichage à arbitrer.** Barre latérale et en-tête mobile : emblème diSPo et nom, avec le centre en sous-titre ; le logo du centre en option, à côté ou à la place. Connexion : logo du centre s'il existe, sinon emblème diSPo, avec la mention « diSPo » toujours présente. Favicon et icônes PWA : **toujours diSPo**, jamais le logo du centre (ce sont des formats multiples et masquables, et le logo du centre n'est pas contrôlé).
3. **Les variantes** (emblème seul, logotype horizontal, monochrome ou inversé pour le sombre, version masquable) sont déclarées dans un **catalogue en configuration**. Elles restent non validées tant que le responsable ne les a pas arbitrées. Un `DISPO_LOGO_VARIANT` lié à l'environnement est déconseillé.
4. **Préparer la PWA sans la développer** :
   - définir la liste des formats attendus (SVG source, favicon 32 px et SVG, 180, 192, 512, 512 masquable avec zone de sécurité) ;
   - ajouter dès C6 le **favicon** et la balise `<link rel="icon">` dans `_theme_head.html` ;
   - aligner la future `theme-color` sur `--primary`.

   Le manifeste, le service worker et l'installation restent dans le jalon PWA. La branche `fonctionnalite/pwa` sert de référence technique et n'est pas fusionnée.
5. **Texte** : arbitrer la graphie officielle (« diSPo » contre `DISPO_NAME` « Dispo » par défaut).

---

## 6. Évolution progressive proposée

**Indispensable pour C6**, au service de T02 et de V02-UI-01 :

1. **Variables** : ajouter les rôles sémantiques, les dimensions des frises et des contrôles compacts, et unifier le focus, dans `theme.css`. Aucune réécriture.
2. **Composant frise et créneau commun** : dimensions et repères définis une seule fois ; l'éditeur et l'aperçu deviennent des variantes. Cela supprime I3, I4 et I5.
3. **Barre temporelle** sur PC et mobile, et **légende commune**.
4. **Titre de page avec actions** et bouton secondaire à bordure claire.
5. **Identité** : séparer diSPo et le centre, ajouter le favicon, intégrer l'emblème une fois fourni et validé.

**Refactorisations facultatives**, à étaler sur V02-UI-01 et après :

6. Migrer `bouton-agents`, `carte-interface-agents` et `profil-*` vers `dispo-*`, écran par écran, puis retirer les alias.
7. Unifier onglets et tableaux d'administration (référentiels).
8. Sortir les variables dans un `variables.css` et les composants dans des feuilles dédiées, seulement si la taille de `theme.css` le justifie.
9. Retirer les styles inutilisés (I9) après preuve.
10. Ajouter `prefers-reduced-motion`, `forced-colors` et la règle des champs à 16 px sur mobile.
11. Documenter les ruptures nommées dans CONVENTIONS.md.

Aucun changement de framework ni de préprocesseur n'est justifié : CSS natif, `light-dark()`, `:where` et `@container` suffisent.

**Principe anti-accumulation** : chaque correction C6 doit **remplacer** une règle existante dans son fichier responsable, et non ajouter une surcharge plus spécifique.

---

## 7. Risques et dépendances

- **Spécificité** : les alias groupés dans `:is(...)` (I1) prennent la spécificité la plus forte de la liste. Modifier `.dispo-bouton` touche aussi les pages d'administration.
- **Frise commune** : risques sur l'éditeur C5 (poignées, repères, sélection, heure répétée), sur l'ajustement des libellés en JS et sur les aperçus D. Les tests JS (`frise_civile.test.js`, éditeur) et les recettes C5.4 et D sont à rejouer.
- **Bascule globale** (taille 14 px, bordures) : effet sur toutes les pages d'administration, à recetter sur PC et smartphone, en clair et sombre.
- **Branding** : `entrypoint.sh`, `settings.py` et la documentation CONFIGURATION.md. Les tests de configuration et de logo existants doivent passer. Le montage `/branding` reste en lecture seule.
- **Dépendances** : arbitrages T02 (C2-R01, C2-R04, D1, 14 px, couleur de sélection) ; fourniture et validation de l'emblème ; règle d'affichage diSPo et centre ; jalon PWA pour les icônes définitives.
- **Thème sombre** : hachures, voile du passé et contours à mesurer en contraste.

## 8. Fichiers susceptibles d'être concernés

- **Socle** : `theme.css`, `composants.css`, `navigation.css`, `_theme_head.html`, `base.html`, `registration/base_compte.html`, `registration/login.html`, `_marque.html`.
- **Calendriers** : `calendrier_personnel.css`, `calendrier_personnel_mobile.css`, `editeur_hebdomadaire.css`, `declaration_disponibilite.css` (aperçu), `mini_calendrier.css`, `_commandes_calendrier_personnel.html`, `_barre_calendrier_mobile.html`, `_semaine_personnelle.html`, `_legende_semaine_personnelle.html`, `_segment_frise_civile.html`, `_bouton_declarer_calendrier.html`, `_frise_personnelle_mobile.html`, `_mois_personnel.html`, `composants/comparaison_disponibilites.html`, `frise_civile.js`.
- **Branding** : `app/config/settings.py` (l.283-318), `app/planning/context_processors.py` (l.33-38), `app/entrypoint.sh`, `static/planning/logo_dispo.svg`, un nouveau dossier d'identité, `docs/CONFIGURATION.md`.
- **Facultatif** : `gestion_agents.css`, `referentiels.css`, `profil.css`, `fiche_agent.css`, `annuaire.css`, `habilitations.css`, `qualifications_collectives.css` et leurs gabarits.
- **Documentation** : `docs/design/mission-04-sexies-b/CONVENTIONS.md` (variables, repères temporels, identité).

---

**Vérification de fin de tâche** : le dépôt est inchangé, comme indiqué en tête de rapport. J'attends vos instructions pour T04.
