# Sécurité des comptes Dispo

## Identifiants et accès

Sur l’écran de connexion Dispo, saisir le matricule numérique, l’identifiant
historique ou l’adresse e-mail, puis le mot de passe habituel. Les zéros
initiaux sont facultatifs à la connexion. Les saisies `00073`, `073`
et `73` sont équivalentes. Un matricule constitué de zéros accepte aussi
la saisie `0`. Le matricule complet reste enregistré et utilisé dans les
fiches, les affichages et les CSV. Les identifiants alphanumériques sont
comparés exactement et les adresses e-mail sans distinction de casse.
Les comptes sans adresse ou sans profil peuvent utiliser leur identifiant.
L’accès aux fonctions opérationnelles dépend du profil et des autorisations.

Si une saisie correspond à plusieurs comptes, elle est refusée, même si
l’un des matricules correspond exactement ou si le compte en conflit
est inactif. Une adresse e-mail unique reste utilisable. Un compte inactif
ou sans mot de passe utilisable reçoit le même message public qu’un compte
inconnu. Dans Django Admin, les superutilisateurs staff actifs saisissent
leur identifiant exact, zéros initiaux compris.

Les saisies d’identité des parcours fonctionnels et techniques vérifient les
conflits sur les adresses et les matricules numériques. La migration 0015
protège aussi l’unicité des adresses ASCII en SQLite. Des identités
historiques peuvent nécessiter une régularisation, notamment une adresse en
doublon ou utilisée comme identifiant d’un autre compte. Django Admin permet au superutilisateur de corriger
l’adresse d’un compte technique et révoque alors les sessions et anciens liens.
La modification des adresses des profils opérationnels demande une procédure
dédiée à définir. Les imports n’écrivent pas cette adresse pour un compte
existant.

## Limitations en base

Les connexions fonctionnelles et techniques partagent le compteur de chaque
compte. Les échecs via les variantes du matricule, l’e-mail ou l’identifiant
technique s’additionnent. Une réussite remet à zéro le compteur du compte.
Le compteur par source reste commun aux personnes partageant le même accès.
Les saisies inconnues ou ambiguës alimentent uniquement le compteur par
source. La fenêtre démarre au premier échec. Au seuil, le blocage démarre
pour la durée configurée. Les essais pendant le blocage conservent son
échéance. Le message public reste générique. [Paramètres de configuration](CONFIGURATION.md)

Les sources IPv4 et les préfixes IPv6 /64 sont distribués dans 65 536
compartiments HMAC par type de compteur. Les destinataires publics utilisent
une autre série de compartiments. SQLite ne conserve ni les IP en clair,
ni les chaînes d’identifiant inconnues, ni les mots de passe présentés.
Deux sources ou adresses peuvent partager un compartiment et son quota.
La commande périodique retire les entrées expirées. L’expiration s’applique
dès que l’échéance est atteinte, même entre deux purges.
[Configuration des adresses derrière un proxy](REVERSE_PROXY.md)

Un tiers qui connaît un identifiant peut provoquer un blocage temporaire
du compte. Attendre l’échéance complète avant de réessayer. Si le compte
reste ciblé, contacter l’administrateur et traiter la source au niveau du
proxy. Le parcours de récupération applique ses propres quotas.

## Courriels d’activation et de récupération

Les demandes publiques valides affichent la même confirmation pour les
adresses éligibles, inactives, inconnues, ambiguës ou ayant épuisé leur
quota. La commande `traiter_demandes_recuperation` est planifiée au
démarrage puis toutes les 30 secondes. Une exécution encore active
occupe son créneau jusqu’à sa fin. Un verrou à côté de la base empêche
également le chevauchement avec un lancement manuel. Chaque exécution
traite jusqu’à 30 entrées, dans une file bornée à 250 demandes. Les entrées
expirent après 15 minutes. La base stocke temporairement la référence du
compte, l’empreinte de son état et le domaine du lien. Les demandes sans
destinataire éligible suivent le même enregistrement avec une référence
vide. La vérification du compte et la fabrication du jeton précèdent le
contact avec SMTP. La file ne contient aucun lien ni jeton.

Gunicorn, la purge des brouillons et des compteurs, et le traitement de
la file ont chacun leur processus. La purge reste planifiée toutes les
cinq minutes. Le délai SMTP de dix secondes limite les opérations sur
le socket. À l’arrêt du conteneur, le traitement termine le courriel en
cours avant de quitter. Le superviseur donne aux processus un délai
commun de 34 secondes avant de terminer ceux qui restent actifs.

L’envoi administratif d’un lien est immédiat, avec un quota par cible et
un quota par auteur communs à l’activation et à la réinitialisation. Les
autorisations, l’éligibilité et la réservation du quota sont vérifiées
dans la transaction. L’envoi a lieu après sa fermeture. Un échec ou un arrêt
durant l’envoi consomme le quota et ne produit aucune relance automatique.
Le demandeur peut renouveler sa demande dans la limite de son quota.
Les journaux applicatifs d’erreur se limitent à un message et, s’il s’agit
d’un envoi administratif, à l’identifiant du profil.

Les trois parcours utilisent le générateur de jetons Django étendu à la
version de sécurité et au statut du compte. Un changement du mot de passe,
d’adresse, de statut ou une révocation invalide les liens déjà émis. Le
formulaire de confirmation vérifie le jeton dans sa transaction d’écriture.
Les liens utilisent l’origine configurée par `DISPO_DOMAIN` et
`DJANGO_HTTPS`, y compris pour les demandes déjà en file. Les journaux
Django et les journaux d’accès Gunicorn du conteneur masquent les chemins
de confirmation. Configurer le même masquage dans les journaux d’accès
du proxy. Le transport de courriel console est réservé aux données
fictives. Les copies de sauvegarde et de restauration sont vidées des
demandes en attente.

## Mot de passe défini par un administrateur

Depuis la fiche modifiable d’un agent, choisir **Définir un mot de passe**
et saisir deux fois le nouveau mot de passe. Les validateurs Django utilisent
le compte cible. L’option **Exiger le changement du mot de passe à la
prochaine connexion** est cochée à l’ouverture. L’enregistrement fonctionne
pour un premier mot de passe, pour un remplacement et pour un compte
désactivé. Le statut, les droits et les données opérationnelles sont
conservés. Si un changement est déjà exigé, seul le parcours personnel
peut lever l’obligation. Les restrictions de gestion des comptes s’appliquent, y compris
l’interdiction d’auto-administration et la protection des comptes privilégiés.
[Autorisations](AUTORISATIONS.md)

Le formulaire est lié à l’état du compte et à son auteur pour 30 minutes.
Une modification concurrente pertinente impose de recharger la fiche.
La définition journalise l’auteur, la cible, la date et l’option retenue.
La même transaction révoque les sessions, les jetons et les confirmations
métier de la cible. Choisir un canal de transmission sûr pour communiquer
un mot de passe temporaire.

Les formulaires de confirmation d’un changement de droits tiennent
compte de l’état de sécurité de l’auteur et du compte cible.

Lorsqu’un changement est exigé, les vues fonctionnelles, techniques et
JSON redirigent vers le formulaire personnel. Les parcours de changement,
de récupération et de déconnexion restent accessibles. Un changement
personnel valide choisit un mot de passe différent. Il conserve la session
courante et ses échéances, actualise sa version et révoque les autres
sessions ainsi que les anciens jetons. Une réinitialisation personnelle
avec un lien encore valide lève aussi l’obligation. Une révocation
survenue depuis l’ouverture du lien empêche sa confirmation.

## Sessions et révocation

La session ordinaire se termine à la fermeture du navigateur et le serveur
l’accepte au maximum 12 heures après connexion. Certains navigateurs
restaurent les cookies de session, auquel cas la limite serveur reste
applicable. La case **Rester connecté** est facultative, décochée par défaut,
et autorise un agent sans droit privilégié à conserver sa session jusqu’à
30 jours. Une activité ultérieure ne décale pas l’échéance. Les comptes
staff, superutilisateurs, membres d’un groupe ou détenteurs d’une permission
individuelle utilisent une session navigateur de 8 heures maximum. Une
session persistante est refusée si le compte devient privilégié. Les
connexions de Django Admin utilisent la politique navigateur.

Les cookies de session Django restent HttpOnly, SameSite=Lax et Secure
en HTTPS. Django renouvelle la clé de session à la connexion et à un
changement personnel de mot de passe. La version enregistrée à la
connexion est vérifiée à chaque requête. **Déconnecter toutes mes
sessions**, dans **Mon profil**, déclenche une révocation explicite
journalisée et ferme la session courante.

Les modifications effectives de statut via le service fonctionnel et
Django Admin révoquent les accès. Une désactivation suivie d’une
réactivation impose une nouvelle connexion. La gestion fonctionnelle des
droits et l’édition des droits, du statut ou de l’identité d’un utilisateur
dans Django Admin révoquent également ses accès. Les permissions de
groupe modifiées depuis la fiche du groupe sont relues aux requêtes
suivantes et les déclencheurs renouvellent la génération métier. Une
requête déjà autorisée peut se terminer. Une intervention directe en SQL
ou via le shell Django sur les utilisateurs doit appeler le service de
révocation dans la même transaction. Une indisponibilité de SQLite peut
retarder la suppression physique d’une session déjà refusée.

## Déploiement et déclencheurs SQLite

Appliquer les migrations jusqu’à 0023. Cette migration installe deux
déclencheurs SQLite pour la création d’un compte et la modification de son
identifiant. Ils bloquent une nouvelle
collision numérique, y compris depuis `createsuperuser`, et préservent
les comptes historiques. Si des comptes historiques sont en collision,
leur connexion Dispo reste disponible par e-mail unique.

L’indicateur ajouté en 0022 est désactivé pour
les comptes existants. Les mots de passe restent utilisables. Les sessions
antérieures à cette évolution exigent une reconnexion pour établir une
échéance absolue. Les liens existants restent utilisables jusqu’à leur
expiration ou leur révocation habituelle. Un retour à 0021 perd l’état
de changement obligatoire ainsi que les compteurs et la file d’attente.

La migration 0020 ajoute une génération aléatoire aux confirmations
métier. Ses sept déclencheurs réagissent aux changements effectifs de
statut, de privilèges, de mot de passe et aux ajouts et retraits des
groupes ou permissions. Ils font expirer les temporaires d’import.
La matrice contrôle également cette génération. L’éditeur SQLite retire
et recrée les déclencheurs dans la même transaction lorsqu’une table
concernée est reconstruite. Le contrôle Django de la base compare leurs
définitions à celles attendues. Après une maintenance SQL qui désactive
les protections, renouveler les générations de confirmation avant de
rouvrir les parcours concernés.

## Recette humaine

Utiliser une base jetable, trois comptes ordinaires fictifs dont un compte
sans mot de passe et un compte désactivé, un compte délégué et un
superutilisateur technique. Prévoir une boîte de test ou le transport
console sur cet environnement de recette.

Pour une recette locale séparée, lancer l’image sur un port de boucle
locale dédié et créer le superutilisateur dans ce conteneur.

```sh
docker run --rm --name dispo-recette-mission-03 \
    --tmpfs /data:rw,mode=1777 -p 127.0.0.1:18003:8000 \
    -e DISPO_DOMAIN=localhost:18003 -e DJANGO_HTTPS=False \
    -e DJANGO_SECRET_KEY=cle-fictive-recette-isolee-mission-03 \
    -e EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend \
    dispo-local-web:mission-03
docker exec -it dispo-recette-mission-03 python manage.py createsuperuser
```

Ouvrir `http://localhost:18003` et créer les agents fictifs depuis la
gestion des agents. Arrêter le conteneur de recette isolé après les essais.

1. En thème clair puis sombre, sur ordinateur et smartphone, utiliser
   **Tab** pour parcourir le formulaire. Tester le matricule avec tous
   ses zéros, avec une partie d’entre eux et sans eux. Tester aussi
   l’adresse avec une casse différente et un identifiant historique.
   Vérifier les libellés, le collage et les gestionnaires de mots de passe.
2. Alterner les variantes du matricule et l’e-mail lors de cinq échecs.
   Vérifier le refus du mot de passe correct pendant la fenêtre, puis
   la connexion après l’échéance. Avec des seuils de recette réduits, vérifier le quota
   commun sur plusieurs agents partageant une adresse.
3. Derrière le proxy de recette, vérifier deux IP sources distinctes,
   dont une IPv6 si disponible. Contrôler qu’un en-tête transmis par un
   client direct ou par le premier proxy exposé ne change pas le compteur.
   Vérifier HTTPS, les cookies Secure et l’indisponibilité publique de
   Gunicorn.
4. Demander un lien pour l’adresse d’un agent actif, une adresse
   inconnue et un compte inactif. Vérifier le même écran de confirmation,
   puis la livraison au seul destinataire éligible au prochain passage
   du traitement. Vérifier l’origine du lien. Répéter pour vérifier les
   quotas et simuler un échec SMTP tout en consultant Dispo.
5. Depuis le compte autorisé, définir le premier mot de passe avec
   l’option cochée. Se connecter en tant qu’agent, tenter d’ouvrir une
   URL du planning et une page technique, puis tester un mot de passe
   nouveau identique à l’ancien et un changement valide. Vérifier
   la conservation de la session courante. Tester aussi une réinitialisation
   personnelle depuis un lien récent.
6. Remplacer le mot de passe d’un compte actif avec l’option décochée.
   Vérifier la révocation d’une session ouverte et d’un ancien lien.
   Vérifier que la définition fonctionne pour le compte désactivé et
   qu’il ne se connecte qu’après réactivation. Depuis les comptes
   délégué et administrateur fonctionnel, vérifier les refus sur
   les cibles protégées.
7. Ouvrir deux navigateurs. Comparer la durée des cookies avec et sans
   **Rester connecté**, puis essayer **Déconnecter toutes mes sessions**.
   Vérifier que les deux sessions se ferment et que l’opération apparaît
   au journal. Refaire le contrôle après désactivation puis réactivation
   d’un compte technique dans Django Admin.
8. Préparer un brouillon d’import et une modification collective avec
   un compte de test autorisé. Changer son mot de passe ou révoquer les
   accès. Vérifier que l’ancienne confirmation est refusée et qu’un
   nouveau brouillon peut être confirmé après reconnexion.

La recette derrière un vrai proxy, la livraison SMTP réelle et la vérification
sur appareil tactile complètent la validation automatisée. Le test historique
`TestsAffichageDiagnostics` de couverture reste suspendu.

Mission réalisée avec la collaboration de ChatGPT (OpenAI) et Codex.

## Changement demandé de matricule ou d’adresse e-mail

Les demandes réutilisent les validations de matricule et d’adresse au dépôt
et à l’acceptation. Le matricule exact est conservé. Pour l’adresse e-mail,
la preuve de possession précède la décision administrative. Le parcours
emploie un code aléatoire dédié, dont seule l’empreinte à clé est en base.
Il est lié à la demande, au titulaire et à l’adresse proposée. Les quotas
de courriel par adresse et IP et un quota par compte limitent les envois.
Les régénérations, l’expiration, les changements de contexte de sécurité
et la fermeture d’une demande rendent les anciens codes inutilisables.
Le lien utilise `DISPO_ORIGINE` et le code est saisi dans un POST protégé
par CSRF.

Un changement effectif de matricule ou d’e-mail révoque les sessions, les
anciens liens de récupération et les confirmations liées à la version de
sécurité ou aux anciennes valeurs du compte. L’adresse officielle précédente
reste utilisable jusqu’au commit d’acceptation. Les demandes et journaux
appliquent les protections décrites dans le guide du profil.
[Profil et demandes](PROFIL_PERSONNEL.md)
