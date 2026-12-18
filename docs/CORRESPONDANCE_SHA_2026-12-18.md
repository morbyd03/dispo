# Correspondance des SHA · neutralisation documentaire du 18 décembre 2026

Avant la première publication des travaux des missions 04 quinquies à
05 C6.3b, l’historique **non publié** de `fonctionnalite/profils-agents`
a été réécrit pour retirer des informations d’exploitation privées. Ce
document permet de retrouver chaque commit cité par son ancien SHA.
Réalisé avec la collaboration de ChatGPT (OpenAI), Codex et Claude Code.

## Périmètre

- **Base publiée conservée** : `5a6e3b8`. L’historique déjà présent sur
  GitHub n’a pas été modifié.
- **Commits 1 et 2 inchangés** : `6f6a43c` et `9ce47cc`.
- **Commits 3 à 49 réécrits** : 47 commits. Seuls changent 17 fichiers
  documentaires et de données de démonstration, et uniquement par les
  remplacements ci-dessous.
- **Inchangés** : ordre, auteurs, adresses, dates et messages des 49 commits,
  ainsi que l’arbre `app/` (sources applicatives et contexte de construction
  Docker), les captures et tous les fichiers binaires.

| Information retirée | Remplacement |
|---|---|
| Adresse du réseau local | `192.0.2.10`, adresse réservée à la documentation (RFC 5737) |
| Chemin personnel du dépôt | `~/Projets/dispo` |
| Dossier des sauvegardes locales | `<sauvegardes-locales>` |
| Horodatage et suffixe aléatoire des sauvegardes | `<horodatage>`, l’étape (par exemple `avant-c1`) étant conservée |
| Nom des bases SQLite sauvegardées | `dispo_<horodatage>.sqlite3` |
| Système, ports, réseau et essais DNS du serveur d’hébergement | Mention générique, sans ces détails |
| Numéros de téléphone de la galerie C6.2-E | Plage `06 39 98` réservée par l’Arcep aux œuvres de fiction |

Les informations générales sur le centre, la commune de première mise en
service et le domaine de préproduction, déjà publiques, sont conservées.
Les numéros fictifs des tests applicatifs et des captures seront traités par
un commit ordinaire. [Règles de confidentialité](../CONTRIBUTING.md#documents-destinés-au-dépôt-public)

## Lecture des anciennes références

Les rapports de livraison, audits et passations antérieurs à cette date
conservent leurs SHA d’origine, ainsi que deux messages de commit. Pour un
SHA compris dans la table, utiliser le nouveau SHA de la même ligne. Les
références courantes de reprise ont été actualisées dans la
[passation](PASSATION_CODEX.md), la [feuille de route](../ROADMAP.md) et le
[rapport C6.3b](LIVRAISON_MISSION_05_C6_3B.md).

L’image `dispo-local-web:mission-05-c6-3b-final`, construite à partir de
l’ancien `342a8a4`, correspond au nouveau `5018053` : l’arbre `app/` est
identique.

L’historique d’origine est conservé hors du dépôt public, dans une
sauvegarde vérifiée et une référence locale qui n’est jamais publiée.

## Table abrégée

| N° | Ancien | Nouveau | Date | Commit |
|---|---|---|---|---|
| 1 | `6f6a43c` | `6f6a43c` | 2026-12-02 | Harmoniser l'annuaire et les fiches individuelles des agents |
| 2 | `9ce47cc` | `9ce47cc` | 2026-12-03 | Mission 04 quinquies C2 : harmonisation des matrices et gestion directe des qualifications |
| 3 | `7099bf2` | `110260d` | 2026-12-07 | Mission 04 quinquies C3 : gestion des profils et des habilitations |
| 4 | `6e61ccc` | `08f2c3f` | 2026-12-08 | Mission 04 quinquies C4 : demandes, journal et harmonisation des interfaces |
| 5 | `853caa4` | `1ee3b63` | 2026-12-08 | Mission 04 quinquies C4-bis : demandes groupees et consultation du journal |
| 6 | `0fb991d` | `084a0e3` | 2026-12-08 | Mission 04 sexies A et B : audit et referentiel ergonomique |
| 7 | `cc82ecb` | `486da48` | 2026-12-08 | Mission 04 sexies C1 : fondations graphiques |
| 8 | `dbaa581` | `bcbb665` | 2026-12-08 | Mission 04 sexies C2 : structure et navigation |
| 9 | `f516999` | `4263859` | 2026-12-09 | Mission 04 sexies C3 : composants communs et ergonomie |
| 10 | `0fb2f91` | `302ca0f` | 2026-12-09 | Mission 04 sexies D : harmonisation generale des interfaces |
| 11 | `2b236fe` | `c8eeed8` | 2026-12-09 | Mission 04 sexies E : recette globale et cloture ergonomique |
| 12 | `61419db` | `2fc9d97` | 2026-12-09 | Mission 05 A : audit et arbitrages du moteur de disponibilites |
| 13 | `b1e6a50` | `9a7b441` | 2026-12-09 | Mission 05 B1 : moteur temporel et plans de disponibilites |
| 14 | `280d281` | `56d2334` | 2026-12-09 | Technique : adoption de Python 3.14 |
| 15 | `a4835d5` | `ef4e1b4` | 2026-12-09 | Mission 05 B2-B3 : ecritures transactionnelles et habilitations des disponibilites |
| 16 | `da30a94` | `3418cd7` | 2026-12-10 | Securite B2B3-O02 : simplification de l authentification et des sessions |
| 17 | `3aff342` | `b8e6402` | 2026-12-10 | Mission 05 B4 : generation de donnees fictives et mesures de performances |
| 18 | `aa8cc24` | `fe07e04` | 2026-12-10 | Mission 05 C0 : regeneration des disponibilites de recette |
| 19 | `235a145` | `ac172c4` | 2026-12-10 | Mission 05 C1 : socle commun des calendriers personnels |
| 20 | `bc12742` | `3817653` | 2026-12-10 | Mission 05 C2 : calendrier personnel hebdomadaire sur ordinateur |
| 21 | `59f9339` | `cd2b08c` | 2026-12-10 | Mission 05 C3 : calendriers personnels mobiles |
| 22 | `e4c1e40` | `4da70a8` | 2026-12-11 | Mission 05 C4 : calendrier mensuel et navigation mobile commune |
| 23 | `c6dad7f` | `935ef6a` | 2026-12-11 | Mission 05 C5.1-B01 : statut systeme IND |
| 24 | `acfd43f` | `26b795f` | 2026-12-11 | Mission 05 C5.1-B02 : composition du brouillon hebdomadaire |
| 25 | `903a44f` | `91de123` | 2026-12-11 | Mission 05 C5.1-B03 : confirmation transactionnelle du brouillon |
| 26 | `91e1d35` | `17e883d` | 2026-12-11 | Documentation : vision strategique et recentrage de la v0.2 |
| 27 | `3237e73` | `301c968` | 2026-12-11 | Mission 05 C5.2-A : raccordement HTTP du brouillon hebdomadaire |
| 28 | `48a6951` | `6374f27` | 2026-12-11 | Mission 05 C5.2-B : structure graphique de l'editeur hebdomadaire |
| 29 | `d3009d1` | `d98c723` | 2026-12-12 | Mission 05 C5.2-C : composition interactive du brouillon hebdomadaire |
| 30 | `d7c0228` | `bc12b46` | 2026-12-12 | Mission 05 C5.2-D : enregistrement et cycle de vie du brouillon |
| 31 | `956652f` | `e11cda8` | 2026-12-12 | Mission 05 C5.3 : synchronisation, concurrence et evolution temporelle |
| 32 | `8c1f44a` | `65fc07f` | 2026-12-12 | Mission 05 E : consolidation du cahier des charges |
| 33 | `d734077` | `8eedcd8` | 2026-12-12 | Mission 05 C5.4 : consolidation et recette d'integration |
| 34 | `fc26ec4` | `e07c3b7` | 2026-12-12 | Mission 05 D : livrer le formulaire commun de déclaration |
| 35 | `a8ced73` | `d8c68bb` | 2026-12-12 | Documentation : élargir le lot C6 et rétablir l’ordre des missions |
| 36 | `19e0999` | `07da949` | 2026-12-13 | Documentation : conserver l'expertise du cadrage C6.1 |
| 37 | `3bcfb68` | `e5b2481` | 2026-12-13 | Documentation : consolider C6 après les retours des agents |
| 38 | `b41038a` | `bbb9c73` | 2026-12-13 | Mission 05 C6.2-A : socle de la galerie comparative et inventaire des matrices |
| 39 | `b88d492` | `a0374bc` | 2026-12-13 | Mission 05 C6.2-B : galerie comparative et arbitrages des frises PC |
| 40 | `1183393` | `049af45` | 2026-12-13 | Mission 05 C6.2-C : galerie des commandes et de la navigation PC |
| 41 | `2eae942` | `b21c2fc` | 2026-12-13 | Mission 05 C6.2-D : galerie des calendriers mobiles et sélecteur à roues |
| 42 | `e6ce308` | `1d2de4e` | 2026-12-13 | Mission 05 C6.2-E : galerie des composants administratifs |
| 43 | `0d8d547` | `a677f97` | 2026-12-13 | Mission 05 C6 : navigation mobile configurable entre les vues |
| 44 | `74c72d0` | `904dc03` | 2026-12-13 | Mission 05 C6 : sélecteur de vues mobiles facultatif |
| 45 | `884b43f` | `326201f` | 2026-12-13 | Mission 05 C6.2-F : galerie des matrices et premières corrections ergonomiques |
| 46 | `ff849b7` | `8ddcbdd` | 2026-12-14 | Mission 05 C6.2-F : validation et consolidation de la galerie des matrices |
| 47 | `4772d41` | `00124a5` | 2026-12-14 | Mission 05 C6.2-G : identité visuelle et clôture de la galerie comparative |
| 48 | `e1a0c32` | `b96d996` | 2026-12-17 | Mission 05 C6.3a : fondations graphiques communes et accessibilité |
| 49 | `342a8a4` | `5018053` | 2026-12-18 | Mission 05 C6.3b : navigation, composants administratifs et matrices |

## SHA complets

| N° | Ancien SHA | Nouveau SHA |
|---|---|---|
| 1 | `6f6a43ce527b47a79f83aca6731c11f9eefa28fc` | `6f6a43ce527b47a79f83aca6731c11f9eefa28fc` |
| 2 | `9ce47cc2295dab9bf19e950a410fc2d7ab75b89e` | `9ce47cc2295dab9bf19e950a410fc2d7ab75b89e` |
| 3 | `7099bf296847500b98efa5b2b7b917a2cdb66859` | `110260dda91b087386b4ed3b7df841d6e733f2a0` |
| 4 | `6e61ccc21786012e82485fbcd163e0faf403e19c` | `08f2c3f2f65a9e450bd65513bc4119779e7dcc7b` |
| 5 | `853caa4003834c450c316a937e4e7cbaa3e32209` | `1ee3b63027e131e982d5be127689faf790d325ad` |
| 6 | `0fb991dd2ef1fcf2fffc6d825a4df41c95c5348f` | `084a0e3c579c4ccedc9236ce459b5fab1429451c` |
| 7 | `cc82ecbb1fbbb48c48be8d002dba0a3eb840834d` | `486da48f67427cd46f2b1d6714d4a7a02bcd9540` |
| 8 | `dbaa5819d43518965d965547d35a9985f08c0c44` | `bcbb66598af7982293b2715df12b6ea75a3bf184` |
| 9 | `f516999dc28956c8b07a2fbff4802563abaa0ddf` | `4263859685f48e403a834d97526e3b226287e65f` |
| 10 | `0fb2f91259fc4f940da1c626cbef9a4ac07621a4` | `302ca0f60af3077a904f80311fa0584b4f56b440` |
| 11 | `2b236fe762786f59cf9e3b1db3fc85b9e51ab7bc` | `c8eeed837a651af5d64dc599e22a8b4b5801c04d` |
| 12 | `61419db3b635b92359c8475942ccb2d203615f91` | `2fc9d97a0af8e95fd0dcb5e423c8dcfb8fbf4a59` |
| 13 | `b1e6a50769297f1d928d3bc2d0d663f4c0f22f34` | `9a7b441a72fc07d9e3e4f33b6b7ef37f9e2380c2` |
| 14 | `280d28111260b44bfd4f0433a69581e219aa6136` | `56d2334af19a0f74b8a9f7e4f748c697e9ef6998` |
| 15 | `a4835d506e5c671db6c560ba1bba45ca1603b16d` | `ef4e1b422efefc20edf4033ab9dbc104a4b20dce` |
| 16 | `da30a949aa25d9bbb8aba23f967afe8e99bd98ba` | `3418cd75153240e046c716ec99514f479b04e067` |
| 17 | `3aff34283d110e6157285f8ff1a5cc3702734251` | `b8e640265b673982e2725e61d6ed68340e9e5fb5` |
| 18 | `aa8cc24e22a440d24cfd5111646e3f01d42c51ef` | `fe07e0426b49e1ab5c3cd6c29460c6fb1ef2b696` |
| 19 | `235a145e8a9787b2b00098972487f9e92b55a7db` | `ac172c4d8ea7064fbe1fce07942b507371acafb2` |
| 20 | `bc12742caec408c0faa0b291279da67db7f32c1c` | `38176539e64941d40341b6a70d0d473a7cd641d9` |
| 21 | `59f93394429b1143626bd27111425495b6df64f3` | `cd2b08ca277b03d81d4cb02253258c042155208b` |
| 22 | `e4c1e4019b0e256b34251ad6c5e3da041b2fce33` | `4da70a8b24e8f8ccd347469246b19f858f0f8856` |
| 23 | `c6dad7fb73f92772d4e2eaabbdffbcaead058b0f` | `935ef6af3eff6a7e5d8a8af5745cb93422f60700` |
| 24 | `acfd43fdb9ddc732a45e63fd1ac1d4b393654ec9` | `26b795fa0f191f50788fbaa104f10aa236dc2a91` |
| 25 | `903a44fab9349fef46079ea5d7d77163a7fdf1f0` | `91de123cc56edead6696d72bfd6911989c61ef33` |
| 26 | `91e1d357baaa691d7fbd68b7e905f3531b73a8e6` | `17e883d1e5b59c4aef4ce415b4d153eaf8ea35b5` |
| 27 | `3237e73127b24820357acd01b6e19f27f2c7f196` | `301c96861fa061643f9d19542ba743fa54eaa4c7` |
| 28 | `48a69514036f18f9acfd3a2e3817b80b41ffc692` | `6374f279311405b2d900480d49f47055c94bd1c2` |
| 29 | `d3009d15211ba3fcdba317561f1e49dc6b1d7704` | `d98c72366d173c7922fda35b3d9157b1c656ac33` |
| 30 | `d7c02287f926c786501e2ea8230dd33b926692eb` | `bc12b462a0778d1977f985961784abe2c2ed9926` |
| 31 | `956652f3ed2e968507981df9b9cc58115872f97e` | `e11cda82d1f1f6efcb938a323a389bf960c1714a` |
| 32 | `8c1f44a7ed5e68205f26cc1380cc3af683af48cc` | `65fc07f1ed55ea399ff86f836198c2be00ae69d8` |
| 33 | `d73407790194a4f2ed0bf322cfd2ad4dcfe1065d` | `8eedcd85bb789253cf11bbd443b645f2e79c641a` |
| 34 | `fc26ec45e7b0eeb0b7e67ea3e9251ec88b982abc` | `e07c3b706a570229b8c331f33fbecee7ff26ce04` |
| 35 | `a8ced73c12af4a1e19d2edb51e7ce933281eb736` | `d8c68bb57118dc604be7c5a465ed84429710cffd` |
| 36 | `19e09990d8e8e310d6d570ca2d5c5fe92eda3c36` | `07da949b032340fa011d1a09dbeb412fd370a948` |
| 37 | `3bcfb684983fcc8a235449a3d38ae582ee3ad714` | `e5b24816df1f9bda583ea58c82a6ad17719971bd` |
| 38 | `b41038a7f48e76aa65dc628ab449742a63167cb2` | `bbb9c73028a965115f688399fc74927f9974e5b5` |
| 39 | `b88d4926fa3ca84b07f200ba6b1c52e2ffd9d147` | `a0374bce768c2ab23230457a45233d2427c760e6` |
| 40 | `118339373e1df937484ddf0f2a59b7231a6847d2` | `049af45bb7aebd16c2b265c550e503082253e2a6` |
| 41 | `2eae942ba4fce96219b36c22b3655e8d3c878955` | `b21c2fc11a2f1f0539a92f401943c2a747a49cc2` |
| 42 | `e6ce308978572bc8908a09b870edef442bb252f5` | `1d2de4eeba04ccc9da9bcd0e77592b2a8c8b04cd` |
| 43 | `0d8d5470ee7dfad760f0c24aebf541415d3b6477` | `a677f97ba88c91491d73df76ac56e7b283bc797e` |
| 44 | `74c72d073eb45b071d4adc43ce6eaba2478382e9` | `904dc03fc51533863e3267871026a99ae980af3c` |
| 45 | `884b43f5528d943d5a004e5089eb46121bbb0264` | `326201fc6c9e67a801585a51903cd4c53d35babf` |
| 46 | `ff849b78045a428aff3c2eea1d2249c5f45d2af5` | `8ddcbdd0122ff9d89980acc1b9ed8565869a9792` |
| 47 | `4772d4134f14c32def2b81d5d3f18e0b0e61d57a` | `00124a5fafdde1c4c4c87640e326806ef179fa7c` |
| 48 | `e1a0c32e209d3e15a57676d9756cf657ad456715` | `b96d996627d67b0c32003c09fe13a9799fb0ad05` |
| 49 | `342a8a4ef88f96908ed6eae0a739f597e234befa` | `5018053eb0cd40681a39528c497b7afb52de2a14` |
