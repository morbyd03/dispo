# Historique des modifications

## En développement — Unreleased

- Préparation de la publication, 18 décembre 2026. L’historique non
  publié de `fonctionnalite/profils-agents` est neutralisé : adresses du
  réseau local, détails d’infrastructure, chemins personnels et noms des
  sauvegardes locales sont retirés de 17 fichiers documentaires, et les
  numéros de la galerie C6.2-E passent dans la plage Arcep réservée à la
  fiction. Les sources applicatives sont inchangées. Ajout de la
  [table de correspondance des SHA](docs/CORRESPONDANCE_SHA_2026-12-18.md),
  des règles de confidentialité des documents publics et du principe de
  bibliothèque commune (`docs/ARCHITECTURE.md`, `AGENTS.md`). Réalisé
  avec la collaboration de ChatGPT (OpenAI), Codex et Claude Code.

- Correctif de recette 04 quinquies C4-bis. Les demandes de fonctions et
  de qualifications utilisent une liste compacte dépliable. Les actions
  collectives de décision sont regroupées et plus faciles à distinguer.
  La migration 0033 ajoute l’habilitation indépendante de consultation
  du journal complet, attribuable directement ou via un profil. Déployé
  en recette locale à l’étape 1735. Recette complémentaire 46/46
  (R01 16/16, R02 14/14, R04 16/16), soit 197/197 avec la recette
  initiale sur ordinateur et smartphone physique. R03 reste reporté
  à sexies et R10 de C4 après v0.2.

- Mission 04 quinquies C4-bis. Les nouvelles demandes concernent le grade,
  les fonctions ou les qualifications. Les demandes de fonctions et
  qualifications peuvent regrouper plusieurs éléments, avec une décision
  pour chacun, un aperçu et une confirmation atomique. Les historiques
  C4 restent disponibles et la migration 0032 bloque tant que des demandes
  administratives sont en attente. Migration validée sur une copie de
  la base de recette avant application locale. Recette initiale
  conforme à 151/151 aux étapes 1713 à 1722.

- Correctif de recette 04 quinquies C4. Menu latéral sans icônes
  provisoires, filtres dynamiques et cartes élargies pour les demandes
  à traiter, états d’historique repérables en clair et en sombre. Les
  champs de **Mes demandes** suivent le type sélectionné. Les sélections
  et filtres protègent la saisie en cours. Les retours redondants vers
  l’annuaire ont été retirés. La pastille indique les demandes encore
  traitables même après consultation. Recette humaine finale 1695 validée le 8 décembre 2026,
  avec 17 contrôles conformes sur 17, smartphone physique compris.

- Mission 04 quinquies C4. Les responsables décident depuis les cartes
  de demandes. Les agents déposent et suivent leurs demandes dans
  **Mes demandes**. Le journal technique est consultable dans diSPo avec
  recherche, filtres, tri et pagination. Le menu indique les demandes
  en attente et retient les groupes ouverts sur l’appareil. Les
  confirmations, la protection de saisie et les pages d’erreur adoptent
  des composants communs. La migration 0031 indexe la date du journal.

- Mission 04 quinquies C3. Trois matrices permettent de préparer les profils
  attribués, les droits individuels et le contenu des profils partagés.
  La fiche distingue les droits détenus et projetés. Une fonction peut
  proposer un profil configurable, soumis à une confirmation commune et
  atomique. La migration 0030 conserve les attributions existantes.
  Création dynamique des profils dans la matrice, panneau intégré,
  symboles harmonisés et améliorations mobiles. Recette humaine
  définitive validée le 7 décembre 2026.

- Mission 04 quinquies C2. Matrices harmonisées, recherche et filtres
  dynamiques, en-têtes fixes et conservation des lots entre les
  contextes. Préparation des qualifications directement dans la fiche.

- Mission 04 quinquies C1 ter. Bloc Identité avec un seul crayon,
  téléphone personnel modifiable directement et confirmations
  administratives dans la fiche. Changement de mot de passe et vérification
  d’adresse e-mail intégrés à **Compte et sécurité**.

- Mission 04 quinquies C1 bis. Recherche dynamique dans l’annuaire,
  filtres compacts et coordonnées visibles sur mobile. Fiche personnelle
  unique, commandes d’édition intégrées, création guidée des demandes et
  fermeture accessible du menu latéral.
- Correction du blocage HTTP par un worker Gunicorn gthread à quatre
  threads. Protection des confirmations d’identité contre le rejeu
  après retour aux valeurs précédentes. Schéma SQLite 0029.

- Mission 04 quinquies C1. Annuaire des agents actifs, avec tri, filtres,
  contacts et photos protégées. Fiche commune en onglets ou accordéons
  selon l’écran, édition administrative confirmée et journalisée, et
  regroupement des demandes personnelles, des responsabilités et de la
  sécurité du compte. Préférence de thème locale à chaque appareil.

- Mission 04 quinquies B. Référentiel des catégories de qualifications avec
  ordre configurable, habilitation dédiée et archivage indépendant de celui
  des qualifications. La migration 0029 reprend les libellés historiques.
  La matrice filtre par identifiant de catégorie et le CSV conserve son format.

- Dernier complément 04 quinquies A. Modification autonome de l’adresse
  e-mail après confirmation du mot de passe et vérification de la nouvelle
  adresse. Notification après validation en base et nouvelles sessions
  requises. La migration 0028 clôt les anciennes demandes ouvertes.
- Mode de récupération technique par mot de passe provisoire, sans SMTP.
  Les protections de comptes et le changement obligatoire sont conservés.

- Correctif 04 quinquies A. Protection des comptes fondée sur les droits
  sensibles actuels et changement personnel exigé après un gain sensible
  lorsque le mot de passe a été défini par un tiers. Le parcours de
  modification d’adresse utilise sa validation habituelle.
- Requêtes d’habilitations mutualisées sur les pages de lecture. Chargement
  groupé des titulaires, de la sécurité et des conséquences des aperçus
  collectifs, avec tests de budget SQL.

- Mission 04 quinquies A. Catalogue fonctionnel et profils Django cumulables,
  attributions individuelles, provenance et aperçus à usage unique.
- Habilitations distinctes pour le personnel, les fonctions, les qualifications,
  les demandes, l’assistance, le CSV et les référentiels. Protection du dernier
  administrateur, révocations selon les droits effectifs et récupération
  exceptionnelle des comptes protégés.
- Migration 0028. Reprise des délégations de qualifications et du statut
  Administrateurs Dispo. Profils types initiaux personnalisables.

- Téléphone et photo privée modifiables depuis Mon profil. Demandes ciblées
  pour les informations officielles, décision par les responsables habilités
  et vérification de la nouvelle adresse e-mail.
- Matrice **Fonctions et qualifications** avec attribution et retrait au
  mode Fonctions, aperçu transactionnel et protection des références archivées.
- Retour contextuel depuis les qualifications individuelles. Le menu Mon
  planning dépend d’un profil opérationnel.
- Migration 0027 pour les demandes, les brouillons de fonctions et les
  références de photos. Pillow 13.0.0 traite les images. Les sauvegardes
  complètes associent la base et le répertoire privé des photos.

- Gestion fonctionnelle des grades, fonctions et qualifications. Archivage
  conservant les associations, protection des suppressions et confirmations
  sensibles. Les versions du catalogue protègent les brouillons concernés.
- Menu adapté aux permissions et sélecteur de thème partagé avec la connexion.
  Migration 0025 pour les versions et l’association initiale des galons SVG.
- Galons de poitrine pour les sapeurs de 1re classe, caporaux et sergents.
  La migration 0026 associe un carré uni à SAP2 lorsque son galon est vide.

- Le calendrier personnel reprend la couleur du statut en fond de créneau,
  avec un texte contrasté. La vue Semaine s’ouvre par défaut sur tous les écrans.
- Catalogue des statuts de disponibilité dans **Configuration → Référentiels**.
  Les déclarations distinguent les statuts mobilisables, les indisponibilités
  explicites et les périodes sans déclaration. La migration 0024 rattache
  les créneaux existants à A1. Les calculs SSUAP et INC comptent uniquement
  les agents ayant un créneau mobilisable.

- Connexion par matricule, identifiant historique ou adresse e-mail.
  Limitation persistante des connexions et des demandes de courriels.
- Zéros initiaux facultatifs à la connexion Dispo et conservés dans les
  fiches agents et les CSV. Les variantes et l’adresse e-mail partagent
  le compteur du compte. La migration 0023 bloque les nouvelles collisions
  numériques et conserve les comptes historiques.
- Définition administrative du mot de passe et changement obligatoire
  à la connexion selon l’option choisie. Sessions à échéance absolue,
  option **Rester connecté** et déconnexion globale journalisée.
- Révocation des accès sur les changements techniques de statut et
  d’identité. Migration 0022 pour l’état de sécurité, les compteurs
  et la file de récupération.
- Traitement des demandes de récupération toutes les 30 secondes dans
  un processus indépendant de Gunicorn et des purges. Les liens utilisent
  l’origine configurée pour l’installation.

- Finalisation de l’import/export CSV des agents. Confirmations révocables,
  références affichées signées, réception bornée et lecture des champs cités.
- Purge automatique des brouillons et assainissement des copies SQLite à la
  sauvegarde et à la restauration. Migration 0020 pour la révocation des imports.

- Matrice des qualifications avec filtres, états de validité et opérations
  collectives prévisualisées et confirmées. Migration 0021 pour les brouillons.
- Tri des agents par nom, prénom, matricule, grade ou statut dans la liste
  et la matrice. Les en-têtes de la liste permettent de trier et d’inverser
  le sens d’un clic, avec conservation des filtres.
- Cellules interactives et modifications de dates dans la matrice. Les
  modifications de plusieurs agents et compétences se prévisualisent et
  se confirment en un seul lot. La purge périodique traite aussi les
  prévisualisations de qualifications expirées.
- Harmonisation de la liste des agents, de la matrice et de l’aperçu
  avec les thèmes de diSPo. Actions collectives repliables, cellules
  cliquables avec calendrier séparé et enregistrement activé lorsque
  les confirmations obligatoires sont cochées.

## 0.1.0 — Première version expérimentale — 2026-11-24

### Fonctionnalités

- Gestion individuelle des disponibilités.
- Créneaux horaires pouvant traverser minuit.
- Calendrier individuel interactif.
- Planning hebdomadaire collectif.
- Copie des disponibilités vers plusieurs journées.
- Analyse des couvertures SSUAP et incendie.
- Détection des qualifications manquantes.
- Gestion des agents et des qualifications.
- Gestion des dates de validité des compétences.
- Gestion des droits administrateurs.
- Activation des comptes par e-mail.
- Réinitialisation des mots de passe.
- Rappel de l'identifiant de connexion dans les e-mails.
- Interface adaptée aux ordinateurs et smartphones.
- Thèmes clair et sombre.
- Bandeau configurable de préproduction.

### Déploiement

- Installation autonome avec Docker Compose.
- Configuration par variables d'environnement.
- Initialisation automatique de la base de données.
- Catalogue initial de compétences.
- Initialisation des permissions administratives.
- Personnalisation du nom, du centre et du logo.
- Hébergement local de FullCalendar.
- Verrouillage des dépendances Python.
- Documentation des reverse proxies et de HTTPS.
- Installation derrière Traefik validée.
- Possibilité de disposer d'une préproduction indépendante.

### Sauvegarde et restauration

- Sauvegarde SQLite à chaud.
- Noms de sauvegardes uniques.
- Permissions restrictives.
- Verrouillage exclusif des opérations de maintenance.
- Validation des sauvegardes avant interruption du service.
- Vérification de l'intégrité SQLite et des clés étrangères.
- Sauvegarde préventive avant remplacement de la base.
- Remplacement atomique du fichier SQLite.
- Tentative de redémarrage automatique en cas d'échec.
- Documentation des procédures de récupération.

### Sécurité et qualité

- Exécution du conteneur sans privilèges root.
- Suppression des capacités Linux du conteneur.
- Interdiction de l'élévation de privilèges.
- Publication locale du port HTTP par défaut.
- Validation des paramètres de configuration.
- Confiance configurable envers le reverse proxy.
- Cookies sécurisés lorsque HTTPS est activé.
- Exclusion des secrets et des données du dépôt Git.
- Suite de 51 tests automatisés validée.
- Tests des parcours d'activation et de réinitialisation.
- Tests de sauvegarde, restauration et récupération après échec.
- Audit des dépendances Python sans vulnérabilité connue
  détectée au 24 novembre 2026.
- Inventaire des licences des composants tiers.

### Licence et documentation

- Publication sous licence GNU AGPL-3.0.
- Guides d'installation et de configuration.
- Guide de sauvegarde et de restauration.
- Politique de sécurité.
- Guide de contribution.
- Mentions des licences tierces.
- Reconnaissance du développement en collaboration
  avec ChatGPT (OpenAI).

### Limites

Cette première version est expérimentale.

Dispo constitue un outil d'aide à la gestion des disponibilités.
Il ne remplace pas les systèmes officiels d'alerte,
de mobilisation ou de gestion opérationnelle.

Les tests et audits réalisés ne constituent pas
une certification de sécurité.
