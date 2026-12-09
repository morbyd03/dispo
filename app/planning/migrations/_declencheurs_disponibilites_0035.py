"""Protections SQLite de la table des disponibilités."""
TABLE = "planning_disponibilite"
NOMS = ("dispo_integrite_insert", "dispo_integrite_update")


def lire_declencheurs(connexion):
    with connexion.cursor() as curseur:
        curseur.execute(
            "SELECT name FROM sqlite_schema WHERE type='trigger' AND name IN (%s, %s)", NOMS,
        )
        return {ligne[0] for ligne in curseur.fetchall()}


def creer(executer):
    for nom, evenement, exclusion in (
        (NOMS[0], "INSERT", ""),
        (NOMS[1], "UPDATE OF profil_id, debut, fin, statut_id", "AND d.id <> OLD.id"),
    ):
        executer(f"""
            CREATE TRIGGER {nom} BEFORE {evenement} ON {TABLE}
            BEGIN
                SELECT RAISE(ABORT, 'Chevauchement de disponibilites')
                WHERE EXISTS (
                    SELECT 1 FROM {TABLE} d WHERE d.profil_id = NEW.profil_id
                    AND d.debut < NEW.fin AND d.fin > NEW.debut {exclusion}
                );
                UPDATE planning_statutdisponibilite SET deja_utilise = 1
                WHERE id = NEW.statut_id AND deja_utilise IS NOT 1;
            END
        """)


def retirer(executer):
    for nom in NOMS:
        executer(f"DROP TRIGGER {nom}")
