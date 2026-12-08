"""Construit les données locales de la galerie et vérifie les preuves."""
import ast
import csv
import hashlib
import json
import re
import struct
from collections import Counter, defaultdict
from pathlib import Path

AUDIT = Path(__file__).resolve().parents[1]
DEPOT = AUDIT.parents[2]
DONNEES = AUDIT / "donnees"


def lire_table(nom, champs):
    contenu = (AUDIT / "scripts" / (nom + ".txt")).read_text()
    for ligne in contenu.splitlines():
        if ligne and not ligne.startswith("#"):
            yield dict(zip(champs.split(), ligne.split("|"), strict=True))


def tsv(nom, champs, lignes):
    with (AUDIT / nom).open("w", newline="") as fichier:
        writer = csv.writer(fichier, delimiter="\t", lineterminator="\n")
        writer.writerow(champs)
        writer.writerows(lignes)


def enregistrer(nom, objet):
    (DONNEES / nom).write_text(json.dumps(objet, ensure_ascii=False, indent=2) + "\n")


def png(chemin):
    with (AUDIT / chemin).open("rb") as fichier:
        entete = fichier.read(24)
    assert entete[:8] == b"\x89PNG\r\n\x1a\n", chemin
    return struct.unpack(">II", entete[16:24])


def raccourci_capture(capture):
    return {cle: capture[cle] for cle in
            ("id", "etat", "largeur", "hauteur", "theme", "fichier", "entiere", "statut")}


def format_capture(capture):
    return f"{capture['largeur']}×{capture['hauteur']} {capture['theme']}"


def traiter_captures():
    sources = {}
    toutes = {}
    controles = defaultdict(list)
    echecs = defaultdict(list)
    for chemin in sorted(DONNEES.glob("mesures-*.json")):
        document = json.loads(chemin.read_text())
        sources[chemin] = document
        for c in document["captures"]:
            cle = c["id"], c["etat"], c["largeur"], c["theme"]
            toutes.setdefault(cle, c)
        for obj in document["controles"]:
            resultat = obj["resultat"]
            if obj["controle"] == "Réponse de la première validation fictive" and not resultat.get("redirect"):
                continue
            if obj not in controles[obj["id"]]:
                controles[obj["id"]].append(obj)
        for obj in document["echecs"]:
            echecs[obj["id"]].append(obj["probleme"])

    # Une copie exacte conserve ses références de scénario via un seul fichier PNG.
    ordre = lambda p: ("/ERR-01/" not in p and "/JRN-01/" not in p,
                       not Path(p).name.startswith("initial-"), p)
    fichiers = sorted({c[k] for c in toutes.values() for k in ("fichier", "entiere") if c[k]}, key=ordre)
    premier = {}
    doublons = {}
    for nom in fichiers:
        fichier = AUDIT / nom
        assert fichier.is_file(), nom
        empreinte = hashlib.sha256(fichier.read_bytes()).hexdigest()
        canonique = premier.setdefault(empreinte, nom)
        if canonique != nom:
            doublons[nom] = canonique

    for chemin, document in sources.items():
        modifie = False
        for c in document["captures"]:
            for cle in ("fichier", "entiere"):
                if c[cle] in doublons:
                    c[cle] = doublons[c[cle]]
                    modifie = True
        if modifie:
            chemin.write_text(json.dumps(document, ensure_ascii=False, separators=(",", ":")) + "\n")
    chemin_doublons = DONNEES / "captures-partagees.json"
    existants = json.loads(chemin_doublons.read_text()) if chemin_doublons.exists() else {}
    existants.update(doublons)
    enregistrer(chemin_doublons.name, existants)
    for nom in doublons:
        (AUDIT / nom).unlink()

    par_interface = defaultdict(list)
    for c in toutes.values():
        largeur, hauteur = png(c["fichier"])
        assert (largeur, hauteur) == (c["largeur"], c["hauteur"]), c["fichier"]
        if c["entiere"]:
            assert png(c["entiere"])[1] > hauteur, c["entiere"]
        par_interface[c["id"]].append(c)
    for captures in par_interface.values():
        captures.sort(key=lambda c: (c["etat"] != "initial", c["etat"], -c["largeur"], c["theme"]))
    references = {c[k] for c in toutes.values() for k in ("fichier", "entiere") if c[k]}
    orphelins = sorted(set(p.relative_to(AUDIT).as_posix() for p in (AUDIT / "captures").rglob("*.png")) - references)
    if orphelins:
        raise ValueError(f"Captures sans fiche de mesure {orphelins}")
    return par_interface, controles, echecs, references


def mesurer_grille(fiche, c, observations):
    if not c:
        texte = fiche["bilan"]
        return [fiche["id"], "", "", *(texte for _ in range(9)), "", ""]
    m = c["mesure"]
    ratio = []
    for couleurs in m["contrastes"]:
        if not couleurs:
            continue
        def luminance(rgb):
            valeurs = [float(v) / 255 for v in re.findall(r"[\d.]+", rgb)[:3]]
            poids = (0.2126, 0.7152, 0.0722)
            return sum(p * (v / 12.92 if v <= .04045 else ((v+.055)/1.055)**2.4)
                       for p, v in zip(poids, valeurs, strict=True))
        try:
            avant, fond = sorted(map(luminance, couleurs[:2]))
            if "rgba" not in couleurs[1] or couleurs[1].endswith(", 1)"):
                ratio.append(f"{couleurs[3] or 'élément relevé'} {couleurs[2]}, {(fond+.05)/(avant+.05):.2f}")
        except ValueError:
            pass
    interne = ", ".join(f"{e[0]} {e[1]}/{e[2]} px" for e in m["conteneurs"] if e[2] > e[1] + 5)
    actions = ", ".join(f"{e[1]} ({e[2]} px)" for e in m["actions"] if e[1]) or "Actions à examiner sur la capture"
    noms = ", ".join(f"{t[0]} {t[1]}" for t in m["titres"][:5])
    fixes = ", ".join(f"{e[0]} {e[1]} {e[2]} px" for e in m["fixes"])
    labels = ", ".join(e[1] or e[0] for e in m["controlesSansLibelle"])
    return [
        fiche["id"], c["etat"], format_capture(c),
        f"Document {m['titre']} · {noms or m['resume'][:160]}",
        " · ".join(ratio) or "Contraste et lisibilité à examiner sur la capture",
        actions,
        f"{m['theme']} · {m['imagesCassees']} image(s) visible(s) en échec DOM",
        f"Document {m['largeur']} × {m['hauteur']} CSS, défilement page {m['defilement']} px",
        f"{m['url']} · rubriques actives {', '.join(m['actif']) or 'aucune relevée'}",
        f"Excès document {max(0,m['largeur']-c['largeur'])} px · conteneurs {interne or 'aucun relevé'} · barres {fixes or 'aucune relevée'}",
        f"Contrôles à libellé à vérifier {labels or 'aucun dans l’échantillon DOM'} · repères {noms or 'aucun H1–H3 dans la zone'}",
        f"Compte {fiche['compte']}, état {c['etat']}, HTTP {c['statut']} · {m['resume']}",
        " ".join(observations), c["fichier"],
    ]


def dresser_routes():
    mapping = {ligne["nom"]: ligne["fiches"] for ligne in lire_table("routes", "nom fiches")}
    lignes = []
    for nom in ("app/config/urls.py", "app/planning/urls.py"):
        arbre = ast.parse((DEPOT / nom).read_text())
        routes = next(n.value for n in arbre.body if isinstance(n, ast.Assign)
                      and any(isinstance(c, ast.Name) and c.id == "urlpatterns" for c in n.targets))
        for route in routes.elts:
            appel = ast.unparse(route.args[1])
            nom_route = next((k.value.value for k in route.keywords if k.arg == "name"), None)
            cle = nom_route or ("planning.urls" if appel.startswith("include") else appel)
            lignes.append([nom, route.lineno, "/" + route.args[0].value, cle, appel, mapping[cle]])
    tsv("routes.tsv", ["Source", "Ligne", "Route", "Identifiant Django", "Vue", "Interfaces"], lignes)
    return len(lignes)


def dresser_gabarits(interfaces):
    templates = DEPOT / "app/planning/templates"
    sources = sorted(p for p in templates.rglob("*") if p.is_file())
    extensions = re.compile(r'''{%(?:\s+)(?:include|extends)\s+["']([^"']+)''')
    gabarits = {}
    for chemin in sources:
        nom = chemin.relative_to(templates).as_posix()
        texte = chemin.read_text()
        enfants = set(extensions.findall(texte))
        feuilles = set(re.findall(r"planning/css/[\w.-]+\.css", texte))
        scripts = set(re.findall(r"planning/(?:js|vendor)/[\w/.-]+\.js", texte))
        gabarits[nom] = [enfants, feuilles, scripts, set()]
        for fiche in interfaces:
            if any(g == nom or g == chemin.name for g in fiche["gabarits"].split(", ")):
                gabarits[nom][3].add(fiche["id"])
    initiales = {nom: set(valeurs[3]) for nom, valeurs in gabarits.items()}
    for _ in range(6):
        for enfants, _, _, parents in gabarits.values():
            for enfant in enfants & gabarits.keys():
                gabarits[enfant][3].update(parents)
    tsv("gabarits.tsv", ["Gabarit", "Inclus ou étendu", "CSS", "JavaScript", "Interfaces directes",
                         "Interfaces par inclusion", "Qualification"],
        ([nom, " ".join(sorted(enfants)), " ".join(sorted(css)), " ".join(sorted(js)),
          " ".join(sorted(initiales[nom])), " ".join(sorted(ids - initiales[nom])),
          "Rattaché à l’inventaire" if ids else "Sans rattachement calculé, voir COMPOSANTS.md"]
         for nom, (enfants, css, js, ids) in gabarits.items()))
    return len(gabarits)


def construire():
    captures, controles, echecs, pngs = traiter_captures()
    interfaces = list(lire_table("interfaces", "id famille type compte mode route nom but droits gabarits etats"))
    fiches = {f["id"]: f for f in interfaces}
    assert len(fiches) == len(interfaces)
    decision = {l["id"]: l for l in lire_table("couverture", "id statut bilan")}
    observations = list(lire_table("observations", "id nature priorite portee criteres interfaces configurations titre constat consequence piste preuves"))
    par_interface = defaultdict(list)
    for obs in observations:
        obs["interfaces"] = obs["interfaces"].split()
        obs["images"] = []
        for id_fiche in obs["interfaces"]:
            assert id_fiche in fiches
            par_interface[id_fiche].append(obs)
        for preuve in obs["preuves"].split():
            id_fiche, _, cas = preuve.partition("@")
            images = [c for c in captures[id_fiche] if not cas or c["etat"] == cas]
            assert images, preuve
            choix = next((c for c in images if c["largeur"] == 320 and c["theme"] == "sombre"), images[0])
            obs["images"].append(raccourci_capture(choix))

    relevements = []
    inventaire = []
    ordre = ["Connexion", "Navigation", "Profil", "Annuaire et agents", "Disponibilités",
             "Référentiels", "Matrices collectives", "Habilitations", "Demandes",
             "Journal", "Échanges CSV", "Erreurs", "Django technique"]
    interfaces.sort(key=lambda f: (ordre.index(f["famille"]), f["id"]))
    couverture = Counter()
    for fiche in interfaces:
        ref = fiche["id"]
        c = captures[ref]
        recu = controles[ref]
        if ref in decision:
            statut, bilan = (decision[ref][k] for k in ("statut", "bilan"))
        elif c or recu:
            statut, bilan = "Audité", "Parcours ou variante de référence examiné dans les configurations prévues pour cette fiche."
        else:
            statut, bilan = "Non examiné", "Inventaire et lecture du code. Aucun rendu ou contrôle d’exécution exploitable."
        if fiche["mode"] == "6":
            ensembles = Counter(x["etat"] for x in c)
            if max(ensembles.values(), default=0) < 6:
                statut, bilan = "Partiel" if c or recu else "Non examiné", "Couverture des six configurations incomplète. " + bilan
        if ref in ("DJA-25", "DJA-33"):
            bilan = "Redirection observée vers le journal fonctionnel. Pas de gabarit visuel autonome."
        if ref in ("PRF-16","AGN-16","DIS-11","CSV-05","ERR-07","HAB-14"):
            bilan = "Réponse HTTP observée dans Firefox. Consultez le résultat du contrôle et, pour les ressources intégrées, les fiches liées."
        if not c and not recu:
            bilan += " " + fiche["etats"]
        if c:
            css_largeurs = sorted({format_capture(x) for x in c})
            bilan += " Configurations représentées " + ", ".join(css_largeurs) + "."
        couverture[statut] += 1
        ids = [obs["id"] for obs in par_interface[ref]]
        for x in c or [None]:
            relevements.append(mesurer_grille({**fiche,"bilan":bilan}, x, ids))
        inventaire.append([ref, fiche["famille"], fiche["type"], fiche["nom"], fiche["route"], fiche["but"],
                          fiche["compte"], fiche["droits"], fiche["gabarits"], fiche["etats"], statut, bilan,
                          " ".join(ids), " ".join(dict.fromkeys(x[k] for x in c for k in ("fichier","entiere") if x[k]))])
        fiche.update(statut=statut, bilan=bilan, observations=par_interface[ref], controles=recu,
                     captures=[raccourci_capture(x) for x in c])

    tsv("interfaces.tsv", ["ID","Famille","Type","Nom","Route ou parcours","Finalité","Compte fictif","Habilitations",
                           "Gabarits et composants","États examinés ou visés","Statut","Limites et méthode","Observations","Captures"], inventaire)
    tsv("observations.tsv", ["ID","Nature","Priorité","Portée","Critères","Interfaces","Configurations","Titre","Constat",
                             "Conséquence","Piste soumise à arbitrage","Preuves PNG"],
        ([o["id"],o["nature"],o["priorite"],o["portee"],o["criteres"]," ".join(o["interfaces"]),o["configurations"],
          o["titre"],o["constat"],o["consequence"],o["piste"]," ".join(c["fichier"] for c in o["images"])] for o in observations))
    tsv("grille.tsv", ["ID","État","Configuration","A Compréhension","B Lisibilité","C Actions","D Cohérence",
                       "E Occupation","F Navigation","G Mobile","H Accessibilité","I Habilitations et états",
                       "Observations liées","Capture"], relevements)
    nombre_routes = dresser_routes()
    nombre_gabarits = dresser_gabarits(interfaces)
    familles = Counter(f["famille"] for f in interfaces)
    natures = Counter(o["nature"] for o in observations)
    priorites = Counter(o["priorite"] for o in observations)
    matrice = {nature: {f"P{i}": sum(o["nature"] == nature and o["priorite"] == f"P{i}" for o in observations)
                       for i in range(4)} for nature in natures}
    synthese = dict(total=len(fiches), routes=nombre_routes, gabarits=nombre_gabarits,
                    familles=familles, couverture=couverture, captures=len(pngs),
                    vues=sum(len(c) for c in captures.values()), pages_entieres=sum("-entiere.png" in p for p in pngs),
                    natures=natures, priorites=priorites, observations_par_nature_et_priorite=matrice)
    rediger_bilan(synthese, interfaces)
    enregistrer("bilan.json", synthese)
    catalogue = dict(synthese, interfaces=interfaces, observations=observations)
    (DONNEES / "catalogue.js").write_text("window.auditSexiesA = " + json.dumps(catalogue, ensure_ascii=False, separators=(",", ":")) + ";\n")
    enregistrer("tentatives.json", {ref: liste for ref,liste in echecs.items()})
    return synthese


def rediger_bilan(synthese, interfaces):
    rapport = AUDIT / "RAPPORT.md"
    if not rapport.exists():
        return
    total = synthese["total"]
    statut = synthese["couverture"]
    photos = synthese["captures"]
    entieres = synthese["pages_entieres"]
    six = sum(any(n >= 6 for n in Counter(c["etat"] for c in f["captures"]).values()) for f in interfaces)
    visuelles = sum(bool(f["captures"]) for f in interfaces)
    paragraphes = [
        f"**{total} interfaces recensées** au travers de {synthese['routes']} déclarations d’URL "
        f"et {synthese['gabarits']} gabarits du dépôt. Les entrées Django incluent les vues générées "
        "par le site d’administration. Les alias et ressources sont identifiés séparément dans l’inventaire.",
        f"**{statut['Audité']} auditées sur le périmètre défini**, **{statut['Partiel']} partiellement auditées** "
        f"et **{statut['Non examiné']} entièrement non examinée(s)**. "
        f"{visuelles} interfaces ont une capture et {six} présentent au moins un état dans les six configurations.",
        f"**{photos} captures PNG distinctes**, dont **{entieres} de page entière**. "
        f"Les {synthese['vues']} rattachements de vues à un état ou une interface partagent les mêmes fichiers "
        "lorsque les pixels sont identiques.",
        "| Famille | Recensées | Auditées | Partielles | Non examinées |\n| --- | ---: | ---: | ---: | ---: |",
    ]
    familles = []
    for famille, nombre in synthese["familles"].items():
        comptes = Counter(f["statut"] for f in interfaces if f["famille"] == famille)
        familles.append(f"| {famille} | {nombre} | {comptes['Audité']} | {comptes['Partiel']} | {comptes['Non examiné']} |")
    paragraphes[-1] += "\n" + "\n".join(familles)
    lignes = ["| Nature des observations | P0 | P1 | P2 | P3 | Total |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    priorites = [f"P{i}" for i in range(4)]
    for nature, repartition in synthese["observations_par_nature_et_priorite"].items():
        colonnes = " | ".join(str(repartition[p]) for p in priorites)
        lignes.append(f"| {nature} | {colonnes} | {sum(repartition.values())} |")
    colonnes = " | ".join(str(synthese["priorites"][p]) for p in priorites)
    lignes.append(f"| **Total** | {colonnes} | **{sum(synthese['natures'].values())}** |")
    paragraphes.append("\n".join(lignes))
    texte = rapport.read_text()
    texte = re.sub(r"(?s)(<!-- BILAN-DEBUT -->).*?(<!-- BILAN-FIN -->)",
                   lambda m: m[1] + "\n\n" + "\n\n".join(paragraphes) + "\n\n" + m[2], texte)
    rapport.write_text(texte)


def inventorier_fichiers():
    inventaire = "fichiers.tsv"
    fichiers = [p for p in sorted(AUDIT.rglob("*")) if p.is_file() and p.name != inventaire]
    tsv(inventaire, ["Chemin relatif", "Octets", "SHA-256"],
        [[p.relative_to(AUDIT).as_posix(), p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest()] for p in fichiers]
        + [[inventaire, "Auto-référence", "Empreinte omise pour éviter une dépendance circulaire"]])


if __name__ == "__main__":
    print(json.dumps(construire(), ensure_ascii=False))
    inventorier_fichiers()
