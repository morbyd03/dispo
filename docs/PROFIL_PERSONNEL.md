# Profil personnel et demandes de validation

## Parcours de l’agent

Dans **Mon profil**, le téléphone et la photo se modifient immédiatement.
Effacer le contenu du champ Téléphone puis enregistrer supprime le numéro.
Le mot de passe et la déconnexion de toutes les sessions restent dans la
rubrique **Sécurité du compte**. Sans profil opérationnel, le compte garde
ces parcours de sécurité et son accès au planning collectif.

Les informations officielles figurent dans les rubriques du profil.
Le nom, le prénom, le matricule, l’adresse e-mail, le grade, les fonctions
et les qualifications font chacun l’objet de demandes ciblées. Une
sélection de plusieurs fonctions ou qualifications crée une demande par
élément. Pour les qualifications, les dates servent à l’attribution, au
renouvellement ou à la correction. La sélection des références archivées
déjà détenues permet de demander leur retrait. Les attributions officielles
seules servent aux calculs de couverture.

**Mes demandes** affiche la proposition, la valeur officielle à l’origine,
l’état, la date et les commentaires. Une demande ouverte peut être annulée.
Une demande ouverte par champ ou par attribution empêche les propositions
contradictoires simultanées. Les commentaires sont facultatifs lors du dépôt.
Les justificatifs de qualifications suivent le canal du SDIS.

## Décisions

**Administration → Demandes à traiter** présente les demandes relevant des
droits du responsable, avec des filtres par agent, nature et état. Le détail
compare la valeur officielle au dépôt, l’état actuel et la proposition.
Pour chaque décision, le service relit les droits, la protection de la cible,
l’état du compte, le référentiel et l’attribution concernés.

- Une demande compatible peut être acceptée. Le commentaire est facultatif.
- Un refus exige un motif, affiché à l’agent.
- Une modification concurrente incompatible permet une clôture **Obsolète**.
- Une proposition déjà réalisée permet une clôture **Déjà satisfaite**.
  Une clôture ne réapplique aucune écriture officielle.

La décision, la mise à jour et les entrées de journal sont dans la même
transaction. Le traitement d’une demande fermée est refusé. Une erreur de
verrouillage est signalée à l’utilisateur et permet de recharger avant
une nouvelle tentative. Les règles d’accès s’appliquent également à
l’historique. [Autorisations](AUTORISATIONS.md)

Le journal identifie les acteurs, les demandes, leur cycle de vie et les
opérations officielles. Il ne recopie ni le numéro de téléphone, ni les
valeurs d’identité, ni les commentaires, ni les photos, ni les codes de
vérification. Le journal de qualification existant conserve ses références et
dates. Les propositions et les commentaires restent dans les demandes
protégées. Ils figurent donc dans les sauvegardes SQLite.
[Traitement des sauvegardes](SAUVEGARDES.md)

## Vérification de l’adresse e-mail

La demande reste dans **Nouvelle adresse à vérifier** jusqu’à la saisie
du code reçu sur la nouvelle boîte. Le lien du courriel ouvre un formulaire
authentifié. Le code est utilisable une fois pendant 30 minutes. Un nouvel
envoi remplace le code précédent. L’adresse officielle continue de servir
pour la connexion et la récupération jusqu’à l’acceptation.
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
le même volume Docker que SQLite. Seuls le titulaire et les responsables
autorisés à modifier sa fiche peuvent le lire via les vues Django. Les
réponses privées utilisent `Cache-Control: no-store`. Le proxy doit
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
   le compteur, les détails autorisés, le refus d’auto-validation et les
   liens de retour.
4. Simuler une modification officielle avant la décision. Vérifier les
   clôtures **Obsolète** et **Déjà satisfaite** sans écriture métier répétée.
5. Tester une nouvelle adresse fictive, un code expiré puis renvoyé et une
   adresse devenue indisponible. Comparer les possibilités de connexion avant
   et après acceptation, et vérifier la révocation des anciennes sessions.
6. Refaire une sauvegarde et une restauration couplées sur un volume de test.
   Recréer le conteneur et vérifier la photo avec le compte de l’agent.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.
