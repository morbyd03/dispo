# Mission 05 · B1 · Calcul temporel et plans d’opération

Le responsable du projet a définitivement validé B1 après recette indépendante du calculateur et des correctifs B1-R01 et B1-R02. Le calculateur prépare les opérations d’un profil sur un instantané en mémoire. Le raccordement, les migrations et la validation transactionnelle relèvent de B2/B3. L’instance locale de référence sexies E demeure arrêtée et inchangée d’après le relevé du responsable.

Le travail part de la branche `fonctionnalite/profils-agents`, HEAD `61419db3b635b92359c8475942ccb2d203615f91`, dépôt initial propre et 12 commits devant la référence locale d’origin. L’empreinte SHA256 de `mission5.txt` est `4544f1c9d6dce04756d09fe19bcfc7238f191c1bf02fe29ab534ea3a347c1076`. Les arbitrages A01 à A10 du lot A et la décision B1 sur les dates entièrement inexistantes s’appliquent. [Audit validé](AUDIT_MISSION_05_A.md#décisions-de-clôture-a01-à-a10)

## Architecture et contrats internes

| Élément | Rôle |
| --- | --- |
| `Intervalle` | Immuable, bornes conscientes du fuseau normalisées en UTC, début inclus et fin exclue. Intersection et durée réelle avec précision à la microseconde. |
| `BorneCivile`, `resoudre_borne`, `vers_horaire_civil` | Une date et heure civiles, avec occurrence 1 ou 2 si l’heure se répète. La saisie `24:00` garde son intention de fin de journée jusqu’à la résolution. La conversion expose l’instant UTC, l’occurrence et le décalage d’un horaire inexistant. Le contrôle par aller-retour UTC distingue les deux occurrences. |
| `intervalle_jour`, `projeter_jours` | Fenêtre entre les premiers instants des journées locales et projection des portions traversantes. Si minuit est répété, la première occurrence ouvre la journée. Si un saut fait disparaître minuit, le premier instant réel ouvre la journée. Une date civile entièrement inexistante est refusée en sélection et omise lorsqu’un intervalle réel la traverse. |
| `Creneau`, `CalculateurDisponibilites` | Instantané d’un seul profil, avec lignes identifiées par leur PK, statut par identifiant stable, catalogue `{ID: actif}`, fuseau et instant de référence fournis par l’appelant. Tri et validation à l’entrée. `portions` donne les fragments d’une fenêtre UTC en conservant la référence de la ligne. |
| `PlanDisponibilites` | Donne l’instantané avant/après, les lignes supprimées, les couples avant/après à mettre à jour et les créations. Le PK est réservé en priorité au premier fragment extérieur survivant, ou au créneau déplacé de même statut si le PK est libre. Les créations ont un PK nul dans le plan. |
| `ApercuJour`, `Avertissement`, `ErreurPlan` et `ErreurTemporelle` | Les collectifs ont une comparaison par jour, avec jour source éventuel et effet `ajout`, `remplacement`, `effacement` ou `inchange`. Les avertissements décrivent notamment le recouvrement, la correction temporelle et le décalage de jour de semaine. Les refus structurés de copie peuvent identifier plusieurs dates invalides et leurs causes. |
| `Portee` et changements effectifs | Les fenêtres d’écriture comprennent les cibles intentionnelles, même vides ou inchangées. Les fenêtres de lecture comprennent les jours sources de copie, même vides. Les statuts consultés et le fragment d’origine complètent ces données. Les changements effectifs distinguent les intervalles dont le statut ou la présence change et les frontières éditables ajoutées ou retirées. |

Le calculateur reçoit les lignes entières qui intersectent les plages utiles, notamment une ligne traversante dont il devra préserver les extérieurs. Le résultat `avant/apres` reprend cet instantané. Le delta et les changements effectifs s’obtiennent à partir des champs dédiés. En B2, une scission sur une ligne traversante pourra changer un PK hors de la portée sans constituer à elle seule une modification pertinente. Le fragment d’origine est une référence de contexte. Le contrôle devra tenir compte des bornes d’origine effectivement reprises et du mode d’édition.

Les deux modules utilisent la bibliothèque standard. Le calcul ne consulte ni l’horloge système ni la base ni les droits de l’appelant. B2 fournira le fuseau d’instance et l’instant serveur après acquisition de sa transaction. C et 06 pourront utiliser les projections de fragments. Les futures lectures 08 et 09 pourront exploiter les bornes UTC et les durées exactes sans dépendre d’une frise ni d’un pas à la minute. [Calcul temporel](../app/planning/services/temps_disponibilites.py) · [Calculateur](../app/planning/services/disponibilites.py)

## Règles réalisées

- **Déclarer** recouvre la plage demandée, y compris les trous, et préserve les extérieurs. Les intervalles contigus restent distincts. Les deux bornes saisies doivent définir au moins une minute réelle avant la correction du début écoulé. La correction conserve les secondes et fractions de seconde de l’instant serveur. Une fin écoulée ou un intervalle invalide est refusé. La saisie `24:00` désigne la frontière exacte de fin de la journée sélectionnée, y compris si le lendemain est sauté ou si son minuit se répète. `23:59` demeure `23:59`.
- **Modifier** vise un PK et une journée locale. Une borne omise reprend exactement celle du fragment éditable, y compris son occurrence et sa précision. À statut identique, la nouvelle plage remplace le fragment éditable initial. À statut différent, la nouvelle plage recouvre seulement l’intervalle demandé. Une modification explicite peut étendre sa portée à un autre jour. Un statut archivé peut être réduit ou remplacé par un statut actif. La nouvelle plage d’un statut archivé doit rester entièrement dans son fragment d’origine.
- **Supprimer** retire le fragment futur du jour visé. La suppression collective reçoit une sélection de dates, conserve le passé aujourd’hui, refuse les jours passés et produit un aperçu pour les jours vides. Les portions hors sélection et leurs statuts sont préservés.
- **Copier** établit le motif relatif à la première source, détecte les collisions entre ancres et prend l’instantané de toutes les sources avant de calculer les destinations. Une source sélectionnée vide efface la journée cible. Une date non sélectionnée laisse son équivalent cible intact. Le décalage de jour de semaine est signalé, avec le prochain jour correspondant proposé sans déplacer la sélection. Les destinations commencent demain et doivent être entièrement futures. Une sélection qui doit traverser une date civile inexistante ne peut cibler cette date.
- **Transposer l’heure d’une copie** conserve les horaires civils et leurs fractions, ainsi que l’occurrence de la source si la destination a aussi une heure répétée. Une borne devenue ambiguë prend par défaut la seconde occurrence. Une borne devenue inexistante avance de la durée du saut et déclenche un avertissement. Les bornes qui coïncident avec les frontières réelles de début et de fin du jour source se transposent aux frontières correspondantes du jour cible. Une plage invalide, superposée à une autre plage copiée ou hors de la journée cible bloque le plan entier.
- **Substituer les archives en copie** exige un statut actif par statut source archivé rencontré. Les morceaux archivés hors de la destination restent en place, y compris en cas de scission technique.
- **Reconnaître le sans-effet** conserve les lignes et les identifiants quand l’état et les frontières éditables coïncident. Une frontière logique de jour existe déjà même si aucune ligne ne s’arrête à minuit. Une modification de frontière à l’intérieur d’une journée est un effet, y compris si le statut à tout instant est identique.

## Correctifs de la revue B1

- **B1-R01 · Saisie 24:00.** À La Havane, le 1er novembre 2025 à 24:00 se résolvait au 2 novembre à 05:00 UTC. Il se résout désormais à 04:00 UTC, la fin exacte de la journée. La saisie ordinaire du 2 novembre à 00:00 continue de sélectionner la seconde occurrence à 05:00 UTC. À Apia, le 29 décembre 2011 à 24:00 atteint le 30 décembre à 10:00 UTC, frontière du jour avant la date civile sautée.
- **B1-R02 · Copie des débuts de journée.** À São Paulo, la copie du 4 au 5 novembre 2018 commence désormais à 00:00 local le 5. Dans le sens inverse, elle commence à la frontière réelle de 01:00 local le 4. La même règle s’applique à la première occurrence de minuit lorsqu’elle ouvre la journée. Les bornes intérieures conservent leurs horaires civils et leur occurrence lorsqu’elle peut être transposée.
- **B1-O01 · Scission d’un créneau en cours.** Lors d’un raccourcissement, la frontière technique à l’instant de référence sépare le passé conservé et le futur de même statut. B2 devra restituer cette scission dans le journal et distinguer, dans le contrôle de concurrence, la conservation de la portion passée, la frontière créée et la plage effectivement retirée ou modifiée. Le calcul du plan reste celui validé par la revue.

## Reprise depuis 0034

**Préférer la reprise additive.** Le modèle actuel contient déjà les deux instants UTC et les clés de profil et de statut. Aucun découpage de données aux minuits ni changement de type n’est nécessaire pour les utiliser. Adapter les lignes ORM au format `Creneau` en conservant les PK et la précision d’origine.

La sauvegarde pré-D `avant-sexies-d-<horodatage>` a été ouverte en lecture seule immuable après vérification de l’empreinte de `db.sqlite3` et de l’absence de WAL compagnon. Elle est au schéma `0034_preference_ordre_matrice`. Agrégats relevés en B1 · 5 déclarations, 0 durée invalide, 0 chevauchement, 0 violation de clé étrangère, `integrity_check` à `ok`. Ce constat porte sur la sauvegarde, pas sur l’instance active. [Modèle de données](MODELE_DONNEES.md#disponibilités) · [Sauvegardes](SAUVEGARDES.md)

Avant une migration B2, refaire l’inventaire sur une copie actuelle vérifiée. Contrôler dates, chevauchements, clés, contraintes, index et déclencheurs, et relever les preuves d’usage des statuts avant tout changement. Si un chevauchement ou une ligne invalide est découvert, bloquer l’installation de la contrainte et présenter l’anomalie. Une reconstruction ciblée des seules disponibilités fictives peut être proposée si elle réduit significativement le travail. La suppression effective requiert un accord. Les comptes, référentiels, journaux et autres données utiles restent à préserver.

## Recette indépendante finale

Le responsable et ChatGPT ont validé B1 sur l’image expérimentale
`dispo-local-web:experiment-python314-b1-final`, ID
`sha256:2196d05eda871306dab2bfe0dbe389da871261c6342ecb41fdae8776c4cde86e`.
L’image utilise Python 3.14.11, Django 5.2.19 et SQLite 3.46.1.
Toutes les dépendances verrouillées sont identiques à celles du relevé
précédent. `pip check` est conforme.

| Contrôle | Résultat de la recette indépendante |
| --- | --- |
| Tests ciblés B1 | 42 réussis, aucun échec ni ignoré, 0,133 s. |
| Django standard | 1 062 recensés, 1 027 réussis, 35 ignorés, aucun échec, 67,985 s. |
| Django sur fichier SQLite, `config.settings_concurrence` | 1 062 recensés, 1 061 réussis, un ignoré, aucun échec, 137,250 s. |
| JavaScript | 31/31. |
| Sauvegardes et restaurations | Quatre scénarios réussis via les trois scripts existants. |
| `collectstatic` | 180 fichiers collectés, 540 post-traités. |
| `check` | Conforme. |
| `makemigrations --check --dry-run` | Aucune modification détectée. |

Les premières tentatives de recette globale ont été invalidées par une
configuration incomplète. La procédure corrigée fournit
`DJANGO_SECRET_KEY` et exécute la collecte des fichiers statiques avant
les suites. Les relances de la recette indépendante ont donné les
résultats ci-dessus, sans correctif applicatif.

## Orientations validées pour la suite

- **Python 3.14.** Le passage définitif est validé. Il fera l’objet d’un commit distinct après celui de B1. L’image expérimentale constitue une preuve de recette. Le Dockerfile et les dépendances restent dans leur état actuel lors de la clôture documentaire.
- **Fuseaux.** La France, principalement le centre de Noyant-d’Allier, est la cible d’usage. La gestion complète des changements d’heure Europe/Paris est obligatoire. Étendre la compatibilité aux autres fuseaux quand le coût reste raisonnable. Pour les cas exceptionnels, privilégier une limitation documentée et un refus explicite dès qu’une opération ne peut être interprétée sans risque de corruption silencieuse. Les correctifs B1-R01 et B1-R02 sont conservés.

## Vérifications de développement

| Contrôle | Résultat |
| --- | --- |
| `PYTHONPATH=app python3 -B -m unittest -v planning.test_calcul_disponibilites` sur Python 3.14.10 hôte, après correctifs | 42 tests réussis en 0,110 s, dont six nouveaux tests. 0 échec, 0 erreur, 0 ignoré. |
| Revue indépendante avant correctifs | 36 tests réussis dans l’image expérimentale Python 3.14.11, Django 5.2.19 et SQLite 3.46.1, selon le relevé du responsable. Une seconde exécution indépendante a également réussi. |
| Vérifications d’invariants dans la suite | 300 recouvrements reproductibles. Ordre, non-chevauchement, unicité des PK survivants, protection du passé, déterminisme et reconstruction de l’état final par application du delta. |
| Copie annuelle synthétique dans la suite | Année bissextile de 366 jours, trois créneaux par jour et deux ancres disjointes. 732 aperçus et 2 196 créations prévues. Ce test n’effectue aucune écriture. |
| Syntaxe des trois nouveaux fichiers Python | Analyse selon la grammaire Python 3.13 et compilation en mémoire réussies. |
| Sauvegarde 0034 | Contrôle d’empreinte, intégrité, clés étrangères et inventaire ciblé conformes. |
| Git et documentation | Branche, HEAD et empreinte du cahier vérifiés. Index propre. Diff et contrôles d’espaces des nouveaux fichiers conformes. |

Les tests couvrent les bornes inclusives/exclusives, minuit et année ISO, dates bissextiles, passages heure d’été et heure d’hiver, deux occurrences, sauts d’une demi-heure et à minuit, jour sauté, archives, collisions et protection des portions hors sélection. Un cas historique de repli au-delà de minuit vérifie qu’une date de destination civile déjà entamée ne peut pas écraser le passé. [Suite B1](../app/planning/test_calcul_disponibilites.py)

Les résultats sur l’hôte documentent le développement du calculateur pur et le contrôle de la sauvegarde ouverte en lecture seule. La recette indépendante finale documente les suites globales et les scénarios de sauvegarde et de restauration. La clôture documentaire s’appuie sur ces résultats. Les mesures de contention du futur service d’écriture relèvent de son intégration.

## Raccordements et validations à venir

- **B2 · Écritures et concurrence.** Adapter le chargement borné des lignes du profil, relire les droits et états, définir l’empreinte et la stratégie de comparaison de la portée et des frontières pour conflit et ABA. Mesurer les bornes de volume et les réactions en contention. Appliquer le delta dans un ordre compatible avec les contrôles de non-chevauchement, dont les cas de déplacement et scission. Valider sur SQLite fichier, avec journal et reçus atomiques, sur bases neuve et 0034 isolées.
- **B3 · Droits et référentiels.** Fournir au calculateur un catalogue revalidé et raccorder la preuve d’usage durable, les habilitations indépendantes et la réactivation transactionnelle. Le calcul d’un retrait futur est disponible. La décision d’autoriser l’action appartient au service applicatif.
- **B4 et C.** Le générateur fictif et les mesures sur volumes de recette relèvent de B4. La représentation graphique des journées de 23 h et 25 h reste à confirmer lors de C.

Fichiers créés · les deux modules métier, la suite ciblée et ce rapport. Fichiers actualisés · [passation Codex](PASSATION_CODEX.md), [feuille de route](../ROADMAP.md) et [modèle de données](MODELE_DONNEES.md). Le HEAD reste celui de la clôture A. B1 est validé et son commit attend une autorisation explicite. Le passage à Python 3.14 et la poursuite vers B2/B3 restent des étapes distinctes.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
