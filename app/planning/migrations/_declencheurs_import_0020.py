"""Définitions SQL de 0020, à versionner si leur structure évolue."""


def declencheurs():
    yield (
        "dispo_import_compte",
        """AFTER UPDATE OF password, is_active, is_superuser, is_staff ON auth_user
           WHEN OLD.password <> NEW.password OR OLD.is_active <> NEW.is_active
             OR OLD.is_superuser <> NEW.is_superuser OR OLD.is_staff <> NEW.is_staff""",
        "NEW.id",
    )
    for table in ("auth_user_groups", "auth_user_user_permissions", "auth_group_permissions"):
        for operation, ligne in (("INSERT", "NEW"), ("DELETE", "OLD")):
            utilisateurs = f"{ligne}.user_id"
            if table == "auth_group_permissions":
                utilisateurs = f"SELECT user_id FROM auth_user_groups WHERE group_id = {ligne}.group_id"
            yield f"dispo_import_{table}_{operation}", f"AFTER {operation} ON {table}", utilisateurs


TABLES = {
    "auth_user", "auth_user_groups", "auth_user_user_permissions",
    "auth_group_permissions", "planning_securitecompte", "planning_importagenttemporaire",
}


def definitions():
    return {
        nom: f"""CREATE TRIGGER {nom} {evenement}
            BEGIN
                UPDATE planning_securitecompte SET generation_import = lower(hex(randomblob(16)))
                    WHERE utilisateur_id IN ({utilisateurs});
                UPDATE planning_importagenttemporaire SET expire_le = MIN(expire_le, CURRENT_TIMESTAMP)
                    WHERE utilisateur_id IN ({utilisateurs});
            END"""
        for nom, evenement, utilisateurs in declencheurs()
    }


def lire_declencheurs(connexion):
    with connexion.cursor() as curseur:
        curseur.execute(
            "SELECT name, sql FROM sqlite_schema WHERE type = 'trigger' AND name GLOB 'dispo_import_*'"
        )
        return dict(curseur.fetchall())


def controles(declencheurs_installes):
    return [
        nom for nom, definition in definitions().items()
        if declencheurs_installes.get(nom, "").split() != definition.split()
    ]


def creer(executer):
    for definition in definitions().values():
        executer(definition)


def retirer(executer):
    for nom in definitions():
        executer(f"DROP TRIGGER IF EXISTS {nom}")
