# Rapport C6.1-T04 · Synthèse et découpage final de C6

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
> remis pendant la session. Erratum : dans la section C6.6, « G18 » désigne
> l'arbitrage **G17**. Les « 4 éléments non suivis » correspondent à sept
> fichiers. Voir le [registre des arbitrages](ARBITRAGES.md#corrections-et-errata).

---

Le dépôt est inchangé : HEAD `a8ced73c12af4a1e19d2edb51e7ce933281eb736`, aucun diff ni dans l'index ni dans l'arbre de travail, et seuls les 4 éléments non suivis qui existaient déjà. Aucune écriture, aucun test, aucun Docker.

Le rapport distingue trois natures :
- **[O]** une orientation retenue par le pilotage ;
- **[R]** une recommandation de ma part ;
- **[A]** un arbitrage encore ouvert, à trancher par l'utilisateur.

**Correction d'un point de T02.** Le repli manuel de la barre latérale existe déjà. Le bouton « Réduire le menu » (`base.html` l.26-30, `navigation.js` l.5-30) conserve son état dans `localStorage`. Pour D3, la question porte donc seulement sur un **repli automatique**.

---

## 1. Découpage final proposé

### Ordre et justification [R]

| Lot | Intitulé | Dépend de | Complexité |
|---|---|---|---|
| C6.1 | Cadrage (T01 à T04, puis cahier des charges) | — | terminé après validation |
| **C6.2** | **Maquette comparative et arbitrages graphiques** (nouveau) | C6.1 | moyenne |
| C6.3a | Socle : variables sémantiques et accessibilité de base | C6.2 (en partie) | moyenne |
| C6.3b | Socle : composants communs, typographie et navigation | C6.2, C6.3a | moyenne à élevée |
| C6.4a | Frise PC commune (lecture et éditeur) | C6.2, C6.3a | **élevée** |
| C6.4b | Commandes PC, légende, Déclarer (D1), 1 024 px (D3) | C6.3b, C6.4a | moyenne à élevée |
| C6.4c | Calendriers mobiles, mini-frises et aperçus D | C6.4a | moyenne à élevée |
| C6.5 | Identité visuelle et favicon | emblème fourni et validé (G13), C6.3b | faible à moyenne |
| C6.6 | Corrections résiduelles D et ergonomie tactile | C6.3a | moyenne |
| C6.7 | Consolidation et recettes | tous les lots | moyenne |

Raisons des écarts avec le découpage provisoire :

1. **La maquette passe en premier (C6.2)**, avant tout code. Une dizaine de décisions graphiques sont liées entre elles : proportions, fond de piste, hachures, sélection, typographie. Les trancher dans le code produirait exactement l'accumulation de surcharges qu'on veut éviter.
2. **L'identité passe de C6.2 à C6.5.** Elle dépend de la fourniture et de la validation de l'emblème, qui ne sont pas maîtrisées. Elle ne bloque aucun autre lot. La séparation technique entre identité de l'application et identité du centre peut toutefois être **avancée** dès que G13 est arbitré.
3. **C6.3 et C6.4 sont subdivisés** pour avoir des points de stabilité commitables et limiter le risque sur l'éditeur C5.
4. **D-O07 (C6.6) est indépendant du graphisme.** Il peut être avancé ou mené en parallèle dès C6.3a. Il doit en tout cas précéder la recette physique D (C6.7).

### C6.2 · Maquette comparative et arbitrages

- **Objectif** : permettre au responsable de trancher sur pièces les arbitrages G1 à G15 (§2), en clair et en sombre, sur PC et smartphone.
- **Périmètre** :
  - une page statique de données fictives, sous `docs/design/`, sur le modèle de B08 ;
  - elle charge les **feuilles réelles** de l'application et une feuille de variantes pilotée par les **variables proposées** en T03 ;
  - commutateurs pour chaque variante (statu quo, B08, intermédiaire) ;
  - vues : semaine PC (lecture et éditeur, avec heure répétée, heure inexistante, conflit, sélection, provisoire), barre de commandes PC (D1), 1 024 × 800, barre mobile à 320 et 390 px, aperçu D, page d'administration type, barre latérale et page de connexion avec l'emplacement de l'emblème.
- **Observations T01 couvertes** : préparation de A5 à A8, A10, A11, D1 et D3.
- **Fichiers** : nouveau dossier de maquette, sans aucun fichier applicatif.
- **Critères d'acceptation** :
  - chaque arbitrage G est illustré par au moins deux alternatives ;
  - les variantes utilisent les noms de variables envisagés ;
  - aucune ressource d'identité n'est inventée (emplacements neutres tant que l'emblème n'est pas fourni) ;
  - les décisions sont consignées dans CONVENTIONS.md (nouvelle section C6).
- **Tests** : aucun test applicatif. Contrôle des liens et absence d'erreur dans la console.
- **Recette humaine** : revue de la maquette par le responsable. La publication éventuelle sur `dispo-demo` reste soumise à validation.
- **Risque** : écart entre la maquette et l'application si la maquette n'utilise pas les feuilles réelles. C'est la raison de les charger.
- **Point de stabilité** : maquette et arbitrages consignés, en un commit documentaire.

### C6.3a · Variables sémantiques et accessibilité de base

- **Objectif** : poser les fondations, sans changement visuel majeur.
- **Périmètre** :
  - dans `theme.css` : rôles `--selection`, `--courant`, `--conflit`, `--provisoire`, `--non-declare`, `--heure-inexistante`, `--heure-repetee` ; dimensions des frises (`--frise-*`) ; `--hauteur-compacte` ; `--rayon-creneau` ; échelle typographique nommée ;
  - **focus unique** en `--focus` (I6) ;
  - `prefers-reduced-motion` ;
  - `forced-colors` (contours de sélection et de focus, créneaux bordés) ;
  - **champs à 16 px sur mobile** ;
  - documentation des ruptures nommées.
- **Observations couvertes** : A12 (en partie), B5 (en partie), I6 et I10 de T03.
- **Fichiers** : `theme.css`, plus les règles de focus locales de `declaration_disponibilite.css`, `profil.css`, `annuaire.css`, `fiche_agent.css` et `qualifications_collectives.css`.
- **Critères d'acceptation** :
  - une seule règle de focus visible, distincte de la sélection ;
  - champs à au moins 16 px sous la rupture mobile ;
  - aucune animation sous `reduce` ;
  - aucun changement de couleur, de dimension ou de disposition en dehors du focus et des champs mobiles.
- **Tests** : `test_socle_graphique.py`, `theme.test.js`, et la suite Django ciblée des gabarits.
- **Recette humaine** : parcours au clavier (PC) ; saisie sur iOS et Android sans zoom ; contraste forcé sous Windows ou en émulation Chromium.
- **Risque** : spécificité des règles de focus locales remplacées.
- **Point de stabilité** : un commit.

### C6.3b · Composants communs, typographie et navigation

- **Objectif** : aligner le socle sur B08 selon les arbitrages G9, G10 et G12.
- **Périmètre** :
  - nouveau composant **titre de page avec actions** (`dispo-entete-page`), qui absorbe `.entete-interface-agents` et `.dispo-entete-creation` ;
  - bouton secondaire à bordure claire et variante compacte ;
  - carte unique (marge, rayon, ombre) ;
  - **composant de légende repliable** (structure et styles ; intégration en C6.4b et C6.4c) ;
  - onglets unifiés, y compris ceux des référentiels ;
  - typographie de base, navigation latérale et en-tête selon G9 et G10.
- **Observations couvertes** : A11 et A12 (composants), A7 (composant).
- **Fichiers** : `theme.css`, `composants.css`, `navigation.css`, `gestion_agents.css`, `referentiels.css`, gabarits d'en-tête (environ 12 pages d'administration), `_navigation.html`, `_marque.html`, `registration/base_compte.html` (le bloc `<style>` est sorti du gabarit).
- **Règle** : chaque changement **remplace** la règle existante dans son fichier responsable. Les alias `bouton-agents` et `carte-interface-agents` restent provisoirement ; leur migration complète est facultative (§6 de T03).
- **Critères d'acceptation** :
  - même en-tête de page sur les écrans touchés ;
  - cibles d'au moins 44 px sur mobile ;
  - contraste de 3:1 pour les bordures des champs ;
  - aucune perte de fonction ni d'habilitation visible ;
  - aucune régression sur 320 px ;
  - mode sombre vérifié.
- **Tests** : `test_socle_graphique.py`, `test_navigation.py`, `test_interfaces_*.py`, `test_referentiels_agents.py`, et les tests JavaScript `fiche_agent`, `matrices_habilitations` et `qualifications_collectives`.
- **Recette humaine** : pages d'administration types (gestion des agents, fiche, habilitations, référentiels, profil), sur PC et smartphone, en clair et sombre.
- **Risque** : effet global du passage à 14 px (si retenu) sur les matrices et tableaux denses.
- **Point de stabilité** : deux commits possibles, composants d'une part, typographie et navigation d'autre part.

### C6.4a · Frise PC commune (lecture et éditeur)

- **Objectif** : une seule définition des proportions et des repères pour la semaine PC, en lecture comme en éditeur.
- **Périmètre** :
  - piste et créneau dimensionnés **une seule fois** par les variables `--frise-*` (fin de I5 : les trois règles d'épaisseur et les deux largeurs de colonne disparaissent) ;
  - fond de piste et quadrillage (G2, G3) ;
  - jour courant (G4) ;
  - colonne des jours (G5) ;
  - convention des repères (non déclaré, heure inexistante, heure répétée sur deux niveaux, conflit, provisoire, passé) ;
  - seuils de `frise_civile.js` revus pour les créneaux de 42 px (A8, partie PC) ;
  - **examen de C52C-O02** pendant la reprise de l'éditeur.

  `editeur_hebdomadaire.css` ne garde que les comportements de l'éditeur : poignées, repère de clic, heure actuelle, sélection, panneau et barre d'actions.
- **Observations couvertes** : A8 (PC), A11 (frises), B4 (examen), D3 (contribution par la hauteur fixe).
- **Fichiers** : `calendrier_personnel.css` (semaine), `editeur_hebdomadaire.css`, `_semaine_personnelle.html`, `_segment_frise_civile.html`, `frise_civile.js`, et le curseur ARIA de l'éditeur pour C52C-O02.
- **Critères d'acceptation** :
  - mêmes dimensions de ligne et de créneau en lecture et en éditeur (valeurs arbitrées en G1, de référence et non impératives) ;
  - heure répétée sur deux niveaux encore lisible dans la ligne ;
  - poignées, déplacement, repère de clic, infobulle C52B-O08 et sélection sans défilement (C52B-O02) intacts ;
  - libellés en deux lignes quand la place le permet ;
  - aucune information portée par la seule couleur ;
  - C52C-O02 corrigé ou explicitement renvoyé en F.
- **Tests** : `frise_civile.test.js`, `editeur_hebdomadaire.test.mjs`, `composition_hebdomadaire.test.mjs`, `synchronisation_hebdomadaire.test.mjs`, `calendrier_personnel.test.js`, ainsi que `test_semaine_personnelle.py`, `test_calendrier_personnel.py` et `test_brouillon_*.py`.
- **Recette humaine** : semaine PC à 1 440 × 900 et 1 280 × 800 ; semaines des 25 octobre et 29 mars (fictives) ; édition complète (création, déplacement, poignées, suppression, conflit) ; mode sombre.
- **Risque élevé** : géométrie des poignées et des repères, mesures JS, hauteur des deux niveaux de l'heure répétée.
- **Point de stabilité** : un commit, sans toucher les commandes ni le mobile.

### C6.4b · Commandes PC, légende commune, Déclarer et 1 024 px

- **Objectif** : une barre de commandes PC unique et cohérente en Semaine (lecture et éditeur) et en Mois.
- **Périmètre** :
  - barre intégrée à la carte selon G6 ;
  - emplacement de « Déclarer » selon G6, avec retrait éventuel du `+` flottant **sur PC seulement** (R17 préservé sur mobile) ;
  - légende repliable commune (A7) ;
  - fin de la surcharge locale des bordures (CP l.447) ;
  - vue Mois PC alignée ;
  - **D3** : gain de hauteur, axe et jours collants dans la zone qui défile ; repli automatique de la barre latérale selon G15.
- **Observations couvertes** : A7, A11 (commandes), D1, D3.
- **Fichiers** : `_commandes_calendrier_personnel.html`, `_legende_semaine_personnelle.html`, `_bouton_declarer_calendrier.html`, `_mois_personnel.html`, `calendrier_personnel.css` (barre, légende, mois), `editeur_hebdomadaire.css` (`+` de l'éditeur), `mini_calendrier.css`, `calendrier_personnel.js`.
- **Critères d'acceptation** :
  - même emplacement de « Déclarer » dans les trois vues PC ;
  - restitution du focus après la modale D vers la commande déplacée ;
  - contrôle du brouillon avant ouverture conservé ;
  - à 1 024 × 800, la frise reste visible lors de la sélection avec le panneau ouvert, vérifié en recette ;
  - légende accessible au clavier, état annoncé ;
  - cible d'autrui (bandeau orange) inchangée.
- **Tests** : `calendrier_personnel.test.js`, `selecteur_agent_calendrier.test.js`, `cycle_brouillon.test.mjs`, `confirmation_classique.test.mjs`, ainsi que `test_calendrier_personnel.py` et `test_declaration_disponibilite.py`.
- **Recette humaine** : 1 440 × 900, 1 280 × 800, **1 024 × 800** et 1 024 × 768 ; consultation d'autrui ; ouverture et fermeture de la modale D depuis chaque vue.
- **Risques** : focus et protection du brouillon autour d'une commande déplacée ; hauteur du Mois.
- **Point de stabilité** : un commit.

### C6.4c · Calendriers mobiles, mini-frises et aperçus D

- **Objectif** : appliquer les conventions communes aux variantes verticale, miniature et comparative.
- **Périmètre** :
  - barre temporelle mobile compacte (G7, A5/A6), **gestes C4-R02/H13 et densités compacte et détaillée conservés** ;
  - retrait et arrondi des créneaux mobiles (G16) ;
  - libellés en mode détaillé (A8, partie mobile) ;
  - mini-frises du mois ;
  - **aperçus D** alignés sur la convention des hachures (fin de I4) et sur la légende commune.
- **Observations couvertes** : A5, A6, A7 (intégration), A8 (mobile).
- **Fichiers** : `calendrier_personnel_mobile.css`, `_barre_calendrier_mobile.html`, `_commandes_calendrier_mobile.html`, `_frise_personnelle_mobile.html`, `declaration_disponibilite.css` (aperçu), `composants/comparaison_disponibilites.html`, `calendrier_personnel.css` (mini-frises).
- **Critères d'acceptation** :
  - barre temporelle sur la hauteur arbitrée, cibles de 44 px ;
  - zones de geste période et vue distinctes ;
  - pleine largeur et `+` flottant (R17) ;
  - même sens pour les hachures dans tous les écrans ;
  - libellés non tronqués sur les plages ordinaires à 320 px.
- **Tests** : `calendrier_personnel_mobile.test.js`, `frise_civile.test.js`, `confirmation_classique.test.mjs`, ainsi que `test_calendrier_personnel.py` et `test_declaration_disponibilite.py`.
- **Recette humaine** : 320, 360, 390 et 430 px, en portrait et en paysage 950 × 540 ; balayages ; densités ; clair et sombre ; Android et iOS.
- **Risques** : collisions de gestes, débordement du libellé de période à 320 px.
- **Point de stabilité** : un commit.

### C6.5 · Identité visuelle et favicon

- **Objectif** : séparer l'identité diSPo de celle du centre, intégrer l'emblème validé, réaliser le favicon.
- **Périmètre** :
  - dossier d'identité livré avec l'application ;
  - règles d'affichage dans la barre latérale, l'en-tête mobile et la connexion (G13) ;
  - favicon (SVG, et PNG ou ICO de 32 px) déclaré dans `_theme_head.html`, donc présent sur toutes les pages, y compris les comptes ;
  - graphie « diSPo » (valeur par défaut de `DISPO_NAME` à arbitrer, G14) ;
  - **liste et conventions des formats PWA** documentées (180, 192, 512, 512 masquable, zone de sécurité), produites seulement si le responsable le demande ;
  - `theme-color` futur aligné sur `--primary`.

  Le mécanisme `/branding` (contrôles de `settings.py` l.288-318, copie par `entrypoint.sh`) est **conservé**. Sont exclus : manifeste, service worker, installation, et fusion de `fonctionnalite/pwa`. Cette branche sert seulement de référence.
- **Observations couvertes** : A10, E-A02 (favicon).
- **Fichiers** : `settings.py`, `context_processors.py`, `_marque.html`, `_theme_head.html`, `registration/base_compte.html`, `registration/login.html`, `navigation.css`, `static/planning/logo_dispo.svg` (conservé ou remplacé), nouveau dossier d'identité, `docs/CONFIGURATION.md`, `README.md` (mention).
- **Critères d'acceptation** :
  - plus aucune erreur 404 sur le favicon ;
  - favicon identique avec ou sans logo de centre ;
  - logo du centre affiché selon la règle arbitrée, sans perte de « diSPo » ;
  - les configurations existantes (`DISPO_LOGO` vide ou renseigné) fonctionnent sans changement ;
  - lisible en clair et sombre.
- **Tests** : aucune occurrence de `DISPO_LOGO` dans les tests actuels (recherche statique). **Ajouter des tests de configuration du logo** (absent, valide, extension refusée, lien symbolique refusé) et de présence du favicon. Lancer aussi `test_preproduction.py` et `test_navigation.py`.
- **Recette humaine** : onglets du navigateur (favicon à 16 et 32 px), barre latérale, connexion, mobile, avec et sans logo de centre fictif.
- **Risques** : redémarrage du conteneur et copie dans `/tmp/dispo-branding` ; mise en cache du favicon.
- **Point de stabilité** : un commit, ou deux (mécanisme d'abord, emblème ensuite) si l'emblème arrive tard.

### C6.6 · Corrections résiduelles D et ergonomie tactile

- **Objectif** : terminer D-O07 et les résidus tactiles.
- **Périmètre** :
  - **D-O07** : sur smartphone, l'appui sur le champ horaire ouvre la roue sans clavier ; une commande dédiée ouvre la saisie libre ; sur PC, la saisie libre reste prioritaire ; les deux modes restent synchronisés à la minute. La règle de détection se décide en G18.
  - vérification des cibles tactiles du formulaire après C6.3 ;
  - corrections D éventuelles relevées par la recette.
- **Observations couvertes** : A1, préparation de A2 à A4.
- **Fichiers** : `declaration_disponibilite.mjs`, `declaration_disponibilite.css`, `formulaire_disponibilite.html` et les gabarits partiels du formulaire.
- **Critères d'acceptation** :
  - aucun clavier à l'appui sur le champ sur smartphone, saisie libre accessible et nommée ;
  - formats `653` et `6h53` toujours acceptés ;
  - report à la fermeture, minuit et 23 h/25 h inchangés ;
  - focus restitué ;
  - PC inchangé.
- **Tests** : `confirmation_classique.test.mjs`, tests JavaScript des roues, `test_declaration_disponibilite.py`.
- **Recette humaine** : Android (Chrome) et iOS (Safari) physiques, en HTTPS de préproduction.
- **Risque** : détection hybride (PC tactile, tablette avec clavier).
- **Point de stabilité** : un commit.

### C6.7 · Consolidation et recettes

- **Objectif** : clôturer C6 sur une base validée.
- **Périmètre** :
  - **recette physique D** : les 5 scénarios, consignés un par un, plus le contrôle des protections de fermeture sur navigateur mobile (A2 à A4) ;
  - **recette humaine des changements d'heure** pour les calendriers et D (A9) ;
  - recette visuelle transversale des écrans touchés : PC 1 440 / 1 280 / 1 024 et mobile 320 / 390, en clair, en sombre et en contraste forcé ;
  - **suites complètes** : Django dans les deux configurations (standard et conteneur SQLite dédié) et JavaScript (A13) ;
  - mise à jour de CONVENTIONS.md, ROADMAP.md, PASSATION (point de reprise périmé, E7/E8) et du rapport de livraison C6 ;
  - intégration des retours d'agents admis (§4).
- **Critères d'acceptation** :
  - toutes les recettes sont consignées avec leurs écarts ;
  - aucun échec sur les suites ; les tests ignorés sont décomptés et justifiés comme en C5.4 ;
  - `git diff --check` est propre ;
  - les observations non résolues sont reportées avec leur destination.
- **Risque** : allers-retours si la recette physique révèle des défauts dans C6.4c ou C6.6.
- **Point de stabilité** : commit de clôture documentaire, puis validation et déploiement en préproduction sur décision du responsable.

---

## 2. Arbitrages graphiques à soumettre

La colonne **M** indique si une maquette comparative est nécessaire en C6.2.

| # | Décision [A] | Alternatives raisonnables | Conséquences | M |
|---|---|---|---|---|
| G1 | Proportions de la frise PC | a) ligne de 52 px et créneau de 42 px dans les deux modes (B08) ; b) 52/42 en éditeur, hauteur adaptative conservée en lecture (ligne d'au moins 52 px, créneau de 42 px au plus) ; c) statu quo (C2-R04) | a révise C2-01 et C2-R04 et simplifie le plus ; b garde une semaine qui remplit l'écran mais avec deux rendus ; c laisse le créneau de 28 px | oui |
| G2 | Fond de piste et sens des hachures | a) piste légèrement teintée, hachures discrètes = non déclaré partout, motif orangé dense = heure inexistante ; b) piste teintée unie, « non déclaré » signalé par un texte seul ; c) statu quo (blanc ; les hachures signalent le changement d'heure dans le calendrier et le non déclaré dans D) | a révise C2-R01 et demande un contraste net entre les deux motifs ; b est plus sobre mais moins explicite ; c laisse l'incohérence I4 | oui, en clair et sombre |
| G3 | Quadrillage | a) un trait par heure (B08) ; b) deux niveaux (4 h marquées, 1 h discrète) ; c) statu quo à quatre niveaux | a est le plus lisible ; b reste proche des correctifs C3 ; c est chargé | oui |
| G4 | Jour courant | a) étiquette seule ; b) étiquette et trait de l'heure actuelle dans la piste ; c) ligne teintée (statu quo) | a et b distinguent le jour courant de la sélection ; c le confond en partie avec elle | oui |
| G5 | Colonne des jours | a) 90 px, format court « Lun 14 » ; b) environ 100 px sur deux lignes (statu quo) | a libère de la place, mais les mentions « Conflit » et « 23 h/25 h » doivent tenir | oui |
| G6 | Barre PC et « Déclarer » (D1) | a) barre unique dans la carte, bouton libellé « + Déclarer » à droite ; b) `+` carré juste après Semaine/Mois (C52C-O04) étendu aux trois vues ; c) « Déclarer » dans un titre de page au-dessus de la carte (B08 strict) | a et b retirent le `+` flottant PC ; a révise C52C-O04 ; c coûte de la hauteur (D3) | oui |
| G7 | Barre temporelle mobile | a) une ligne `[‹][période][›][●●●]` ; b) une ligne, les indicateurs de vue passant dans le libellé de période ; c) deux lignes (statu quo) | a et b gagnent environ 44 px ; il faut vérifier le libellé à 320 px et la distinction des gestes | oui, avec un essai tactile |
| G8 | Légende | a) repliée par défaut, bouton dans la barre ; b) repliée avec état mémorisé ; c) visible sur PC, repliée sur mobile | a et b gagnent de la hauteur ; c reste plus explicite pour un nouvel agent | non, intégré à G6 et G7 |
| G9 | Taille du texte | a) 14 px partout (B08) ; b) 14 px pour la navigation et les calendriers, 15 px dans l'administration ; c) 15 px (statu quo). Champs à 16 px sur mobile dans tous les cas. | a est cohérent mais touche toutes les pages ; b crée deux échelles ; c garde l'écart visible | oui, sur une page d'administration |
| G10 | Navigation latérale et en-tête | a) B08 (liens 13 px en gris secondaire, groupes en capitales, en-tête de 64 px) ; b) taille seulement ; c) statu quo | a est le plus proche ; les capitales espacées sont à vérifier en lisibilité | oui, avec G9 |
| G11 | Couleur de la sélection | a) orange (C52B-O07) ; b) rouge accent (B08) ; c) foncé neutre. Le focus reste bleu dans tous les cas. | a peut se confondre avec le conflit, qui est aussi orange ; b peut se confondre avec l'heure actuelle ou un statut rouge | oui |
| G12 | Bordures | a) bordures claires pour boutons secondaires et cartes, `#818d9e` pour les champs ; b) tout clair ; c) statu quo | b risque de passer sous le contraste de 3:1 pour les champs | non, intégré à G9 |
| G13 | Identité : emblème, variantes, usages | emblème fourni par le responsable ; placement a) emblème diSPo et nom, centre en sous-titre, logo du centre en option à côté ; b) logo du centre à la place de l'emblème avec la mention diSPo (statu quo amélioré) ; c) logo du centre seulement sur la connexion | a affirme l'identité de l'application ; b privilégie l'appropriation par le centre. Favicon et icônes : diSPo dans tous les cas [R]. | oui |
| G14 | Graphie et `DISPO_NAME` | a) valeur par défaut changée en « diSPo » ; b) « diSPo » écrit en dur dans l'identité et `DISPO_NAME` gardé pour l'instance | a est simple, mais les instances qui ont défini la variable ne changent pas ; b distingue le nom de l'application de celui de l'instance | non |
| G15 | 1 024 px (D3) | a) gain de hauteur seulement ; b) repli automatique de la barre latérale sous environ 1 100 px ; c) repli manuel existant, mémorisé | b gagne environ 180 px de large mais change la navigation ; c ne demande rien de nouveau | oui |
| G16 | Créneaux mobiles | a) retrait de 2 à 6 px et arrondi (B08) ; b) pleine largeur (statu quo) | a est plus lisible ; il reste un peu moins de place pour le texte | oui, avec G7 |
| G17 | D-O07 : détection et saisie libre | détection a) `pointer: coarse` ; b) type de pointeur de l'événement (`pointerType`) ; commande a) icône clavier libellée à côté du champ ; b) lien texte « Saisir l'heure » | b gère les appareils hybrides ; l'icône est plus compacte que le lien mais demande un nom accessible | non, prototype recetté sur appareil |

**Arbitrages déjà validés qui seraient révisés** selon les choix ci-dessus : C2-01, C2-R01, C2-R03, C2-R04, le quadrillage C3, C52C-O04 et C52B-O07. Toute révision doit être consignée explicitement dans CONVENTIONS.md.

---

## 3. Traçabilité des 50 entrées de T01

Légende des destinations :
- **T** : traitement dans C6 ;
- **V** : vérification dans C6 ;
- **J** : autre jalon avant v0.2 ;
- **R** : report après v0.2 ;
- **Arb** : arbitrage restant.

| T01 | Objet | Destination | Lot ou jalon |
|---|---|---|---|
| A1 | D-O07 | T (et G17) | C6.6 |
| A2 | Recette physique D | V | C6.7 |
| A3 | D-O03, OBS-002 (déclaration), OBS-019, OBS-029 | V (clôture par A2) | C6.7 |
| A4 | Protections de fermeture sur mobile | V | C6.7 |
| A5 | Hauteur de la barre temporelle mobile | T (G7) | C6.4c |
| A6 | Indicateurs de vue | T (G7) | C6.4c |
| A7 | Légende unifiée | T (G8) | C6.3b et C6.4b/c |
| A8 | Libellés horaires et OBS-022 (volet 05) | T | C6.4a et C6.4c |
| A9 | Changements d'heure (C2-H07) | V : recette humaine des calendriers et de D | C6.7. La copie relève de E, les tests synthétiques 23/25 h de F. |
| A10 | Identité, favicon, E-A02 | T (G13, G14) | C6.5. Icônes définitives et manifeste : jalon PWA. |
| A11 | Harmonisation B08 | T (G1 à G12) | C6.3b et C6.4 |
| A12 | V02-UI-01, volet composants | T | C6.3 |
| A13 | Suites complètes après D-O06 | V | C6.7 |
| B1 | V02-UI-01, volet transversal | J | audit graphique final v0.2 |
| B2 | V02-REF-01 | J | finalisation v0.2 |
| B3 | C52D-O06 | J et Arb (orientation de confidentialité) | audit de sécurité v0.2 |
| B4 | C52C-O02 | T (examen) | C6.4a. Renvoi à F si non résolu. |
| B5 | OBS-032 (audit WCAG) | J. C6 en couvre une partie (focus, mouvement réduit, contraste forcé). | audit d'accessibilité avant v0.2 |
| B6 | OBS-036 (administration) | J | audit final |
| B7 | OBS-033 et reliquats O02 | J | jalon PWA |
| B8 | OBS-022, volet 06 | J | mission 06 |
| B9 | OBS-002 (copie) et OBS-020 | J | lot E, qui réutilise les composants C6 |
| B10 | Relecture des grands aperçus | J | lot E |
| B11 | HTTPS, cookies, proxy | J | mise en service |
| B12 | SMTP réel | J | mise en service |
| B13 | Sauvegardes et restauration | J | F et mise en service |
| B14 | Politique de conservation | J et Arb | mise en service |
| B15 | Performances | J | audit final |
| B16 | CE-T02-03 | J | audit final |
| B17 | Suivi import/export | J | avant l'audit |
| B18 | E1 (« janvier 2027 ») | J (orientation confirmée : plus d'échéance ferme) | contextualisation documentaire. Peut être absorbé par C6.7 si le pilotage l'accepte. |
| B19 | E3 | J | avant l'audit |
| B20 | E4/E5, README et CHANGELOG | J | avant publication |
| B21 | E6 | J | avant publication |
| B22 | Historique collectif | J et Arb | mission 06 |
| C1 à C7 | R10, OBS-026, CE-T02-04 et prototype, C53-O02/O03, glisser-déposer, XLSX et cellules vides, date sautée | R | après v0.2 (C3 avec les missions 08 et 09) |
| D1 | `+` sur la semaine PC | T (G6) | C6.4b |
| D2 | Retours du 13/12 | Arb | point d'entrée, §4 |
| D3 | Frise PC à 1 024 px | T (G15) et V | C6.4b et C6.7 |
| D4 | E2 (V02-SEC, MAINT, DOC) | Arb | pilotage, hors C6 |
| D5 | E7/E8 (quatre éléments non suivis) | T, documentaire | C6.7 |
| D6 | `DISPO_ORIGINE` et port | J (vérification) | F |
| D7 | C1 ter sur smartphone physique | J (vérification) | F |
| D8 | Push en v0.2.0 | J. **Clos par orientation** (push obligatoire, non rouvert). Mention historique à contextualiser dans la PASSATION. | jalon PWA |

**Décompte** : T 12 · V 5 · J 24 · R 7 · Arb 2. Total : **50**. Aucune entrée n'est perdue. Les entrées J et R restent dans leurs jalons, et le rapport de livraison C6 devra en reprendre la liste.

Hors des 50 entrées, la PASSATION (« Point de reprise technique ») indique encore `903a44f` et la migration 0036. Ce point est à corriger en C6.7.

---

## 4. Intégrer les retours des agents (manœuvre du 13 décembre)

Aucun retour n'est disponible et je n'en invente aucun.

**Point d'entrée proposé [R]** : une **étape de tri entre la validation de T04 et le gel des arbitrages de C6.2**. Chaque retour est reçu sous la forme « constat, écran, appareil, gravité » et classé selon la grille de T01.

1. **Absorbable dans C6** : il porte sur un écran ou un composant déjà touché par un sous-lot, ne change pas ses dépendances et n'introduit aucune exigence métier. Il est rattaché à ce sous-lot comme critère d'acceptation supplémentaire.
2. **Il éclaire un arbitrage** : il devient un argument dans la décision G concernée, présentée avec la maquette.
3. **Nouvelle demande fonctionnelle** : elle est soumise au pilotage et dirigée par défaut vers E, F, la mission 06 ou un jalon après v0.2, **sans rouvrir le périmètre C6**.
4. **Anomalie bloquante** (perte de données, sécurité) : elle est traitée en priorité, hors du découpage graphique.

Un **second point d'entrée** existe en C6.7. Les retours sur le résultat C6 déployé en préproduction y sont triés selon la même grille. Ce qui dépasse la correction de recette est reporté.

---

## 5. Synthèse pour le cahier des charges C6

**Orientations retenues [O]**
- B08 est la référence prioritaire.
- CSS natif et architecture actuelle conservés ; composants communs et variables sémantiques.
- Les corrections remplacent les règles existantes dans leur fichier responsable.
- Fonctionnalités, habilitations et protections conservées.
- Graphie « diSPo », favicon dans C6.
- Manifeste, service worker et installation restent au jalon PWA ; pas de fusion de l'ancienne branche.
- Accessibilité minimale incluse : focus, contraste, cibles, champs à 16 px, mouvement réduit, contraste forcé, C52C-O02.
- Recettes : physique D et changements d'heure (calendriers et D) dans C6 ; copie dans E ; validation globale dans F.
- Clôture : suites Django dans les deux configurations, plus suites JavaScript.

**Recommandations [R]**
- Maquette comparative en premier (C6.2), construite sur les feuilles réelles et les variables proposées.
- C6.3 et C6.4 subdivisés en commits stables.
- Identité en C6.5, indépendante du reste.
- D-O07 pouvant être avancé.
- Dans l'éditeur, ne garder que les comportements ; dimensions et repères communs ailleurs.
- Favicon et icônes toujours diSPo.
- Point d'entrée pour les retours d'agents avant le gel de C6.2.

**Arbitrages ouverts [A]** : G1 à G17, avec maquette pour G1 à G7, G9 à G11, G13, G15 et G16. Restent aussi D4 (E2), B3 (orientation C52D-O06) et B14 (conservation).

**Critères transversaux d'acceptation** :
- aucune surcharge de spécificité supplémentaire ;
- mêmes dimensions de frise en lecture et en édition ;
- un seul sens par repère, jamais porté par la seule couleur ;
- focus distinct de la sélection ;
- cibles d'au moins 44 px sur mobile ;
- R17 et gestes C4 préservés ;
- clair et sombre vérifiés ;
- recettes consignées ;
- suites complètes sans échec.

**Principaux risques** :
- éditeur C5 (poignées, heure répétée, mesures JS) ;
- effet global de la typographie sur l'administration ;
- gestes mobiles ;
- focus et brouillon autour d'une commande déplacée ;
- calendrier de fourniture de l'emblème.

---

Le dépôt est inchangé, comme vérifié en tête de rapport. Ce rapport est le livrable final de T04 ; j'attends la validation du pilotage avant toute autre intervention.
