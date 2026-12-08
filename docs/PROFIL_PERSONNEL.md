# Profil personnel et demandes de validation

## Parcours de l’agent

Dans **Mon profil**, le crayon **Identité** ouvre les champs modifiables
dans la rubrique. Effacer le champ Téléphone puis l’enregistrer supprime
le numéro. Si les habilitations donnent accès au nom, au prénom, au
matricule ou au grade, leurs modifications passent par l’aperçu et la
confirmation administrative. Le crayon sur l’avatar permet d’ajouter,
de remplacer ou de supprimer la photo.

Dans **Compte et sécurité**, ouvrir la ligne **Mot de passe** pour
saisir le mot de passe actuel et le nouveau mot de passe. La rubrique
regroupe aussi le changement d’adresse e-mail et la déconnexion de
toutes les sessions. Sans profil opérationnel, le compte garde le
changement de mot de passe et la déconnexion globale. Le statut
administrateur maintient l’accès au planning collectif.

Dans l’annuaire, un clic sur son nom ou son prénom ouvre **Mon profil**.
Le lien Retour à l’annuaire restaure les paramètres de la liste et rejoint
la ligne consultée. Les onglets d’ordinateur et les accordéons de smartphone
donnent accès aux mêmes contenus, y compris aux opérations administratives
autorisées sur son propre profil. Un lien avec
une ancre telle que `#fonctions` ou `#qualifications` ouvre la
rubrique correspondante. **Préférences** permet de choisir le thème clair,
sombre ou système pour ce navigateur. La bascule rapide reste dans le menu.

Dans **Mes demandes**, choisir l’information à modifier dans le
formulaire **Nouvelle demande**. Les champs correspondants s’affichent
à la sélection. Sans JavaScript, utiliser **Continuer**. Le formulaire présente la valeur officielle lorsqu’elle est
disponible. Le nom, le prénom, le matricule, le grade, les fonctions et
les qualifications font chacun l’objet de demandes ciblées. Une
sélection de plusieurs fonctions ou qualifications crée une demande par
élément. Pour les qualifications, les dates servent à l’attribution, au
renouvellement ou à la correction. La sélection des références archivées
déjà détenues permet de demander leur retrait. Les attributions officielles
seules servent aux calculs de couverture.

**Mes demandes** réunit le formulaire et l’historique, du plus récent au
plus ancien. Chaque ligne affiche le type, la date et l’état. Le détail
replié présente la proposition, la valeur officielle à l’origine et les
commentaires disponibles. Une demande ouverte peut être annulée.
Une demande ouverte par champ ou par attribution empêche les propositions
contradictoires simultanées. Les commentaires sont facultatifs lors du dépôt.
Les justificatifs de qualifications suivent le canal du SDIS.

## Décisions

**Gestion du personnel → Demandes à traiter** présente les demandes relevant
des droits du responsable. Les cartes en attente commencent par les plus
anciennes. Elles réunissent la comparaison, les commentaires et la décision.
Les filtres par agent, nature et état s’appliquent aussi à l’historique.
Avec JavaScript, ils s’appliquent à la saisie et au changement de choix.
Une décision en cours de rédaction garde ses champs et bloque le
remplacement des résultats. L’historique conserve les états textuels
et distingue visuellement l’acceptation, le refus et l’annulation.
Pour chaque décision, le service relit les droits, la protection de la cible,
l’état du compte, le référentiel et l’attribution concernés.

- Une demande compatible peut être acceptée. Le commentaire est facultatif.
- Un refus exige un motif, affiché à l’agent.
- Une décision sur sa propre demande exige aussi le droit d’appliquer
  la modification, une confirmation explicite et une trace dédiée.
- Une modification concurrente incompatible permet une clôture **Obsolète**.
- Une proposition déjà réalisée permet une clôture **Déjà satisfaite**.
  Une clôture ne réapplique aucune écriture officielle.

La décision, la mise à jour et les entrées de journal sont dans la même
transaction. Le traitement d’une demande fermée est refusé. Une erreur de
verrouillage est signalée à l’utilisateur et permet de recharger avant
une nouvelle tentative. Les règles d’accès s’appliquent également à
l’historique. [Autorisations](AUTORISATIONS.md)

Le journal des demandes et des modifications personnelles identifie les
acteurs et le cycle de vie. Il omet les propositions, les commentaires,
les photos et les codes de vérification. La modification administrative
directe conserve les différences dans le journal réservé à l’administration.
Le journal de qualification conserve ses références et dates.
Les propositions et les commentaires restent dans les demandes
protégées. Ils figurent donc dans les sauvegardes SQLite.
[Traitement des sauvegardes](SAUVEGARDES.md)

## Modification de l’adresse e-mail

Dans **Compte et sécurité**, ouvrir **Adresse e-mail**, indiquer la
nouvelle adresse et confirmer son mot de passe actuel. Le formulaire de
vérification s’ouvre sous cette ligne après l’envoi du code. On peut
aussi le rouvrir depuis le lien du courriel reçu sur la nouvelle boîte.
Sa vérification applique directement l’adresse et ferme les anciennes
sessions. La procédure dure 30 minutes à partir de sa préparation.
L’ancienne adresse est utilisée jusqu’à la vérification et reçoit ensuite
une notification informative. Elle peut être inaccessible au titulaire.

Dans **Mes demandes**, une demande d’adresse ouverte avec l’ancien
parcours porte la mention **Obsolète** et indique de recommencer depuis
le profil. Les décisions historiques restent visibles au titulaire.
[Sécurité des comptes](SECURITE_COMPTES.md)

## Photos privées

Les photos sont facultatives. La silhouette locale s’affiche en l’absence
d’image et lorsque le fichier référencé est inaccessible. JPG/JPEG, PNG et
WebP fixes sont acceptés jusqu’à 10 Mio et 25 millions de pixels. Pillow
vérifie et décode l’image, utilise l’orientation EXIF et conserve les
proportions dans un cadre maximal de 256 × 256 pixels. Les petites images
conservent leurs dimensions. Le JPEG recomposé est dépourvu des métadonnées
et l’original est écarté après traitement.

Le JPEG possède un identifiant aléatoire sous `/data/photos-profils`, sur
le même volume Docker que SQLite. Les agents actifs peuvent lire la photo
d’un collègue actif via une vue Django protégée. La photo d’un agent
désactivé exige l’habilitation de lecture administrative. L’annuaire charge
les images à mesure de la consultation de la liste. Les réponses privées
utilisent `Cache-Control: no-store`. Le proxy doit
transmettre ces URL à Django et respecter cet en-tête. Le futur service
worker devra exclure les URL de photos protégées de ses caches.

L’application enregistre et synchronise la nouvelle image avant le commit
SQLite. Si l’opération échoue, elle retire le nouveau fichier. L’ancienne
photo est retirée après un commit réussi. SQLite et les fichiers ont
leurs propres garanties de durabilité. Un arrêt brutal ou une erreur du
stockage peut laisser un JPEG sans référence ou une référence vers une
image absente. La silhouette permet de continuer à consulter la fiche.
Pour un rapprochement, arrêter les écritures, identifier les noms non
référencés par `ProfilAgent.photo`, puis les isoler après vérification.
Conserver toujours SQLite et les photos ensemble.
[Sauvegarde et restauration](SAUVEGARDES.md)

## Parcours de recette humaine

1. Sur une installation fictive, renseigner puis effacer un téléphone.
   Ajouter, remplacer et supprimer une photo depuis un ordinateur puis
   un téléphone. Vérifier la silhouette et le rendu des deux thèmes.
2. Déposer des demandes sur plusieurs rubriques. Vérifier les motifs de
   refus, l’annulation par l’auteur et la différence entre les valeurs avant
   et après une acceptation.
3. Utiliser un délégué limité à une opération de qualification, un
   administrateur opérationnel et un compte technique. Vérifier le menu,
   la pastille, les détails autorisés et les liens de retour. Vérifier le
   refus d’auto-traitement sans le droit d’appliquer, puis la décision avec
   les deux droits et la confirmation explicite.
4. Simuler une modification officielle avant la décision. Vérifier les
   clôtures **Obsolète** et **Déjà satisfaite** sans écriture métier répétée.
5. Tester une nouvelle adresse fictive, un code expiré puis renvoyé et une
   adresse devenue indisponible. Comparer les possibilités de connexion avant
   et après vérification, puis contrôler la révocation des anciennes sessions
   et la notification informative à l’ancienne adresse.
6. Refaire une sauvegarde et une restauration couplées sur un volume de test.
   Recréer le conteneur et vérifier la photo avec le compte de l’agent.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.
