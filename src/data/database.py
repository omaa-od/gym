"""Connexion SQLite et gestion transactionnelle.

Ce module ne contient ni schéma SQL métier, ni règles d'entraînement.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from collections.abc import Generator

from src.data.paths import DATABASE_PATH, ensure_directories


def get_connection() -> sqlite3.Connection:
    """Ouvre une connexion configurée vers la base principale.

    Une nouvelle connexion est créée par opération. Cela évite de partager
    une connexion SQLite entre plusieurs gestionnaires d'événements Flet.
    """

    ensure_directories()

    connection = sqlite3.connect( 
        DATABASE_PATH,
        timeout=5.0,
        isolation_level=None,
    )

    # Permet d'accéder aux colonnes par nom :
    # row["exercise_id"] plutôt que row[1]
    connection.row_factory = sqlite3.Row

    # Sécurité relationnelle SQLite
    connection.execute("PRAGMA foreign_keys = ON")

    # Évite les erreurs immédiates en cas de concurrence légère
    connection.execute("PRAGMA busy_timeout = 5000")

    # Mode adapté aux applications mobiles :
    # - meilleure concurrence lecture/écriture
    # - moins de verrouillages
    connection.execute("PRAGMA journal_mode = WAL")

    # Compromis performance / sécurité des écritures
    connection.execute("PRAGMA synchronous = NORMAL")

    return connection


@contextmanager
def connection() -> Generator[sqlite3.Connection, None, None]:
    """Fournit une connexion SQLite automatiquement fermée.

    Usage :

        with connection() as conn:
            conn.execute(...)

    La connexion est toujours fermée même en cas d'exception.
    """

    conn = get_connection()

    try:
        yield conn

    finally:
        conn.close()


@contextmanager
def transaction(
    *,
    immediate: bool = False,
) -> Generator[sqlite3.Connection, None, None]:
    """Exécute plusieurs opérations SQLite dans une transaction atomique.

    Args:
        immediate:
            Si True, réserve immédiatement le verrou d'écriture.
            Utile pour les migrations ou modifications critiques.

    Exemple :

        with transaction() as conn:
            conn.execute(...)
            conn.execute(...)

    Si une erreur survient :
        - rollback automatique
        - exception propagée
    """

    conn = get_connection()

    try:
        conn.execute(
            "BEGIN IMMEDIATE"
            if immediate
            else "BEGIN"
        )

        yield conn

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def initialize_database() -> None:
    """Initialise la base au lancement de l'application.

    Cette fonction :
        1. vérifie l'existence des dossiers nécessaires ;
        2. applique les migrations SQL ;
        3. insère les données initiales si nécessaire.
    """

    from src.data.migrations import apply_migrations
    from src.data.seed import seed_initial_data

    ensure_directories()

    apply_migrations()
    seed_initial_data()