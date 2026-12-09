# Mission 05 · B2/B3 · Écritures et habilitations des disponibilités

Branche `fonctionnalite/profils-agents`, HEAD de départ et de livraison
`280d28111260b44bfd4f0433a69581e219aa6136`. Le moteur de calcul validé
en B1 reste la source des règles temporelles et métier. B2/B3 ajoute
l’autorisation, la préparation, la confirmation et la persistance des
opérations sur une installation. [Calculateur B1](LIVRAISON_MISSION_05_B1.md) ·
[Arbitrages A01 à A10](AUDIT_MISSION_05_A.md#décisions-de-clôture-a01-à-a10)

Le responsable a validé la clôture définitive de B2/B3. La livraison
documentée attend l’autorisation de commit.

## Contrats et atomicité

| Entrée interne | Contrat |
| --- | --- |
| `lire_disponibilites` | Auteur, bornes UTC et cible facultative, ou lecture collective. Les restrictions de date et de cible s’appliquent en amont et les portions traversantes sont bornées avant restitution. Une vue qui a déjà chargé son auteur et ses droits effectifs peut utiliser `lire_pour_auteur`. |
| `preparer_disponibilites` | Auteur, profil et commande. Relit les droits, la cible et les statuts. Renvoie un plan B1 et une preuve signée. Une commande de déclaration ou modification porte des bornes civiles sous forme `[date ISO, HH:mm, occurrence facultative]`. Les suppressions ponctuelles portent le PK et le jour affiché. Les copies portent les sources, ancres et substitutions. Les suppressions collectives portent des dates. |
| `confirmer_disponibilites` | Auteur et preuve. Résultat enregistré ou conflit contenant la commande et, s’il est calculable, un nouvel aperçu. Une nouvelle preuve correspond à une nouvelle intention et exige une confirmation. Un incident SQLite renvoie un état incertain qui permet de rejouer la même preuve. |
| Service de réactivation | Confirme la transition du compte et le choix explicite prévu par A04. Le retrait des disponibilités passe par le calculateur B1 et le même chemin d’écriture du delta. L’identifiant de la confirmation de réactivation identifie aussi le reçu du retrait. |

Le service charge les lignes intersectant l’enveloppe des jours et des bornes
utiles, puis remet au calculateur les lignes entières pour préserver les
extérieurs. Les lignes brutes du plan B1 restent internes. Les aperçus
présentés à un gestionnaire sans droit historique masquent les portions
d’autrui antérieures au début de la journée courante, y compris les portions
intactes d’un créneau multijour. Les lectures collectives existantes utilisent
une fenêtre hebdomadaire. Le calendrier personnel charge encore son historique
autorisé pour FullCalendar. Le service interne permet de borner cette lecture,
à raccorder au calendrier C. Le plafond technique proposé pour un plan
collectif est de 1 500 jours cibles ou supprimés par opération, indépendamment
de leur date. Le formulaire de copie transitoire conserve sa limite de 100
dates. Une enveloppe de dates très dispersées peut charger des lignes
intermédiaires. Le coût réel des grands volumes relève de la mesure B4/E.

SQLite utilise `transaction_mode=IMMEDIATE` et le délai existant de 20 s.
L’instant de confirmation est pris dans la transaction. L’application enlève
les anciennes lignes qui disparaissent, réduit les fragments conservés,
puis déplace ou étend les autres lignes avant insertion des créations.
Cette séquence conserve les PK prévus par B1 et respecte le contrôle SQL
à chaque instruction. Les créations, mises à jour et suppressions sont
atomiques avec le journal et le reçu. Les plans sans effet conservent
l’état et produisent seulement un reçu. [Service applicatif](../app/planning/services/ecritures_disponibilites.py)

## Concurrence et rejeu

La preuve signée lie l’auteur, la cible, la commande, un UUID unique,
l’époque de la base, l’instant de référence initial, le curseur du journal,
les versions du catalogue utile et l’état de sécurité des comptes et droits.
Elle est valable **20 minutes** pour la première application. Ce délai borne
le nombre d’événements à relire et laisse le temps de vérifier un aperçu
collectif. La préparation, comme la confirmation, utilise une transaction
courte pour prendre un instantané cohérent.

Au moment de la confirmation, le service reconstitue d’abord la projection
dans le référentiel temporel initial. Il compare le contenu et les bords
utiles, puis cherche les intersections avec les mutations successives du
journal depuis le curseur. Ce second contrôle détecte un changement suivi
d’un retour aux mêmes valeurs. La portée comprend les jours sources et
cibles vides. Une scission disjointe peut changer un PK sans changer
le fragment d’origine. Lorsque les bornes et le statut du fragment observé
correspondent toujours, le service retrouve la portion. Le calcul à
l’instant serveur courant applique ensuite le nouveau seuil de passé sans
attribuer à la concurrence le seul passage du temps.

Le journal conserve les anciens et nouveaux fragments utiles, les
intervalles modifiés et les frontières ajoutées ou retirées. La frontière
de référence B1-O01 est distinguée dans le détail. Le contrôle utilise les
intervalles réellement changés et les frontières intérieures à la portée.
Une ligne scindée pour préserver son passé ne déclare pas toute la ligne
comme changée. La catégorie **Disponibilités** appartient au journal central.
Le droit de journal est vérifié lors de sa consultation. Les détails des
mutations d’autrui requièrent aussi le droit historique.

Le reçu durable est identifié par UUID et rattache la commande normalisée à
son auteur et à son profil cible. Un rejeu identique restitue le résultat
appliqué, même après expiration de la preuve, sous réserve de droits encore
valables. Une réutilisation incompatible est refusée. Les reçus réussis de
v0.2 sont conservés sans purge. Lors d’une restauration, le script change
l’époque uniquement sur la copie de travail. Un reçu présent dans la
sauvegarde reste consultable après restauration. Une preuve ouverte ou
un reçu absent qui aurait pu être produit après la sauvegarde exige de
vérifier le résultat avant une nouvelle intention. Les anciennes preuves
ne peuvent pas déclencher une nouvelle écriture sur la base restaurée.

Le parcours transitoire répond en HTTP 409 lorsqu’une autre confirmation
est nécessaire. Il répond en HTTP 503 si le résultat reste incertain, avec
un bouton qui renvoie la preuve initiale. Un refus d’accès renvoie HTTP 403.

## Intégrité et reprise

`0035_ecritures_disponibilites` est additive. Elle préserve les instants,
PK, comptes, profils, référentiels et journaux. Elle contrôle les durées
et chevauchements avant d’installer les protections. Une anomalie empêche
la migration et demande un inventaire de la copie. Le schéma impose les
FK et la durée positive déjà présentes, et ajoute l’index
`dispo_profil_debut_idx` sur profil et début. Les déclencheurs SQLite
`dispo_integrite_insert` et `dispo_integrite_update` refusent le
chevauchement pour un même profil. La contiguïté est autorisée. Ces
déclencheurs enregistrent aussi l’usage durable du statut en cas de
création ou changement effectif. L’éditeur restaure les déclencheurs
pendant la reconstruction des tables concernées.

La migration marque les statuts actuellement référencés comme utilisés.
Pour un statut hérité sans référence, l’usage historique est indéterminé.
Les nouveaux statuts partent d’une absence d’usage établie. La suppression
définitive n’est possible que dans ce dernier état, en l’absence de FK.
L’archivage conserve les usages, la mobilisabilité et les références.
L’interface emploie le terme **ordre**. Le champ `priorite` reste en
base comme ordre d’affichage pour préserver le format existant.
[Migration](../app/planning/migrations/0035_ecritures_disponibilites.py) ·
[Déclencheurs](../app/planning/migrations/_declencheurs_disponibilites_0035.py) ·
[Statuts](STATUTS_DISPONIBILITE.md)

La sauvegarde pré-D 0034, dont les empreintes des fichiers correspondent
au manifeste, a été extraite dans un conteneur temporaire et copiée sur
son `/data` mémoire. La migration 0035 y a conservé les cinq
disponibilités. `integrity_check` renvoie `ok`, `foreign_key_check`
est vide et les deux déclencheurs sont présents. Les suites utilisent
également une base neuve. Ces vérifications n’échantillonnent pas la base
de référence sexies E. Avant une éventuelle activation, obtenir une
sauvegarde actuelle vérifiée par la [procédure du dépôt](SAUVEGARDES.md),
refaire l’inventaire et répéter la migration sur une copie isolée. Toute
reconstruction destructive demanderait un accord distinct.

## Droits et parcours

Les deux droits sont sensibles et indépendants. Ils s’attribuent
directement ou via un profil d’habilitation actif et sont visibles dans
les matrices et la provenance. Ils sont exclus des droits reçus
automatiquement par le groupe Administrateurs Dispo et du rôle de
superutilisateur technique. Un administrateur Dispo opérationnel peut
recevoir une délégation explicite par le mécanisme existant. Un délégué
actif sans profil peut gérer ou consulter ses cibles autorisées. Le
superutilisateur technique garde les parcours techniques préexistants.
Les profils d’utilisateurs techniques ne sont pas des cibles.

L’agent actif gère son futur et consulte son propre historique. Il lit le
collectif futur et l’intégralité de la journée courante. La gestion d’autrui
n’autorise pas à lire les journées passées d’un autre agent. Un titulaire du
droit historique peut consulter l’historique d’un compte désactivé depuis sa
fiche. Celle-ci se limite au compte désactivé et au lien d’historique si
l’auteur ne dispose pas des autres droits de fiche. Les agents désactivés
sont écartés du sélecteur courant et des lectures opérationnelles futures.

La confirmation de désactivation indique le nombre de déclarations futures
et préserve ces déclarations. À la réactivation, les choix **Conserver**
et **Supprimer** apparaissent sans présélection s’il reste du futur. La
suppression requiert la gestion des disponibilités d’autrui. La confirmation
recalcule le futur, y compris la queue des créneaux en cours. Un effacement
effectif produit une entrée de disponibilité distincte de l’entrée de
réactivation. La mise à jour du compte, la révocation des sessions, les
disponibilités, les journaux et le reçu du retrait sont transactionnels.
[Autorisations](AUTORISATIONS.md)

| Point d’entrée existant | Raccordement transitoire |
| --- | --- |
| Calendrier personnel | Le calendrier existant ouvre les formulaires dédiés. Il conserve son moteur de rendu. Le planning collectif propose le sélecteur d’agents actifs aux délégués de gestion. |
| Ajouter, modifier, supprimer | Les formulaires préparent un plan signé et la page de confirmation l’applique. Le fragment courant est borné au jour choisi et au futur. Les anciennes soumissions sans preuve n’écrivent rien. |
| Copier une journée | Le parcours autonome réutilise le sélecteur existant et demande les substitutions nécessaires avant confirmation. Il présente l’aperçu signé par date. L’ancienne copie intégrée ouvre le même formulaire autonome. |
| État du compte et référentiel | Les confirmations existantes vérifient les droits et l’état courant. La réactivation ajoute les choix nécessaires, et le référentiel utilise la preuve durable d’usage. |

C, D et E remplaceront les présentations transitoires. Les tests de recettes
anciennes ont été adaptés lorsque la règle avait été remplacée. Les ajouts
et éditions passent maintenant par une confirmation, une source vide
efface sa cible, les heures inexistantes sont décalées, et les chevauchements
sont refusés à la base. Les tests couvrant ces anciens comportements
vérifient désormais leur remplacement explicite. Les protections de comptes,
de droits, de CSRF et de sauvegarde sont maintenues.

## Procédure de recette et retour arrière

L’image expérimentale B1 contient Python 3.14.11, Django 5.2.19 et
SQLite 3.46.1 avec les dépendances verrouillées. Les recettes ont transféré
les sources B2/B3 dans un conteneur temporaire avec deux espaces mémoire,
réseau désactivé et sans montage de volumes. Une clé Django fictive et
`DISPO_DOMAIN=localhost` sont fournis, puis `collectstatic` est lancé dans
le même conteneur avant les tests. Les commandes de recette sont
`python manage.py test planning --noinput` puis la même commande avec
`--settings=config.settings_concurrence`. Depuis la racine du dépôt, ces
contrôles sont reproductibles dans l’image de recette avec les sources locales.

```bash
tar -C app --exclude=staticfiles --exclude=__pycache__ -cf - \
    manage.py superviser_web.py config planning -C .. scripts |
docker run --pull never --rm -i --network none \
    --tmpfs /data:rw,mode=1777 --tmpfs /validation:rw,mode=1777 \
    -e DJANGO_SECRET_KEY=cle-fictive-b2b3 -e DISPO_DOMAIN=localhost \
    --entrypoint sh dispo-local-web:experiment-python314-b1-final -ec '
        tar --no-same-owner -xf - -C /validation
        cd /validation
        python -m pip check
        python manage.py collectstatic --noinput
        python manage.py check
        python manage.py makemigrations --check --dry-run
        python -m unittest -q planning.test_calcul_disponibilites
        python manage.py test planning --noinput
        python manage.py test planning --settings=config.settings_concurrence --noinput
        for script in test_sauvegarde_import test_sauvegarde_c4bis test_sauvegarde_c4bis_correctif test_sauvegarde_disponibilites
        do
            PYTHONPATH=/validation python "scripts/$script.py"
        done
    '
```

Le retour d’une future installation 0035 doit associer image et sauvegarde
compatibles. Conserver d’abord une copie vérifiée de la base et des photos
après utilisation de 0035, dont les reçus et journaux. Une rétrogradation
du seul schéma supprimerait les reçus et les droits introduits par 0035.
Utiliser une copie prémigration pour un retour autorisé vers l’image
locale de référence sexies E. L’instance de référence reste hors de la
recette ci-dessus. [Sauvegardes](SAUVEGARDES.md)

## Validation et limites

| Contrôle | Résultat |
| --- | --- |
| Python 3.14.11, Django 5.2.19, SQLite 3.46.1 | Image expérimentale B1, code B2/B3 transféré dans un conteneur temporaire. `pip check` conforme. |
| Calculateur B1 ciblé | 42 réussis, aucun échec ni ignoré, 0,132 s. |
| Django standard | 1 083 recensés, 1 046 réussis, 37 ignorés, aucun échec, 69,783 s. |
| Django sur fichier SQLite | 1 083 recensés, 1 082 réussis, 1 ignoré, aucun échec, 92,145 s. |
| Régression ciblée de l’aperçu multijour | 1 réussi, aucun échec ni ignoré, 0,048 s. |
| JavaScript | 31 réussis, aucun échec ni ignoré. |
| Sauvegardes et restaurations | Cinq scénarios réussis via quatre scripts, avec un cas dédié aux reçus, preuves, droits et déclencheurs. |
| `collectstatic`, `check`, `makemigrations --check --dry-run` | 180 fichiers collectés et 540 post-traités, contrôle Django conforme, aucune migration manquante. |
| Plan de requête SQLite | `EXPLAIN QUERY PLAN` confirme l’usage de `dispo_profil_debut_idx` pour la recherche d’intervalles par profil. Le test vérifie aussi la reconstruction de table et un refus de migration en présence de chevauchements. |

Les tests sur fichier incluent le rejeu concurrent et les suppressions
disjointes de deux portions d’une même ligne par deux connexions. Les deux
suites globales incluent le filtrage des comptes techniques et la régression
sur l’aperçu multijour d’autrui.

La première invocation des scripts autonomes après les suites a échoué
à charger `config.settings`. Le rejeu des quatre scripts avec
`PYTHONPATH=/validation` a confirmé les cinq scénarios. La procédure
ci-dessus inclut ce chemin vers les sources transférées.

Une revue Firefox hors ligne des pages fictives a porté sur l’aperçu à
390 × 844 et sur la réactivation à 320 × 740 et 1 440 × 900. Le rendu
mobile a motivé de plus grandes zones tactiles pour le choix de réactivation.
La recette sur smartphone physique et les mesures de charge avec la migration
restent à faire. Le formulaire transitoire utilise l’occurrence par défaut
pour une nouvelle borne ambiguë. Le choix visuel des deux occurrences reste
à raccorder au lot C, à partir du contrat qui accepte déjà l’occurrence.
Les heures et minuits Europe/Paris sont prioritaires. Le service peut
refuser les cas exceptionnels des autres fuseaux lorsqu’il ne peut les
résoudre avec certitude.

L’ouverture de B4 est conditionnée au correctif de sécurité décrit ci-dessous
et à l’accord du responsable. Préparer son jeu fictif sur base isolée,
avec graine, fuseau et date de référence maîtrisés, 15 et 100 agents,
créneaux courts, contigus, multijours et archivés, transitions Europe/Paris
et copies annuelles. Mesurer les lectures, le temps transactionnel
et l’attente SQLite, puis ajuster les protections de volume sur preuves.

## Observation B2B3-O02

Lors de l’attribution des droits de gestion des disponibilités d’autrui et de
consultation de leur historique, le responsable a dû changer son mot de
passe. La règle préexistait à B2/B3. L’observation ne bloque pas la clôture.

Le service compare les droits effectifs avant et après l’opération. Un gain
ou une perte révoque les sessions. Un gain sensible impose aussi un
renouvellement lorsque le compte est marqué comme ayant un mot de passe
administré par un tiers. Cela protège l’accès aux fonctions sensibles
lorsqu’un tiers a pu connaître le secret. Les deux nouveaux droits sont
sensibles et suivent donc cette règle, qu’ils soient accordés directement ou
hérités. Les attributions, retraits, modifications et changements d’état des
profils d’habilitation suivent le même calcul. Un changement de provenance
qui laisse les droits effectifs identiques ne révoque pas les sessions par
ce mécanisme. [Calcul des conséquences](../app/planning/services/droits.py#L124)

Les services distinguent déjà l’incrément de la version des sessions de
l’indicateur de renouvellement. Une révocation manuelle peut ainsi intervenir
sans renouvellement. La définition administrative d’un mot de passe et la
réactivation d’un compte sensible au mot de passe administré relèvent des
règles propres à ces opérations. Un changement personnel ou une
récupération personnelle par lien efface l’indicateur de définition
administrative et l’obligation éventuelle.
[Politique de sécurité en vigueur](SECURITE_COMPTES.md#protection-des-moyens-dauthentification)

Le correctif transversal sera étudié et réalisé **dans un commit
indépendant avant B4**. Il devra maintenir la révocation à chaque changement
de droits effectifs pour que la reconnexion applique les nouveaux droits.
Le renouvellement devra découler d’un motif lié au secret. L’étude devra
préciser le traitement des secrets administrés par des tiers, préserver les
obligations déjà actives et vérifier la cohérence des aperçus et des journaux.

## Fichiers modifiés

| Répertoire | Fichiers |
| --- | --- |
| Racine | `ROADMAP.md` |
| `app/config/sqlite` | `base.py` |
| `app/planning` | `autorisations.py`, `catalogue_habilitations.py`, `copie.py` (retiré), `fiches_agents.py`, `forms.py`, `gestion_agents.py`, `habilitations.py`, `journal_actions.py`, `models.py`, `preferences_matrices.py`, `referentiels.py`, `urls.py`, `views.py` |
| `app/planning/services` | `agents.py`, `droits.py`, `ecritures_disponibilites.py` (créé), `statuts_disponibilite.py` |
| `app/planning/migrations` | `0035_ecritures_disponibilites.py` et `_declencheurs_disponibilites_0035.py` (créés) |
| `app/planning/templates/planning` | `_plages_apercu_disponibilites.html`, `apercu_disponibilites.html` et `fiche_historique_disponibilites.html` (créés), `confirmation_habilitations.html`, `copier_journee.html`, `fiche_agent.html`, `formulaire_disponibilite.html`, `mes_disponibilites.html`, `operation_statut_disponibilite.html`, `planning_hebdomadaire.html`, `statuts_disponibilite.html` |
| Tests de `app/planning` | `test_ecritures_disponibilites.py` et `tests_outils_disponibilites.py` (créés), `test_categories_qualifications.py`, `test_disponibilites.py`, `test_navigation.py`, `test_services_droits.py`, `test_statut_agents.py`, `test_statuts_disponibilite.py`, `tests.py` |
| `scripts` | `_sqlite_maintenance.py`, `test_sauvegarde_disponibilites.py` (créé) |
| `docs` | `AUDIT_MISSION_05_A.md`, `AUTORISATIONS.md`, `LIVRAISON_MISSION_05_B2_B3.md` (créé), `MODELE_DONNEES.md`, `PASSATION_CODEX.md`, `SAUVEGARDES.md`, `STATUTS_DISPONIBILITE.md` |

L’index Git est propre. La migration 0035 a été appliquée uniquement sur
des bases isolées. Les sources Python du calculateur B1, le Dockerfile et
les fichiers de dépendances ont conservé leurs empreintes au HEAD.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
