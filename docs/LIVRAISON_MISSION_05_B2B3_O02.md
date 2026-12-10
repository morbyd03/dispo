# Mission 05 · Correctif de sécurité des comptes B2B3-O02

Clôture définitive validée le 10 décembre 2026 par le responsable et
ChatGPT. Le point de départ est le commit
`a4835d506e5c671db6c560ba1bba45ca1603b16d`, sur
`fonctionnalite/profils-agents`. Le correctif attend l’autorisation du
commit indépendant qui précède B4. [Observation initiale](LIVRAISON_MISSION_05_B2_B3.md#observation-b2b3-o02)

## Décisions et effets

| Arbitrage | Comportement livré |
| --- | --- |
| S01 · Activation | Le lien d’activation personnelle reste le parcours à privilégier. Les mots de passe utilisables définis pour autrui par l’interface fonctionnelle ou Django Admin sont provisoires et leur remplacement est requis. La confirmation impose cette règle côté serveur, y compris si un ancien brouillon contient l’ancienne option. |
| S02 · Habilitations et secret | Le gain ou la perte de droits effectifs révoque les sessions, quelle que soit la source du droit. Modifier uniquement la provenance laisse la session valide. Un mot de passe personnel permet une reconnexion ordinaire. Le gain sensible et la réactivation sensible continuent de protéger les anciens secrets administrés encore utilisables. Les deux formulaires personnels refusent le même secret lorsque l’un des deux indicateurs est actif. Le journal enregistre séparément, pour chaque titulaire concerné, la révocation due aux habilitations et le renouvellement éventuellement requis. |
| S03 · Sessions | Avec les valeurs par défaut, le plafond des sessions navigateur est de 12 h. Les administrateurs Dispo et les agents qui détiennent des droits sensibles ont accès à « Rester connecté », comme les autres comptes opérationnels. Cette option fixe une échéance glissante de 30 jours d’inactivité, sans plafond absolu. Le superutilisateur technique Django conserve une session navigateur avec un plafond de 8 h. |
| S04 · Tentatives répétées | Les défauts passent à 10 échecs par compte, 100 par source, une fenêtre de 15 minutes et un blocage de 5 minutes. Les variantes d’identifiant partagent le même compteur. À son échéance, un compteur n’intervient plus dans la décision, même si sa ligne reste présente jusqu’à la purge ou au prochain enregistrement. |
| S05 · Existant et récupération | Les obligations et marqueurs historiques sont conservés sans remise à zéro collective. La réparation technique par mot de passe reste provisoire. En mode e-mail, la commande rend le secret inutilisable et conserve le marqueur qui autorise la demande publique de récupération. Le titulaire efface les indicateurs par son parcours personnel. |

Les contrôles de session et d’habilitation restent côté serveur. Les
sessions, les liens de récupération et les confirmations métier suivent
leurs mécanismes existants d’invalidation. Après une révocation, une
session présentée est refusée dès sa requête suivante. Une requête déjà
autorisée peut se terminer.

## Renouvellement d’une session persistante

Le serveur prolonge l’échéance lors d’une navigation authentifiée GET ou
POST qui aboutit, identifiée par le mode de navigation du navigateur.
Une demande HTML sert de repli pour les navigateurs sans Fetch Metadata.
Les préchargements et appels de fond sont exclus. L’échéance est conservée
à la seconde dans les structures existantes. Une nouvelle navigation dans
la même seconde ne décale pas cette échéance. Un renouvellement périodique
avec une fenêtre de regroupement aurait réduit la précision de l’expiration
après 30 jours d’inactivité. Les écritures de session se limitent ici aux
navigations qui font réellement avancer l’échéance.

Les interactions qui utilisent exclusivement Fetch ne prolongent pas la
session par elles-mêmes. Lors des chantiers des calendriers dynamiques
et de la PWA, vérifier que les interactions réelles de l’utilisateur
prolongent la session et que les rafraîchissements automatiques laissent
l’échéance intacte.
La recette sur application installée, y compris le stockage des cookies
sur Android et iOS, relève du chantier PWA.

## Comptes existants et exploitation

Les sessions navigateur déjà ouvertes conservent leur échéance initiale.
Une session persistante existante suit la nouvelle règle à sa première
navigation admissible si elle est encore valide. Les durées et seuils
personnalisés dans la configuration de l’instance priment sur les valeurs
par défaut. La recette indépendante a confirmé les réglages effectifs
présentés ci-dessous.

Les secrets restent stockés via Django. Les deux indicateurs de sécurité
et la version de session suffisent à la transition. Les marqueurs
historiques incertains restent en place. Le correctif ne requiert aucune
migration. Les fonctionnalités 2FA, passkeys, inventaire avancé des
appareils et nouvelles politiques de sécurité sont prévues après la v0.2.

## Fichiers et vérifications

- Parcours et sécurité des comptes · formulaires et vues d’habilitation,
  administration technique, services de comptes et de droits, middleware
  de session, paramètres de connexion et journal.
- Présentation · connexion, définition du provisoire et aperçu des
  habilitations. « Mon profil » dispose aussi des liens manquants vers le
  planning pour les titulaires des droits de disponibilités. Le test O02
  a révélé cette omission lors de la reconnexion.
- Tests · connexions, authentification Django Admin, habilitations,
  matrices et statut des agents. Les assertions historiques sur le provisoire
  facultatif et le journal ont été adaptées aux règles S01 et S02.
- Documentation · sécurité des comptes, autorisations, configuration,
  profil personnel, feuille de route et passation.

La recette automatisée sur bases isolées utilise l’image expérimentale diSPo avec Python 3.14.11,
Django 5.2.19 et SQLite 3.46.1. Les sources sont transférées dans un
conteneur temporaire sans réseau et sans volume de données de l’instance.
Le même conteneur collecte les fichiers statiques, exécute les contrôles
Django puis les deux suites, dont celle avec
`--settings=config.settings_concurrence`.

| Contrôle | Résultat |
| --- | --- |
| Django standard | 1 088 recensés, 1 051 réussis, 37 ignorés, aucun échec, 73,656 s. |
| Django sur fichier SQLite | 1 088 recensés, 1 087 réussis, 1 ignoré, aucun échec, 95,946 s. |
| JavaScript | 31 réussis, aucun échec ni ignoré, 81,163 ms. Node 22.23.4, lecture limitée à une copie des sources et des tests. |
| `collectstatic`, `check`, `makemigrations --check --dry-run` | 180 fichiers collectés et 540 post-traités, contrôle Django conforme, aucune migration manquante. |

La recette automatisée vérifie les échéances de session et de blocage
avec une horloge simulée.

## Préparation et recette indépendantes du 10 décembre 2026

La sauvegarde avant O02 se trouve dans
`<sauvegardes-locales>/avant-b2b3-o02-<horodatage>`.
La base SQLite de 584 Kio, l’archive des photos et le manifeste SHA256 ont
été vérifiés.

L’image `dispo-local-web:mission-05-b2b3-o02`, identifiée par
`sha256:8ddb7e882e41d664b20861113c0fb22525604a537234b4a16846c8ca04f0d8e4`,
a été activée en recette locale le 10 décembre 2026 à 10:48:57.
Le contrôle a relevé HTTP 302, Gunicorn opérationnel et un contrôle Django
conforme. L’intégrité SQLite et les clés étrangères sont conformes.
La base compte 53 migrations appliquées et O02 ne requiert aucune migration.

| Paramètre | Valeur effective |
| --- | ---: |
| `DISPO_CONNEXION_BLOCAGE` | 300 s |
| `DISPO_CONNEXION_FENETRE` | 900 s |
| `DISPO_CONNEXION_SEUIL_COMPTE` | 10 |
| `DISPO_CONNEXION_SEUIL_IP` | 100 |
| `DISPO_SESSION_NAVIGATEUR` | 43 200 s |
| `DISPO_SESSION_PERSISTANTE` | 2 592 000 s |
| `DISPO_SESSION_PRIVILEGIEE` | 28 800 s |

Les sept paramètres correspondent aux arbitrages validés.
`SESSION_COOKIE_SECURE` est désactivé en recette locale HTTP.
Vérifier son activation lors de la mise en service HTTPS.

| Scénario de recette humaine | Résultat |
| --- | --- |
| H01 · Modification des habilitations et reconnexion avec le mot de passe personnel | Validé, aucun renouvellement imposé |
| H02 · Mot de passe provisoire et personnalisation obligatoire | Validé |
| H03 · Connexion persistante sur smartphone physique | Validé |
| H04 · Accès aux disponibilités d’autrui depuis les nouveaux liens | Validé |

Les quatre scénarios sont conformes, sans observation supplémentaire.
La recette de la PWA installée et l’envoi SMTP réel restent à réaliser
dans leurs chantiers respectifs. B4 est le prochain lot à réaliser,
après le commit indépendant d’O02 et l’autorisation d’ouvrir B4.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
