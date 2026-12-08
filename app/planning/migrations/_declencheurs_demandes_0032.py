"""Déclencheurs des révisions de situation, figés pour la migration 0032."""


def incrementer(nature, profil, reference):
    return f"""
        INSERT INTO planning_revisionsituationdemande (nature, profil, reference, revision)
        SELECT '{nature}', {profil}, {reference}, 1 WHERE 1
        ON CONFLICT(nature, profil, reference) DO UPDATE SET revision = revision + 1;
    """


def declencheurs():
    yield (
        "grade", "AFTER UPDATE OF grade_id ON planning_profilagent WHEN OLD.grade_id IS NOT NEW.grade_id",
        incrementer("grade", "NEW.id", "0"),
    )
    for nature, table, profil, reference, champs in (
        ("fonction", "planning_profilagent_fonctions", "profilagent_id", "fonctionagent_id", ()),
        ("qualification", "planning_competenceagent", "profil_id", "competence_id",
         ("date_validation", "date_expiration", "valide_par_id")),
    ):
        for evenement, ligne in (("INSERT", "NEW"), ("DELETE", "OLD")):
            yield (
                f"{nature}_{evenement.lower()}", f"AFTER {evenement} ON {table}",
                incrementer(nature, f"{ligne}.{profil}", f"{ligne}.{reference}"),
            )
        colonnes = (profil, reference, *champs)
        changements = " OR ".join(f"OLD.{colonne} IS NOT NEW.{colonne}" for colonne in colonnes)
        yield (
            f"{nature}_update", f"AFTER UPDATE ON {table} WHEN {changements}",
            incrementer(nature, f"OLD.{profil}", f"OLD.{reference}")
            + f"""
                INSERT INTO planning_revisionsituationdemande (nature, profil, reference, revision)
                SELECT '{nature}', NEW.{profil}, NEW.{reference}, 1
                WHERE OLD.{profil} IS NOT NEW.{profil} OR OLD.{reference} IS NOT NEW.{reference}
                ON CONFLICT(nature, profil, reference) DO UPDATE SET revision = revision + 1;
            """,
        )


def definitions():
    return {
        f"dispo_demande_revision_{nom}": f"CREATE TRIGGER dispo_demande_revision_{nom} {evenement} BEGIN {corps} END"
        for nom, evenement, corps in declencheurs()
    }


def anomalies(connexion):
    with connexion.cursor() as curseur:
        curseur.execute(
            "SELECT name, sql FROM sqlite_schema WHERE type = 'trigger' AND name GLOB 'dispo_demande_revision_*'"
        )
        installees = dict(curseur.fetchall())
    return [nom for nom, sql in definitions().items() if installees.get(nom, "").split() != sql.split()]
