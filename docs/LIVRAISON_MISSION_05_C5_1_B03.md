# Mission 05 C5.1-B03 · Confirmation transactionnelle du brouillon hebdomadaire

B03 livre le service serveur de contexte initial, d’aperçu,
de confirmation et de consultation des reçus. Il part de
`acfd43fdb9ddc732a45e63fd1ac1d4b393654ec9` sur
`fonctionnalite/profils-agents`, après validation de B01 et B02.
La migration de référence est `0036_statut_systeme_ind`.

## Architecture et contexte signé

`confirmation_brouillon.py` utilise le calcul B02 sur l’instantané
initial puis sur les données courantes. La confirmation appelle
l’enregistrement commun des disponibilités dans
`ecritures_disponibilites.py`. L’application du delta, le journal et
le reçu durable utilisent les mêmes modèles et le même chemin que les
confirmations classiques. Les règles temporelles et la portée des
conflits du formulaire classique continuent de relever de sa commande B1.

Le contexte est signé et horodaté par Django. Il lie l’auteur, le
profil cible, le lundi ISO, le fuseau, l’instant serveur, l’empreinte des
droits et versions de comptes, l’époque de la base et le curseur du
journal de la cible. Il contient les portions initiales autorisées des
lignes, leurs PK et le catalogue des statuts actifs et archivés visibles
avec leurs versions. Cette base suffit à reconstruire la projection
initiale des sept journées et les références B02. Pour les sources
multijours, elle contient une empreinte authentifiée des bornes
physiques et du statut, utilisable côté serveur pour établir la provenance.

La signature assure l’intégrité du contexte. Son contenu est lisible
par le client. Pour la gestion d’autrui sans droit historique, les
jours précédant la journée courante sont marqués `visible: false`
et la partie ancienne d’une ligne traversante est exclue du contexte.
Les bornes physiques complètes nécessaires à l’application du plan
restent côté serveur. Les services relisent les droits, exigent une
cible opérationnelle active et vérifient l’accès au planning à chaque
appel. Une révocation est opposable même avec un contexte et une
preuve encore valides.

La lecture des lignes est limitée dans la requête SQL à **2 049** pour
refuser un instantané au-delà de **2 048** avant de composer. La
requête utilise le profil et l’intersection avec la fenêtre visible.
Le contexte signé est borné à **512 Kio** et son catalogue à **4 096**
lignes. Le catalogue courant est relu et les versions sont comparées
pour les statuts pertinents déterminés par le plan et ses intentions.

## Contrat de transport

Tous les appels reçoivent `auteur_id` depuis l’authentification
serveur, `profil_id` entier positif et `lundi` civil ISO au format
`AAAA-MM-JJ`. La semaine commence un lundi. Le paramètre
`intentions` contient un tableau JSON UTF-8, sous forme de chaîne
ou d’octets, de **64 Kio** et **128 intentions** au maximum. Les
objets refusent les champs inconnus ou dupliqués. L’ordre du tableau
est significatif. L’ordre des propriétés et les espaces JSON sont
indifférents à l’empreinte.

| `type` | Champs spécifiques |
| --- | --- |
| `ajouter` | `jour`, `debut`, `fin`, `statut`. |
| `modifier` | `cible`, puis `debut`, `fin` et `statut` facultatifs. Omettre un champ conserve sa valeur. |
| `deplacer` | `cible`, `jour`, `debut`. B02 conserve la durée réelle. |
| `supprimer` | `cible`. |

Chaque objet porte aussi `id`, UUID canonique minuscule unique
dans le tableau. Une borne est `["HH:MM"]` ou `["HH:MM", 1]` ou
`["HH:MM", 2]` pendant l’heure répétée. `24:00` est une fin,
sans occurrence. Le jour d’un ajout ou déplacement vient de `jour`.
Celui d’une modification vient de sa cible. Une cible reprend
exactement un fragment retourné par le serveur avec
`source` (PK entier ou UUID), `jour`, `debut`, `fin` et `statut`.
Les instants de référence des fragments sont en UTC `+00:00` avec
leur précision exacte. Les PK sont des entiers strictement positifs
représentables en SQLite.

Exemple d’une intention pour une journée dans la semaine demandée.

```json
[
  {
    "type": "ajouter",
    "id": "6738d18c-35a6-4677-98e9-27c90c45e860",
    "jour": "2026-12-14",
    "debut": ["09:45"],
    "fin": ["11:45"],
    "statut": 3
  }
]
```

## Entrées serveur et expiration

| Fonction | Contrat |
| --- | --- |
| `ouvrir_brouillon` | Retourne `contexte`, `lundi`, `reference`, `fuseau` et sept `jours`. Chaque jour porte sa date, son intervalle UTC ou `null`, son indicateur `visible` et ses `fragments`. |
| `preparer_brouillon` | Reçoit les identifiants de périmètre, le `contexte`, les `intentions` et un `operation_id` canonique stable fourni par l’appelant. Vérifie le rejeu, retourne `preuve`, `operation_id`, `jours` du brouillon initial rejoué et `jours_modifies`. Les références de cette projection restent utilisables sur le contexte initial. |
| `confirmer_brouillon` | Reçoit la même demande et sa `preuve`. Recontrôle le contexte et recompose en transaction. Retourne le reçu avec l’opération, le profil, le lundi, le bilan du delta, les avertissements et l’indicateur `sans_effet`. |
| `consulter_recu_brouillon` | Reçoit le périmètre et `operation_id`. Retourne le reçu de cet auteur et de cette semaine, ou `None` si aucun résultat n’est accessible sous cet identifiant. La consultation exécute uniquement des lectures. |

Le contexte est valable **8 h** et la preuve **20 min** à partir de
sa préparation. Une preuve expirée se renouvelle par un nouveau
`preparer_brouillon` avec le même contexte, les mêmes intentions et le
même UUID, après contrôle des données et des droits. Un contexte
expiré exige une nouvelle ouverture et une revue explicite des
intentions sur la projection fraîche. Le serveur renvoie un code
d’expiration et laisse l’appelant conserver le brouillon. Une
reconfirmation après succès peut restituer le reçu après expiration
des signatures horodatées, sous réserve d’une signature valide,
du même contenu et des droits courants.

## Conflits et heure serveur

La lecture couvre la semaine de la cible dans le périmètre visible à
l’ouverture. Les jours effectivement mutés se calculent sur le rejeu
initial B02. Pour ces jours, la confirmation compare la projection de
départ aux portions courantes, avec leurs bornes exactes, leurs
statuts et leurs frontières éditables. Elle applique aussi la
détection ABA du journal sur les fenêtres civiles de ces jours,
y compris pour un changement sur des heures disjointes du créneau édité.
Une modification distante d’un jour indépendant reste compatible si
le rejeu produit exactement les mêmes jours modifiés et le même état
sur chacun d’eux. Le plan appliqué est celui calculé sur l’état courant.

Lors d’une scission distante, une référence de PK peut être rapprochée
si sa portion civile d’origine a un équivalent exact et unique dans
la projection courante. Un changement de PK exige une origine
multijour attestée par le contexte, la trace de mutation de cette
ligne physique dans le journal depuis le curseur et l’absence de
changement journalisé sur la journée du fragment. Les références
provisoires gardent leur UUID. Le rejeu complet doit retrouver les
fragments ciblés, puis les mêmes effets, sans ajouter de jour modifié.
Toute ambiguïté ou extension du delta provoque un conflit.

L’heure de référence initiale sert à reconstruire exactement
l’intention. L’heure de confirmation est relue dans la transaction.
Un effet devenu passé entraîne `brouillon_devenu_passe` et demande
un ajustement explicite. Pour un créneau entamé dont l’effet métier
reste entièrement futur, B02 peut produire une frontière technique
à la référence initiale. Un second rejeu à la référence actuelle
peut déplacer cette seule scission si les plages modifiées, les
autres frontières et l’ensemble des journées modifiées restent
identiques. Toute troncature d’un effet métier est refusée.
Les instants hérités, minuits civils et transitions DST suivent B02.

## Dépendances et cycles SQLite

Les réductions et déplacements forment un graphe. Chaque plage
de destination dépend de la libération des anciennes plages
qu’elle recoupe. Le service supprime les lignes retirées par le
plan et applique les mutations acycliques en ordre topologique,
y compris lorsqu’une cible attend la libération de plusieurs lignes.

Si l’ordre contient un cycle, le service choisit une ligne de ce
cycle, mémorise son `cree_le` et la libère. Il répète cette étape
pour les cycles restants, puis applique l’ordre obtenu et réinsère
les lignes libérées à leur destination finale. Cette sélection
opère sur les cycles détectés. Les lignes qui dépendent d’un cycle
sans en faire partie sont mises à jour sur place. Les insertions
techniques utilisent des valeurs paramétrées, préparées par les
champs Django, pour conserver exactement le PK et `cree_le` malgré
`auto_now_add`. `modifie_le` reçoit le même instant d’application
que les autres mises à jour. Le journal décrit uniquement le delta
métier. Les déclencheurs restent actifs et les lignes conservent
des dates réelles tout au long de la transaction.

La revue des modèles, des signaux et de SQLite confirme l’absence
de FK entrante vers une disponibilité et de signal métier sur sa
création ou suppression. Ses relations sortantes vers le profil et
le statut restent vérifiées. Les déclencheurs d’insertion et de mise
à jour contrôlent le chevauchement et mémorisent l’usage du statut.
Le journal décrit des plages et des statuts. Le reçu stocke l’auteur,
le profil et le bilan de l’opération. Il n’existe pas de référence
de ligne à modifier dans ces deux structures. Un test recense les FK
entrantes dans Django et via `PRAGMA foreign_key_list`. Toute
introduction ultérieure d’une relation entrante appelle une revue
de la stratégie de réinsertion.

La transaction SQLite `IMMEDIATE` recouvre la relecture, les
contrôles, le calcul du plan, le delta, le journal et le reçu.
Un échec d’application ou d’enregistrement du reçu annule le tout.
Le sans-effet produit uniquement le reçu et conserve les métadonnées.

## Idempotence et codes pour C5.2 et C5.3

L’UUID stable est la clé primaire du reçu existant. L’empreinte lie
la commande normalisée à son contexte, qui porte l’auteur, le profil,
la semaine, l’époque et l’instantané. Après succès, une confirmation
identique retourne le reçu existant. Un changement de contenu pour
le même UUID est refusé. Un reçu présent après restauration reste
consultable si les droits le permettent. L’époque bloque l’application
nouvelle d’une opération issue d’un ancien contexte.

| Situation | Contrat interne |
| --- | --- |
| Opération enregistrée | Reçu durable. `operation_deja_enregistree` si une préparation est redemandée avec le même UUID et contenu. |
| Opération inconnue | `consulter_recu_brouillon` retourne `None`. Ce résultat exprime l’absence de reçu visible au moment de la lecture. |
| Refus d’autorisation | `PermissionDenied` pour auteur, cible, périmètre ou droits incompatibles. |
| Erreur de demande ou de métier | `ErreurBrouillonServeur` avec `code`, éventuellement `index` à partir de zéro et `jour`. Exemples `contexte_invalide`, `preuve_incompatible`, `intention_invalide`, `reference_fragment_invalide`, `heure_inexistante`, `occurrence_requise`, `statut_archive`, `instantane_trop_volumineux`. |
| Conflit | `ConflitBrouillon` avec `jour_modifie`, `reference_modifiee`, `rejeu_impossible`, `effets_modifies`, `statut_modifie`, `contexte_securite_modifie`, `epoque_modifiee`, `brouillon_devenu_passe` ou `operation_reutilisee`. |
| Expiration | `ExpirationBrouillon` porte `contexte_expire` ou `preuve_expire`. |
| Échec technique | `ErreurBrouillonTechnique` porte `etat_indisponible` pour une lecture indisponible ou `ecriture_annulee` après annulation d’une confirmation. |
| Issue incertaine | `ResultatDisponibilitesIncertain` indique un incident opérationnel pendant la confirmation. Consulter le reçu ou répéter la confirmation à l’identique avec le même UUID. |

C5.2 devra raccorder ces fonctions à des routes authentifiées,
protéger les appels d’écriture contre le CSRF et borner le corps HTTP.
L’interface conservera le contexte, les intentions et l’UUID de
l’opération tant que son résultat reste incertain. Elle réutilisera
les références renvoyées dans l’aperçu et demandera une confirmation
explicite à partir du résultat préparé. Pour le futur raccordement
HTTP, les conventions existantes donnent 403 pour l’autorisation,
409 pour le conflit, 503 pour l’issue incertaine. Les codes
d’expiration et de validation permettent au client de distinguer
les reprises. Les fonctions Python constituent la limite de B03.
La construction des routes, les interactions d’édition, le
stockage local et la synchronisation sont des raccordements ultérieurs.

## Vérifications

Les essais hôtes utilisent Python 3.14.10, Django 5.2.19 et SQLite
3.51.2 avec les chemins redirigés vers `/tmp/dispo-b03`.
La validation SQLite fichier conserve le backend et les options
de l’instance. Le test exigeant `/data/test_concurrence.sqlite3`
a utilisé le conteneur jetable `dispo-local-b03-tests` créé depuis
`dispo-local-web:mission-05-c5-1-b01-recette`, hors réseau avec
`/data` en tmpfs et les sources transférées en entrée standard.

| Vérification | Résultat |
| --- | --- |
| Ciblée SQLite fichier | 146 recensés, 145 réussis, 1 ignoré, aucun échec, 7,441 s. |
| Concurrence des statuts dans le conteneur isolé | 1 réussi à l’adresse SQLite exacte attendue. Aucune exclusion. |
| Suite Django globale `planning --failfast` | 1 173 recensés, 1 134 réussis, 39 ignorés, aucun échec, 75,420 s. |
| `collectstatic`, `check`, `makemigrations --check --dry-run` | Conformes. Aucune migration à générer. |
| Intégrité SQLite | `integrity_check`, `foreign_key_check` et présence des deux déclencheurs vérifiés dans les scénarios d’application, de concurrence et d’annulation. |
| Git et références locales | `git diff --check` et `git diff --cached --check` conformes. Empreintes des trois éléments hors suivi préservées. |

La suite ciblée couvre `test_confirmation_brouillon`,
`test_brouillon_disponibilites`, `test_calcul_disponibilites`,
`test_ecritures_disponibilites`, `test_statuts_disponibilite`,
`test_statut_systeme_ind`, `test_securite_sessions` et
`test_recette_disponibilites`. Elle inclut les 26 tests B03, dont
les deux validations concurrentes sur deux connexions et les
tests de dépendance, de cycles et de rollback. Le test ignoré sur
fichier hôte est celui rejoué dans le conteneur. Sur la suite
globale mémoire, les deux tests B03 sur fichier et les 37 exclusions
préexistantes sont ignorés. La première suite ciblée a révélé une
fixture de concurrence qui persistait la preuve d’usage IND pendant
le nettoyage Django. La fixture utilise désormais un statut
configurable fictif recréé par test. Les protections et les tests de
migration ont été conservés.

## Fichiers et point d’arrêt

- `app/planning/services/confirmation_brouillon.py`
- `app/planning/services/transport_brouillon.py`
- `app/planning/services/ecritures_disponibilites.py`
- `app/planning/test_confirmation_brouillon.py`
- `docs/LIVRAISON_MISSION_05_C5_1_B03.md`
- `docs/PASSATION_CODEX.md`
- `ROADMAP.md`

La validation humaine précède le raccordement C5.2. Le volume actif
et les données de recette ont été préservés. La livraison reste
dans l’arbre de travail, avec un index vide.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Validation finale — 11 décembre 2026

Rapport de livraison, moteur d'écriture commun,
service de confirmation et contrat de transport
examinés par ChatGPT dans le cadre du pilotage du projet.

Architecture et garanties jugées conformes aux exigences.

- Confirmation transactionnelle atomique.
- Réutilisation du moteur d'écriture commun.
- Détection des conflits par journée civile et des cas ABA.
- Résolution des dépendances et cycles.
- Conservation des PK et de cree_le.
- Maintien des protections SQLite.
- Protection temporelle.
- Idempotence et consultation des reçus en lecture seule.
- Validation stricte des données transportées.

### Observations de revue

B03-O01 : changement du fuseau horaire.

La protection existe dans l'empreinte du contexte
de sécurité produite par _etat_comptes().
Un changement du fuseau déclenche un conflit
contexte_securite_modifie avant recomposition.
Observation levée sans modification du code.
Prévoir un test explicite lors de la recette C5.4.

B03-O02 : transactions SQLite IMMEDIATE lors
de l'ouverture et de la préparation du brouillon.

L'instantané cohérent justifie leur utilisation actuelle.
Surveiller la contention et éviter les acquisitions
inutiles du verrou d'écriture lors du futur polling C5.3.
Observation non bloquante.

### Conclusion

B03 validé après revue du code et des résultats des tests.
Aucune anomalie bloquante identifiée.

Le socle serveur C5.1 est validé.
Les vérifications d'intégration HTTP, graphique
et de synchronisation restent à réaliser en C5.2 à C5.4.
