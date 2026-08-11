"""Façade de compatibilité pour les anciens imports ``core.database``."""

from data.database import get_connection, initialize_database, transaction
from data.paths import DATABASE_PATH as DB_PATH


def init_db() -> None:
    """Ancien nom conservé : applique migrations et seed."""

    initialize_database()


__all__ = ["DB_PATH", "get_connection", "init_db", "initialize_database", "transaction"]
