from unicodedata import category, normalize

from django.db import transaction
from django.db.backends.sqlite3.base import DatabaseWrapper as SQLiteDatabaseWrapper
from django.db.backends.sqlite3.operations import DatabaseOperations as SQLiteDatabaseOperations
from django.db.backends.sqlite3.schema import DatabaseSchemaEditor as SQLiteSchemaEditor
from django.db.utils import DatabaseError

from planning.migrations import _declencheurs_disponibilites_0035 as protection_dispo
from planning.migrations import _declencheurs_import_0020 as protection
from planning.migrations import _declencheurs_matricules_0023 as protection_matricules
from planning.migrations import _protection_ind_0036 as protection_ind


class DatabaseSchemaEditor(SQLiteSchemaEditor):
    def _remake_table(self, model, *args, **kwargs):
        if model._meta.db_table in {protection_dispo.TABLE, "planning_statutdisponibilite"}:
            with transaction.atomic(using=self.connection.alias):
                ind = (protection_ind.lire_declencheurs(self.connection)
                       if model._meta.db_table == protection_ind.TABLE else set())
                if ind:
                    if ind != set(protection_ind.NOMS):
                        raise DatabaseError("Déclencheurs du statut système IND incomplets.")
                    protection_ind.retirer(self.execute)
                installes = protection_dispo.lire_declencheurs(self.connection)
                if installes:
                    if installes != set(protection_dispo.NOMS):
                        raise DatabaseError("Déclencheurs de disponibilités incomplets.")
                    protection_dispo.retirer(self.execute)
                super()._remake_table(model, *args, **kwargs)
                if installes:
                    protection_dispo.creer(self.execute)
                if ind:
                    protection_ind.creer(self.execute)
            return
        if model._meta.db_table not in protection.TABLES:
            return super()._remake_table(model, *args, **kwargs)

        installes = protection.lire_declencheurs(self.connection)
        if not installes:
            with self.connection.cursor() as curseur:
                curseur.execute("PRAGMA table_info(planning_securitecompte)")
                champs = {colonne[1] for colonne in curseur.fetchall()}
            champ_supprime = kwargs.get("delete_field")
            retour_0020 = (model._meta.db_table == "planning_securitecompte"
                           and getattr(champ_supprime, "column", None) == "generation_import")
            if "generation_import" in champs and not retour_0020:
                raise DatabaseError("Déclencheurs de révocation des imports absents.")
            return super()._remake_table(model, *args, **kwargs)

        anomalies = protection.controles(installes)
        if anomalies:
            raise DatabaseError("Déclencheurs d'import absents ou modifiés : " + ", ".join(anomalies))

        # Django reconstruit la table dans l'éditeur transactionnel SQLite.
        # Ce bloc rend également le retrait et la recréation indivisibles
        # lorsqu'une future migration est déclarée non atomique.
        with transaction.atomic(using=self.connection.alias):
            matricules = (
                protection_matricules.lire_declencheurs(self.connection)
                if model._meta.db_table == "auth_user" else {}
            )
            if matricules:
                if protection_matricules.anomalies(matricules):
                    raise DatabaseError("Déclencheurs d’unicité des matricules absents ou modifiés.")
                protection_matricules.retirer(self.execute)
            protection.retirer(self.execute)
            super()._remake_table(model, *args, **kwargs)
            protection.creer(self.execute)
            if matricules:
                protection_matricules.creer(self.execute)


def cle_alphabetique(texte):
    if texte is None:
        return None
    return "".join(
        caractere for caractere in normalize("NFD", texte.casefold())
        if category(caractere) != "Mn"
    )


class DatabaseOperations(SQLiteDatabaseOperations):
    def sql_flush(self, style, tables, *, reset_sequences=False, allow_cascade=False):
        commandes = super().sql_flush(
            style, tables, reset_sequences=reset_sequences, allow_cascade=allow_cascade,
        )
        effacer_statuts = "{} {} {};".format(
            style.SQL_KEYWORD("DELETE"), style.SQL_KEYWORD("FROM"),
            style.SQL_FIELD(self.quote_name(protection_ind.TABLE)),
        )
        if effacer_statuts in commandes and protection_ind.lire_declencheurs(self.connection):
            # La remise à zéro Django conserve la ligne native sans désarmer les protections.
            commandes[commandes.index(effacer_statuts)] = effacer_statuts[:-1] + " WHERE code <> 'IND';"
        return commandes


class DatabaseWrapper(SQLiteDatabaseWrapper):
    SchemaEditorClass = DatabaseSchemaEditor
    ops_class = DatabaseOperations

    def get_new_connection(self, conn_params):
        connexion = super().get_new_connection(conn_params)
        connexion.create_function("dispo_cle_alphabetique", 1, cle_alphabetique, deterministic=True)
        connexion.create_function(
            "dispo_email_normalise", 1, lambda valeur: valeur.strip().casefold(), deterministic=True,
        )
        return connexion
