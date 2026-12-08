"""Peuplement exclusivement fictif, exécuté dans le conteneur temporaire."""
import io
import json
from datetime import date, datetime, time, timedelta

from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import Group, Permission, User
from django.core.files.base import ContentFile
from django.utils import timezone
from PIL import Image, ImageDraw

from planning.autorisations import GROUPE_ADMINISTRATEURS
from planning.models import (
    CategorieQualification, Competence, CompetenceAgent, DemandeProfil,
    Disponibilite, FonctionAgent, Grade, JournalAction, ProfilAgent,
    ProfilHabilitation, SecuriteCompte, StatutDisponibilite,
)
from planning.services.demandes_profil import (
    annuler_demande, charger_situations_demandes, contexte_decision,
    creer_demande_groupee, decider_demande, demandes_avec_elements, droits_demandes,
)
from planning.services.profil import modifier_photo

assert not User.objects.exists(), "Le peuplement exige une base vierge."
mot = "DiSPo-Sexies-A-Seulement-Fictif!27"
condense = make_password(mot)
comptes = {}
infos = {"comptes": {}, "refs": {}, "demandes": {}}
grades = list(Grade.objects.filter(active=True))
grade_archive = Grade.objects.create(code="AUDX", nom="Grade expérimental archivé", active=False)

def compte(cle, matricule, prenom, nom, *, technique=False, profil=True, actif=True, telephone=""):
    utilisateur = User.objects.create(
        username=matricule, first_name=prenom, last_name=nom,
        email=f"{cle}@example.test", is_staff=technique, is_superuser=technique,
        is_active=actif, password=condense,
    )
    fiche = ProfilAgent.objects.create(
        utilisateur=utilisateur, grade=grades[len(comptes) % len(grades)] if actif else grade_archive,
        telephone=telephone,
    ) if profil else None
    comptes[cle] = (utilisateur, fiche)
    infos["comptes"][cle] = {"login": matricule, "agent": fiche.pk if fiche else None, "user": utilisateur.pk}
    return utilisateur, fiche

tech, _ = compte("tech", "audit-technique", "Morgan", "Technique", technique=True, profil=False)
admin, pa = compte("admin", "00701", "Soline", "Arbrefable", telephone="0100000120")
Group.objects.get(name=GROUPE_ADMINISTRATEURS).user_set.add(admin)
agent, p = compte("agent", "00702", "Iris", "Archipel-des-Lucioles-et-du-Grand-Orme", telephone="0100000101")
lecteur, pl = compte("lecteur", "00703", "Noé", "Boussole")
delegue, pd = compte("delegue", "00704", "Jo", "Céladon")
journal, _ = compte("journal", "audit-journal", "Lee", "Journal", profil=False)
inactif, pi = compte("inactif", "00705", "Alix", "Dormance", actif=False)
vide, pv = compte("vide", "00706", "É", "Étoile")
assistance, ps = compte("assistance", "00707", "Lou", "Fougère")
recuperation, pr = compte("recuperation", "00708", "Maël", "Galaxie")
obligatoire, _ = compte("obligatoire", "00709", "Luz", "Horizon")
SecuriteCompte.objects.update_or_create(utilisateur=obligatoire, defaults={"changement_mot_de_passe_requis": True})

def perm(*codes):
    return Permission.objects.filter(content_type__app_label="planning", codename__in=codes)

def habilitation(nom, *codes, archive=False):
    groupe = Group.objects.create(name=nom)
    groupe.permissions.set(perm(*codes))
    return ProfilHabilitation.objects.create(
        groupe=groupe, nom=nom, archive=archive,
        description="Profil fictif utilisé pour comparer les droits effectifs et leur provenance.",
    )

equipe = habilitation("Audit · Gestion des qualifications", "consulter_qualifications_agents",
                       "add_competenceagent", "change_competenceagent", "traiter_demande_qualification")
archive = habilitation("Audit · Habilitations archivées", "consulter_agents", archive=True)
equipe.groupe.user_set.add(delegue)
archive.groupe.user_set.add(delegue)
delegue.user_permissions.add(*perm("consulter_qualifications_agents", "consulter_agents"))
lecteur.user_permissions.add(*perm("consulter_qualifications_agents"))
journal.user_permissions.add(*perm("consulter_journal_actions"))
groupe_assistance = ProfilHabilitation.objects.filter(nom__icontains="référent").first()
if groupe_assistance:
    groupe_assistance.groupe.user_set.add(assistance)
else:
    assistance.user_permissions.add(*perm("consulter_agents", "envoyer_activation", "envoyer_recuperation",
                                          "definir_mot_de_passe", "revoquer_sessions"))
infos["refs"].update(profil=equipe.pk, archive=archive.pk, grade=grades[0].pk, grade_archive=grade_archive.pk)

categories = [
    CategorieQualification.objects.create(nom=nom, ordre=i)
    for i, nom in enumerate(("Exercices internes", "Formations fictives", "Coordination territoriale et liaison interéquipes"))
]
cat_archive = CategorieQualification.objects.create(nom="Organisation ancienne", active=False)
fonctions = [
    FonctionAgent.objects.create(nom=nom, description="Description du rôle dans le centre fictif.")
    for nom in ("Appui fictif", "Coordination des exercices interéquipes et de la logistique",
                "Liaison expérimentale", "Organisation fictive", "Inventaire fictif",
                "Documentation du centre", "Réserve fictive", "Accueil fictif")
]
fonctions[1].profil_habilitation = equipe
fonctions[1].save(update_fields=["profil_habilitation"])
fonction_archive = FonctionAgent.objects.create(nom="Fonction archivée de démonstration", active=False)
quals = [Competence.objects.create(
    nom=nom, code=f"audit-q{i:02}", categorie=categories[i % 3] if i != 5 else None,
    description="Qualification générique fictive et configurable.",
) for i, nom in enumerate(("Appui radio fictif", "Radio fictive", "Organisation d’un exercice de coordination à plusieurs équipes",
                            "Logistique", "Transmissions", "Initiation", "Préparation", "Liaison",
                            "Mise en situation", "Formation A", "Formation B", "Formation C"))]
qarchive = Competence.objects.create(nom="Qualification archivée", code="audit-q-archive",
                                    categorie=cat_archive, active=False)
infos["refs"].update(categorie=categories[0].pk, categorie_archive=cat_archive.pk, fonction=fonctions[0].pk,
                     fonction_archive=fonction_archive.pk, qualification=quals[0].pk,
                     qualification_archive=qarchive.pk)
p.fonctions.add(fonctions[0], fonctions[1], fonction_archive)
pd.fonctions.add(fonctions[1])
pi.fonctions.add(fonction_archive)
aujourdhui = timezone.localdate()
for i, q in enumerate([*quals[:4], qarchive]):
    CompetenceAgent.objects.create(
        profil=p, competence=q,
        date_validation=aujourdhui - timedelta(days=100) if i else None,
        date_expiration=aujourdhui + timedelta(days={1:15, 2:390, 3:-10, 4:-60}.get(i, 0)) if i else None,
    )
CompetenceAgent.objects.create(profil=pi, competence=quals[1])

noms = ("Amande", "Brume", "Cèdre", "Dune", "Écume", "Forêt", "Galet", "Herbier", "Îlot", "Jardin")
prenoms = ("Ana", "Sam", "Maximilienne", "Nour", "Louison", "Charlie")
for i in range(32):
    u, fiche = compte(f"agent-{i+10}", f"{720+i:05}", prenoms[i % len(prenoms)],
                      f"{noms[i % len(noms)]}–Fictif {i+1:02}", actif=i not in (30, 31))
    if i % 3:
        fiche.fonctions.add(fonctions[i % len(fonctions)])
    for qualification in quals[i % 8:i % 8 + i % 4]:
        CompetenceAgent.objects.create(profil=fiche, competence=qualification)
    if i < 10:
        JournalAction.objects.create(auteur=admin, action="fonction.attribuer", type_objet="planning.profilagent",
                                     objet_id=fiche.pk, details={"fonction_id": fonctions[i % len(fonctions)].pk})

for index, utilisateur in enumerate((agent, delegue, inactif)):
    image = Image.new("RGB", (192, 192), ("#e5bf8d", "#8fb9bb", "#b897c2")[index])
    dessin = ImageDraw.Draw(image)
    dessin.ellipse((63, 24, 129, 90), fill="#483c43")
    dessin.rounded_rectangle((37, 100, 155, 202), radius=42, fill="#293d50")
    fichier = io.BytesIO()
    image.save(fichier, "PNG")
    if utilisateur.is_active:
        modifier_photo(utilisateur.pk, ContentFile(fichier.getvalue(), name="portrait-fictif.png"))

statuts = list(StatutDisponibilite.objects.filter(actif=True))
mobilisable = next((s for s in statuts if s.mobilisable), None)
if not mobilisable:
    mobilisable = StatutDisponibilite.objects.create(code="AUD-OK", libelle="Mobilisable", couleur="#2d7b59")
non = next((s for s in statuts if not s.mobilisable), None)
if not non:
    non = StatutDisponibilite.objects.create(code="AUD-NON", libelle="Non mobilisable", couleur="#a83445", mobilisable=False)
long = StatutDisponibilite.objects.create(code="AUD-LONG", libelle="Disponibilité déclarée sous conditions (exemple fictif)", couleur="#edc94d")
ancien = StatutDisponibilite.objects.create(code="AUD-ARC", libelle="Déclaration historique", couleur="#55697d", actif=False)
infos["refs"].update(statut=mobilisable.pk, statut_archive=ancien.pk)

def occurrence(fiche, statut, decalage, heure, duree):
    debut = timezone.make_aware(datetime.combine(aujourdhui + timedelta(days=decalage), time(heure)))
    return Disponibilite.objects.create(profil=fiche, statut=statut, debut=debut, fin=debut + timedelta(hours=duree))

infos["dispo"] = occurrence(p, mobilisable, 0, 8, 4).pk
infos["jour"] = str(aujourdhui)
for i in range(1, 16):
    occurrence(p, [non, mobilisable, long, ancien][i % 4], i-6, 21 if i % 3 == 0 else 8, 7)
for i, cle in enumerate(("admin", "delegue", "assistance", "agent-10", "agent-13", "agent-15")):
    for j in range(4):
        occurrence(comptes[cle][1], [non, mobilisable, long][(i+j) % 3], (i+j*2) % 7 - 2, 8+i, 4+j)

def demande(cle, utilisateur, nature, *propositions):
    dossier = creer_demande_groupee(auteur_id=utilisateur.pk, nature=nature,
        propositions=[{"operation": operation, "valeur": objet.pk} for operation, objet in propositions],
        commentaire="Contexte fictif · préparation des exercices du centre. Le commentaire peut être développé.")
    infos["demandes"][cle] = dossier.pk
    return dossier

def terminer(dossier, *choix):
    dossier = demandes_avec_elements(DemandeProfil.objects).get(pk=dossier.pk)
    situations = charger_situations_demandes([dossier])
    decider_demande(auteur_id=admin.pk, identifiant=dossier.pk,
                    revision=contexte_decision(dossier, droits_demandes(admin), situations),
                    decisions={element.pk: (decision, "Motif fictif de refus" if decision == "refuse" else "")
                               for element, decision in zip(dossier.elements.all(), choix)},
                    commentaire="Décision fictive motivée.")

demande("lot", agent, "fonction", ("attribuer", fonctions[3]), ("retirer", fonctions[0]))
grade_initial = pd.grade
grade_propose = next(g for g in grades if g.pk != grade_initial.pk)
demande("simple", delegue, "grade", ("modifier", grade_propose))
pd.grade = None
pd.save(update_fields=["grade"])
demande("qualifications", agent, "qualification", ("attribuer", quals[5]), ("retirer", quals[3]))
demande("propre", admin, "fonction", ("attribuer", fonctions[4]))
terminer(demande("partielle", agent, "fonction", ("attribuer", fonctions[5]), ("attribuer", fonctions[6])),
         "accepte", "refuse")
terminer(demande("refusee", agent, "qualification", ("attribuer", quals[7])), "refuse")
terminer(demande("acceptee", agent, "fonction", ("attribuer", fonctions[7])), "accepte")
annulee = demande("annulee", agent, "fonction", ("attribuer", fonctions[2]))
annuler_demande(auteur_id=agent.pk, identifiant=annulee.pk)
for i in range(36):
    JournalAction.objects.create(auteur=admin if i % 3 else assistance, action="compte.revoquer_sessions",
                                 type_objet="auth.user", objet_id=agent.pk, details={"motif": "Journal fictif"})
infos["totaux"] = {"utilisateurs": User.objects.count(), "profils": ProfilAgent.objects.count(),
                   "demandes": DemandeProfil.objects.count(), "journal": JournalAction.objects.count(),
                   "creneaux": Disponibilite.objects.count()}
print("SEXIES_FIXTURE " + json.dumps(infos, ensure_ascii=False))
