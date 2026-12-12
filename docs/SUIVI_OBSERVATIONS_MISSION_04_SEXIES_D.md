# Suivi des 38 observations de l’audit A

Les identifiants, constats et preuves d’origine proviennent de
[l’audit A](audit/mission-04-sexies-a/observations.tsv). Les résultats
automatisés et les contrôles sur matériel réel sont distingués dans
[le rapport D](LIVRAISON_MISSION_04_SEXIES_D.md). Pour E, reprendre
chaque repère sur ordinateur et smartphone selon le rôle et la
configuration de l’observation.

La mission 05 D consigne ses propres observations, dont la validation
visuelle de D-O06 et D-O07, désormais affectée à C6. La recette physique
du lot D se poursuit en C6. [Suivi du lot D de la mission 05](LIVRAISON_MISSION_05_D.md#observations)

À la reprise, l’inventaire en lecture seule croisera ce suivi avec les
autres sources du projet. Les échéances déjà consignées servent de
point de départ au classement soumis au responsable.
[Ordre de reprise](PASSATION_CODEX.md#ordre-de-reprise-de-la-mission-05)

## OBS-001 · Débordement de la page des formulaires autonomes

Le document mesure 458 px sur les deux petits formats, soit 68 px au-delà de 390 et 138 px au-delà de 320. Les contrôles natifs de date et d’heure arrivent sur une composition sans adaptation du formulaire.

**Corrigée pendant C2.** Le formulaire autonome hérite de la structure responsive et des contrôles de thème. Contrôler à 320 l’ajout et la modification.

Repère de recette · formulaire_disponibilite.html · rendu « disponibilité-autonome ». [Capture A](audit/mission-04-sexies-a/captures/DIS-03/initial-320x740-sombre.png)

## OBS-002 · Trois présentations pour un même parcours calendrier

L’écran autonome de saisie et celui de suppression emploient un titre sérif, des marges de navigateur et des contrôles de 22 px relevés à 320. Le calendrier emploie cartes et actions larges. La copie autonome utilise encore une autre structure centrée.

**Volet déclaration réalisé dans le lot D de la mission 05.** Le formulaire partagé sur PC et smartphone utilise le mini-calendrier, la palette de la semaine et l’aperçu signé de suppression. Les captures Firefox documentent ce volet. La recette sur smartphone physique a commencé en préproduction HTTPS. Les résultats pour ce volet restent à confirmer en C6. Le parcours de copie relève du lot E. [Livraison D](LIVRAISON_MISSION_05_D.md)

Repère de recette · formulaire_disponibilite.html, copier_journee.html · références 05. [Capture A](audit/mission-04-sexies-a/captures/DIS-01/initial-320x740-sombre.png)

## OBS-003 · Deux rubriques actives sur une demande directe

Le menu marque Mon profil et Demandes à traiter comme page courante sur le même écran. WebDriver retrouve deux liens avec aria-current=page. Le motif _profil correspond aussi au nom de route traiter_demande_profil.

**Corrigée pendant C2.** La route directe d’une demande a une seule rubrique principale active, Demandes à traiter. Rejouer depuis une URL copiée sur PC et mobile.

Repère de recette · navigation_dispo.py · test_navigation.py. [Capture A](audit/mission-04-sexies-a/captures/NAV-01/double-surlignage-demande-directe-320x740-sombre.png)

## OBS-004 · Libellés et placement des boutons d’ajout

Ajouter seul apparaît dans l’annuaire et plusieurs catalogues, Ajouter un statut est explicite, le calendrier utilise un plus suivi d’un libellé et la matrice place Ajouter un profil sous la légende.

**Corrigée pendant D.** Ajouter un agent, Ajouter au catalogue et Ajouter un statut emploient le plus local. Ajouter un profil rejoint l’en-tête du mode gestion. Le verbe Déclarer du futur calendrier relève de 05.

Repère de recette · gestion_agents.html, catalogue_agents.html, statuts_disponibilite.html, liste_habilitations.html. [Capture A](audit/mission-04-sexies-a/captures/AGN-02/initial-320x740-sombre.png)

## OBS-005 · Création d’un agent avec ou sans panneau intégré

La création d’un agent ouvre un formulaire autonome d’environ 1 485 px de hauteur à 320. La création d’un profil d’habilitation dispose d’un panneau de matrice et d’un écran autonome.

**Corrigée pendant C3.** La création simple ouvre un panneau F2. La même URL garde le formulaire autonome sans JavaScript. Tester une erreur, Échap et retour aux filtres.

Repère de recette · ajouter_agent.html, dialogue_distant.html · Firefox D. [Capture A](audit/mission-04-sexies-a/captures/AGN-02/initial-320x740-sombre.png)

## OBS-006 · Défilement horizontal volontaire des tableaux

À 320, la matrice des qualifications fait défiler 2 883 px dans 291 px, les habilitations individuelles 3 371 px dans 291 px, le journal 784 px dans 288 px. Le document reste à 320 px. Les tableaux exposent des régions et des en-têtes.

**Comportement volontairement conservé.** Les matrices gardent leur défilement interne et leurs en-têtes figés. Le journal passe en cartes sur mobile pendant D.

Repère de recette · qualifications_collectives.css, profil.css · Firefox D et R01. [Capture A](audit/mission-04-sexies-a/captures/MAT-01/initial-320x740-sombre.png)

## OBS-007 · Barres de lot visibles et volumineuses à vide

À 320 sombre, la barre de lot fait 149 px pour les qualifications, 125 px pour les fonctions et 86 px dans les habilitations alors que le bilan affiche zéro et que la prévisualisation est désactivée. Dans la matrice des qualifications l’en-tête du site occupe aussi 56 px.

**Corrigée pendant C3.** Les barres interactives apparaissent avec un lot préparé. Le formulaire de secours d’habilitation reste disponible sans JavaScript.

Repère de recette · qualifications_collectives.js, matrices_habilitations.js · Firefox D et R01. [Capture A](audit/mission-04-sexies-a/captures/MAT-01/initial-320x740-sombre.png)

## OBS-008 · Réorganisation personnelle et ordre par défaut

Le tri de liste et les filtres modifient la présentation. Le code et les commandes visibles ne proposent pas de déplacement persistant de colonnes. Réinitialiser cible les filtres et le tri de recherche. Le brouillon de lot est conservé dans la session du navigateur.

**Corrigée pendant C3.** Ordre personnel, restauration officielle, poignées, flèches et panneau Réorganiser disponibles. Vérifier également l’aperçu R01.

Repère de recette · ordre_matrices.js · test_preferences_matrices.py et Firefox R01. [Capture A](audit/mission-04-sexies-a/captures/MAT-01/initial-320x740-sombre.png)

## OBS-009 · Portée des préférences entre appareils

Le thème et l’ouverture de groupes du menu utilisent le stockage local. Les lots de matrices utilisent le stockage de session. Le profil Préférences expose le thème et le choix système.

**Corrigée pendant C3.** Ordre synchronisé par compte et matrice. Thème et menu compact restent propres à l’appareil, le lot reste en session.

Repère de recette · test_preferences_matrices.py · test_navigation.py. [Capture A](audit/mission-04-sexies-a/captures/PRF-06/initial-320x740-sombre.png)

## OBS-010 · Pages d’erreur et sorties hétérogènes

Le 403, le 404 et l’erreur CSRF utilisent une carte autonome grise et une action bleue. La confirmation indisponible conserve l’habillage applicatif. Les écrans anonymes de récupération présentent le logo rouge et une autre sortie.

**Corrigée pendant C1.** Les sorties d’erreur diSPo partagent la palette et les actions C1. D mutualise les pages de récupération, le refus et la confirmation indisponible gardent leurs finalités.

Repère de recette · erreur.html, registration/base_compte.html. [Capture A](audit/mission-04-sexies-a/captures/ERR-01/initial-320x740-sombre.png)

## OBS-011 · Conventions des icônes de navigation

Le menu observé expose surtout les libellés, un bouton hamburger, le commutateur de thème et des indicateurs de demandes. navigation.py définit des symboles par destination et groupe que le fragment courant ne rend pas comme icônes de lien. Les actions de fiche utilisent un crayon. L’annuaire représente aussi des coordonnées par des pictogrammes de contact, avec le texte alternatif selon l’action.

**Corrigée pendant C2.** Navigation, menu et compte utilisent Lucide local avec leurs libellés accessibles. D raccorde aussi les contacts et les crayons de fiche.

Repère de recette · _lien_navigation.html, _icone.html, _contact_agent.html. [Capture A](audit/mission-04-sexies-a/captures/NAV-01/menu-complet-320x740-sombre.png)

## OBS-012 · Présentation des modifications directes

Les actions de gestion d’identité utilisent un crayon et un aperçu, les formulaires de compte sont imbriqués dans des accordéons, le téléphone a sa propre édition et le mot de passe administratif ouvre une page autonome. Les actions passent de Enregistrer à Prévisualiser selon le cas.

**Corrigée pendant D.** Les champs d’identité, de photo, des formulaires de compte et de changement de mot de passe reprennent les champs C3. Les confirmations sensibles gardent leurs étapes.

Repère de recette · _fiche_identite.html, _fiche_photo.html, _formulaire_compte.html, changer_mot_de_passe.html. [Capture A](audit/mission-04-sexies-a/captures/AGN-09/initial-320x740-sombre.png)

## OBS-013 · Décision sous une longue lecture des situations

Sur dossier direct à 320, l’identification longue, le lot et les trois situations occupent la première zone visible. Le résumé Préparer une décision arrive après comparaison et commentaire. La page atteint 2 119 px pour deux éléments avant interaction supplémentaire.

**Corrigée pendant D.** Le raccourci de chaque dossier en attente mène à son résumé de décision. Les situations détaillées restent consultables.

Repère de recette · _resultats_demandes.html, _decision_demande.html · Firefox D. [Capture A](audit/mission-04-sexies-a/captures/DEM-06/initial-320x740-sombre.png)

## OBS-014 · Actions collectives de décision correctement distinguées

Tout accepter et Tout refuser sont écrits, avec valeurs mesurées de 4,57 et 5,30 en clair, 5,23 et 5,84 en sombre. Le motif d’un refus et les choix explicites restent dans le parcours.

**Comportement volontairement conservé.** Les actions globales restent explicites, les motifs et choix par élément sont conservés. Les boutons emploient le positif et le négatif C1.

Repère de recette · _decision_demande.html · tests des demandes dans la suite globale. [Capture A](audit/mission-04-sexies-a/captures/DEM-10/choix-mixte-et-motif-390x844-sombre.png)

## OBS-015 · Sélection préparée à distance du filtre

Les lignes réservées indiquent explicitement leur indisponibilité. Un élément préparé reste dans le récapitulatif quand le filtre le masque. À un seul élément la barre reste dans le flux. À deux éléments, la barre passe en position fixe à 320.

**Comportement volontairement conservé.** Le récapitulatif et les opérations hors filtres restent gérés par le formulaire de demandes groupées. Rejouer les seuils de la barre et une sélection masquée en E.

Repère de recette · _fiche_demandes.html, demandes_groupees.js · grille DEM-11. [Capture A](audit/mission-04-sexies-a/captures/DEM-03/initial-320x740-sombre.png)

## OBS-016 · Variantes sensibles des fiches et du menu

L’agent actif voit les contacts des actifs. Sur la fiche désactivée le lecteur opérationnel voit la qualification et l’identité. Le gestionnaire accède au compte et le lecteur indépendant voit Profil et Journal. La provenance directe et héritée s’affiche pour l’administrateur.

**Comportement volontairement conservé.** Les conditions d’affichage de la photo, des liens de contact, du compte et de la provenance des droits restent celles des vues existantes. Rejouer chaque délégation.

Repère de recette · _resultats_annuaire.html, fiche_agent.html · test_interfaces_agents.py, test_navigation.py. [Capture A](audit/mission-04-sexies-a/captures/AGN-04/initial-320x740-sombre.png)

## OBS-017 · Lecture opérationnelle et accès à la matrice

Le compte de lecture des qualifications accède à une fiche opérationnelle mais reçoit 403 sur la matrice. Une délégation avec attribution ou édition entre et voit des cellules dont l’action de retrait reste indisponible. Le contrôle exige un droit de gestion.

**Comportement volontairement conservé.** La consultation d’une fiche ne donne pas accès à la matrice de gestion. Firefox vérifie le refus de l’accès direct depuis un compte ordinaire.

Repère de recette · qualifications_collectives.py · test_qualifications_collectives.py. [Capture A](audit/mission-04-sexies-a/captures/ERR-01/initial-320x740-sombre.png)

## OBS-018 · Filtres et densité du journal

Les filtres sont dépliés en arrivant sur ordinateur et repliés à 320. Sur le petit format le tableau apparaît après le premier volume de recherche et nécessite un balayage pour voir les colonnes après l’auteur. La page peuplée atteint environ 2 580 px sur le premier écran de pagination.

**Corrigée pendant D.** Le journal montre ses événements en cartes sur petit écran avec les mêmes détails, des tris accessibles et des filtres identifiés.

Repère de recette · _resultats_journal.html, journal_actions.html, profil.css · Firefox D. [Capture A](audit/mission-04-sexies-a/captures/JRN-01/initial-320x740-sombre.png)

## OBS-019 · Dialogue de disponibilité avec contenu plus large que le cadre

À 320 sombre, le dialogue fait 280 px de largeur intérieure pour 321 px de contenu mesuré. Le document reste à 320. Échap ferme le dialogue mais le focus relevé ensuite n’est pas clairement restitué au bouton d’ouverture.

**Correction technique dans le lot D de la mission 05.** Le formulaire commun et ses sélecteurs escamotables ont été mesurés à 320 et 390 px en clair et sombre sous Firefox. Le geste tactile a été vérifié en émulation Chromium. La recette sur smartphone physique a commencé et la validation de ce point reste à confirmer en C6. D-O07 suit le choix du mode de saisie horaire dans ce même lot. [Livraison D](LIVRAISON_MISSION_05_D.md#observations)

Repère de recette · mes_disponibilites.html · références 05. [Capture A](audit/mission-04-sexies-a/captures/DIS-07/dialogue-ajout-320x740-sombre.png)

## OBS-020 · Dimensions tactiles variables selon les écrans

Le champ de fichier mesure 24 px, les liens de semaine et commandes autonomes 22 px, plusieurs boutons et champs de catalogue 35 px, et les crayons de fiche 44 px. Ces relevés concernent des hauteurs CSS de l’échantillon.

**Corrigée pendant D.** Les cibles de l’annuaire et les champs CSV utilisent les dimensions communes. Les commandes historiques de semaine et de copie relèvent de 05 et 06.

Repère de recette · annuaire.css, composants.css, theme.css · Firefox D. [Capture A](audit/mission-04-sexies-a/captures/AGN-02/initial-320x740-sombre.png)

## OBS-021 · Largeurs de lecture et alignements variés

La fiche occupe une large zone avec des lignes d’identité courtes. L’ajout d’agent et la définition du mot de passe occupent des cartes étroites. Les titulaires étirent le fond du formulaire autour d’une colonne de cases, alors que le catalogue de galons constitue une grille.

**Corrigée pendant D.** Fiche à colonnes adaptatives, formulaires de sécurité centrés, panneaux CSV côte à côte et tableaux administratifs sur la largeur utile.

Repère de recette · fiche_agent.css, composants.css · rendus 1440 et 1920. [Capture A](audit/mission-04-sexies-a/captures/AGN-05/initial-320x740-sombre.png)

## OBS-022 · Repères de statut dans le calendrier et la semaine

Le calendrier affiche des aplats selon la couleur configurée et abrège certains créneaux dans la vue compacte. Le planning collectif représente les événements avec des informations d’origine et distingue une semaine vide. Le jeu comprend un libellé long et un statut non mobilisable.

**Reportée à la mission 05 et 06.** Les couleurs et libellés demeurent configurés. La lecture des statuts sur des plages étroites sera vérifiée avec les frises 05 et 06.

Repère de recette · _etiquette_statut_disponibilite.html · références 05 et 06. [Capture A](audit/mission-04-sexies-a/captures/DIS-01/semaine-390x844-sombre.png)

## OBS-023 · Archivage, réactivation et suppression protégée

Les opérations exposent une confirmation quand elle est applicable. Les éléments référencés affichent une raison de blocage. La suppression d’un statut utilisé renvoie vers l’archivage, et les catégories et qualifications ont leurs propres dépendances.

**Comportement volontairement conservé.** Confirmer, archiver, réactiver et supprimer gardent leurs conséquences et restrictions. Vérifier une dépendance bloquante et une restauration.

Repère de recette · operation_statut_disponibilite.html, operation_referentiel_agents.html · test_referentiels_agents.py. [Capture A](audit/mission-04-sexies-a/captures/REF-04/initial-320x740-sombre.png)

## OBS-024 · Repères pour les états vides

L’absence de résultat apparaît comme un texte bref, une zone de tableau ou une section de planning. Les messages distinguent une sélection vide de l’absence de déclaration mais les possibilités de reprise sont placées à différents endroits.

**Corrigée pendant D.** Annuaire, catalogues, journal et demandes utilisent le composant d’état de liste. Les périodes sans activité des calendriers restent propres à leurs vues.

Repère de recette · composants/etat_liste.html · rendus vides Firefox D. [Capture A](audit/mission-04-sexies-a/captures/AGN-03/aucun-resultat-320x740-sombre.png)

## OBS-025 · Import dense et bilan réparti sur plusieurs étapes

La page d’import distingue la sélection du fichier et le mode d’emploi détaillé. L’aperçu change de présentation selon les anomalies. Le bilan de confirmation est porté dans les messages de la page d’import. Le formulaire de fichier est plus discret que les boutons de téléchargement.

**Corrigée pendant D.** Sélection du fichier, guide, aperçu et bilan sont identifiables dans les pages dédiées. Les résultats d’analyse, protections et deux formats d’export restent ceux des vues existantes.

Repère de recette · import_agents.html, previsualisation_import_agents.html, export_agents.html · test_interfaces_import_agents.py. [Capture A](audit/mission-04-sexies-a/captures/CSV-01/initial-320x740-sombre.png)

## OBS-026 · Largeur minimale de la connexion Django

L’écran de connexion technique atteint 332 px pour 320 px. Le formulaire diSPo utilise une autre composition à 320.

**Limite technique documentée.** La connexion de Django Admin reste celle du site technique. Le défaut historique concernait 320 px. Vérifier séparément si l’usage mobile technique devient requis.

Repère de recette · LIMITES.md de l’audit · gabarits natifs de Django Admin. [Capture A](audit/mission-04-sexies-a/captures/DJA-01/initial-320x740-sombre.png)

## OBS-027 · Frontière graphique de Django Admin

Le site technique utilise les gabarits et thèmes de Django avec un libellé spécifique. Le superutilisateur consulte les modèles planning en lecture seule. La fiche du compte technique diffère de celle d’un usager opérationnel protégé.

**Comportement volontairement conservé.** L’administration Django garde son environnement et les restrictions de mutation. L’harmonisation couvre les pages de gestion diSPo.

Repère de recette · admin.py · audit DJA. [Capture A](audit/mission-04-sexies-a/captures/DJA-02/initial-320x740-sombre.png)

## OBS-028 · Contraste des liens et états à traiter par composant

Le texte des rubriques et corps de carte reste distinguable sur les vues revues. Les liens des coordonnées mesurent 6,47 en clair et 5,89 en sombre à 320. Les liens rouges secondaires et le bouton bleu des erreurs présentent d’autres palettes et fonds. L’accent du thème sombre remplit aussi la fonction de couleur d’action.

**Traitée pendant C1 et E-R01.** C1 couvre les liens, actions, erreurs et focus. E-H05 est conforme. E-R01 fait passer le point d’attente de 1,71:1 à 4,99:1 en clair et conserve le rapport de 6,66:1 en sombre. Le responsable a validé sa visibilité à 4/4 sur ordinateur, en menu réduit, sur smartphone physique et en sombre, sans remarque. [Rapport E](LIVRAISON_MISSION_04_SEXIES_E.md#clôture-définitive)

Repère de recette · theme.css, erreur.html · test_socle_graphique.py. [Capture A](audit/mission-04-sexies-a/captures/CON-01/initial-320x740-sombre.png)

## OBS-029 · Fermeture de panneaux et retour au déclencheur

Échap ferme le menu et remet le focus au bouton de menu. Le panneau de profil rétablit le focus sur le lien du profil. Le dialogue de dates et le calendrier utilisent d’autres mécanismes qui méritent un contrôle de restitution ciblé.

**Corrigée pendant C3.** La fermeture du panneau et la restitution du focus sont vérifiées dans Firefox. Le focus du futur dialogue calendrier relève de 05.

Repère de recette · dialogues.js · Firefox D. [Capture A](audit/mission-04-sexies-a/captures/HAB-11/panneau-ouvert-320x740-sombre.png)

## OBS-030 · États et dates de qualifications dispersés

La fiche combine catégories, états et dates. La matrice s’appuie sur des symboles plus compacts et sa légende. La demande reprend la situation officielle et les dates souhaitées dans une ligne dépliable.

**Corrigée pendant D (D-R01).** La comparaison directe avec B08 a confirmé que les symboles seuls de D obligeaient à revenir à la légende. La matrice affiche désormais les six états avec un symbole et un libellé visible, et distingue les dates enregistrées des dates préparées. Les archives gardent leur colonne dédiée. La commande Dates ouvre le détail des deux bornes. La fiche et les demandes gardent les mêmes états métier dans leurs propres présentations.

**Validée humainement dans la recette D-R01.** Le responsable a accepté la présentation des cinq matrices sur ordinateur et smartphone physique, en clair et sombre. La lisibilité des libellés, des couleurs et des dates, ainsi que la distinction des modifications préparées, ont été validées sans remarque.

Repère pour E · Comparer la fiche, la matrice et une demande sur les mêmes données. À 320 et 390 px, contrôler un état proche de l’expiration, une qualification archivée, une modification de dates préparée, puis son annulation. Firefox a vérifié la visibilité des six états et le libellé des dates préparées. [Clôture D-R01](LIVRAISON_MISSION_04_SEXIES_D.md#clôture-de-d-et-du-correctif-d-r01) · [Capture A](audit/mission-04-sexies-a/captures/PRF-03/initial-320x740-sombre.png)

## OBS-031 · Décisions groupées et portée personnelle

Les dossiers groupés demandent une décision pour chaque élément, une raison par refus et une confirmation explicite sur sa propre demande. La décision partielle et le changement de situation depuis le dépôt ont des marqueurs textuels.

**Comportement volontairement conservé.** Le dossier groupé conserve les décisions par élément, la situation officielle et les contrôles de demande personnelle.

Repère de recette · _decision_demande.html, confirmation_demande.html · suite globale Django. [Capture A](audit/mission-04-sexies-a/captures/DEM-06/initial-320x740-sombre.png)

## OBS-032 · Périmètre des vérifications d’accessibilité et de mobilité

Les tailles CSS sont reproduites sur Firefox de bureau, des ordres et retours de focus sont échantillonnés et certains contrastes sont mesurés. L’audit ne comprend aucun lecteur d’écran ni appareil et clavier mobile physiques.

**Limite technique documentée.** Formats, orientation, texte agrandi et clavier sont vérifiables en Firefox de bureau. E-H03 et E-H07 sont conformes, dont la lecture assistée sur smartphone physique Android pour E-H07. La couverture reste celle des parcours joués.

Repère de recette · Scénario Firefox D · grille A. [Capture A](audit/mission-04-sexies-a/captures/NAV-01/double-surlignage-demande-directe-320x740-sombre.png)

## OBS-033 · Installation, messagerie et futures notifications

Le socle exécute la simulation locale des courriels. Le bandeau d’environnement est observé séparément. PWA et notifications push sont des travaux v0.2 hors de cette mission.

**Reportée à la mission PWA et notifications push v0.2.** Jeux et courriels fictifs pour D. Installation, permissions de notifications et conditions de messagerie réelle relèvent de la PWA et des notifications v0.2.

Repère de recette · ROADMAP.md · LIMITES.md de l’audit. [Capture A](audit/mission-04-sexies-a/captures/NAV-03/preproduction-320x740-sombre.png)

## OBS-034 · Vocabulaire des aperçus et confirmations

Les flux emploient Voir l’aperçu, Prévisualiser, Confirmer, Enregistrer le lot et plusieurs labels de correction. La présentation de l’avant et de l’après varie entre tableau horizontal et piles de cartes.

**Corrigée pendant D.** Les lots vérifient puis confirment les modifications. Les confirmations complexes gardent leurs preuves et retours contextuels.

Repère de recette · previsualisation_qualifications.html, confirmation_habilitations.html, _decision_demande.html. [Capture A](audit/mission-04-sexies-a/captures/AGN-14/fonctions-apercu-320x740-sombre.png)

## OBS-035 · Filtres et conservation du contexte

Le fragment de recherche, le panneau de filtre, le reset et le tri visible se répètent. Les matrices doivent en plus afficher les opérations masquées et la file de demandes distingue des ensembles indépendants. Réinitialiser reste visible dans plusieurs écrans malgré l’absence de filtre.

**Corrigée pendant C3.** Recherche, tri, filtre actif et retour contextualisé reposent sur le composant existant. D ajoute un accès équivalent au tri mobile du journal.

Repère de recette · recherche_dynamique.js, _resultats_journal.html · Firefox D. [Capture A](audit/mission-04-sexies-a/captures/AGN-03/aucun-resultat-320x740-sombre.png)

## OBS-036 · États d’incident et de concurrence

L’audit distingue lien invalide, rejet CSRF, confirmation introuvable et situation métier différente du dépôt. Les rendus 500 et 503 ont été déclenchés dans un conteneur séparé. La contention et la perte réseau au milieu d’une soumission restent à déclencher dans les parcours concernés.

**Vérifications selon le parcours.** Les suites historiques couvrent transactions et conflits. E-T04 simule une interruption avant envoi. E-H08 confirme la coupure effective du Wi-Fi avant envoi, avec perte d’accès au réseau local. La mission 05 D a exercé la perte de réponse après écriture et le rejeu dans le formulaire classique de disponibilité. La vérification de ce scénario dans les parcours administratifs reste au programme de l’audit. [Livraison D](LIVRAISON_MISSION_05_D.md#recette-technique-et-captures)

Repère de recette · Rapport C3, test_securite_comptes.py, test_preferences_matrices.py. [Capture A](audit/mission-04-sexies-a/captures/ERR-04/formulaire-a-rouvrir-320x740-sombre.png)

## OBS-037 · Le titre du navigateur annonce un ajout lors d’une modification

Le H1 affiche Modifier une disponibilité, tandis que document.title vaut Ajouter une disponibilité. Le gabarit autonome choisit le H1 selon modification et conserve un titre fixe.

**Corrigée pendant C2.** Le titre du document et le H1 varient entre ajout et modification. Contrôler les deux URL autonomes en E.

Repère de recette · formulaire_disponibilite.html · branches modification. [Capture A](audit/mission-04-sexies-a/captures/DIS-03/initial-320x740-sombre.png)

## OBS-038 · Le journal technique renvoie vers le journal diSPo

L’entrée Action journalisée et son URL de détail dans Django entraînent une redirection vers /journal/. L’administration ne rend aucun gabarit de liste ou de détail distinct pour ce modèle.

**Comportement volontairement conservé.** L’entrée technique continue à rediriger vers le journal diSPo, qui conserve son habilitation indépendante.

Repère de recette · admin.py · test_journal.py. [Capture A](audit/mission-04-sexies-a/captures/JRN-01/initial-320x740-sombre.png)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
