import sqlite3
from pathlib import Path
import shutil

from core.data.paths import (
    APP_DATA_DIR,
    DB_PATH,
    LEGACY_DB_PATH,
)


def get_connection():
    """
    Ouvre une connexion à la base SQLite principale.

    Toutes les fonctions du projet doivent utiliser cette
    fonction plutôt que sqlite3.connect() directement.
    """

    # S'assure que le dossier de stockage existe.
    APP_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    conn = sqlite3.connect(
        DB_PATH
    )

    # Permet d'accéder aux colonnes par leur nom :
    #
    # row["name"]
    #
    # plutôt que :
    #
    # row[1]
    conn.row_factory = sqlite3.Row

    # Active les contraintes FOREIGN KEY.
    conn.execute(
        "PRAGMA foreign_keys = ON"
    )

    # Attente courte si la base est momentanément verrouillée.
    conn.execute(
        "PRAGMA busy_timeout = 5000"
    )

    return conn


def migrate_legacy_database():
    """
    Copie l'ancienne base SQLite vers le nouveau stockage Flet.

    Cette fonction ne fait rien si la nouvelle base existe déjà.

    La copie utilise SQLite .backup() plutôt qu'une simple copie
    de fichier : cela est plus sûr si la base utilise WAL ou
    possède des informations transactionnelles récentes.
    """

    # Rien à faire : la nouvelle base existe déjà.
    if DB_PATH.exists():
        return False

    # Aucune ancienne base à migrer.
    if not LEGACY_DB_PATH.exists():
        return False

    print(
        "Migration de l'ancienne base SQLite..."
    )

    source = sqlite3.connect(
        LEGACY_DB_PATH
    )

    destination = sqlite3.connect(
        DB_PATH
    )

    try:

        source.backup(
            destination
        )

    finally:

        destination.close()
        source.close()

    print(
        f"Ancienne base copiée vers : {DB_PATH}"
    )

    return True