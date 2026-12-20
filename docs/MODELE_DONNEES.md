# Modèle de données de Dispo

## Principes

Dispo repose sur une base de données relationnelle SQLite,
gérée par Django.

Les données sont séparées des interfaces et des traitements métier.

Les grades, fonctions, compétences et permissions informatiques
sont indépendants.

## Tables principales

| Modèle | Responsabilité |
| --- | --- |
| User | Identité, matricule, email et authentification |
| ProfilAgent | Informations complémentaires de l'agent |
| Grade | Référentiel des grades |
| FonctionAgent | Référentiel des fonctions |
| Competence | Référentiel des compétences |
| CategorieQualification | Classement configurable des qualifications |
| CompetenceAgent | Attribution des compétences aux agents |
| JournalAction | Événements datés et révision des confirmations d’identité |
| PrevisualisationQualifications | Brouillon à usage unique d’une modification de qualifications |
| StatutDisponibilite | Catalogue des statuts de déclaration |
| Disponibilite | Créneaux de disponibilité |

## Schéma relationnel

```mermaid
erDiagram
    USER ||--o| PROFIL_AGENT : possede
    GRADE o|--o{ PROFIL_AGENT : caracterise
    PROFIL_AGENT }o--o{ FONCTION_AGENT : exerce
    STATUT_DISPONIBILITE ||--o{ DISPONIBILITE : qualifie
    PROFIL_AGENT ||--o{ COMPETENCE_AGENT : detient
    COMPETENCE ||--o{ COMPETENCE_AGENT : reference
    PROFIL_AGENT ||--o{ DISPONIBILITE : declare
    USER o|--o{ COMPETENCE_AGENT : valide
```

## Identité et authentification

Le compte Django conserve le matricule dans le champ username.

Le matricule est une chaîne de caractères afin de préserver
les éventuels zéros initiaux.

La connexion Dispo accepte le matricule numérique avec ou sans ses
zéros initiaux, l’identifiant historique ou l’adresse e-mail.

## Profil agent

Le profil complète le compte utilisateur avec :

- Un grade.
- Un numéro de téléphone facultatif.
- Une ou plusieurs fonctions.

Le grade reste temporairement facultatif en base pour permettre
la migration des installations existantes.

## Compétences

La migration 0025 ajoute une version de concurrence à `Grade`,
`FonctionAgent` et `Competence`. L’archivage conserve les clés et relations.
Les suppressions passent par le service de référentiel qui contrôle aussi
les associations ManyToMany et les codes des moteurs historiques.
[Référentiels](REFERENTIELS.md)

Les compétences sont définies dans un catalogue indépendant. Depuis la
migration 0029, `Competence.categorie` est une clé étrangère facultative
vers `CategorieQualification`. La relation est protégée par `PROTECT`.
Un renommage conserve les identifiants et les associations. L’état d’une
catégorie est indépendant de l’état de ses qualifications.

Une catégorie possède un nom, une description facultative, un ordre
d’affichage, un état et une version de concurrence. Une clé SQL unique
représente le nom aux espaces normalisés, replié selon la casse Unicode.
Les accents sont conservés. Une qualification sans catégorie a une clé
étrangère nulle et figure en fin des listes ordonnées par catégorie.

La table CompetenceAgent assure la liaison entre les profils
agents et les compétences.

Elle conserve les dates de validation et d'expiration,
ainsi que le validateur.

Une même compétence ne peut être attribuée deux fois
au même agent.

## Disponibilités

Les disponibilités sont stockées indépendamment des compétences. Chaque
déclaration référence un statut par son identifiant interne. Le code est
modifiable et unique sans distinction de casse. La relation est obligatoire
et protège les statuts utilisés contre la suppression.

La migration 0024 crée le catalogue initial et rattache les créneaux
existants à A1. Le statut conserve son effet sur les déclarations qui le
référencent après archivage. La priorité sert à ordonner les statuts.
Les moteurs SSUAP et INC s’appuient sur l’indicateur mobilisable et
comptent chaque agent une seule fois.
[Statuts de disponibilité](STATUTS_DISPONIBILITE.md)

Le sous-lot 05 B1 ajoute un calculateur indépendant de la persistance.
Il projette les intervalles continus semi-ouverts en UTC sur les jours
civils et prépare les différences à appliquer, sans changer le schéma.
La reprise recommandée depuis 0034 conserve les PK et les instants
existants sur une copie conforme. [Contrats et reprise B1](LIVRAISON_MISSION_05_B1.md)

La migration 0035 ajoute les déclencheurs SQLite anti-chevauchement
en insertion et en mise à jour et l’index `(profil_id, debut)`.
Le champ booléen nullable `deja_utilise` distingue l’usage établi,
l’absence établie et l’historique indéterminé. Les reçus d’opération
conservent l’UUID, l’auteur, la cible, l’empreinte de la commande et
le résultat. La version d’époque invalide les preuves ouvertes après
restauration et les reçus réussis conservés restent rejouables.
[Service et reprise B2/B3](LIVRAISON_MISSION_05_B2_B3.md)

## Intégrité et évolutivité

- Préserver les données lors des migrations.
- Éviter la duplication des informations.
- Utiliser des relations entre les tables.
- Ne pas déduire les permissions informatiques du grade.
- Ne pas déduire les compétences du grade.
- Ne pas utiliser de données personnelles réelles dans les tests.

## Validation

Les tests de structure et de migration accompagnent
les évolutions de la base.

Les nouveaux tests métier de couverture seront développés
après la consolidation des référentiels et des interfaces.

Les tests existants restent conservés.

## Évolutions prévues

- Validation des modifications de profil.
- Unicité des adresses email.
- Import et export des agents.
- Gestion collective des compétences.
- Communications internes.
- Gestion des stocks et de la pharmacie.
- Inventaires des véhicules et des matériels.


## Relations opérationnelles

Les disponibilités et les attributions de compétences
référencent obligatoirement un ProfilAgent.

Un compte technique peut exister sans profil agent.

La suppression d'un profil possédant des disponibilités
ou des compétences est protégée.

La migration 0014 supprime les anciennes relations vers User.
Elle nécessite une sauvegarde préalable et bloque les
relations absentes ou incohérentes.

## Identité et unicité des comptes

Le modèle utilisateur natif auth.User est conservé.

Le matricule est stocké dans username sous forme de chaîne
de caractères afin de préserver les éventuels zéros initiaux.

La migration 0015 introduit un index unique partiel SQLite
sur LOWER(TRIM(email)) dans la table auth_user.

Les adresses non vides doivent être uniques, indépendamment
de la casse ASCII et des espaces ordinaires périphériques.

Les comptes techniques peuvent ne pas posséder d'adresse
e-mail ni de profil agent.

La présence de cet index doit être vérifiée après chaque
évolution du schéma de la table auth_user.

Les doublons historiques bloquent la migration sans
modification automatique des comptes existants.

Les services agents et l’administration technique contrôlent les
collisions entre adresses et identifiants. La résolution d’une connexion
par adresse utilise une comparaison sans distinction de casse, y compris
pour les adresses historiques. Une résolution avec plusieurs comptes échoue.

La migration 0023 ajoute deux déclencheurs sur `auth_user` pour refuser
les collisions numériques à la création et lors d’un changement de
`username`. La comparaison porte sur des chaînes sans zéros initiaux et
traite tous les matricules composés uniquement de zéros comme équivalents.
Les collisions historiques restent enregistrées. Les relations métier
conservent les mêmes clés.

## Sécurité de l’authentification

La migration 0022 étend `SecuriteCompte` d’un indicateur de changement de
mot de passe obligatoire. Un compte sans ligne a implicitement la version
0 et aucune obligation. La migration conserve les déclencheurs de la
migration 0020 et les valeurs de sécurité existantes.

`CompteurSecurite` enregistre des compteurs à échéance indexée, identifiés
par référence de compte ou compartiment HMAC. `DemandeRecuperation` stocke
brièvement des demandes de récupération à échéance, avec une référence
facultative au destinataire et une empreinte de l’état du compte. Les
sessions Django portent la version du compte et leur échéance absolue.
[Sécurité des comptes](SECURITE_COMPTES.md)

## Profil et demandes de validation

La migration 0027 ajoute `ProfilAgent.photo`, un nom de JPEG privé ou
une chaîne vide. Elle introduit `DemandeProfil` et
`PrevisualisationFonctions` à côté des brouillons de qualifications.
La migration 0032 ajoute `ElementDemandeProfil` et
`RevisionSituationDemande`. Le dossier `DemandeProfil` porte une seule
nature, le profil d’origine, les auteurs, les dates, les commentaires et
l’état global. Chaque élément porte une seule cible et une opération,
les valeurs au dépôt, une proposition, la décision et le motif éventuel.
Le bilan de traitement contient les valeurs officielles avant et après,
la révision et l’existence d’une écriture. Les libellés historiques sont
copiés lors du dépôt. Les dossiers C4 conservent leurs données scalaires
et reçoivent un élément pour le grade, la fonction ou la qualification.
Les dossiers d’identité et d’adresse e-mail restent dans leur format
historique. Les informations jamais enregistrées par C4 restent
indisponibles.

L’index partiel `element_demande_reserve_unique` réserve une cible par
demandeur et nature jusqu’à la clôture. L’unicité interne lie une cible
à un seul élément du dossier. L’index partiel du dossier protège toujours
la vérification personnelle d’adresse et le grade en attente. La
vérification d’adresse enregistre une empreinte, une échéance et un
contexte de sécurité. Elle renseigne l’état final et la date sans
validateur administratif.

Sept déclencheurs SQLite incrémentent les révisions pour le grade ou pour
le couple profil–référence. Ils couvrent les insertions, mises à jour et
retraits des attributions, y compris les écritures en bloc. La clé de
révision survit à la suppression de l’attribution. Toute migration
future qui reconstruit ces tables doit réinstaller les déclencheurs.
La décision vérifie leur présence avant de confirmer. Les références
aux éléments dans les traces métier relient les effets enregistrés au
dossier et à sa décision. L’annulation administrative des décisions
traitées est reportée.

La migration 0040 (C6.6, C6-O06) rend la décision indépendante par
élément. `ElementDemandeProfil` reçoit une `justification` facultative de
l’agent, ainsi que `traite_le` et `validateur` pour sa propre décision.
La décision « classe » (classé sans suite) s’ajoute à « accepte » et
« refuse » ; elle n’écrit aucune donnée métier. Un dossier reste en
attente jusqu’à la décision de son dernier élément, puis prend l’état
acceptée, partiellement acceptée, refusée, classée sans suite ou clôturée
(refus et classements sans acceptation). Les éléments antérieurs gardent
ces nouveaux champs vides ; leur date et leur validateur restent ceux du
dossier. Les commentaires globaux ne sont plus saisis mais restent
conservés et lisibles.

Les brouillons de fonctions conservent la sélection, l’empreinte,
l’échéance et l’auteur, avec un identifiant à usage unique. L’attribution
reste portée par la relation ManyToMany existante. Les deux nouveaux
modèles coexistent avec les index et déclencheurs SQLite existants.
[Profil et demandes](PROFIL_PERSONNEL.md)

## Habilitations et protections de la mission 04 quinquies A

La migration 0028 ajoute deux modèles et complète `SecuriteCompte`.

| Modèle | Responsabilité |
| --- | --- |
| `ProfilHabilitation` | Métadonnées d’un groupe Django, nom unique, description, archivage et révision |
| `ConfirmationHabilitations` | Une opération à durée limitée par auteur, identifiant opaque et empreinte de l’état initial |
| `SecuriteCompte.mot_de_passe_administre` | Indicateur levé par un changement personnel ou une récupération personnelle |

Les permissions des profils, leurs titulaires et les attributions individuelles
restent dans les liaisons Django existantes. Le groupe réservé représente
le statut administrateur. Les données de grade, de fonction, de qualification,
de demande, de photo et de disponibilité gardent leurs relations. SQLite
conserve l’index d’unicité normalisée de l’e-mail et les neuf déclencheurs
historiques. Les sauvegardes purgent les opérations préparées, y compris
les empreintes salées de mots de passe encore en attente.

## Reprise des catégories de qualifications

La migration 0029 reprend le texte des qualifications dans l’ordre de leurs
identifiants. Elle réduit les suites de caractères d’espacement à un espace
et retire les espaces aux extrémités. Les libellés de même clé repliée sont
regroupés. Le libellé normalisé du plus petit identifiant détermine
l’orthographe affichée. Les valeurs vides donnent une association nulle.
Les catégories reprises sont actives et ont initialement l’ordre zéro.

Les attributions, dates, demandes, journaux et profils d’habilitations
sont conservés. Les données de couverture continuent d’utiliser les codes
et états des qualifications. Les neuf déclencheurs SQLite et l’index
unique d’e-mail gardent leur définition. Le retour à 0028 remet le libellé
courant dans le champ texte et perd les variantes déjà regroupées ainsi
que les métadonnées propres au référentiel.
[Rapport du lot B](LIVRAISON_MISSION_04_QUINQUIES_B.md)

## Fonction et profil d’habilitations proposé

La migration `0030_fonction_profil_propose` ajoute à `FonctionAgent` la clé
étrangère facultative `profil_habilitation` vers `ProfilHabilitation`.
La relation inverse `fonctions_associees` sert à présenter les associations.
`PROTECT` protège un profil encore référencé, même par une fonction archivée.
Toutes les fonctions antérieures commencent avec une valeur nulle.

L’appartenance au groupe du profil reste l’attribution de référence pour
l’agent. Accepter une proposition crée ou retire cette appartenance dans
la même transaction que le changement de fonction. Changer la référence
dans le catalogue conserve les fonctions détenues et les groupes des agents.
Les lots utilisent le modèle existant `ConfirmationHabilitations`.


## Consultation du journal

La migration `0031_journal_date_idx` ajoute un index SQLite sur la date
et la clé du journal, en ordre décroissant. Les événements, leurs clés
et l’index par type et objet sont conservés. Les catégories et résultats
sont des libellés calculés en lecture selon le type d’action. La
pagination et les filtres sont appliqués par SQLite.

La confirmation d’identité administrative utilise la dernière clé du
journal parmi les mutations pertinentes de la cible. Cet ordre
d’écriture est indépendant de l’ordre de consultation choisi par le
lecteur. Voir l’audit dans le [rapport C4](LIVRAISON_MISSION_04_QUINQUIES_C4.md).


La migration `0033_consulter_journal_actions` ajoute une permission
Django sur le ContentType `planning.profilhabilitation`. Elle
n’ajoute aucune ligne dans les associations avec les groupes et les
utilisateurs. Elle ne modifie ni les données du journal, ni ses index,
ni les déclencheurs SQLite existants. Un octroi ou un retrait ultérieur
utilise les services d’habilitation et leurs protections de sécurité.

## Préférences du calendrier mobile

La migration `0039_preference_calendrier_mobile` (C6.4c) crée
`PreferenceCalendrierMobile` : une ligne au plus par compte
(`OneToOneField`, suppression en cascade avec le compte), un champ JSON
`reglages` (`db_default` à `{}`) et une `revision` UUID renouvelée à
chaque écriture. Les clés et valeurs admises sont fixées par
`preferences_calendrier.CHOIX` : destination du toucher d’une journée
depuis Jour, Semaine et Mois (C6-O03), et affichage du sélecteur de vues.
Toute clé ou valeur inconnue est refusée à l’écriture (400) et ignorée
à la lecture, qui complète par les valeurs par défaut. Les pages qui
chargent le profil du compte joignent la préférence
(`utilisateur__preference_calendrier_mobile`) au lieu de la relire. La
commande `regenerer_disponibilites_fictives` accepte les sauvegardes à
cette migration. Ces préférences
ne concernent que le mobile. La densité Jour et Semaine reste mémorisée
localement par le navigateur.
