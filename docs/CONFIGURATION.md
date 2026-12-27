# Configuration de Dispo

La configuration est centralisée dans le fichier .env.

Le fichier .env.example fournit un modèle à compléter.

Après une modification du fichier .env :

    docker compose up -d --force-recreate

## Réseau

| Variable | Description |
|---|---|
| DISPO_DOMAIN | Hôte public des liens de compte, avec port facultatif, sans protocole ni chemin |
| DISPO_PORT | Port HTTP local sur la machine hôte |
| DJANGO_ALLOWED_HOSTS | Domaines autorisés, séparés par des virgules |
| DJANGO_CSRF_TRUSTED_ORIGINS | Origines CSRF autorisées avec protocole |

## Serveur HTTP

L’image Docker lance Gunicorn 23 avec un worker, la classe `gthread` et
quatre threads. Le timeout Gunicorn reste à 30 secondes et le délai HTTP
keep-alive par défaut est de deux secondes. Le timeout supervise
l’activité du worker. Un thread occupé à lire une requête HTTP incomplète
peut rester en attente pendant que le worker répond aux autres clients.

Les quatre threads peuvent être occupés simultanément. Pour une
installation publique, placer l’application derrière un reverse proxy de
confiance qui borne la lecture des requêtes et isoler le port Gunicorn.
Le superviseur fourni conserve son traitement des signaux, les purges,
le traitement des courriels et le filtrage des journaux.
[Configuration du reverse proxy](REVERSE_PROXY.md)

## Sécurité

| Variable | Description |
|---|---|
| DJANGO_SECRET_KEY | Clé secrète unique et obligatoire |
| DJANGO_DEBUG | Doit rester False en production |
| DJANGO_HTTPS | Active les protections liées à HTTPS |
| DJANGO_TRUST_PROXY | Autorise la confiance dans X-Forwarded-Proto |
| DJANGO_HSTS_SECONDS | Durée HSTS en secondes |
| DISPO_PROXYS_IP | Adresses ou réseaux CIDR IPv4/IPv6 des proxys autorisés à transmettre l’IP du client |

DJANGO_TRUST_PROXY ne doit être activé que derrière un
reverse proxy de confiance qui contrôle les en-têtes transmis.

Le serveur applicatif ne doit pas être directement
accessible depuis Internet.

Activer HSTS progressivement après validation du HTTPS.

HSTS pour les sous-domaines et HSTS Preload ne sont pas
activés par défaut.

### Connexions et sécurité des comptes

| Variable | Valeur initiale | Limite de configuration | Effet |
|---|---:|---:|---|
| DISPO_CONNEXION_SEUIL_COMPTE | 10 | 1 000 | Échecs par compte |
| DISPO_CONNEXION_SEUIL_IP | 100 | 10 000 | Échecs par source, avec marge pour une connexion partagée |
| DISPO_CONNEXION_FENETRE | 900 | 86 400 | Fenêtre des échecs, en secondes |
| DISPO_CONNEXION_BLOCAGE | 300 | 86 400 | Blocage à partir de l’échec au seuil, en secondes |
| DISPO_COURRIEL_SEUIL_DESTINATAIRE | 3 | 1 000 | Demandes publiques par adresse ou administratives par cible, compteurs séparés |
| DISPO_COURRIEL_SEUIL_IP | 30 | 10 000 | Demandes publiques par source |
| DISPO_COURRIEL_SEUIL_ADMIN | 100 | 10 000 | Envois administratifs par auteur, pour plusieurs agents |
| DISPO_COURRIEL_FENETRE | 900 | 86 400 | Fenêtre des demandes et envois, en secondes |
| DISPO_SESSION_NAVIGATEUR | 43 200 | 86 400 | Plafond absolu de la session navigateur, en secondes |
| DISPO_SESSION_PRIVILEGIEE | 28 800 | 86 400 | Plafond absolu du superutilisateur technique Django, en secondes |
| DISPO_SESSION_PERSISTANTE | 2 592 000 | 7 776 000 | Délai glissant d’inactivité de la session persistante, en secondes |

Les valeurs sont des entiers strictement positifs, vérifiés au démarrage.
La durée privilégiée doit être inférieure ou égale à la durée navigateur,
elle-même inférieure ou égale à la durée persistante. Les sessions en cours
conservent l’échéance fixée à leur ouverture. Les compteurs restent en base
en cas de redémarrage. Les changements de délais s’appliquent aux prochaines
fenêtres et aux prochains blocages.

`DISPO_PROXYS_IP` est vide par défaut. Les listes de confiance sont
séparées par des virgules. Les réseaux universels `0.0.0.0/0` et `::/0`
sont refusés. [Configuration du reverse proxy](REVERSE_PROXY.md)

## Messagerie

| Variable | Description |
|---|---|
| EMAIL_BACKEND | Moteur d'envoi des e-mails |
| EMAIL_HOST | Serveur SMTP |
| EMAIL_PORT | Port SMTP |
| EMAIL_HOST_USER | Identifiant SMTP |
| EMAIL_HOST_PASSWORD | Mot de passe SMTP |
| EMAIL_USE_TLS | Utilisation de STARTTLS |
| EMAIL_USE_SSL | Utilisation de TLS implicite |
| DEFAULT_FROM_EMAIL | Adresse d'expédition |
| SERVER_EMAIL | Adresse utilisée pour les messages serveur |

Ne pas activer simultanément EMAIL_USE_TLS et EMAIL_USE_SSL.

Les paramètres exacts dépendent du fournisseur SMTP.

Les liens d’activation et de récupération utilisent l’hôte `DISPO_DOMAIN`
et le protocole choisi par `DJANGO_HTTPS`. Si `DJANGO_ALLOWED_HOSTS` est
renseigné, sa liste doit autoriser cet hôte. Pour un accès local sur un port
non standard, renseigner l’hôte et le port visibles par le navigateur,
par exemple `DISPO_DOMAIN=localhost:18003`.

Le superviseur du conteneur planifie `traiter_demandes_recuperation` toutes
les 30 secondes et `purger_imports_temporaires` toutes les cinq minutes.
La limite d’attente SMTP reste de dix secondes. Si Gunicorn est lancé sans
le superviseur fourni, planifier séparément les deux commandes à ces
fréquences. [Sécurité des comptes](SECURITE_COMPTES.md)

## Personnalisation

| Variable | Description |
|---|---|
| DISPO_CENTRE | Nom du centre de secours, affiché sous « diSPo » et dans l'objet des courriels |
| DISPO_LOGO | Nom du fichier image personnalisé (logo du centre) |
| DISPO_NAME | **Obsolète** depuis C6.5 : encore accepté, sans effet. La graphie « diSPo » est fixe |
| TZ | Fuseau horaire |

## Logo personnalisé

Le logo du centre remplace l'emblème diSPo dans le menu, l'en-tête
mobile et la page de connexion. La mention « diSPo » reste affichée à
côté. Le favicon et les icônes restent toujours ceux de diSPo.

Placer une image PNG, JPEG ou WebP dans le dossier branding.
Format conseillé : fond transparent, au moins 256 px sur le petit côté,
proportions de 1:1 à 4:1. Au-delà de 3:2, le logo est traité comme
horizontal (une rangée entière dans le menu ; l'emblème diSPo le
remplace dans le menu réduit). Les proportions d'origine sont toujours
conservées. La transparence du logo est respectée dans les deux thèmes,
sans fond ajouté : fournir un logo lisible sur fond clair comme sur
fond sombre (arbitrage C6.7).

Exemple :

    branding/logo.png

Configurer :

    DISPO_LOGO=logo.png

Vérifier les permissions :

    chmod 755 branding
    chmod 644 branding/logo.png

Recréer le conteneur :

    docker compose up -d --force-recreate

Aucune reconstruction de l'image Docker n'est nécessaire.

Pour revenir à l'emblème diSPo :

    DISPO_LOGO=

Puis recréer le conteneur.

Les fichiers de personnalisation sont exclus du dépôt Git.

## Fuseau horaire

Le fuseau horaire par défaut est Europe/Paris.

## Environnement de préproduction

La variable suivante permet d'afficher un bandeau orange
sur les pages de l'application :

    DISPO_PREPRODUCTION=True

Par défaut, cette option est désactivée.

Le bandeau permet de distinguer visuellement une installation
de test d'une installation de production.

Cette option est uniquement visuelle. Elle ne protège pas
l'accès à l'application et n'empêche pas les envois d'e-mails.

Pour une préproduction, il est recommandé d'utiliser :

- Une base de données indépendante.
- Des comptes et des données fictifs.
- Une clé secrète distincte.
- Une protection supplémentaire du reverse proxy.
- Le backend email console de Django.

## Photos et vérification des adresses

Monter le volume persistant existant sous `/data`. Les photos sont écrites
par le compte de service dans `/data/photos-profils`. Le dossier est créé
au premier téléversement avec des droits privés. Pillow est verrouillé
pour le décodage, l’orientation et le réencodage. Le proxy doit accepter
un téléversement de 10 Mio plus l’enveloppe multipart et transférer les
lectures de photos authentifiées à Django. [Profil et photos](PROFIL_PERSONNEL.md)

La vérification de la nouvelle adresse utilise les paramètres de
messagerie, les quotas et l’origine de l’instance. En développement,
quand le backend console est configuré, les courriels fictifs de cette
vérification sont déposés dans `/data/courriels-verification-locaux`
avec un répertoire privé. Nettoyer ces fichiers fictifs après la recette.
Les essais automatisés utilisent la boîte en mémoire de Django.
