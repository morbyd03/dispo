# Autorisations de Dispo

## Sources et comptes

Les grades, fonctions du centre et qualifications opérationnelles décrivent
l’agent. Les habilitations sont attribuées indépendamment. Un compte actif
avec profil opérationnel accède à ses disponibilités, au planning collectif,
à l’annuaire interne, à son profil, à ses demandes et à sa sécurité personnelle. Ces droits
communs découlent du profil opérationnel. Un compte ordinaire sans
profil conserve sa sécurité personnelle. Le statut administrateur maintient
l’accès technique ou administratif au planning collectif.

Le groupe réservé **Administrateurs Dispo** porte le statut fonctionnel.
Ses membres actifs disposent de tout le catalogue et administrent les
habilitations. Ce statut ne change ni `is_staff`, ni `is_superuser`.
L’administration technique exige un compte actif cumulant ses deux
indicateurs Django. Le superutilisateur peut aussi intervenir sur les
parcours fonctionnels dans les limites de protection des cibles.

Les profils configurables utilisent les relations entre groupes et permissions
Django. Les attributions individuelles utilisent les permissions de
l’utilisateur. Dispo contrôle l’identité exacte de chaque permission
fonctionnelle par son type de contenu et son code. Seuls les groupes
gérés comme profils actifs contribuent aux habilitations. Un groupe peut
être attribué à plusieurs agents et un agent peut cumuler plusieurs profils.

Les droits sont l’union des sources actives. Un droit dont un prérequis
manque reste attribué mais sans effet. Un prérequis peut provenir d’un autre
profil ou d’une attribution individuelle. Le retrait d’une source conserve
les droits couverts par les autres sources. Les outils correspondant aux
droits effectifs sont proposés par la navigation, sur PC comme dans le menu
mobile ; l’onglet « Mes responsabilités » de Mon profil a été retiré en
C6.6 (C6.6-O03), sans modification des droits.
La fiche administrative d’habilitations présente les profils attribués,
les droits individuels et la provenance des droits effectifs.

## Annuaire et fiches individuelles

| Consultation ou opération | Contrôle |
| --- | --- |
| Identité, grade et galon, fonctions, téléphone, e-mail, photo et qualifications détenues d’un agent actif | Compte opérationnel actif authentifié. La fiche de consultation inclut l’état et les dates des qualifications. |
| Fiche, coordonnées, photo et état du compte d’un agent désactivé | `planning.consulter_agents`. L’inclusion dans l’annuaire est facultative. |
| Contexte opérationnel d’un agent désactivé | `planning.consulter_qualifications_agents`. L’accès couvre l’identité, le grade, les fonctions et les qualifications détenues. Les coordonnées, la photo et l’état du compte exigent la lecture administrative. |
| État du compte actif et assistance à la connexion | Lecture administrative pour l’état. Chaque action d’assistance applique son habilitation et la protection de la cible. |
| Profils d’habilitations, droits individuels, droits effectifs et provenance | Administration Dispo. Le catalogue complet se consulte lors de l’édition. |
| Édition de l’identité administrative, des fonctions et des qualifications | Habilitations de modification exactes, pour soi ou pour un autre agent. L’édition d’un référentiel relève de ses propres habilitations. |
| Import, export et traitement des demandes | Habilitations et prérequis applicables à chaque opération. Les demandes personnelles restent visibles à leur auteur. |

Le périmètre des cibles est appliqué en base avant le tri, la recherche
et le compteur, pour la page complète comme pour le fragment de résultats.
Une fiche ou photo inaccessible à un agent ordinaire
renvoie la même réponse qu’un identifiant inconnu. Les comptes Django
techniques sont exclus des résultats et des cibles de l’annuaire. Les
comptes habilités sans profil opérationnel conservent leurs parcours de
gestion. Le changement de mot de passe obligatoire s’applique aussi aux
fiches et aux photos.

L’accès de base à l’annuaire découle du profil opérationnel. Les deux
habilitations de lecture du catalogue portent toujours les parcours de gestion
et leurs prérequis. Les 25 codes d’habilitation restent applicables à la
migration 0029.

## Catalogue des habilitations

Les identifiants ci-dessous sont préfixés par `planning.`. Les droits de
consultation du personnel et des qualifications sont classés en lecture.
Les autres droits sont classés sensibles pour la politique de session. Les prérequis de consultation
sont des droits à attribuer explicitement.

| Domaine | Identifiant | Opération | Prérequis |
| --- | --- | --- | --- |
| Personnel | `consulter_agents` | Consulter la fiche administrative | — |
| Personnel | `creer_agent` | Créer un agent | Consulter les fiches |
| Personnel | `modifier_agent` | Modifier les informations administratives | Consulter les fiches |
| Personnel | `modifier_statut_agent` | Activer ou désactiver | Consulter les fiches |
| Fonctions | `attribuer_fonction` | Attribuer une fonction | Consulter les fiches |
| Fonctions | `retirer_fonction` | Retirer une fonction | Consulter les fiches |
| Qualifications | `consulter_qualifications_agents` | Consulter le contexte opérationnel des qualifications | — |
| Qualifications | `add_competenceagent` | Attribuer une qualification | Consulter les qualifications |
| Qualifications | `change_competenceagent` | Modifier les dates | Consulter les qualifications |
| Qualifications | `delete_competenceagent` | Retirer une qualification | Consulter les qualifications |
| Demandes | `traiter_demande_grade` | Traiter les demandes de changement de grade | Modifier les informations |
| Demandes | `traiter_demande_fonction` | Traiter les demandes de fonctions | Consulter les fiches et droit d’attribution ou de retrait concerné |
| Demandes | `traiter_demande_qualification` | Traiter les demandes de qualifications | Consulter les qualifications et droit correspondant à l’opération |
| Assistance | `envoyer_activation` | Envoyer un lien d’activation | Consulter les fiches |
| Assistance | `envoyer_recuperation` | Envoyer un lien de récupération | Consulter les fiches |
| Assistance | `definir_mot_de_passe` | Définir un mot de passe | Consulter les fiches |
| Assistance | `revoquer_sessions` | Révoquer les sessions | Consulter les fiches |
| CSV | `importer_agents` | Préparer et confirmer l’import | Consulter les fiches et droits liés aux opérations demandées |
| CSV | `exporter_agents` | Télécharger le CSV | Consulter les fiches |
| Disponibilités | `gerer_disponibilites_autrui` | Déclarer, modifier, copier ou supprimer le futur d’un autre agent actif | — |
| Disponibilités | `consulter_historique_disponibilites` | Consulter les journées passées d’autrui et l’historique d’un compte désactivé | — |
| Journal | `consulter_journal_actions` | Consulter le journal des actions | — |
| Référentiels | `administrer_grades` | Administrer les grades | — |
| Référentiels | `administrer_fonctions` | Administrer les fonctions | — |
| Référentiels | `administrer_qualifications` | Administrer les qualifications | — |
| Référentiels | `administrer_categories_qualifications` | Administrer les catégories de qualifications | — |
| Référentiels | `administrer_statuts` | Administrer les statuts de disponibilité | — |

Le catalogue comporte 27 habilitations depuis la migration 0035.
Les deux droits de disponibilité sont sensibles et indépendants.
Ils s’attribuent directement ou via un profil d’habilitation actif.
Le groupe Administrateurs Dispo ne les attribue pas automatiquement.
Le superutilisateur technique conserve ses accès administratifs existants.
Un délégataire actif sans profil agent peut accéder aux cibles autorisées.
Le collectif d’un agent ordinaire couvre le futur et toute la journée
courante. L’historique personnel reste accessible à l’intéressé. Le
journal garde son droit propre et masque les détails des mutations
d’autrui aux lecteurs sans droit historique.

 Le droit
d’administration des catégories est sensible et disponible automatiquement
pour les administrateurs diSPo. Les profils ordinaires le reçoivent par
délégation explicite. Ce droit couvre la consultation et les opérations
du référentiel des catégories. Il est indépendant du droit d’administration
des qualifications et des droits d’attribution aux agents. Les utilisateurs
autorisés à consulter une qualification voient sa catégorie dans leur
parcours existant.

La liste, le compteur, le détail, l’historique administratif et la décision
utilisent les mêmes critères. Les responsables traitent les demandes
des agents opérationnels, y compris les administrateurs. Pour traiter
sa propre demande, le responsable doit détenir à la fois l’habilitation
de traitement et celle qui permet d’appliquer la modification considérée.
Le formulaire exige une confirmation explicite et la décision porte
une mention d’auto-traitement dans le journal. Pour une demande groupée,
la délégation doit couvrir les opérations de tous ses éléments pour que le
dossier soit visible et traitable par la session. Le refus exige un motif
pour chaque élément refusé. Les services qui appliquent les éléments acceptés
contrôlent à nouveau leurs droits métier dans la transaction. L’attribution
d’une fonction depuis une demande n’attribue aucun profil d’habilitation.
Les demandes personnelles peuvent être suivies par leur auteur. Une modification directe
autorise la gestion de ses propres fonctions, informations administratives
et qualifications depuis **Mon profil**. La confirmation présente les
changements et la portée personnelle de l’opération. Le journal enregistre
cette portée pour l’identité administrative, les fonctions et les qualifications.
Les anciennes routes de sa fiche mènent à **Mon profil** en lecture et
gardent leurs contrôles de mutation. Le téléphone personnel suit un
seul formulaire. La désactivation de son propre compte reste réservée
aux titulaires de l’habilitation qui satisfont les protections du compte
et du dernier administrateur. Les autres opérations d’assistance sur son
propre compte passent par les parcours personnels prévus à cet effet.

La confirmation d’identité administrative signe aussi la révision lue
dans le journal des modifications de l’agent. Une opération autorisée
qui rétablit les anciennes valeurs invalide les confirmations antérieures
comme toute autre modification effective de l’identité.

Le changement d’adresse e-mail appartient aux parcours personnels.
L’agent, y compris un administrateur opérationnel, confirme son mot de
passe puis vérifie la nouvelle adresse. Une modification administrative
du matricule depuis la fiche révoque les accès existants.

La migration 0032 retire uniquement `traiter_demande_identite` de
`planning.profilhabilitation`, y compris ses attributions individuelles
et les associations de groupes. La modification administrative du nom,
du prénom, du matricule et du grade conserve `modifier_agent`. Les
administrateurs Dispo peuvent consulter les anciens dossiers d’identité.
Leur auteur les retrouve dans l’historique personnel, qui donne également
accès à ses dossiers d’adresse e-mail. Les membres du groupe réservé
gardent leur statut et les protections du groupe restent applicables.

### Profils initiaux

- **Référent diSPo**. Consultation des fiches et quatre habilitations
  d’assistance. Les cibles d’authentification restent soumises aux protections.
- **Gestionnaire personnel**. Consultations administrative et opérationnelle,
  création, modification administrative, fonctions, qualifications et
  traitement des demandes de grade, de fonctions et de qualifications.
- **Gestionnaire qualifications**. Consultation du contexte opérationnel,
  gestion des qualifications et demandes correspondantes.

La migration crée les profils types sans les attribuer. Les installations
les personnalisent ensuite. `initialiser_dispo` initialise uniquement le
groupe réservé et ne recrée pas les modèles supprimés.

## Gestion et confirmations

Dans **Habilitations**, un administrateur crée et compose les profils,
modifie les attributions et visualise leurs conséquences. L’archivage
suspend la source tout en conservant ses titulaires. La suppression
exige un profil archivé et sans titulaire. Le statut administrateur reste
distinct des profils. Les groupes réservés sont en lecture seule dans
Django Admin, y compris pour le superutilisateur.

Une confirmation valable 30 minutes contient côté serveur l’opération exacte,
l’auteur et une empreinte de l’état initial. Une nouvelle préparation remplace
le brouillon précédent du même auteur. La confirmation relit la session,
les droits, les titulaires et les empreintes, puis consomme le brouillon
dans la transaction d’écriture. L’aperçu affiche les droits gagnés, perdus
et conservés. Une opération échouée annule également les écritures et le
journal. La version de sécurité change uniquement chez les titulaires dont
les droits effectifs changent. Les générations SQLite existantes peuvent
invalider les anciens brouillons lors d’un changement de composition,
même si le droit reste acquis par une autre source.

L’interface lit les droits de l’auteur une fois par requête GET. Les
opérations sensibles interrogent l’état courant dans leur transaction.
Les aperçus collectifs chargent les attributions et les états de sécurité
des titulaires en bloc. Les droits sont recalculés après l’écriture
provisoire avant l’annulation de la prévisualisation.

La protection d’un compte dépend de ses droits sensibles actuels et de son
statut technique ou administrateur. L’aperçu indique les sessions qui
seront révoquées et la reconnexion attendue. Un titulaire au mot de passe
personnel se reconnecte avec son secret. Un gain sensible exige le
renouvellement d’un ancien secret administré encore utilisable. Toute
obligation légitime en cours est conservée.
[Sécurité des comptes](SECURITE_COMPTES.md)


## Installation et mise à niveau

Sur une installation neuve, le superutilisateur crée un agent puis lui
attribue le statut Dispo depuis **Habilitations**. Avec un administrateur
fonctionnel actif, les parcours gérés vérifient que l’état final en conserve
au moins un. Un ancien administrateur Dispo sans profil continue à compter
s’il est actif et sans indicateur technique. L’interface exige un profil
pour les nouvelles attributions.

La migration 0028 conserve le statut réservé et les délégations métier
de qualifications. Elle reprend la consultation opérationnelle limitée
et le traitement des demandes de qualifications avec leurs prérequis.
Si un groupe historique combine qualifications et droits hors catalogue,
sa partie fonctionnelle reçoit un profil séparé. Les droits hors catalogue
des autres groupes et des utilisateurs restent des données techniques.
La migration journalise la composition historique du groupe réservé avant
de retirer ses permissions. La commande `inventorier_habilitations_dispo`
recense les groupes hors catalogue et les permissions individuelles
non reprises sans afficher les identifiants des titulaires.

## Ajouter une habilitation

Déclarer un identifiant stable, son libellé, son domaine, ses prérequis et
sa classification dans `catalogue_habilitations.py`. Créer la permission
Django par une migration versionnée, avec le type de contenu
`planning.profilhabilitation` pour les nouveaux identifiants du module
Planning. Les trois permissions historiques de qualifications conservent
leur type `planning.competenceagent`. Enregistrer les prérequis avant les
droits qui en dépendent dans le catalogue. Pour un module doté d’un autre
type de contenu, étendre explicitement la sélection de ces permissions.

Contrôler les droits dans la transaction du service métier, partager ce
contrôle avec la sélection et la présentation HTTP, et tester les requêtes
directes, la portée des cibles et les révocations. Le statut administrateur
couvre automatiquement les droits enregistrés dans le catalogue actif.
L’enrichissement des profils ordinaires demeure une attribution explicite.

[Protection des comptes et récupération](SECURITE_COMPTES.md)
[Import et export CSV](IMPORT_EXPORT_AGENTS.md)
[Rapport de livraison du lot A](LIVRAISON_MISSION_04_QUINQUIES_A.md)

## Administration par matrices

Les administrateurs diSPo accèdent à trois onglets. **Profils attribués**
prépare les appartenances des agents. **Habilitations individuelles**
présente les droits directs par domaine et permet d’ouvrir le bouclier
pour lire les profils sources. **Gestion des profils** réunit création,
composition et consultation des titulaires. La fiche individuelle permet
de préparer ensemble droits directs et profils. La projection tient compte
des prérequis, de l’état du compte et des profils actifs.

La prévisualisation serveur indique le bilan pour chaque titulaire.
Retirer une source peut laisser le droit effectif via un autre profil
ou une attribution directe. Le service calcule les gains et pertes à
partir de l’état final de tout le lot, puis applique les révocations de
sessions et les règles de changement de mot de passe correspondantes.

Le gestionnaire du référentiel peut associer un profil à une fonction.
Lors d’une attribution ou d’un retrait, un administrateur peut accepter
explicitement la proposition pour certains agents ou pour toute la sélection.
Si plusieurs fonctions du même agent proposent ce profil, leurs noms sont
indiqués au retrait. La confirmation commune recontrôle les habilitations,
les cibles, les appartenances, les révisions et les associations. Elle valide
les deux catégories de changements et leur journal dans une transaction.

Le navigateur conserve les cellules en préparation dans `sessionStorage`,
par session et par matrice. Une recherche peut masquer une partie du lot. Pour ouvrir l’aperçu,
réafficher les cellules concernées ou annuler leurs opérations masquées.
Les formulaires de fiche et de profil existant comparent leur révision à
l’état courant avant la préparation de cet aperçu.
Le serveur conserve une confirmation d’habilitations active par auteur
pendant trente minutes. Ouvrir un autre aperçu remplace le précédent.
Une opération devenue obsolète doit être revue.


## Journal et navigation

L’entrée **Journal des actions** est visible avec l’habilitation
indépendante `planning.consulter_journal_actions`. Un compte opérationnel
peut la recevoir directement ou par un profil actif. Les matrices
d’habilitation et les confirmations habituelles gèrent ses attributions.
Le droit est sensible. Le superutilisateur et l’administrateur Dispo
disposent de cet accès au titre de leurs habilitations globales.
Le groupe réservé garde sa fonction de statut. Les entrées techniques de
Django Admin conservent leurs contrôles et redirigent vers le journal.

Le journal présente toutes les natures d’événements normalement
consultables. Les détails et filtres existants restent en lecture seule.
La recherche porte sur les libellés, les auteurs et les cibles présentés.
Les motifs et commentaires des dossiers restent dans leurs parcours
protégés. La vue ne présente un lien vers une demande que si la session
a accès à cette demande. La destination vérifie de nouveau ses propres
droits. Un retrait du droit bloque les accès suivants lorsque la session
n’a plus de source active, directe, héritée ou globale.

Le menu latéral, la barre mobile et la page Menu partagent le
catalogue des destinations filtrées selon les habilitations effectives.
L’entrée **Demandes à traiter** signale les dossiers en attente
correspondant aux habilitations de la session. Le signal est repris
dans l’en-tête et sur **Menu** en mobile. La consultation conserve le
signal, qui disparaît quand la dernière demande traitable quitte
l’attente. Le dépôt, la décision et la consultation directe continuent
d’appliquer leurs contrôles côté serveur.
