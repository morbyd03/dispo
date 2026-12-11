# Mission 05 C5.2-A · Raccordement HTTP du brouillon hebdomadaire

Livraison technique soumise à la revue et à la validation humaines.
Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## État initial vérifié

| Référence | État au départ |
| --- | --- |
| Branche | `fonctionnalite/profils-agents`, 26 commits devant la référence locale d’origin |
| HEAD | `91e1d357baaa691d7fbd68b7e905f3531b73a8e6` |
| C5.1 validé | B01 `c6dad7f`, B02 `acfd43f`, B03 `903a44f` |
| Dernière migration | `0036_statut_systeme_ind` |
| Répertoire de travail | Aucun changement suivi ni indexé. Trois éléments hors suivi préexistants, empreintes relevées au départ. |

## Audit ciblé et choix

- Le calendrier personnel existant passe par `mes_disponibilites`.
  La vue dispose du profil opérationnel sélectionné, de l’ancre, du lundi
  calculé à partir de cette ancre et de l’indicateur de modification.
  Le futur éditeur pourra recevoir les routes résolues par Django, le PK
  du profil sous forme de chaîne et le lundi ISO depuis ce parcours.
  Le formulaire classique conserve son propre chemin de confirmation.
- Les API Django existantes emploient `JsonResponse`. Les confirmations
  classiques rendent du HTML et emploient 403, 409 et 503 pour les refus,
  conflits et issues incertaines. Les nouvelles routes réutilisent ces
  statuts et donnent des codes JSON exploitables sans analyser du texte
  ou suivre une redirection de connexion.
- Les services B03 continuent de relire les habilitations, de valider
  l’instantané, de calculer les jours affectés et d’écrire le delta,
  le journal et le reçu dans une transaction. L’ouverture et la préparation
  conservent leurs transactions de lecture cohérente SQLite `IMMEDIATE`.
  La consultation du reçu utilise les lectures B03. L’ouverture et la
  préparation n’écrivent ni disponibilité, ni journal métier, ni reçu.
- Un contrôle limité aux quatre routes borne le transport avant que
  Django tente de lire un formulaire POST pour le CSRF. Les POST JSON
  passent ensuite par `CsrfViewMiddleware` et les vérifications de
  session. Les GET sont en lecture seule sur le plan métier. L’ouverture
  réussie initialise le cookie CSRF si nécessaire.
- Les identifiants SQLite sont des chaînes décimales dans le contrat HTTP
  pour supporter les 64 bits sans perte dans JavaScript. L’adaptation
  restitue les entiers au contrat Python B03. Les dates, bornes exactes,
  UUID, signatures et codes métier suivent B03.
- La maquette V3 et les références B08/C4 décrivent les futurs gestes et
  la sélection. Le présent lot concerne les routes et leurs contrats.
  La version reste au schéma 0036 et utilise les dépendances existantes.

## Contrat HTTP

Utiliser les URL canoniques avec la barre finale et la session Django
de même origine. Les réponses des quatre routes sont des objets JSON
avec `Cache-Control: no-store`. Les deux POST exigent
`Content-Type: application/json` (option `charset=utf-8`) et
`X-CSRFToken`, obtenu du formulaire Django ou du cookie CSRF
(`csrftoken` avec la configuration actuelle). Les GET portent leurs
paramètres dans l’URL. Les POST portent tous leurs champs dans le corps.

| Méthode et route | Nom Django | Entrée | Réponse 200 |
| --- | --- | --- | --- |
| GET `/api/disponibilites/brouillon/ouvrir/` | `ouvrir_brouillon` | `profil_id`, `lundi` | `contexte`, `lundi`, `reference`, `fuseau`, `jours` |
| POST `/api/disponibilites/brouillon/preparer/` | `preparer_brouillon` | `profil_id`, `lundi`, `contexte`, `intentions`, `operation_id` | `preuve`, `operation_id`, `jours`, `jours_modifies` |
| POST `/api/disponibilites/brouillon/confirmer/` | `confirmer_brouillon` | Corps de préparation et `preuve` | Reçu, y compris lors d’un rejeu identique |
| GET `/api/disponibilites/brouillon/recu/` | `consulter_recu_brouillon` | `profil_id`, `lundi`, `operation_id` | Même reçu |

### Périmètre, identifiants et limites

- L’auteur vient de la session authentifiée. `profil_id` désigne la clé
  du profil cible et `lundi` un lundi civil canonique `AAAA-MM-JJ` dans
  le fuseau de l’instance. Les services exigent l’accès au planning et
  une cible opérationnelle active. Agir pour autrui exige
  `planning.gerer_disponibilites_autrui`. Hors droit historique, les journées
  antérieures à la journée courante d’autrui ont des fragments masqués.
- Tout PK public est une chaîne ASCII décimale de `"1"` à
  `"9223372036854775807"`, sans zéro initial. Les nombres JSON servent
  aux compteurs, à l’index d’erreur et à l’occurrence d’une heure civile.
- `operation_id` est un UUID canonique minuscule à tirets. Le client
  génère un UUID aléatoire neuf (par exemple `crypto.randomUUID()`) pour
  chaque intention de confirmation distincte. Garder le même UUID
  jusqu’à résolution du résultat. Les intentions portent chacune leur
  propre UUID `id`, unique dans le tableau et stable pendant le rejeu.
- Les chemins GET acceptent exactement leurs paramètres, à raison d’une
  valeur par paramètre, et une chaîne de requête de 256 octets au maximum
  sur le fil. Les POST acceptent exactement les champs annoncés, sans
  champs d’URL ni compression du corps. Le JSON UTF-8 exclut les clés
  dupliquées et les constantes numériques hors JSON.
- Le corps est plafonné à **594 944 octets** (512 Kio pour le contexte,
  64 Kio pour les intentions, 4 Kio pour la preuve et 1 Kio d’enveloppe).
  Le flux segmenté est également borné. Les jetons ASCII ont chacun
  leur plafond. Le tableau est limité à **128 intentions** et **64 Kio**
  pour sa représentation JSON compacte UTF-8 convertie au contrat B03.
  B03 refuse aussi les instantanés au-delà de **2 048 lignes** ou les
  catalogues au-delà de **4 096 statuts**.

### Jours, fragments et intentions

`jours` contient sept objets dans l’ordre du lundi au dimanche.
`jours_modifies` contient les dates civiles des jours dont l’état
ou les frontières éditables changent. Exemple d’un objet dans `jours`.

```json
{
  "jour": "2027-01-04",
  "intervalle": ["2027-01-03T23:00:00+00:00", "2027-01-04T23:00:00+00:00"],
  "visible": true,
  "fragments": [
    {
      "source": "9007199254740993",
      "jour": "2027-01-04",
      "debut": "2027-01-04T07:00:00.123456+00:00",
      "fin": "2027-01-04T09:00:00+00:00",
      "statut": "3"
    }
  ]
}
```

- `intervalle` représente `[debut, fin[` en UTC et vaut `null` si la
  date civile est inexistante dans le fuseau. `visible: false` implique
  `fragments: []`. Quand le jour est visible et existe, un tableau vide
  représente l’absence de déclaration. IND est une déclaration, avec
  l’identifiant du statut configuré par l’installation.
- Les instants sont des chaînes ISO 8601 UTC terminées par `+00:00`.
  `reference` est l’heure serveur de l’ouverture. `fuseau` donne le
  fuseau civil, par exemple `Europe/Paris`. Conserver les chaînes
  d’origine pour le rejeu, fractions de seconde comprises.
- `source` est le PK décimal de la ligne existante ou l’UUID de
  l’intention qui a produit le fragment provisoire. Pour une `cible`,
  recopier **les cinq champs exacts** du fragment renvoyé par le serveur,
  sans arrondir les bornes, convertir les identifiants en nombres ou
  repasser les instants par `Date.toISOString()`. Une source peut avoir
  plusieurs portions distinctes. Les références provisoires servent
  au rejeu et ne prédisent aucune clé de création en base.
- `intentions` est un tableau ordonné. Chaque élément a `type`, `id`
  et les champs ci-dessous. Omettre un champ facultatif conserve sa
  valeur. Une nouvelle heure utilise `["HH:MM"]`, ou `["HH:MM", 1]`
  et `["HH:MM", 2]` pour les occurrences de l’heure répétée.
  `["24:00"]` est admissible en fin de journée. B03 contrôle la date
  civile, la durée, la portée, le passé et le statut.

| `type` | Champs spécifiques |
| --- | --- |
| `ajouter` | `jour`, `debut`, `fin`, `statut` |
| `modifier` | `cible` et, facultativement, `debut`, `fin`, `statut` |
| `deplacer` | `cible`, `jour`, `debut`. Le moteur conserve la durée réelle. |
| `supprimer` | `cible` |

### Signatures et reçu

Le `contexte` est signé et horodaté. Sa validité pour préparer ou
appliquer une nouvelle opération est de **8 h**. Il lie l’auteur, la
cible et le lundi à l’instantané et à son périmètre de sécurité. La
`preuve` signée, valable **20 min** pour une nouvelle écriture, lie
l’UUID au contenu préparé. Traiter les deux chaînes comme opaques
côté client. La signature assure l’intégrité et leur contenu reste
lisible. Garder signatures, projections et intentions hors des URL
et des journaux clients. Les paramètres GET contiennent les identifiants
du périmètre et, pour le reçu, l’UUID de l’opération.

Le reçu durable provient de la transaction B03. Les compteurs portent
sur les mutations physiques et `avertissements` contient des codes
du moteur. Un résultat `sans_effet: true` a un reçu sans écriture de
disponibilité ni trace au journal métier.

```json
{
  "operation": "brouillon_hebdomadaire",
  "operation_id": "e1f70db9-88e5-4c52-81e6-97ec9bd13896",
  "profil_id": "21",
  "lundi": "2027-01-04",
  "creations": 1,
  "modifications": 0,
  "suppressions": 0,
  "avertissements": [],
  "sans_effet": false
}
```

### Statuts et codes

Une erreur contient `{"erreur":{"code":"…"}}`. Selon le motif B03
elle contient aussi `index` (position à partir de zéro dans
`intentions`) ou `jour` (date civile ISO), par exemple
`{"erreur":{"code":"jour_modifie","jour":"2027-01-04"}}`.
Les erreurs ne renvoient ni le contenu soumis, ni les messages
d’exception, ni l’état distant. Les 503 portent `Retry-After: 5`
en secondes.

| HTTP | Codes et interprétation |
| --- | --- |
| 400 | Requête invalide. `requete_invalide`, `profil_invalide`, `semaine_invalide`, `identifiant_operation_invalide`, `intentions_invalides`, `intention_invalide`, `contexte_invalide`, `preuve_invalide`, `preuve_incompatible`. Le service transmet aussi ses codes de saisie et de composition, notamment `identifiant_intention_invalide`, `jour_hors_semaine`, `date_civile_inexistante`, `heure_invalide`, `heure_inexistante`, `occurrence_requise`, `horaire_non_ambigu`, `duree_invalide`, `duree_saisie_inferieure_minute`, `plage_hors_jour_cible`, `debut_ecoule`, `fragment_passe`, `reference_fragment_invalide`, `statut_inconnu` et `statut_archive`. |
| 401 | `authentification_requise`. Session absente, expirée ou révoquée. Se reconnecter via le parcours existant. |
| 403 | `acces_refuse`, `changement_mot_de_passe_requis`, `csrf_invalide`. Contrôler la session et ses droits, ou renouveler le jeton CSRF via une ouverture valide lorsque le contrôle CSRF échoue. Une cible absente ou inaccessible produit le même refus générique. |
| 404 | `recu_introuvable`. Aucun reçu visible dans ce périmètre au moment de la lecture. Un reçu appartenant à un autre périmètre et un UUID inconnu produisent le même résultat de consultation. |
| 405 | `methode_interdite`. L’en-tête `Allow` indique l’unique méthode acceptée. |
| 409 | `contexte_expire`, `preuve_expire`, `epoque_modifiee`, `contexte_securite_modifie`, `statut_modifie`, `jour_modifie`, `reference_modifiee`, `rejeu_impossible`, `effets_modifies`, `brouillon_devenu_passe`, `operation_deja_enregistree`, `operation_reutilisee`. Ce dernier code signale un UUID indisponible pour ce contenu et ne donne aucun détail sur le reçu existant. |
| 413 | `corps_trop_volumineux`, `contexte_trop_volumineux`, `preuve_trop_volumineux`, `intentions_trop_volumineuses`, `trop_d_intentions`, `instantane_trop_volumineux`, `catalogue_trop_volumineux`. |
| 414 | `parametres_trop_volumineux`. |
| 415 | `format_non_pris_en_charge`. |
| 500 | `erreur_interne`. Incident inattendu. Après une tentative de confirmation, vérifier le reçu. |
| 503 | `contention` (verrou SQLite identifié sur une lecture ou une préparation), `etat_indisponible` (état serveur inutilisable), `ecriture_annulee` (annulation technique de la transaction), `resultat_incertain` (incident opérationnel pendant la confirmation, y compris verrou SQLite selon le contrat B03). |

### Séquence et reprise

1. Ouvrir la semaine avec, par exemple,
   `GET /api/disponibilites/brouillon/ouvrir/?profil_id=21&lundi=2027-01-04`.
   Conserver le contexte avec la projection de départ.
2. Préparer avec un corps tel que l’exemple ci-dessous. Les signatures
   de l’exemple sont des marqueurs à remplacer par les valeurs reçues.
3. Présenter l’aperçu renvoyé. À la confirmation explicite, renvoyer le
   même corps augmenté de `"preuve": "<preuve reçue>"`. L’ordre du
   tableau est significatif. Les espaces et l’ordre des propriétés
   JSON sont indifférents à l’empreinte B03.
4. Si la réponse de confirmation se perd, si son corps est illisible ou
   si l’issue est incertaine, conserver corps, preuve et UUID. Consulter
   `GET /api/disponibilites/brouillon/recu/?profil_id=21&lundi=2027-01-04&operation_id=e1f70db9-88e5-4c52-81e6-97ec9bd13896`.
   Si le reçu est visible, il confirme le résultat. Un 404 peut survenir
   pendant qu’une confirmation est encore en cours. Après l’attente
   indiquée le cas échéant, consulter à nouveau ou rejouer exactement
   la confirmation, avec le même UUID et la même preuve. Un rejeu après
   succès renvoie le reçu sans nouvelle écriture, même après expiration
   des signatures horodatées si elles sont encore vérifiables et que
   les droits courants le permettent. Garder une seule opération de
   confirmation en résolution pour ce brouillon.
5. Pour `preuve_expire` sans résultat enregistré, préparer à nouveau
   avec le même contexte, les mêmes intentions et le même UUID, puis
   présenter l’aperçu. Pour `contexte_expire` ou un conflit d’état,
   rouvrir et revoir explicitement les intentions sur les références
   fraîches. En cas d’issue encore inconnue, résoudre d’abord l’opération
   précédente. `operation_deja_enregistree` invite à consulter le reçu.
   Pour une validation invalide ou un accès refusé, conserver la
   distinction entre erreur de saisie, session, CSRF et habilitations.

```json
{
  "profil_id": "21",
  "lundi": "2027-01-04",
  "contexte": "<contexte reçu>",
  "operation_id": "e1f70db9-88e5-4c52-81e6-97ec9bd13896",
  "intentions": [
    {
      "type": "ajouter",
      "id": "6738d18c-35a6-4677-98e9-27c90c45e860",
      "jour": "2027-01-04",
      "debut": ["09:45"],
      "fin": ["11:45"],
      "statut": "3"
    }
  ]
}
```

### Activité de session

Une requête déclenchée directement par une action de l’utilisateur
peut envoyer `X-Dispo-Activite: utilisateur`. L’échéance glisse selon
B2B3-O02 pour une session persistante valide, si la réponse aboutit
et que la nouvelle échéance est postérieure. Si le navigateur fournit
Fetch Metadata, le site doit être `same-origin` et le mode
`same-origin` ou `cors`. Les préchargements sont exclus.
Les sessions navigateur et techniques gardent leurs plafonds.

L’en-tête indique l’intention du client et n’accorde aucun droit.
Le futur client doit l’omettre pour les requêtes automatiques, y
compris une consultation de reçu lancée en arrière-plan. Un GET
réussi sans cet en-tête ne prolonge pas l’échéance. Le mécanisme de
navigation HTML de B2B3-O02 reste applicable aux autres vues.
[Rapport B2B3-O02](LIVRAISON_MISSION_05_B2B3_O02.md)

## Fichiers principaux

- `app/planning/brouillon_http.py` et `app/planning/urls.py` portent les
  quatre routes, leur transport borné et la traduction des réponses B03.
- `app/config/settings.py`, `app/planning/erreurs.py` et
  `app/planning/securite_sessions.py` intègrent le traitement du
  transport, les erreurs CSRF et le renouvellement des sessions.
- `app/planning/services/transport_brouillon.py` partage le décodage
  JSON strict. `app/planning/services/confirmation_brouillon.py`
  nomme la limite existante de 4 Kio de la preuve pour la partager.
- `app/planning/test_brouillon_http.py` couvre les quatre routes et
  réutilise les jeux fictifs de B03.
- `ROADMAP.md`, `docs/PASSATION_CODEX.md`,
  `docs/SECURITE_COMPTES.md` et le présent rapport documentent la livraison.

## Vérifications

Les essais s’exécutent sur AsthePC avec Python 3.14.10, Django 5.2.19,
SQLite 3.51.2, les versions verrouillées et le backend SQLite du projet
en mode `IMMEDIATE`. Les réglages de test redirigent bases, médias
et statiques dans un répertoire temporaire, avec une clé fictive générée
à chaque commande. Les tests emploient exclusivement des données
fictives. Docker, le conteneur et les volumes de recette, le tag
`dispo-local-web:latest` et Morbox n’ont fait l’objet d’aucune opération.

| Vérification | Résultat |
| --- | --- |
| `test planning.test_brouillon_http --verbosity 2` | 16 recensés et réussis, aucun ignoré, 0,638 s. |
| Suite ciblée sur SQLite fichier, `--verbosity 2 --failfast` | 162 recensés, 161 réussis, 1 ignoré, aucun échec, 8,414 s. |
| Suite Django standard `test planning --verbosity 2 --failfast` avec base de test en mémoire | 1 189 recensés, 1 150 réussis, 39 ignorés, aucun échec, 75,709 s. |
| `collectstatic --noinput --verbosity 0`, `check`, `makemigrations --check --dry-run` | Réussis. Aucun problème Django ni migration à créer. |
| `git diff --check`, `git diff --cached --check` | Conformes. |

La suite fichier couvre `test_brouillon_http`,
`test_confirmation_brouillon`, `test_brouillon_disponibilites`,
`test_calcul_disponibilites`, `test_ecritures_disponibilites`,
`test_statuts_disponibilite`, `test_statut_systeme_ind`,
`test_securite_sessions` et `test_recette_disponibilites`, dans
l’application `planning`. Les deux tests B03 sur deux connexions
(même jour et jours indépendants) et les deux tests d’écriture
classique sur deux connexions sont réussis sur fichier. Le seul
test ignoré de cette suite, `ConcurrenceStatutsTests`, exige
explicitement `/data/test_concurrence.sqlite3`. Ce test du référentiel
n’a pas été relancé dans le conteneur.

Dans la suite globale standard, 38 tests exigent SQLite sur disque
ou les réglages de concurrence prévus par leur fixture. Ce total
inclut les quatre tests d’écriture du paragraphe précédent, qui
ont réussi sur fichier. Le dernier test ignoré relève des diagnostics
historiques suspendus pendant la refonte du planning et de la
couverture opérationnelle. Les conditions d’exclusion sont celles
du dépôt.

## Risques, limites et reprise des lots suivants

- L’observation B03-O02 reste ouverte pour C5.3. Les lectures B03
  d’ouverture et de préparation prennent un verrou SQLite `IMMEDIATE`
  même sans écriture métier. Mesurer la contention avant de choisir le
  mécanisme de rafraîchissement. Tester le changement de fuseau entre
  ouverture et confirmation lors de la recette C5.4, conformément à B03-O01.
- C5.2-B reprend le contexte de la page hebdomadaire et la V3 pour
  le montage et la sélection. Déterminer le raccordement des statuts
  d’affichage depuis le référentiel existant. La projection fournit les
  identifiants de statut, et le calendrier existant fournit la sélection
  de cible et de semaine.
- C5.2-C réutilise les références exactes et l’ordre des intentions pour
  les interactions, l’aperçu et l’historique local des gestes.
- C5.2-D raccorde la confirmation explicite, l’UUID stable, la résolution
  des réponses perdues et le cycle de vie du brouillon selon le CDC.
  Les clauses de renouvellement sont à intégrer et à vérifier avec les
  interactions réelles de ces lots. La recette graphique PC et mobile
  relève des sous-lots d’interface.
- Les protections globales de Django, du serveur HTTP et des proxys
  peuvent répondre avant les routes, par exemple lors d’une requête HTTP
  non sécurisée. Un client doit aussi traiter les réponses hors contrat,
  en particulier après l’envoi d’une confirmation.

## État Git final

Travail dans le répertoire local au HEAD
`91e1d357baaa691d7fbd68b7e905f3531b73a8e6` sur
`fonctionnalite/profils-agents`. Modifications livrées hors index.
Les trois éléments hors suivi initiaux ont conservé leurs empreintes.
Aucun commit, push ni merge. Le sous-lot attend la revue et la
validation humaines.

## Revue technique et validation C5.2-A

Revue ChatGPT du 11 décembre 2026.

Inspection du raccordement HTTP (262 lignes), des tests
HTTP (373 lignes), de la sécurité des sessions et des
modifications documentaires.

Contrôles satisfaisants :

- Limitation du transport HTTP et des flux sans longueur.
- Authentification, habilitations et CSRF.
- Renouvellement conditionnel des sessions persistantes.
- Confidentialité des réponses et des erreurs.
- Identifiants SQLite exacts sur 64 bits.
- Conservation des bornes avec microsecondes.
- Confirmation atomique, rollback et rejeu idempotent.
- Consultation sécurisée des reçus.
- Protection du passé et gestion des conflits.

Aucune anomalie bloquante relevée.
Validation technique sans correctif supplémentaire.

Les résultats des tests sont ceux de la livraison Codex :
16 tests HTTP réussis, 161 tests ciblés SQLite fichier
réussis et 1150 tests Django standard réussis.

Le test ConcurrenceStatutsTests ignoré sur SQLite fichier
avait été exécuté avec succès lors de B03. Il n'a pas
été relancé pendant C5.2-A.

Aucune recette graphique requise pour ce sous-lot.

### Points de vigilance transmis aux lots suivants

- C52A-O01 : réserver le signal X-Dispo-Activite aux
  interactions utilisateur réelles. Ne jamais le joindre
  aux requêtes automatiques de polling ou de consultation
  de reçu en arrière-plan. Contrôler en C5.2-C/D et C5.3.
- C52A-O02 : conserver les identifiants sous forme de
  chaînes et les références temporelles exactes.
  Ne pas reconstruire les références depuis les valeurs
  arrondies utilisées pour le rendu graphique. C5.2-C.
- C52A-O03 : traiter les réponses HTTP hors contrat,
  notamment après une confirmation potentiellement
  appliquée. Conserver la commande et son UUID jusqu'à
  résolution du résultat. C5.2-D.
- C52A-O04 : garantir la génération d'UUID avec une
  source aléatoire cryptographique, y compris dans
  l'environnement de recette HTTP local lorsque
  crypto.randomUUID() n'est pas disponible.
  Vérifier la compatibilité Firefox et HTTPS. C5.2-C/D.

B03-O01 et B03-O02 restent ouverts aux échéances
précédemment définies.

Prochain sous-lot : C5.2-B, structure graphique et
sélection, après autorisation explicite du responsable.

Aucune activation de l'instance locale nécessaire
pour la validation de C5.2-A.
