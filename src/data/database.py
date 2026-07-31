"""Connexion SQLite et gestion transactionnelle.

Ce module ne contient ni schéma SQL métier, ni règles d'entraînement.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from collections.abc import Iterator

from data.paths import DATABASE_PATH, ensure_directories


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
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 5000")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA synchronous = NORMAL")
    return connection


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    """Fournit une connexion en lecture puis la ferme systématiquement."""

    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def transaction(*, immediate: bool = False) -> Iterator[sqlite3.Connection]:
    """Exécute plusieurs requêtes de manière atomique.

    ``immediate=True`` réserve immédiatement l'écriture. Ce mode est utile
    pour les migrations et les opérations qui modifient plusieurs tables.
    """

    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE" if immediate else "BEGIN")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_database() -> None:
    """Prépare le stockage au lancement de l'application."""

    from data.migrations import apply_migrations
    from data.seed import seed_initial_data

    ensure_directories()
    apply_migrations()
    seed_initial_data()
