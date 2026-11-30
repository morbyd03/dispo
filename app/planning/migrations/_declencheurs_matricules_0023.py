def est_numerique(champ):
    return f"{champ} <> '' AND instr({champ}, char(0)) = 0 AND {champ} NOT GLOB '*[^0-9]*'"


DECLENCHEURS = {
    nom: f"""
        CREATE TRIGGER {nom}
        BEFORE {evenement} ON auth_user
        WHEN {condition}{est_numerique('NEW.username')}
        AND EXISTS (
            SELECT 1 FROM auth_user AS compte
            WHERE {exclusion}{est_numerique('compte.username')}
            AND LTRIM(compte.username, '0') = LTRIM(NEW.username, '0')
        )
        BEGIN
            SELECT RAISE(ABORT, 'Matricule numérique déjà utilisé');
        END
    """.strip()
    for nom, evenement, condition, exclusion in (
        ("dispo_matricule_insertion", "INSERT", "", ""),
        ("dispo_matricule_modification", "UPDATE OF username",
         "NEW.username <> OLD.username AND ", "compte.id <> OLD.id AND "),
    )
}


def lire_declencheurs(connexion):
    with connexion.cursor() as curseur:
        curseur.execute(
            "SELECT name, sql FROM sqlite_master WHERE type = 'trigger' AND name IN (%s, %s)",
            tuple(DECLENCHEURS),
        )
        return dict(curseur.fetchall())


def creer(executer):
    for sql in DECLENCHEURS.values():
        executer(sql)


def retirer(executer):
    for nom in DECLENCHEURS:
        executer(f"DROP TRIGGER {nom}")


def anomalies(declencheurs):
    return [nom for nom, sql in DECLENCHEURS.items() if declencheurs.get(nom) != sql]
