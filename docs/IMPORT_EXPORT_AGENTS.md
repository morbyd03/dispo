# Import et export des agents

## Objectifs

Permettre la gestion collective des agents sans dépendance
à un tableur particulier ni à un service externe.

Les pages « Importer les agents » et « Exporter les agents » utilisent
les mêmes services métier que les appels internes.

## Format CSV

- Encodage UTF-8, avec ou sans BOM à l'import.
- Séparateur point-virgule ou virgule à l'import.
- Séparateur point-virgule à l'export.
- Limite de 2 Mio par CSV et 1 000 lignes de données non vides.
- La réception accepte un seul fichier et réserve 64 Kio supplémentaires
  à l’enveloppe HTTP multipart. Gunicorn et la configuration Traefik fournie
  appliquent la limite via l’application et le routeur d’import respectivement.
- Les doubles guillemets échappent un guillemet dans un champ cité.
  Un retour à la ligne dans un champ cité fait partie du même enregistrement.
  Les contrôles et normalisations métier s’appliquent ensuite.

### Colonnes obligatoires

| Colonne | Description |
| --- | --- |
| matricule | Identifiant unique de l'agent |
| nom | Nom de famille |
| prenom | Prénom |
| grade | Code du grade dans le référentiel |
| email | Adresse électronique |

### Colonnes facultatives

| Colonne | Description |
| --- | --- |
| telephone | Numéro de téléphone |
| fonction | Fonctions séparées par une barre verticale |

Les matricules sont validés comme des chaînes de chiffres ASCII. Les deux
exports conservent les zéros initiaux. Saisir le matricule complet dans le
CSV, même si les zéros sont facultatifs lors de la connexion à Dispo.

Les grades, fonctions et qualifications proviennent des
référentiels configurés dans Dispo.

## Qualifications

Les colonnes de qualifications correspondent aux codes
des qualifications actives.

Valeurs acceptées :

- 1 : attribuer ou conserver la qualification.
- 0 : retirer la qualification si elle existe.
- Cellule vide : ne pas modifier la qualification.
- Colonne absente : ne pas modifier la qualification.

Les dates et le validateur des attributions existantes
sont conservés lorsque celles-ci restent inchangées.

Tout retrait nécessite une confirmation explicite.

## Identification des agents

Le rapprochement repose sur le matricule exact. Une variante numérique
d’un matricule enregistré constitue une erreur, y compris pour les
comptes inactifs ou techniques. L’import refuse aussi un matricule en
collision historique et les variantes d’un même matricule dans un lot.
La confirmation revérifie ces collisions dans sa transaction.

Un import peut conserver un grade archivé déjà attribué à l’agent. Les
fonctions archivées de son profil sont conservées même si la cellule fixe
un nouvel ensemble de fonctions actives. Une cellule de qualification
archivée contenant `1` peut uniquement conserver une attribution existante.
Les qualifications archivées restent exclues des colonnes générées par
l’export. La confirmation contrôle les versions des éléments du
catalogue utilisés par le brouillon.

Trois opérations sont possibles :

- Création d'un compte et de son profil.
- Modification d'un profil existant.
- Rattachement d'un profil à un compte historique.

L'absence d'un agent dans le fichier ne provoque
ni suppression ni désactivation.

Le rattachement exige un nom, un prénom et un e-mail existants valides.
La prévisualisation indique la ligne à régulariser avant une nouvelle analyse.

## Adresses électroniques

Chaque agent doit disposer d'une adresse électronique
explicitement renseignée dans le fichier CSV.

Dispo ne génère aucune adresse automatiquement
et n'impose aucun domaine de messagerie.

Les adresses personnelles et professionnelles
sont acceptées sous réserve de validité et d'unicité.

Une adresse absente, vide, invalide ou en doublon
bloque l'import.

Cette obligation concerne également les agents
déjà présents dans Dispo.

Le changement d'une adresse électronique existante
nécessite une procédure distincte.

## Prévisualisation et confirmation

La prévisualisation conserve les agents en l’état. Pour une confirmation
web, elle enregistre le CSV et le jeton en base et transmet au navigateur
l’identifiant opaque de l’import. Chaque auteur dispose d’un seul brouillon.

Elle présente les créations, modifications, rattachements,
attributions et retraits envisagés, avec la catégorie des qualifications
concernées. Les catégories ne sont pas des colonnes du CSV. Le traitement
continue d’utiliser le code stable de chaque qualification. Après la
migration 0029, les anciennes prévisualisations contenant des colonnes
de qualifications demandent une nouvelle préparation.

La confirmation repose sur un jeton signé :

- Durée de validité de 30 minutes.
- Association à l'administrateur.
- Identifiant unique.
- Empreinte du fichier original.
- Empreinte de la prévisualisation, de l’état initial et des libellés affichés.
- Version de sécurité du compte et valeur aléatoire renouvelée aux changements
  de mot de passe, statut, privilèges techniques, groupes ou permissions.
- Vérification de la présence du brouillon pour les confirmations issues du web.
- Protection contre les rejeux par unicité en base.

Un changement détecté depuis la prévisualisation
impose une nouvelle confirmation.

Les opérations et la consommation du jeton appartiennent
à une même transaction.

En cas d'échec, l'ensemble des opérations est annulé.

## Protection des comptes

L'import ne modifie pas les mots de passe, les matricules,
les adresses électroniques existantes, les permissions
ou les statuts des comptes existants.

Les nouveaux comptes sont créés actifs, sans mot de passe
utilisable et sans privilège administratif.

Aucun courrier électronique n'est envoyé automatiquement.

## Modes d'export

### Consultation

Mode par défaut, destiné à la consultation des données.

Les valeurs potentiellement interprétables comme des
formules sont neutralisées par une apostrophe.

Ce mode peut modifier la représentation de certaines
valeurs et n'est pas destiné au réimport.

### Réimport

Mode destiné aux échanges avec Dispo.

Les valeurs sont conservées sans transformation.

Les valeurs potentiellement dangereuses sont refusées,
sauf les téléphones internationaux strictement numériques.

Le fichier est soumis au moteur de prévisualisation.
L'export est refusé si un réimport immédiat entraînerait
une modification détectée des données existantes.

Ce fichier ne doit pas être ouvert directement dans un
tableur susceptible d'interpréter les cellules.

## Autorisations et journalisation

Les habilitations d’import et d’export sont indépendantes. Les administrateurs
Dispo fonctionnels disposent des deux. À la préparation et à la confirmation,
l’import vérifie les habilitations nécessaires à chaque action effective
sur les fiches, les fonctions et les qualifications. Le rattachement d’un
compte existant sans profil reste exceptionnel et réservé au superutilisateur.
Le changement d’adresse, de statut et d’habilitations reste hors CSV. Un
export exclut les comptes techniques. Les deux modes d’export contiennent
des données personnelles et répondent avec des en-têtes sans cache.

Un lot qui modifie les qualifications de son auteur exige une confirmation
personnelle supplémentaire. Les écritures et les mentions au journal
partagent la transaction de confirmation. Les cellules facultatives vides
gardent leur comportement de conservation des données.

Le journal identifie l’auteur, l’objet et l’opération. Pour les modifications
par import il conserve les noms des champs modifiés. Les anciennes valeurs
personnelles restent soumises à la politique de conservation de l’historique.
Les rapports d’erreur des vues CSV écartent le contenu, les variables locales
et les jetons.

La prévisualisation et l'export ne modifient pas
les données des agents.

## Limites

- Le CSV ne constitue pas une sauvegarde complète.
- Les disponibilités ne sont pas exportées.
- Les dates de validité des qualifications ne sont pas exportées.
- Les qualifications désactivées ne sont pas exportées.
- Les mots de passe et les permissions ne sont pas exportés.
- Les cellules vides de téléphone ou de fonction ne permettent
  pas actuellement d'effacer une valeur existante.
- Les tableurs peuvent supprimer les zéros initiaux.
- La protection CSV ne garantit pas la sécurité dans
  tous les tableurs.
- Les écritures SQLite restent sérialisées. Un conflit temporaire peut produire
  une réponse 503 avec un délai de reprise de cinq secondes. L’export utilise
  une transaction de lecture différée pour conserver un instantané cohérent.
- La politique de purge des confirmations consommées
  et de conservation du journal reste à définir.


## Tests automatisés

Les tests métier sont regroupés notamment dans :

- planning.test_import_agents
- planning.test_export_agents
- planning.test_services_agents
- planning.test_services_competences
- planning.test_integrite_donnees
- planning.test_identites
- planning.test_journal

Ces tests utilisent exclusivement des données fictives.


## Purge automatique

Au démarrage normal du conteneur web, le superviseur de Gunicorn lance la commande
`purger_imports_temporaires` puis la répète à chaque tranche de cinq minutes.
Elle fonctionne sans trafic et supprime les brouillons expirés ou révoqués.
La cible nominale est de 35 minutes après préparation, dont 30 minutes de
validité. Un arrêt du service ou un échec peut prolonger le stockage. Le
redémarrage déclenche un passage immédiat. Les journaux du service web
indiquent le nombre supprimé ou l’échec, suivi d’un nouvel essai au cycle
suivant. À l’arrêt, le superviseur transmet le signal au maître Gunicorn,
interrompt une purge active et attend les deux processus. Une installation
avec un démarrage personnalisé doit planifier la
même commande toutes les cinq minutes.

## Recette PC et mobile

Sur une installation de recette autorisée, utiliser exclusivement des agents
fictifs. Refaire le parcours sur PC et sur téléphone en portrait.

1. Exporter en consultation puis en réimport. Contrôler les noms de fichiers,
   les accents, les guillemets et un matricule avec zéros initiaux dans un
   éditeur texte.
2. Charger un lot avec création, rattachement et retrait. Vérifier la lisibilité
   des colonnes avant/après, des erreurs à la ligne et des deux cases de
   confirmation, y compris au clavier et sur écran étroit.
3. Annuler, revenir à la prévisualisation précédente et vérifier le refus.
   Recharger le fichier, confirmer les retraits et comparer le bilan final
   avec les profils fictifs.
4. Renommer une qualification du lot après la prévisualisation et vérifier
   la demande de nouvelle analyse. Vérifier également le message pour un
   fichier trop volumineux et l’interdiction pour un administrateur délégué.

Voir aussi [Sauvegarde et restauration](SAUVEGARDES.md) et
[Sécurité des comptes](SECURITE_COMPTES.md).

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

### Vérification sur Traefik

Sur la recette Traefik existante, vérifier que le routeur `-import` reçoit
`POST /agents/importer/`. Avec une session et un jeton CSRF valides, envoyer
un CSV fictif par HTTP/1.1 chunked sans `Content-Length` et observer la
prévisualisation. Vérifier qu’un CSV de plus de 2 Mio reçoit `413` et qu’un
corps multipart de plus de 2 162 688 octets est rejeté par Traefik avant
transmission à Django. Vérifier le `403` pour un petit CSV sans jeton CSRF
et une connexion normale via `POST /connexion/`.

## Après une modification de matricule ou d’adresse

Le matricule suit la demande d’identité. L’adresse suit la vérification
personnelle. Une fois la modification appliquée, repartir d’un export
récent pour préparer les CSV. Un ancien matricule ne désigne plus le compte
modifié lors du rapprochement exact. Vérifier la prévisualisation, en
particulier les créations proposées. Les protections contre les collisions
et les modifications d’adresse par import restent applicables.
[Profil et demandes](PROFIL_PERSONNEL.md)
