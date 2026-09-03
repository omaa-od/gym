"""Test d'intégration complet du transfert de base SQLite."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from app.services.database_transfer_service import (
    DatabaseTransferService,
    IncompatibleDatabaseError,
    InvalidDatabaseError,
)


CURRENT_SCHEMA_VERSION = 2


def create_gym_database(path: Path) -> None:
    """Crée une base Gym minimale mais structurellement valide."""

    connection = sqlite3.connect(path)

    try:
        connection.executescript(
            """
            PRAGMA foreign_keys = ON;

            CREATE TABLE schema_version (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                version INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );

            INSERT INTO schema_version (id, version, updated_at)
            VALUES (1, 2, 0);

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
            );

            CREATE TABLE program (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                description TEXT,
                active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );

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
                UNIQUE (program_id, position),
                FOREIGN KEY (program_id)
                    REFERENCES program(id)
                    ON DELETE CASCADE,
                FOREIGN KEY (exercise_id)
                    REFERENCES exercise(id)
                    ON DELETE RESTRICT
            );

            CREATE TABLE workout (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                started_at INTEGER NOT NULL,
                duration INTEGER CHECK (
                    duration IS NULL OR duration >= 0
                ),
                status TEXT NOT NULL DEFAULT 'active'
                    CHECK (
                        status IN (
                            'active',
                            'completed',
                            'cancelled'
                        )
                    ),
                finished_at INTEGER,
                notes TEXT
            );

            CREATE TABLE workout_program (
                workout_id INTEGER NOT NULL,
                program_id INTEGER,
                position INTEGER NOT NULL CHECK (position >= 0),
                program_name_snapshot TEXT NOT NULL,
                PRIMARY KEY (workout_id, position),
                FOREIGN KEY (workout_id)
                    REFERENCES workout(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE set_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                workout_id INTEGER NOT NULL,
                exercise_id INTEGER NOT NULL,
                is_warmup INTEGER NOT NULL DEFAULT 0,
                grip TEXT NOT NULL DEFAULT 'normal',
                side TEXT NOT NULL DEFAULT 'both'
                    CHECK (side IN ('both', 'l', 'r')),
                program_id INTEGER,
                session_run_id TEXT,
                set_number INTEGER NOT NULL CHECK (set_number > 0),
                weight REAL NOT NULL CHECK (weight >= 0),
                reps INTEGER NOT NULL CHECK (reps > 0),
                rir REAL CHECK (rir IS NULL OR rir >= 0),
                partials REAL CHECK (partials IS NULL OR partials >= 0),
                eccentrics REAL CHECK (eccentrics IS NULL OR eccentrics >= 0),
                created_at INTEGER NOT NULL,
                FOREIGN KEY (workout_id)
                    REFERENCES workout(id)
                    ON DELETE CASCADE,
                FOREIGN KEY (exercise_id)
                    REFERENCES exercise(id)
                    ON DELETE RESTRICT,
                FOREIGN KEY (program_id)
                    REFERENCES program(id)
                    ON DELETE SET NULL
            );

            CREATE TABLE app_setting (
                key TEXT PRIMARY KEY,
                value_json TEXT NOT NULL,
                updated_at INTEGER NOT NULL
            );
            """
        )

        connection.execute(
            """
            INSERT INTO exercise (
                name,
                muscle,
                rep_min,
                rep_max,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("TEST EXERCISE", "test", 6, 12, 0, 0),
        )

        connection.commit()

    finally:
        connection.close()


def create_foreign_sqlite_database(path: Path) -> None:
    """Crée une base SQLite valide mais étrangère à Gym."""

    connection = sqlite3.connect(path)

    try:
        connection.execute(
            """
            CREATE TABLE foreign_table (
                id INTEGER PRIMARY KEY,
                value TEXT
            )
            """
        )
        connection.execute(
            """
            INSERT INTO foreign_table (id, value)
            VALUES (1, 'foreign database')
            """
        )
        connection.commit()
    finally:
        connection.close()


def create_incompatible_gym_database(path: Path) -> None:
    """Crée une base Gym dont la version de schéma est incompatible."""

    create_gym_database(path)

    connection = sqlite3.connect(path)

    try:
        connection.execute(
            """
            UPDATE schema_version
            SET version = ?
            WHERE id = 1
            """,
            (999,),
        )
        connection.commit()
    finally:
        connection.close()


def read_exercise_names(path: Path) -> list[str]:
    """Lit les exercices d'une base SQLite."""

    connection = sqlite3.connect(path)

    try:
        rows = connection.execute(
            """
            SELECT name
            FROM exercise
            ORDER BY id
            """
        ).fetchall()

        return [str(row[0]) for row in rows]

    finally:
        connection.close()


@pytest.fixture
def service(tmp_path: Path) -> DatabaseTransferService:
    """Construit un service complètement isolé du stockage réel."""

    database_path = tmp_path / "workouts.db"
    export_directory = tmp_path / "exports"
    backup_directory = tmp_path / "backups"

    create_gym_database(database_path)

    return DatabaseTransferService(
        database_path=database_path,
        export_directory=export_directory,
        backup_directory=backup_directory,
    )


def test_complete_export_import_cycle(
    service: DatabaseTransferService,
) -> None:
    """Teste le cycle complet export -> modification -> import."""

    # --------------------------------------------------------------
    # État A
    # --------------------------------------------------------------

    initial_names = read_exercise_names(service.database_path)

    assert initial_names == ["TEST EXERCISE"]

    # --------------------------------------------------------------
    # Export
    # --------------------------------------------------------------

    exported_data = service.export_bytes()

    assert exported_data.startswith(b"SQLite format 3\x00")

    exported_validation = service.validate_bytes(exported_data)

    assert exported_validation.schema_version == CURRENT_SCHEMA_VERSION

    # --------------------------------------------------------------
    # État B : modification après export
    # --------------------------------------------------------------

    connection = sqlite3.connect(service.database_path)

    try:
        connection.execute(
            """
            INSERT INTO exercise (
                name,
                muscle,
                rep_min,
                rep_max,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("EXERCISE AFTER EXPORT", "test", 8, 10, 0, 0),
        )
        connection.commit()
    finally:
        connection.close()

    modified_names = read_exercise_names(service.database_path)

    assert modified_names == [
        "TEST EXERCISE",
        "EXERCISE AFTER EXPORT",
    ]

    # --------------------------------------------------------------
    # Import de l'état A
    # --------------------------------------------------------------

    result = service.import_bytes(exported_data)

    # --------------------------------------------------------------
    # Vérification de l'état restauré
    # --------------------------------------------------------------

    restored_names = read_exercise_names(service.database_path)

    assert restored_names == ["TEST EXERCISE"]

    # La donnée créée après l'export doit avoir disparu.
    assert "EXERCISE AFTER EXPORT" not in restored_names

    # La base restaurée doit rester valide.
    validation = service.validate_path(service.database_path)

    assert validation.schema_version == CURRENT_SCHEMA_VERSION

    # Une sauvegarde de sécurité doit avoir été créée.
    assert result.safety_backup_path.exists()

    backup_validation = service.validate_path(
        result.safety_backup_path
    )

    assert backup_validation.schema_version == CURRENT_SCHEMA_VERSION


def test_export_to_file_is_native_sqlite(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """Vérifie qu'un export fichier est un SQLite natif."""

    destination = tmp_path / "export.db"

    result = service.export_to_path(destination)

    assert result == destination
    assert destination.exists()

    with destination.open("rb") as file:
        header = file.read(16)

    assert header == b"SQLite format 3\x00"

    validation = service.validate_path(destination)

    assert validation.schema_version == CURRENT_SCHEMA_VERSION


def test_invalid_file_is_rejected(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """Un fichier arbitraire doit être refusé."""

    invalid_file = tmp_path / "not-sqlite.db"
    invalid_file.write_bytes(
        b"This is definitely not an SQLite database."
    )

    with pytest.raises(InvalidDatabaseError):
        service.validate_path(invalid_file)


def test_empty_sqlite_database_is_rejected(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """Une base SQLite vide doit être refusée."""

    empty_database = tmp_path / "empty.db"

    connection = sqlite3.connect(empty_database)
    connection.close()

    with pytest.raises(InvalidDatabaseError):
        service.validate_path(empty_database)


def test_foreign_sqlite_database_is_rejected(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """Une base SQLite valide mais étrangère à Gym doit être refusée."""

    foreign_database = tmp_path / "foreign.db"

    create_foreign_sqlite_database(foreign_database)

    with pytest.raises(InvalidDatabaseError):
        service.validate_path(foreign_database)


def test_incompatible_schema_is_rejected(
    service: DatabaseTransferService,
    tmp_path: Path,
) -> None:
    """Une base Gym d'une mauvaise version doit être refusée."""

    incompatible_database = tmp_path / "incompatible.db"

    create_incompatible_gym_database(incompatible_database)

    with pytest.raises(IncompatibleDatabaseError):
        service.validate_path(incompatible_database)


def test_safety_backup_contains_previous_state(
    service: DatabaseTransferService,
) -> None:
    """La sauvegarde avant import conserve bien l'ancien état."""

    exported_data = service.export_bytes()

    connection = sqlite3.connect(service.database_path)

    try:
        connection.execute(
            """
            INSERT INTO exercise (
                name,
                muscle,
                rep_min,
                rep_max,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("STATE BEFORE IMPORT", "test", 6, 12, 0, 0),
        )
        connection.commit()
    finally:
        connection.close()

    result = service.import_bytes(exported_data)

    backup_names = read_exercise_names(
        result.safety_backup_path
    )

    assert backup_names == [
        "TEST EXERCISE",
        "STATE BEFORE IMPORT",
    ]

    current_names = read_exercise_names(
        service.database_path
    )

    assert current_names == ["TEST EXERCISE"]


def test_default_export_filename(
    service: DatabaseTransferService,
) -> None:
    """Le nom d'export automatique est correctement formé."""

    filename = service.default_export_filename()

    assert filename.startswith("gym-backup-")
    assert filename.endswith(".db")