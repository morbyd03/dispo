# Mission 04 sexies A — Audit des interfaces diSPo

## Synthèse

Le calendrier personnel et les matrices révèlent deux problèmes mobiles de nature différente. Les formulaires autonomes d’ajout et de modification d’une disponibilité élargissent tout le document à 458 px à 390 et 320. Les matrices conservent la largeur du document et défilent dans leur cadre, mais leurs barres de lot occupent jusqu’à 149 px à 320 quand aucune modification n’est préparée. La route directe d’une demande marque simultanément **Mon profil** et **Demandes à traiter** comme rubrique courante. Ces constats fournissent des critères précis pour les futurs choix de mise en page, de navigation et de saisie. [OBS-001, OBS-003, OBS-006, OBS-007](index.html#synthese)

Les écrans de consultation des agents, de gestion des qualifications et d’administration technique exposent volontairement des actions et données différentes selon la session. La fiche unifiée, les confirmations et la recherche partielle fournissent déjà des bases de réutilisation. Les points à arbitrer concernent surtout les formats d’édition, les actions principales, les repères de navigation et les états de reprise. [Composants et variantes](COMPOSANTS.md)

## Bilan chiffré

<!-- BILAN-DEBUT -->

**169 interfaces recensées** au travers de 68 déclarations d’URL et 95 gabarits du dépôt. Les entrées Django incluent les vues générées par le site d’administration. Les alias et ressources sont identifiés séparément dans l’inventaire.

**116 auditées sur le périmètre défini**, **53 partiellement auditées** et **0 entièrement non examinée(s)**. 160 interfaces ont une capture et 80 présentent au moins un état dans les six configurations.

**759 captures PNG distinctes**, dont **56 de page entière**. Les 716 rattachements de vues à un état ou une interface partagent les mêmes fichiers lorsque les pixels sont identiques.

| Famille | Recensées | Auditées | Partielles | Non examinées |
| --- | ---: | ---: | ---: | ---: |
| Connexion | 9 | 6 | 3 | 0 |
| Navigation | 3 | 3 | 0 | 0 |
| Profil | 18 | 12 | 6 | 0 |
| Annuaire et agents | 17 | 11 | 6 | 0 |
| Disponibilités | 11 | 5 | 6 | 0 |
| Référentiels | 23 | 21 | 2 | 0 |
| Matrices collectives | 8 | 5 | 3 | 0 |
| Habilitations | 15 | 8 | 7 | 0 |
| Demandes | 14 | 7 | 7 | 0 |
| Journal | 3 | 2 | 1 | 0 |
| Échanges CSV | 5 | 3 | 2 | 0 |
| Erreurs | 7 | 5 | 2 | 0 |
| Django technique | 36 | 28 | 8 | 0 |

| Nature des observations | P0 | P1 | P2 | P3 | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Défaut avéré | 0 | 4 | 2 | 0 | 6 |
| Incohérence graphique | 0 | 1 | 4 | 0 | 5 |
| Décision ergonomique à arbitrer | 0 | 0 | 3 | 1 | 4 |
| Comportement volontaire ou contrainte métier | 0 | 0 | 5 | 3 | 8 |
| Proposition d’amélioration | 0 | 0 | 10 | 2 | 12 |
| Limite de l’audit | 0 | 0 | 0 | 3 | 3 |
| **Total** | 0 | 5 | 24 | 9 | **38** |

<!-- BILAN-FIN -->

## Référence et méthode

Le cahier des charges compte 423 lignes et 13 021 octets. Son empreinte SHA-256 est `73b0324a548a7a4fcd384c3107194b3f860316c4e25d30b29352f6b0aac4b151`. Il est exclu par `.git/info/exclude`. La branche `fonctionnalite/profils-agents` et le HEAD `853caa4003834c450c316a937e4e7cbaa3e32209`, cinq commits devant la référence locale `origin`, ont été contrôlés avant la première capture. La passation décrit la clôture historique à `6e61ccc…` avant la pose du tag final. Le HEAD et le tag fournis pour sexies A priment sur ce point d’arrêt documentaire. Les deux tags contrôlés et l’image du conteneur actif portent l’empreinte de référence `sha256:a6a337c33a5f5266a0461c1d01c42e3cb03049154671f14af3e13b769604156d`. La recette humaine à 197/197 est reprise du bilan de C4-bis. [Passation](../../PASSATION_CODEX.md) · [Clôture du correctif](../../LIVRAISON_MISSION_04_QUINQUIES_C4BIS_CORRECTIF.md) · [Relevé initial](donnees/reference-avant.txt)

La campagne s’appuie sur l’image locale verrouillée par empreinte et sur des conteneurs temporaires nommés explicitement. `/data` est une mémoire temporaire indépendante. L’initialisation applique les migrations emballées dans l’image uniquement à cette base fictive neuve et atteint `0033_consulter_journal_actions`. Les profils Firefox sont également temporaires. La campagne utilise les connexions et habilitations réelles, les formulaires et les réponses HTTP de l’application. Les seuls déclencheurs ajoutés à un conteneur séparé servent à observer les vrais rendus 500 et 503. Le bandeau de préproduction est issu d’une autre configuration temporaire de l’image. [Procédure et scripts](REPRODUCTION.md)

Le jeu de départ comporte 43 comptes, 41 profils opérationnels, 8 demandes, 40 créneaux et 62 événements de journal. Tous les noms, coordonnées et portraits sont fictifs. Les matricules à zéros initiaux, photos présentes ou absentes, noms longs, qualifications avec et sans dates, et statuts ou profils d’habilitation archivés font varier la densité et les autorisations. Les confirmations effectivement jouées enrichissent ce jeu au fil de l’audit. [Peuplement](scripts/peupler.py)

Firefox 161.0 est piloté par WebDriver BiDi comme en C4-bis. Les pages principales sont examinées en clair et sombre à 1440 × 900, 390 × 844 et 320 × 740. Les variantes réutilisant un même gabarit ont une sélection ciblée. Les états interactifs documentent notamment les en-têtes et barres fixes, le défilement dans les matrices, le tiroir, les panneaux de profil, les dates, les mises à jour partielles, les confirmations, les sélections réservées et l’annulation de demande. Les preuves combinent lecture visuelle, mesures CSS, navigation clavier et toucher synthétique ponctuel. [Grille A–I par capture](grille.tsv) · [Données de campagne](donnees/bilan.json)

## Principaux constats

| Domaine | Conséquence concrète | Preuves |
| --- | --- | --- |
| Disponibilités | 68 px de largeur supplémentaire à 390 et 138 px à 320 sur les deux formulaires autonomes. Le dialogue mobile d’ajout dispose lui aussi d’un contenu plus large que son cadre. Le texte du titre d’onglet annonce Ajouter en mode Modifier. | DIS-03, DIS-04, DIS-07 · OBS-001, OBS-002, OBS-019, OBS-037 |
| Navigation | Double repère actif sur le détail direct de demande. Repère absent de certaines pages autonomes de secours. Le tiroir contrôlé se ferme via Échap et restitue le focus au bouton. | NAV-01, DEM-06, DIS-03 · OBS-003, OBS-011, OBS-029 |
| Matrices | Le défilement interne garde le document dans la fenêtre. À 320, la matrice des qualifications dispose de 291 px pour 2 883 px de grille. Les habilitations individuelles atteignent 3 371 px dans le même cadre. L’en-tête du site et la barre du lot réduisent simultanément la première zone de lecture. | MAT-01, MAT-07, HAB-02 · OBS-006, OBS-007 |
| Création et édition | Boutons Ajouter, Ajouter un statut et Ajouter une disponibilité placés et nommés différemment. Les modifications directes passent selon le cas par un crayon, un accordéon, une page ou un aperçu. | AGN-02, AGN-08, AGN-09, REF-01, HAB-12 · OBS-004, OBS-005, OBS-012 |
| Demandes | À petit format, une décision se prépare après une longue comparaison. Les actions collectives restent explicites, et la barre de dépôt passe réellement en position fixe dès deux modifications à 320. Les préparations en dehors du filtre restent visibles dans le récapitulatif. | DEM-06, DEM-10, DEM-11 · OBS-013, OBS-014, OBS-015 |
| Lisibilité entre thèmes | Les actions de décision ont des contrastes mesurés de 4,57 et 5,30 en clair puis 5,23 et 5,84 en sombre. Les liens de coordonnées de la fiche échantillonnée atteignent 6,47 et 5,89. Le risque ergonomique porte aussi sur les dimensions, le défilement et l’alternance entre gabarits. | PRF-01, DEM-06, DEM-10 · OBS-014, OBS-020, OBS-028 |
| Erreurs et confirmations | Le gabarit d’erreur autonome emploie une autre palette et parfois une autre destination. Le sens de Corriger, Prévisualiser, Enregistrer et Confirmer varie dans les écrans. Les exceptions techniques 500 et 503 restent explicites dans leur contexte de contrôle. | ERR-01 à ERR-06, HAB-13, DEM-10, CSV-02 · OBS-010, OBS-034, OBS-036 |
| Droits et variantes | Le droit de lecture des qualifications permet un accès opérationnel à une fiche désactivée. L’accès à la matrice exige un droit de gestion, et le lecteur de journal sans profil opérationnel a un menu minimal. Les pages Django de gestion du personnel relèvent d’un mode technique restreint. | AGN-06, MAT-03, JRN-02, NAV-02, DJA-08 · OBS-016, OBS-017, OBS-027 |

Chaque observation indique la nature, la priorité proposée, ses interfaces et configurations, sa conséquence et ses preuves. Les sélections dans la galerie lient l’observation à des images représentatives. Les priorités restent soumises à validation du responsable. [Registre détaillé](observations.tsv)

## Proposition pour regrouper les travaux de sexies B

| Groupe de travail | Décisions à soumettre au responsable | Interfaces de comparaison |
| --- | --- | --- |
| Navigation et retour | Attribuer une rubrique à chaque parcours, clarifier les retours depuis l’édition et les pages autonomes, choisir les usages des icônes et les règles de focus. | NAV-01, NAV-02, AGN-04, DEM-06, ERR-01 |
| Socle des formulaires et commandes | Choisir les primitives de taille tactile, les variantes de bouton, les alignements, les champs datés et les conventions d’ajout. Comparer création autonome de l’agent et aide en panneau sans prédéterminer la solution. | AGN-08, AGN-09, REF-08, HAB-12, DIS-03, CSV-01 |
| Listes, matrices et préférences | Arbitrer le niveau de détails visible au premier écran, la place de la barre de lot et les repères lors du balayage. Spécifier les préférences personnelles, le rétablissement de l’ordre par défaut et la portée appareil ou compte avant de concevoir une synchronisation. | AGN-02, PRF-06, MAT-01, HAB-02, JRN-01 |
| États, demandes et confirmations | Constituer une galerie de composants avec états chargés, vides, restreints, préparés, archivés, en conflit et en échec. Conserver les protections métier et l’avant/après avec une structure commune et des variantes adaptées à la tâche. | REF-06, HAB-10, DEM-07, DEM-10, CSV-02, ERR-04 |
| Préparation de la PWA et des notifications | Reprendre les critères de rôle, état et accessibilité par thème. Arbitrer l’arrivée depuis un lien de notification, le comportement avec clavier mobile, les zones sûres et le retour malgré une coupure. PWA et notifications push sont prévues pour la v0.2 selon le cahier des charges. | NAV-01, DIS-01, DEM-06, ERR-04, PRF-06 |

La refonte métier des disponibilités, du planning et des règles de couverture relève des chantiers prévus. La mission ne décide d’aucune convention définitive. L’annulation administrative des décisions reste après la v0.2.

## Contrôles de livraison et intégrité

<!-- VALIDATION-DEBUT -->

| Contrôle | Résultat |
| --- | --- |
| Django standard sur l’image finale et base jetable, après collecte statique | 1 008 recensés, 973 réussis, 35 ignorés, zéro échec et zéro erreur. Durée 65,440 s. |
| JavaScript existant depuis les sources du HEAD | 24 réussis, zéro échec, zéro ignoré. |
| Revue Firefox | 60 pages de référence aux six configurations. Variantes et parcours planifiés complétés par l’échange partiel, deux écrans sans JavaScript, accès refusés, 500 et 503, clavier et toucher synthétique ponctuel. |
| Galerie Firefox au format fichier local et en HTTP de boucle locale | Navigation et filtrage, recherche par identifiant, comparaison côte à côte, accès page entière, image aux pixels d’origine, fermeture par Échap et absence de débordement à 320 vérifiés. |
| Référence locale | Comparaison avant/après identique, y compris contenu de l’index Git, identité et date de démarrage du conteneur actif, absence de redémarrage, tags finale et latest et métadonnées du volume actif. |
| Diff du dépôt | `git diff --check` et `git diff --cached --check` conformes. Les nouveaux fichiers sont hors index, sous un seul répertoire d’audit. |

La suite Django sur fichier SQLite, les exercices de restauration, les autres navigateurs et la recette smartphone physique n’ont pas été rejoués dans cette mission. Les migrations standard sont observées sur la base de revue fictive. La migration annoncée de la recette active est reprise du bilan de clôture et aucune lecture de cette base n’a été effectuée. [Relevé initial](donnees/reference-avant.txt) · [Relevé final](donnees/reference-apres.txt) · [Résultats de validation](donnees/validation.txt)

<!-- VALIDATION-FIN -->

La galerie est indépendante de diSPo, et l’ensemble des livrables se trouve sous `docs/audit/mission-04-sexies-a/`. Le code suivi, les styles, les gabarits, les tests et la documentation métier ont été conservés à l’identique. Aucun commit, push, merge, déploiement ou ajout à l’index. Aucun accès à Morbox. Aucun montage du volume actif dans l’audit. [Consultation](CONSULTATION.md) · [Limites par parcours](LIMITES.md) · [Fichiers et empreintes](fichiers.tsv)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
