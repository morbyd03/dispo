# Recette complémentaire 04 sexies E

Référence `0fb2f91259fc4f940da1c626cbef9a4ac07621a4` sur
`fonctionnalite/profils-agents`. D finale et D-R01 sont les références
validées. Le responsable a validé intégralement la recette humaine E,
avec **6/6 contrôles obligatoires** et **2/2 contrôles particuliers**.
Aucune remarque générale.

## Résultats de la recette humaine

| Contrôle | Résultat et précision du responsable |
| --- | --- |
| E-H01 | Conforme. |
| E-H02 | Conforme. |
| E-H03 | Conforme. |
| E-H04 | Conforme. |
| E-H05 | Conforme. Le contrôle a bien été effectué. La mention initiale « Non joué » provenait d’une erreur de saisie du responsable. |
| E-H06 | Conforme. |
| E-H07 | Conforme. Lecteur d’écran Android sur smartphone physique. |
| E-H08 | Conforme. Wi-Fi effectivement coupé avant l’envoi, avec perte d’accès au réseau local. La perte d’une réponse après écriture effective sur le serveur reste non testée spécifiquement. |

### Validation humaine du correctif E-R01

| Contrôle | Résultat |
| --- | --- |
| Ordinateur en thème clair | Indicateur visible. |
| Menu réduit sur ordinateur | Indicateur visible. |
| Smartphone physique | Indicateur visible dans la navigation et la page Menu. |
| Thème sombre | Visibilité préservée. |

**4/4 conformes**, sans remarque. OBS-028 est traitée. La recette
humaine E et son correctif sont définitivement validés.
[Rapport de clôture](LIVRAISON_MISSION_04_SEXIES_E.md#clôture-définitive)

## Scénarios de référence

| ID et statut | Objectif, compte et appareil | Préparation et manipulation | Attendu | Audit |
| --- | --- | --- | --- | --- |
| E-H01 · Obligatoire | Conserver une sélection masquée. Agent, smartphone physique | Avoir deux choix différents disponibles dans une demande. Préparer un élément, puis un second. Filtrer pour masquer le premier, revenir aux résultats, ouvrir le récapitulatif et annuler la saisie. | Le choix masqué reste dans le récapitulatif. Les compteurs et la barre suivent la sélection. Le clavier et la navigation laissent la commande d’annulation accessible. | OBS-015, OBS-032, OBS-035 |
| E-H02 · Obligatoire | Passer de la liste à la fiche et revenir. Agent, smartphone physique | Rechercher un nom accentué, trier, ouvrir une fiche autorisée et utiliser le retour affiché. | Résultats, filtre et tri sont conservés. Les commandes de contact restent accessibles suivant les droits. | OBS-016, OBS-035 |
| E-H03 · Obligatoire | Vérifier une édition personnelle et la saisie. Agent, smartphone physique en paysage, clavier virtuel | Ouvrir la modification de téléphone. Saisir une valeur fictive, tenter de quitter, choisir de rester, puis annuler sans enregistrer. | Le focus et les commandes restent accessibles. Si le départ est refusé, la saisie est conservée. Le profil officiel garde sa valeur. | OBS-012, OBS-029, OBS-032 |
| E-H04 · Obligatoire | Lire un dossier long et atteindre la décision. Gestionnaire délégué, ordinateur au clavier ou smartphone en texte agrandi | Ouvrir un dossier fictif groupé. Lire les situations, suivre le raccourci de décision, saisir un refus motivé et vérifier l’aperçu. Annuler l’aperçu sur le jeu fictif. | Le raccourci mène à la décision, les états restent identifiables, l’aperçu associe chaque choix et motif à son élément. Aucun changement après annulation. | OBS-013, OBS-014, OBS-031, OBS-034 |
| E-H05 · Obligatoire | Vérifier la lisibilité des états en contexte. Administrateur, smartphone physique | Ouvrir une qualification avec état et date dans la matrice, puis consulter une fiche et une demande du jeu concerné. Lire un petit libellé et un état dans les deux thèmes. En clair, vérifier aussi si le point indiquant une demande en attente se repère rapidement. | Le sens de l’état et de la date reste compréhensible dans chaque parcours. Noter la visibilité du point et les écarts de lecture. | OBS-028, OBS-030, E-A01 |
| E-H06 · Obligatoire | Vérifier la distinction des rôles et le journal. Lecteur opérationnel puis lecteur indépendant du journal, ordinateur | Avec le premier compte, ouvrir une fiche autorisée puis tenter la matrice avec l’URL préparée. Avec le second, rechercher un événement fictif et en ouvrir les détails. | La fiche est consultable et la matrice de gestion est refusée au lecteur opérationnel. Le lecteur du journal accède aux filtres et détails sans destination de gestion supplémentaire. | OBS-016, OBS-017, OBS-018 |
| E-H07 · Moyen particulier | Vérifier la lecture assistée. Agent et gestionnaire, appareil équipé de VoiceOver, TalkBack ou lecteur d’écran de bureau | Parcourir le menu et un formulaire fautif, puis une cellule de matrice avec date. Faire annoncer le contrôle, son état et les commandes de retour. | Destination active et rôle annoncés, erreur reliée au champ, état et commande Dates identifiables, reprise du focus compréhensible. | OBS-003, OBS-029, OBS-030, OBS-032 |
| E-H08 · Moyen particulier | Vérifier la reprise après interruption de réseau. Gestionnaire, navigateur sur instance fictive | Préparer un lot et ouvrir l’aperçu, couper la connexion avant la confirmation, constater le résultat, rétablir la connexion et relire le dossier avant tout nouvel envoi. | Aucun succès affiché pendant l’incident. En cas de réponse inconnue, l’état officiel et l’historique permettent de déterminer le résultat avant une reprise. | OBS-036 |
| E-H09 · Acquis | Socle, navigation et périmètre des matrices sur matériel réel | C1 15/15, C2 19/19, C3 initiale 52/52, C3-R01 15 contrôles humains conformes et un contrôle de mouvement réduit réussi dans Firefox, D initiale globalement favorable et D-R01 18/18. | Ces recettes restent acquises. | OBS-007 à OBS-011, OBS-029, OBS-030 |

## Consolidation des 38 observations

Les constats et priorités viennent de l’audit A. Les preuves techniques
portent sur leur scénario explicite. Une validation humaine de famille
est indiquée en tant que telle lorsqu’aucun détail individuel n’est
disponible. Les reports 05, 06 et PWA restent associés aux travaux
prévus. [Audit A](audit/mission-04-sexies-a/observations.tsv) ·
[Suivi D et captures](SUIVI_OBSERVATIONS_MISSION_04_SEXIES_D.md)

### OBS-001 · P1 · Débordement de la page des formulaires autonomes

**Statut E3 · Correction acquise sur les preuves associées.**

Le document mesure 458 px sur les deux petits formats, soit 68 px au-delà de 390 et 138 px au-delà de 320. Les contrôles natifs de date et d’heure arrivent sur une composition sans adaptation du formulaire. [Preuve A](audit/mission-04-sexies-a/captures/DIS-03/initial-320x740-sombre.png)

- Traitement · C2 reprend le thème et le formulaire autonome responsive.
- Preuve technique · D Firefox à 320 sur ajout, édition et copie.
- Validation humaine acquise · C2 mobile, cadre général.
- Contrôle E ou report · Acquis pour la largeur globale.

### OBS-002 · P1 · Trois présentations pour un même parcours calendrier

**Statut E3 · Report à la mission indiquée.**

L’écran autonome de saisie et celui de suppression emploient un titre sérif, des marges de navigateur et des contrôles de 22 px relevés à 320. Le calendrier emploie cartes et actions larges. La copie autonome utilise encore une autre structure centrée. [Preuve A](audit/mission-04-sexies-a/captures/DIS-01/initial-320x740-sombre.png)

- Traitement · C1–C2 raccordent les variantes au socle commun.
- Preuve technique · C2 Firefox formulaires autonome et intégré, D sur ajout et copie.
- Validation humaine acquise · C2 navigation et mobile.
- Contrôle E ou report · Unification des calendriers reportée à 05.

### OBS-003 · P1 · Deux rubriques actives sur une demande directe

**Statut E3 · Correction acquise sur les preuves associées.**

Le menu marque Mon profil et Demandes à traiter comme page courante sur le même écran. WebDriver retrouve deux liens avec aria-current=page. Le motif _profil correspond aussi au nom de route traiter_demande_profil. [Preuve A](audit/mission-04-sexies-a/captures/NAV-01/double-surlignage-demande-directe-320x740-sombre.png)

- Traitement · C2 attribue une destination active par contexte.
- Preuve technique · C2 Firefox demande directe, test_navigation.py.
- Validation humaine acquise · C2 une seule entrée active.
- Contrôle E ou report · Acquis.

### OBS-004 · P2 · Libellés et placement des boutons d’ajout

**Statut E3 · Comportement conservé.**

Ajouter seul apparaît dans l’annuaire et plusieurs catalogues, Ajouter un statut est explicite, le calendrier utilise un plus suivi d’un libellé et la matrice place Ajouter un profil sous la légende. [Preuve A](audit/mission-04-sexies-a/captures/AGN-02/initial-320x740-sombre.png)

- Traitement · D harmonise les actions d’ajout de l’annuaire, des catalogues et des profils.
- Preuve technique · D Firefox sur annuaire et catalogues, D-R01 sur gestion des profils.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · Déclarer et actions calendrier dans 05–06.

### OBS-005 · P2 · Création d’un agent avec ou sans panneau intégré

**Statut E3 · Correction acquise sur les preuves associées.**

La création d’un agent ouvre un formulaire autonome d’environ 1 485 px de hauteur à 320. La création d’un profil d’habilitation dispose d’un panneau de matrice et d’un écran autonome. [Preuve A](audit/mission-04-sexies-a/captures/AGN-02/initial-320x740-sombre.png)

- Traitement · C3 fournit le panneau d’ajout et son repli autonome.
- Preuve technique · C3 Firefox erreur, focus et sans JavaScript, rejeu sur D.
- Validation humaine acquise · C3 52/52, parcours panneau.
- Contrôle E ou report · Acquis.

### OBS-006 · P2 · Défilement horizontal volontaire des tableaux

**Statut E3 · Comportement conservé.**

À 320, la matrice des qualifications fait défiler 2 883 px dans 291 px, les habilitations individuelles 3 371 px dans 291 px, le journal 784 px dans 288 px. Le document reste à 320 px. Les tableaux exposent des régions et des en-têtes. [Preuve A](audit/mission-04-sexies-a/captures/MAT-01/initial-320x740-sombre.png)

- Traitement · Matrices à défilement interne, journal sur cartes en D.
- Preuve technique · D-R01 Firefox contrôle du figement et des deux axes, D Firefox journal mobile.
- Validation humaine acquise · C1 puis D-R01 sur les matrices.
- Contrôle E ou report · Acquis.

### OBS-007 · P1 · Barres de lot visibles et volumineuses à vide

**Statut E3 · Correction acquise sur les preuves associées.**

À 320 sombre, la barre de lot fait 149 px pour les qualifications, 125 px pour les fonctions et 86 px dans les habilitations alors que le bilan affiche zéro et que la prévisualisation est désactivée. Dans la matrice des qualifications l’en-tête du site occupe aussi 56 px. [Preuve A](audit/mission-04-sexies-a/captures/MAT-01/initial-320x740-sombre.png)

- Traitement · C3 réserve la barre interactive aux lots utiles.
- Preuve technique · C3 et R01 vérifient le lot, D Firefox avant et après préparation.
- Validation humaine acquise · C2 vérifie la barre mobile accessible, D-R01 conserve les lots.
- Contrôle E ou report · Acquis.

### OBS-008 · P2 · Réorganisation personnelle et ordre par défaut

**Statut E3 · Correction acquise sur les preuves associées.**

Le tri de liste et les filtres modifient la présentation. Le code et les commandes visibles ne proposent pas de déplacement persistant de colonnes. Réinitialiser cible les filtres et le tri de recherche. Le brouillon de lot est conservé dans la session du navigateur. [Preuve A](audit/mission-04-sexies-a/captures/MAT-01/initial-320x740-sombre.png)

- Traitement · C3 et R01 ajoutent ordre personnel, geste, clavier et retour visuel.
- Preuve technique · C3 Firefox et test_preferences_matrices.py, rejeu R01 sur D-R01.
- Validation humaine acquise · C3 et D-R01.
- Contrôle E ou report · Acquis.

### OBS-009 · P2 · Portée des préférences entre appareils

**Statut E3 · Correction acquise sur les preuves associées.**

Le thème et l’ouverture de groupes du menu utilisent le stockage local. Les lots de matrices utilisent le stockage de session. Le profil Préférences expose le thème et le choix système. [Preuve A](audit/mission-04-sexies-a/captures/PRF-06/initial-320x740-sombre.png)

- Traitement · Thème et menu par appareil, ordre par compte, lot par session.
- Preuve technique · C2 état après rechargement, C3 deux contextes et contrôle d’isolement.
- Validation humaine acquise · C1 persistance, C2 menu réduit, C3 isolement.
- Contrôle E ou report · Acquis.

### OBS-010 · P2 · Pages d’erreur et sorties hétérogènes

**Statut E3 · Correction acquise sur les preuves associées.**

Le 403, le 404 et l’erreur CSRF utilisent une carte autonome grise et une action bleue. La confirmation indisponible conserve l’habillage applicatif. Les écrans anonymes de récupération présentent le logo rouge et une autre sortie. [Preuve A](audit/mission-04-sexies-a/captures/ERR-01/initial-320x740-sombre.png)

- Traitement · C1 harmonise les erreurs et D les pages autonomes de compte.
- Preuve technique · A pour 500/503 simulées, C1 socle, D Firefox page introuvable et refus direct.
- Validation humaine acquise · Validation C1 de la famille graphique.
- Contrôle E ou report · E-H08 valide la coupure du Wi-Fi avant envoi. Réponse perdue après écriture non testée spécifiquement.

### OBS-011 · P3 · Conventions des icônes de navigation

**Statut E3 · Correction acquise sur les preuves associées.**

Le menu observé expose surtout les libellés, un bouton hamburger, le commutateur de thème et des indicateurs de demandes. navigation.py définit des symboles par destination et groupe que le fragment courant ne rend pas comme icônes de lien. Les actions de fiche utilisent un crayon. L’annuaire représente aussi des coordonnées par des pictogrammes de contact, avec le texte alternatif selon l’action. [Preuve A](audit/mission-04-sexies-a/captures/NAV-01/menu-complet-320x740-sombre.png)

- Traitement · C2 intègre Lucide et les noms accessibles du menu.
- Preuve technique · C2 Firefox par rôle et focus, D annuaire et ses contacts.
- Validation humaine acquise · C2 navigation PC et smartphone.
- Contrôle E ou report · E-H07 conforme avec lecteur d’écran Android sur smartphone physique.

### OBS-012 · P2 · Présentation des modifications directes

**Statut E3 · Correction acquise sur les preuves associées.**

Les actions de gestion d’identité utilisent un crayon et un aperçu, les formulaires de compte sont imbriqués dans des accordéons, le téléphone a sa propre édition et le mot de passe administratif ouvre une page autonome. Les actions passent de Enregistrer à Prévisualiser selon le cas. [Preuve A](audit/mission-04-sexies-a/captures/AGN-09/initial-320x740-sombre.png)

- Traitement · D réutilise les champs C3 et conserve les confirmations métier.
- Preuve technique · Test_annuaire_fiches.py, tests de compte, D Firefox sur pages de sécurité.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · E-H03 pour clavier virtuel et retour.

### OBS-013 · P2 · Décision sous une longue lecture des situations

**Statut E3 · Correction acquise sur les preuves associées.**

Sur dossier direct à 320, l’identification longue, le lot et les trois situations occupent la première zone visible. Le résumé Préparer une décision arrive après comparaison et commentaire. La page atteint 2 119 px pour deux éléments avant interaction supplémentaire. [Preuve A](audit/mission-04-sexies-a/captures/DEM-06/initial-320x740-sombre.png)

- Traitement · D ajoute un raccourci vers le résumé de décision.
- Preuve technique · D Firefox dossier et ancre de décision.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · E-H04 sur dossier long.

### OBS-014 · P2 · Actions collectives de décision correctement distinguées

**Statut E3 · Comportement conservé.**

Tout accepter et Tout refuser sont écrits, avec valeurs mesurées de 4,57 et 5,30 en clair, 5,23 et 5,84 en sombre. Le motif d’un refus et les choix explicites restent dans le parcours. [Preuve A](audit/mission-04-sexies-a/captures/DEM-10/choix-mixte-et-motif-390x844-sombre.png)

- Traitement · Actions collectives explicites et choix par élément conservés.
- Preuve technique · A mesure les contrastes historiques, test_demandes_groupees.py couvre la décision mixte.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · E-H04 et mesure E-T03.

### OBS-015 · P2 · Sélection préparée à distance du filtre

**Statut E3 · Comportement conservé.**

Les lignes réservées indiquent explicitement leur indisponibilité. Un élément préparé reste dans le récapitulatif quand le filtre le masque. À un seul élément la barre reste dans le flux. À deux éléments, la barre passe en position fixe à 320. [Preuve A](audit/mission-04-sexies-a/captures/DEM-03/initial-320x740-sombre.png)

- Traitement · Sélection masquée conservée dans le récapitulatif.
- Preuve technique · A DEM-11 et preuve de barre à deux éléments, complément E-T02.
- Validation humaine acquise · Aucune preuve humaine individualisée.
- Contrôle E ou report · E-H01 sur smartphone.

### OBS-016 · P2 · Variantes sensibles des fiches et du menu

**Statut E3 · Comportement conservé.**

L’agent actif voit les contacts des actifs. Sur la fiche désactivée le lecteur opérationnel voit la qualification et l’identité. Le gestionnaire accède au compte et le lecteur indépendant voit Profil et Journal. La provenance directe et héritée s’affiche pour l’administrateur. [Preuve A](audit/mission-04-sexies-a/captures/AGN-04/initial-320x740-sombre.png)

- Traitement · Variantes sensibles et restrictions par rôle conservées.
- Preuve technique · Test_annuaire_fiches.py, test_navigation.py et D Firefox compte ordinaire.
- Validation humaine acquise · C2 habilitations et C3 isolation.
- Contrôle E ou report · E-T01 et E-H02/E-H06.

### OBS-017 · P2 · Lecture opérationnelle et accès à la matrice

**Statut E3 · Comportement conservé.**

Le compte de lecture des qualifications accède à une fiche opérationnelle mais reçoit 403 sur la matrice. Une délégation avec attribution ou édition entre et voit des cellules dont l’action de retrait reste indisponible. Le contrôle exige un droit de gestion. [Preuve A](audit/mission-04-sexies-a/captures/ERR-01/initial-320x740-sombre.png)

- Traitement · Consultation et gestion restent distinctes.
- Preuve technique · A MAT-03, test_qualifications_collectives.py, D Firefox refus agent.
- Validation humaine acquise · C3 habilitations, sans relevé de ce couple de rôles.
- Contrôle E ou report · E-T01 et E-H06, aucun élargissement de droit.

### OBS-018 · P2 · Filtres et densité du journal

**Statut E3 · Correction acquise sur les preuves associées.**

Les filtres sont dépliés en arrivant sur ordinateur et repliés à 320. Sur le petit format le tableau apparaît après le premier volume de recherche et nécessite un balayage pour voir les colonnes après l’auteur. La page peuplée atteint environ 2 580 px sur le premier écran de pagination. [Preuve A](audit/mission-04-sexies-a/captures/JRN-01/initial-320x740-sombre.png)

- Traitement · D passe le journal en cartes et conserve filtres et tris.
- Preuve technique · D Firefox tri, résultats vides et repli.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · E-H06 pour détails et rôle indépendant.

### OBS-019 · P1 · Dialogue de disponibilité avec contenu plus large que le cadre

**Statut E3 · Report à la mission indiquée.**

À 320 sombre, le dialogue fait 280 px de largeur intérieure pour 321 px de contenu mesuré. Le document reste à 320. Échap ferme le dialogue mais le focus relevé ensuite n’est pas clairement restitué au bouton d’ouverture. [Preuve A](audit/mission-04-sexies-a/captures/DIS-07/dialogue-ajout-320x740-sombre.png)

- Traitement · Dialogue du calendrier historique conservé.
- Preuve technique · A DIS-07 mesure le débordement interne.
- Validation humaine acquise · Aucune validation de restitution propre à ce dialogue.
- Contrôle E ou report · Report 05 avec le nouveau panneau de déclaration.

### OBS-020 · P2 · Dimensions tactiles variables selon les écrans

**Statut E3 · Correction acquise sur les preuves associées.**

Le champ de fichier mesure 24 px, les liens de semaine et commandes autonomes 22 px, plusieurs boutons et champs de catalogue 35 px, et les crayons de fiche 44 px. Ces relevés concernent des hauteurs CSS de l’échantillon. [Preuve A](audit/mission-04-sexies-a/captures/AGN-02/initial-320x740-sombre.png)

- Traitement · D applique les dimensions du socle sur les écrans harmonisés.
- Preuve technique · D Firefox contacts et formulaires, D-R01 sur commandes tactiles.
- Validation humaine acquise · C1, C2 et D-R01 sur smartphone physique.
- Contrôle E ou report · E-H03 pour clavier, calendrier historique en 05–06.

### OBS-021 · P2 · Largeurs de lecture et alignements variés

**Statut E3 · Correction acquise sur les preuves associées.**

La fiche occupe une large zone avec des lignes d’identité courtes. L’ajout d’agent et la définition du mot de passe occupent des cartes étroites. Les titulaires étirent le fond du formulaire autour d’une colonne de cases, alors que le catalogue de galons constitue une grille. [Preuve A](audit/mission-04-sexies-a/captures/AGN-05/initial-320x740-sombre.png)

- Traitement · D distribue l’espace selon le type de page.
- Preuve technique · D Firefox 1440 et 1920 et captures de fiche, CSV et journal.
- Validation humaine acquise · C1 largeur utile, D initiale qualitative.
- Contrôle E ou report · Acquis.

### OBS-022 · P2 · Repères de statut dans le calendrier et la semaine

**Statut E3 · Report à la mission indiquée.**

Le calendrier affiche des aplats selon la couleur configurée et abrège certains créneaux dans la vue compacte. Le planning collectif représente les événements avec des informations d’origine et distingue une semaine vide. Le jeu comprend un libellé long et un statut non mobilisable. [Preuve A](audit/mission-04-sexies-a/captures/DIS-01/semaine-390x844-sombre.png)

- Traitement · Statuts et couleurs métier configurables conservés.
- Preuve technique · A DIS-01/DIS-09, C1 vérification des couleurs métier.
- Validation humaine acquise · C1 couleurs métier.
- Contrôle E ou report · Lecture des créneaux compacts reportée à 05–06.

### OBS-023 · P3 · Archivage, réactivation et suppression protégée

**Statut E3 · Comportement conservé.**

Les opérations exposent une confirmation quand elle est applicable. Les éléments référencés affichent une raison de blocage. La suppression d’un statut utilisé renvoie vers l’archivage, et les catégories et qualifications ont leurs propres dépendances. [Preuve A](audit/mission-04-sexies-a/captures/REF-04/initial-320x740-sombre.png)

- Traitement · Archivage, dépendances et confirmation conservés.
- Preuve technique · Test_referentiels_agents.py, D Firefox restauration et archivage.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · Acquis sur le périmètre, aucune mutation requise en E.

### OBS-024 · P3 · Repères pour les états vides

**Statut E3 · Correction acquise sur les preuves associées.**

L’absence de résultat apparaît comme un texte bref, une zone de tableau ou une section de planning. Les messages distinguent une sélection vide de l’absence de déclaration mais les possibilités de reprise sont placées à différents endroits. [Preuve A](audit/mission-04-sexies-a/captures/AGN-03/aucun-resultat-320x740-sombre.png)

- Traitement · D réunit états vides et résultats filtrés.
- Preuve technique · D Firefox annuaire et journal vides, C3 recherche sans résultat.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · Calendriers vides dans 05–06.

### OBS-025 · P2 · Import dense et bilan réparti sur plusieurs étapes

**Statut E3 · Correction acquise sur les preuves associées.**

La page d’import distingue la sélection du fichier et le mode d’emploi détaillé. L’aperçu change de présentation selon les anomalies. Le bilan de confirmation est porté dans les messages de la page d’import. Le formulaire de fichier est plus discret que les boutons de téléchargement. [Preuve A](audit/mission-04-sexies-a/captures/CSV-01/initial-320x740-sombre.png)

- Traitement · D clarifie les étapes CSV et garde la confirmation.
- Preuve technique · D Firefox fichier refusé, aperçu valide et annulation.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · Acquis.

### OBS-026 · P2 · Largeur minimale de la connexion Django

**Statut E3 · Limite documentée.**

L’écran de connexion technique atteint 332 px pour 320 px. Le formulaire diSPo utilise une autre composition à 320. [Preuve A](audit/mission-04-sexies-a/captures/DJA-01/initial-320x740-sombre.png)

- Traitement · Django Admin reste technique.
- Preuve technique · A DJA-01 constate 332 px à 320.
- Validation humaine acquise · Non applicable à la recette quotidienne.
- Contrôle E ou report · Limite documentée, à reprendre seulement si un usage mobile technique est requis.

### OBS-027 · P3 · Frontière graphique de Django Admin

**Statut E3 · Comportement conservé.**

Le site technique utilise les gabarits et thèmes de Django avec un libellé spécifique. Le superutilisateur consulte les modèles planning en lecture seule. La fiche du compte technique diffère de celle d’un usager opérationnel protégé. [Preuve A](audit/mission-04-sexies-a/captures/DJA-02/initial-320x740-sombre.png)

- Traitement · Frontière et restrictions de Django Admin conservées.
- Preuve technique · A DJA-02 et tests du site technique.
- Validation humaine acquise · Non applicable à la recette quotidienne.
- Contrôle E ou report · Acquis dans ce périmètre.

### OBS-028 · P2 · Contraste des liens et états à traiter par composant

**Statut E3 · Correction E-R01 validée techniquement et humainement.**

Le texte des rubriques et corps de carte reste distinguable sur les vues revues. Les liens des coordonnées mesurent 6,47 en clair et 5,89 en sombre à 320. Les liens rouges secondaires et le bouton bleu des erreurs présentent d’autres palettes et fonds. L’accent du thème sombre remplit aussi la fonction de couleur d’action. [Preuve A](audit/mission-04-sexies-a/captures/CON-01/initial-320x740-sombre.png)

- Traitement · C1 unifie les couleurs, D-R01 les applique aux états.
- Preuve technique · A mesure des cas historiques. E-T03 mesure les paires actuelles. Écart de contraste sur le point d’attente en clair (E-A01).
- Validation humaine acquise · C1 thèmes, D-R01 couleurs et libellés, sans mesure normative.
- Contrôle E ou report · E-H05 conforme. E-R01 porte le contraste du point d’attente à 4,99:1 en clair et conserve 6,66:1 en sombre. Les quatre contrôles humains du correctif sont conformes.

### OBS-029 · P2 · Fermeture de panneaux et retour au déclencheur

**Statut E3 · Correction acquise sur les preuves associées.**

Échap ferme le menu et remet le focus au bouton de menu. Le panneau de profil rétablit le focus sur le lien du profil. Le dialogue de dates et le calendrier utilisent d’autres mécanismes qui méritent un contrôle de restitution ciblé. [Preuve A](audit/mission-04-sexies-a/captures/HAB-11/panneau-ouvert-320x740-sombre.png)

- Traitement · C3 applique Échap et retour du focus aux panneaux.
- Preuve technique · C3 et D Firefox, focus et erreurs avec saisie conservée.
- Validation humaine acquise · C2 et C3 navigation et dialogues.
- Contrôle E ou report · E-H03/E-H07, dialogue calendrier en 05.

### OBS-030 · P2 · États et dates de qualifications dispersés

**Statut E3 · Correction acquise sur les preuves associées.**

La fiche combine catégories, états et dates. La matrice s’appuie sur des symboles plus compacts et sa légende. La demande reprend la situation officielle et les dates souhaitées dans une ligne dépliable. [Preuve A](audit/mission-04-sexies-a/captures/PRF-03/initial-320x740-sombre.png)

- Traitement · D-R01 affiche les six états, dates et changements préparés.
- Preuve technique · 40 rendus D-R01 et captures avec date modifiée.
- Validation humaine acquise · 18/18 D-R01, OBS-030 explicitement validée.
- Contrôle E ou report · E-H05 pour passage fiche–matrice–demande seulement.

### OBS-031 · P2 · Décisions groupées et portée personnelle

**Statut E3 · Comportement conservé.**

Les dossiers groupés demandent une décision pour chaque élément, une raison par refus et une confirmation explicite sur sa propre demande. La décision partielle et le changement de situation depuis le dépôt ont des marqueurs textuels. [Preuve A](audit/mission-04-sexies-a/captures/DEM-06/initial-320x740-sombre.png)

- Traitement · Décisions par élément et portée personnelle conservées.
- Preuve technique · Test_demandes_groupees.py décision partielle, reprise, refus et expiration.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · E-T01 et E-H04.

### OBS-032 · P3 · Périmètre des vérifications d’accessibilité et de mobilité

**Statut E3 · Limite documentée.**

Les tailles CSS sont reproduites sur Firefox de bureau, des ordres et retours de focus sont échantillonnés et certains contrastes sont mesurés. L’audit ne comprend aucun lecteur d’écran ni appareil et clavier mobile physiques. [Preuve A](audit/mission-04-sexies-a/captures/NAV-01/double-surlignage-demande-directe-320x740-sombre.png)

- Traitement · Les preuves virtuelles et humaines sont distinguées.
- Preuve technique · C2 et D Firefox paysage et texte agrandi, C3-R01 mouvement réduit.
- Validation humaine acquise · C2 et D-R01 smartphone physique.
- Contrôle E ou report · E-H03 et E-H07 conformes, dont lecture assistée sur smartphone physique Android. Cette recette ciblée ne constitue pas un audit d’accessibilité global.

### OBS-033 · P3 · Installation, messagerie et futures notifications

**Statut E3 · Report à la mission indiquée.**

Le socle exécute la simulation locale des courriels. Le bandeau d’environnement est observé séparément. PWA et notifications push sont des travaux v0.2 hors de cette mission. [Preuve A](audit/mission-04-sexies-a/captures/NAV-03/preproduction-320x740-sombre.png)

- Traitement · Messagerie locale simulée.
- Preuve technique · A récupération et code local, essais de compte D.
- Validation humaine acquise · Hors recette de l’installation et du push.
- Contrôle E ou report · Report PWA/notifications v0.2.

### OBS-034 · P2 · Vocabulaire des aperçus et confirmations

**Statut E3 · Correction acquise sur les preuves associées.**

Les flux emploient Voir l’aperçu, Prévisualiser, Confirmer, Enregistrer le lot et plusieurs labels de correction. La présentation de l’avant et de l’après varie entre tableau horizontal et piles de cartes. [Preuve A](audit/mission-04-sexies-a/captures/AGN-14/fonctions-apercu-320x740-sombre.png)

- Traitement · D harmonise les verbes des aperçus et confirmations.
- Preuve technique · D Firefox aperçu de lot et annulation, variantes dans les tests des demandes.
- Validation humaine acquise · D initiale qualitative.
- Contrôle E ou report · E-H04 sur décision mixte et contexte.

### OBS-035 · P3 · Filtres et conservation du contexte

**Statut E3 · Correction acquise sur les preuves associées.**

Le fragment de recherche, le panneau de filtre, le reset et le tri visible se répètent. Les matrices doivent en plus afficher les opérations masquées et la file de demandes distingue des ensembles indépendants. Réinitialiser reste visible dans plusieurs écrans malgré l’absence de filtre. [Preuve A](audit/mission-04-sexies-a/captures/AGN-03/aucun-resultat-320x740-sombre.png)

- Traitement · C3 mutualise le filtrage, D ajoute le tri mobile du journal.
- Preuve technique · Test_annuaire_fiches.py, C3 recherche accentuée et matricule, D journal mobile.
- Validation humaine acquise · C2 retours contextuels, D-R01 lots conservés.
- Contrôle E ou report · E-H01/E-H02.

### OBS-036 · P3 · États d’incident et de concurrence

**Statut E3 · Limite documentée.**

L’audit distingue lien invalide, rejet CSRF, confirmation introuvable et situation métier différente du dépôt. Les rendus 500 et 503 ont été déclenchés dans un conteneur séparé. La contention et la perte réseau au milieu d’une soumission restent à déclencher dans les parcours concernés. [Preuve A](audit/mission-04-sexies-a/captures/ERR-04/formulaire-a-rouvrir-320x740-sombre.png)

- Traitement · Incidents et concurrence couverts par scénarios séparés.
- Preuve technique · A 403/CSRF/500/503, D SQLite sur fichier, C3 révision et panne simulée.
- Validation humaine acquise · Aucune validation humaine individualisée.
- Contrôle E ou report · E-T01 pour expiration, session et rejeu. E-T04 et E-H08 vérifient la coupure avant envoi. La perte d’une réponse après écriture effective reste non testée spécifiquement.

### OBS-037 · P2 · Le titre du navigateur annonce un ajout lors d’une modification

**Statut E3 · Correction acquise sur les preuves associées.**

Le H1 affiche Modifier une disponibilité, tandis que document.title vaut Ajouter une disponibilité. Le gabarit autonome choisit le H1 selon modification et conserve un titre fixe. [Preuve A](audit/mission-04-sexies-a/captures/DIS-03/initial-320x740-sombre.png)

- Traitement · C2 aligne titre et H1 sur l’action.
- Preuve technique · D Firefox vérifie la branche de modification, gabarit pour les deux branches.
- Validation humaine acquise · Validation C2 générale.
- Contrôle E ou report · Acquis pour le libellé, refonte en 05.

### OBS-038 · P3 · Le journal technique renvoie vers le journal diSPo

**Statut E3 · Comportement conservé.**

L’entrée Action journalisée et son URL de détail dans Django entraînent une redirection vers /journal/. L’administration ne rend aucun gabarit de liste ou de détail distinct pour ce modèle. [Preuve A](audit/mission-04-sexies-a/captures/JRN-01/initial-320x740-sombre.png)

- Traitement · Renvoi technique au journal fonctionnel conservé.
- Preuve technique · A DJA-25 et test_journal.py.
- Validation humaine acquise · Non applicable à la recette quotidienne.
- Contrôle E ou report · Acquis.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
