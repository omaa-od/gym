"""Tests du service d'import/export de la base SQLite."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from app.services.database_transfer_service import (
    DatabaseTransferService,
    IncompatibleDatabaseError,
    InvalidDatabaseError,
)
from data.migrations import apply_migrations
from data.paths import (
    BACKUP_DIRECTORY,
    DATABASE_PATH,
    EXPORT_DIRECTORY,
)


def _create_database(path: Path) -> None:
    """Crée une base Gym valide dans ``path``."""

    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        path,
        isolation_level=None,
    )

    try:
        connection.execute(
            """
            CREATE TABLE schema_version (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                version INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            )
            """
        )

        connection.execute(
            """
            INSERT INTO schema_version (id, version, updated_at)
            VALUES (1, 2, 0)
            """
        )

        connection.execute(
            """
            CREATE TABLE exercise (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                muscle TEXT NOT NULL,
                rep_min INTEGER NOT NULL DEFAULT 6 CHECK (rep_min > 0),
                rep_max INTEGER NOT NULL DEFAULT 12 CHECK (rep_max >= rep_min),
                select_grip INTEGER NOT NULL DEFAULT 0 CHECK (select_grip IN (0, 1)),
                active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE program (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                description TEXT,
                active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE program_exercise (
                program_id INTEGER NOT NULL,
                exercise_id INTEGER NOT NULL,
                position INTEGER NOT NULL CHECK (position >= 0),
                target_sets INTEGER NOT NULL DEFAULT 3 CHECK (target_sets > 0),
                rep_min INTEGER NOT NULL DEFAULT 6 CHECK (rep_min > 0),
                rep_max INTEGER NOT NULL DEFAULT 12 CHECK (rep_max >= rep_min),
                rest_min INTEGER,
                rest_max INTEGER,
                comment TEXT,
                PRIMARY KEY (program_id, exercise_id),
                UNIQUE (program_id, position)
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE workout (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                started_at INTEGER NOT NULL,
                duration INTEGER,
                status TEXT NOT NULL DEFAULT 'active',
                finished_at INTEGER,
                notes TEXT
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE workout_program (
                workout_id INTEGER NOT NULL,
                program_id INTEGER,
                position INTEGER NOT NULL,
                program_name_snapshot TEXT NOT NULL,
                PRIMARY KEY (workout_id, position)
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE set_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                workout_id INTEGER NOT NULL,
                exercise_id INTEGER NOT NULL,
                is_warmup INTEGER NOT NULL DEFAULT 0,
                grip TEXT NOT NULL DEFAULT 'normal',
                side TEXT NOT NULL DEFAULT 'both',
                program_id INTEGER,
                session_run_id TEXT,
                set_number INTEGER NOT NULL,
                weight REAL NOT NULL,
                reps INTEGER NOT NULL,
                rir REAL,
                partials REAL,
                eccentrics REAL,
                created_at INTEGER NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE app_setting (
                key TEXT PRIMARY KEY,
                value_json TEXT NOT NULL,
                updated_at INTEGER NOT NULL
            )
            """
        )

    finally:
        connection.close()


@pytest.fixture
def service(tmp_path: Path) -> DatabaseTransferService:
    """Retourne un service utilisant uniquement des chemins temporaires."""

    database_path = tmp_path / "workouts.db"
    export_directory = tmp_path / "exports"
    backup_directory = tmp_path / "backups"

    _create_database(database_path)

    return DatabaseTransferService(
        database_path=database_path,
        export_directory=export_directory,
        backup_directory=backup_directory,
    )


def test_validate_database(service: DatabaseTransferService) -> None:
    """Une base Gym valide est correctement reconnue."""

    result = service.validate_path(service.database_path)

    assert result.schema_version == 2
    assert "exercise" in result.tables
    assert "workout" in result.tables


def test_export_bytes_produces_native_sqlite(
    service: DatabaseTransferService,
) -> None:
    """L'export mémoire produit un véritable fichier SQLite."""

    data = service.export_bytes()

    assert data.startswith(b"SQLite format 3\x00")

    validation = service.validate_bytes(data)

    assert validation.schema_version == 2


def test_export_to_path(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """L'export fichier produit une base SQLite exploitable."""

    destination = tmp_path / "exported.db"

    result = service.export_to_path(destination)

    assert result == destination
    assert destination.exists()

    validation = service.validate_path(destination)

    assert validation.schema_version == 2


def test_import_bytes_creates_safety_backup(
    service: DatabaseTransferService,
) -> None:
    """Un import crée une sauvegarde de sécurité avant remplacement."""

    source_service = service

    source_data = source_service.export_bytes()

    result = service.import_bytes(source_data)

    assert result.database_path == service.database_path
    assert result.safety_backup_path.exists()

    service.validate_path(service.database_path)


def test_import_from_path(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """Une base SQLite externe valide peut être importée."""

    source = tmp_path / "source.db"

    _create_database(source)

    result = service.import_from_path(source)

    assert result.database_path == service.database_path
    assert result.safety_backup_path.exists()

    validation = service.validate_path(service.database_path)

    assert validation.schema_version == 2


def test_invalid_file_is_rejected(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """Un fichier non SQLite est rejeté."""

    invalid_file = tmp_path / "invalid.db"
    invalid_file.write_bytes(b"ceci n'est pas sqlite")

    with pytest.raises(InvalidDatabaseError):
        service.validate_path(invalid_file)


def test_empty_database_is_rejected(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """Une base SQLite vide mais sans schéma Gym est rejetée."""

    empty_database = tmp_path / "empty.db"

    connection = sqlite3.connect(empty_database)
    connection.close()

    with pytest.raises(InvalidDatabaseError):
        service.validate_path(empty_database)


def test_incompatible_schema_is_rejected(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """Une version de schéma incompatible est rejetée."""

    incompatible_database = tmp_path / "incompatible.db"

    _create_database(incompatible_database)

    connection = sqlite3.connect(incompatible_database)

    try:
        connection.execute(
            """
            UPDATE schema_version
            SET version = 999
            WHERE id = 1
            """
        )
        connection.commit()
    finally:
        connection.close()

    with pytest.raises(IncompatibleDatabaseError):
        service.validate_path(incompatible_database)


def test_export_default_filename(
    service: DatabaseTransferService,
) -> None:
    """Le nom d'export par défaut possède l'extension SQLite."""

    filename = service.default_export_filename()

    assert filename.startswith("gym-backup-")
    assert filename.endswith(".db")