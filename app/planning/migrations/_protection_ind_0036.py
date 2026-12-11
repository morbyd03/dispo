"""Protège la ligne IND, y compris les remplacements implicites de SQLite."""


TABLE = "planning_statutdisponibilite"
NOMS = ("statut_ind_insert", "statut_ind_update", "statut_ind_delete")


def lire_declencheurs(connexion):
    with connexion.cursor() as curseur:
        curseur.execute(
            "SELECT name FROM sqlite_schema WHERE type='trigger' AND name IN (%s, %s, %s)", NOMS,
        )
        return {ligne[0] for ligne in curseur.fetchall()}


def creer(executer):
    # SQLite ne déclenche pas toujours DELETE pour les suppressions de REPLACE.
    # Intercepter ces remplacements avant résolution du conflit d’unicité.
    pk_ind = f"NEW.id IN (SELECT id FROM {TABLE} WHERE code = 'IND')"
    faux_ind = f"(lower(NEW.code) = 'ind' OR {pk_ind})"
    conditions = (
        ("INSERT", faux_ind),
        ("UPDATE", f"""
            (OLD.code <> 'IND' AND {faux_ind})
            OR (OLD.code = 'IND' AND (
                NEW.id IS NOT OLD.id OR NEW.code IS NOT OLD.code
                OR NEW.libelle IS NOT OLD.libelle OR NEW.actif IS NOT OLD.actif
                OR NEW.mobilisable IS NOT OLD.mobilisable
                OR NEW.description IS NOT OLD.description OR NEW.priorite IS NOT OLD.priorite
                OR (NEW.couleur IS NOT OLD.couleur AND (
                    NEW.version IS OLD.version
                    OR NEW.couleur NOT GLOB '#[0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f]'
                ))
            ))
        """),
        ("DELETE", "OLD.code = 'IND'"),
    )
    for nom, (evenement, condition) in zip(NOMS, conditions):
        executer(f"""
            CREATE TRIGGER {nom} BEFORE {evenement} ON {TABLE}
            WHEN {condition}
            BEGIN
                SELECT RAISE(ABORT, 'Le statut systeme IND est protege');
            END
        """)


def retirer(executer):
    for nom in NOMS:
        executer(f"DROP TRIGGER {nom}")
