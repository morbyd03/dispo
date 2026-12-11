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
La modification des adresses des profils opérationnels suit le parcours
personnel vérifié décrit ci-dessous. Les imports conservent l’adresse
officielle des comptes existants.

## Limitations en base

Les connexions fonctionnelles et techniques partagent le compteur de chaque
compte. Les échecs via les variantes du matricule, l’e-mail ou l’identifiant
technique s’additionnent. Une réussite remet à zéro le compteur du compte.
Le compteur par source reste commun aux personnes partageant le même accès.
Les saisies inconnues ou ambiguës alimentent uniquement le compteur par
source. La fenêtre démarre au premier échec. Au seuil, le blocage démarre
pour la durée configurée. Les essais pendant le blocage conservent son
échéance. Par défaut, le seuil est de 10 échecs par compte et 100 par
source, la fenêtre dure 15 minutes et le blocage 5 minutes. À l’échéance
du blocage, le compteur expiré est ignoré même si la purge n’est pas encore
passée. Un nouvel échec ouvre une fenêtre neuve pour ce compteur. Un autre
compteur encore bloqué, notamment celui de la source, continue à s’appliquer.
Le message public reste générique. [Paramètres de configuration](CONFIGURATION.md)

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

L’envoi administratif d’un lien suit un aperçu confirmé avec un quota par cible et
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

Privilégier l’activation personnelle par lien si le titulaire accède à son
adresse officielle. Depuis la fiche modifiable d’un agent, choisir
**Définir un mot de passe** et saisir deux fois le mot de passe provisoire.
Les validateurs Django utilisent le compte cible. Tout secret défini par
un tiers doit être remplacé par le titulaire à sa prochaine connexion.
L’enregistrement fonctionne
pour un premier mot de passe, pour un remplacement et pour un compte
désactivé. Le statut, les droits et les données opérationnelles sont
conservés. Si un changement est déjà exigé, seul le parcours personnel
peut lever l’obligation. Les restrictions de gestion des comptes s’appliquent, y compris
l’interdiction d’auto-administration et la protection des comptes privilégiés.
[Autorisations](AUTORISATIONS.md)

L’aperçu est lié à l’état du compte et à son auteur pour 30 minutes. Il
garde côté serveur l’empreinte salée produite par le programme de hachage
Django. Il distingue la révocation, la reconnexion et le remplacement
obligatoire du secret provisoire.
La confirmation consomme le brouillon. Une modification concurrente
pertinente impose une nouvelle préparation.
La définition journalise l’auteur, la cible, la date et ses effets.
La même transaction révoque les sessions, les jetons et les confirmations
métier de la cible. Choisir un canal de transmission sûr pour communiquer
un mot de passe temporaire.

Les formulaires de confirmation d’un changement de droits tiennent
compte de l’état de sécurité de l’auteur et du compte cible.

Lorsqu’un changement est exigé, les vues fonctionnelles, techniques et
JSON redirigent vers le formulaire personnel. Les parcours de changement,
de récupération et de déconnexion restent accessibles. Un changement
personnel valide choisit un mot de passe différent si le secret est marqué
comme administré ou si son remplacement est exigé. Il conserve la session
courante et ses échéances, actualise sa version et révoque les autres
sessions ainsi que les anciens jetons. Une réinitialisation personnelle
avec un lien encore valide lève aussi l’obligation. Une révocation
survenue depuis l’ouverture du lien empêche sa confirmation.

## Sessions et révocation

La session ordinaire se termine à la fermeture du navigateur et le serveur
l’accepte au maximum 12 heures après connexion. Certains navigateurs
restaurent les cookies de session, auquel cas la limite serveur reste
applicable. La case **Rester connecté** est facultative et décochée par
défaut. Elle permet aux comptes opérationnels, y compris les administrateurs
Dispo et les agents qui détiennent des droits sensibles, de rester connectés
jusqu’à 30 jours d’inactivité. Les navigations authentifiées renouvellent
l’échéance du cookie et de la session, sans plafond absolu. Seuls les
superutilisateurs techniques Django utilisent une session navigateur de
8 heures maximum et restent exclus de l’option persistante.

Une navigation principale du navigateur, y compris une soumission de
formulaire, constitue une activité. Pour les navigateurs sans Fetch
Metadata, la détection repose sur une demande HTML hors XMLHttpRequest
et préchargement. Le raccordement du brouillon hebdomadaire accepte aussi
les requêtes de même origine marquées `X-Dispo-Activite: utilisateur`
lorsqu’elles aboutissent. Les appels JSON automatiques, les
préchargements et les sous-ressources laissent l’échéance intacte.
Une activité admissible écrit uniquement si l’échéance avance.
[Contrat HTTP C5.2-A](LIVRAISON_MISSION_05_C5_2_A.md)

Pour la future PWA, utiliser des requêtes dédiées, sans navigation de
document, pour les interrogations périodiques et le travail en arrière-plan.
Vérifier sur Android et iOS la réouverture après inactivité, la reconnexion
après révocation et l’ouverture depuis une notification.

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
dans Django Admin révoquent également ses accès. L’interface d’habilitations
compare les droits effectifs avant et après pour chaque titulaire. Une perte
ou un gain effectif révoque ses accès. Les protections SQLite renouvellent
aussi les générations des confirmations métier concernées. Une
requête déjà autorisée peut se terminer. Une intervention directe en SQL
ou via le shell Django sur les utilisateurs doit appeler le service de
révocation dans la même transaction. Une indisponibilité de SQLite peut
retarder la suppression physique d’une session déjà refusée.

## Déploiement et déclencheurs SQLite

Appliquer les migrations jusqu’à 0028. La migration 0023 installe deux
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
5. Depuis le compte autorisé, définir le premier mot de passe provisoire.
   Se connecter en tant qu’agent, tenter d’ouvrir une
   URL du planning et une page technique, puis tester un mot de passe
   nouveau identique à l’ancien et un changement valide. Vérifier
   la conservation de la session courante. Tester aussi une réinitialisation
   personnelle depuis un lien récent.
6. Définir un mot de passe provisoire pour un compte actif.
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

## Changement autonome d’adresse e-mail

Dans **Mon profil → Compte et sécurité**, ouvrir **Adresse e-mail**,
puis saisir la nouvelle adresse et le mot de passe actuel. Le même parcours s’applique
aux agents et aux administrateurs Dispo qui possèdent un profil opérationnel.
Le contrôle du mot de passe précède la validation de l’adresse proposée.
Le code à usage unique est envoyé à la nouvelle adresse et saisi dans un
formulaire authentifié de la rubrique, protégé par CSRF. Le lien du
courriel ouvre cette même étape. L’accès à l’ancienne boîte ne fait
pas partie du parcours.

L’autorisation expire 30 minutes après sa préparation. Un renvoi remplace
le code, dans la fenêtre initiale. En cas d’expiration, recommencer depuis
le profil et confirmer de nouveau son mot de passe. Les quotas d’envoi
existants couvrent le compte, le destinataire et l’IP. Les tentatives de
mot de passe et de code sont limitées par compte, séparément, selon les
paramètres de durée et de seuil de connexion.

Le code est lié au titulaire, à la nouvelle adresse et à l’état de son
compte lors de la saisie du mot de passe. L’application recontrôle
l’unicité normalisée et cet état au moment de la vérification. La nouvelle
adresse devient officielle dans la transaction qui consomme le code,
inscrit l’événement au journal et révoque les sessions, les liens de
récupération et les confirmations obsolètes. Le titulaire se reconnecte.
Le courriel à l’ancienne adresse est envoyé après validation en base.
Un échec d’envoi laisse l’adresse vérifiée en vigueur.

La migration 0028 clôt les anciennes demandes d’adresse encore ouvertes,
efface leurs preuves et affiche dans **Mes demandes** le motif et la
marche à suivre. L’historique des demandes déjà traitées est conservé.
L’agent qui souhaite changer son matricule dépose une demande soumise à
décision administrative s’il ne dispose pas de l’habilitation de
modification directe. L’application du changement révoque les accès.
[Profil et demandes](PROFIL_PERSONNEL.md)

## Protection des moyens d’authentification

Un compte ordinaire, y compris un agent qui possède uniquement des droits
de consultation, peut recevoir un mot de passe défini par un responsable
habilité. La protection des moyens d’authentification s’applique aux
comptes techniques, administrateurs Dispo et titulaires d’habilitations
effectives sensibles. Elle tient compte des droits que retrouverait un
compte inactif à sa réactivation. Après la perte de ses derniers droits
sensibles, le compte relève de nouveau de la politique ordinaire.

La modification des droits effectifs révoque les sessions. Le titulaire
qui utilise un mot de passe personnel se reconnecte avec ce mot de passe.
Pour les anciens comptes dont le secret administré est encore utilisable,
un gain sensible ou une réactivation sensible exige son remplacement.
Le changement personnel et la récupération personnelle par lien lèvent
l’obligation et effacent l’indicateur de définition administrative après
choix d’un secret différent. Le mode de réparation par e-mail conserve
le marqueur pour permettre la récupération publique du compte dont le
mot de passe est devenu inutilisable.

L’administration fonctionnelle repose sur des personnes de confiance. Un
administrateur malveillant pourrait retirer les droits d’un compte, définir
son mot de passe, lui rendre des droits et changer ce mot de passe à la
place du titulaire. Le changement obligatoire ne prouve pas l’identité
de la personne qui l’effectue. Les changements de droits et les définitions
administratives restent attribués à leur auteur dans le journal.

Les définitions administratives historiques figurant dans le journal
alimentent l’indicateur lors du passage à 0028. Un ancien changement personnel
n’était pas journalisé. Ces comptes peuvent donc recevoir une demande de
changement supplémentaire à l’occasion d’un nouveau droit sensible ou
d’une réactivation sensible.

### Récupération technique exceptionnelle

L’opérateur vérifie l’identité du titulaire et le compte visé hors
application avant d’exécuter la commande sur l’instance autorisée. Il
s’authentifie avec un superutilisateur technique actif dans un terminal
interactif. La commande exige l’identifiant exact du compte opérationnel
et la confirmation de l’opération.

Pour rétablir la récupération par courriel lorsque la messagerie est
disponible, vérifier hors application la nouvelle adresse officielle et
utiliser le mode par défaut.

```sh
python manage.py reparer_compte_dispo --auteur operateur-technique --compte 00123 --mode email
```

La commande enregistre l’adresse vérifiée, rend l’ancien mot de passe
inutilisable et révoque les accès. Le titulaire demande ensuite son lien
depuis la page de connexion.

Si la messagerie est indisponible ou inaccessible au titulaire, utiliser
le mode mot de passe provisoire.

```sh
python manage.py reparer_compte_dispo --auteur operateur-technique --compte 00123 --mode mot-de-passe
```

Saisir et confirmer le mot de passe provisoire dans les invites masquées.
Les validateurs Django s’appliquent. Transmettre le mot de passe au
titulaire par un canal sûr après la vérification de son identité. Le
titulaire se connecte et choisit immédiatement un autre mot de passe.
Ce mode fonctionne sans SMTP et conserve l’adresse officielle, le statut,
les habilitations et les données métier. Pour un compte inactif, une
réactivation séparée par une personne autorisée est nécessaire avant
connexion, quel que soit le mode.

Les deux opérations révoquent les accès et journalisent le mode, l’auteur
et la cible dans la transaction. La saisie de mots de passe passe
exclusivement par les invites masquées. Django Admin conserve ses
protections sur les comptes opérationnels.

Si l’installation ne dispose plus d’un administrateur fonctionnel accessible,
un superutilisateur technique actif peut attribuer le statut Dispo à un
profil opérationnel depuis **Habilitations**. Si l’accès technique lui-même
est perdu, restaurer cet accès par la procédure d’exploitation Django puis
effectuer l’attribution depuis l’interface.
