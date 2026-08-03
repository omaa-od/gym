"""Migrations versionnées du schéma SQLite."""

from __future__ import annotations

import time
from collections.abc import Callable

from src.data.database import transaction

Migration = Callable[[object], None]


def _create_version_table(conn) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_version (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            version INTEGER NOT NULL,
            updated_at INTEGER NOT NULL
        )
        """
    )
    conn.execute(
        """
        INSERT OR IGNORE INTO schema_version (id, version, updated_at)
        VALUES (1, 0, ?)
        """,
        (int(time.time()),),
    )


def _migration_001_initial_tables(conn) -> None:
    """Tables initiales : catalogue, programmes, séances et séries."""

    conn.executescript(
        """
        CREATE TABLE exercise (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL COLLATE NOCASE UNIQUE,
            muscle TEXT NOT NULL,
            rep_min INTEGER NOT NULL DEFAULT 8 CHECK (rep_min > 0),
            rep_max INTEGER NOT NULL DEFAULT 12 CHECK (rep_max >= rep_min),
            sides INTEGER NOT NULL DEFAULT 1 CHECK (sides IN (1, 2)),
            select_grip INTEGER NOT NULL DEFAULT 0 CHECK (select_grip IN (0, 1)),
            base_weight REAL NOT NULL DEFAULT 20 CHECK (base_weight >= 0),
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
            rest_min INTEGER CHECK (rest_min IS NULL OR rest_min >= 0),
            rest_max INTEGER CHECK (
                rest_max IS NULL OR (
                    rest_max >= 0 AND
                    (rest_min IS NULL OR rest_max >= rest_min)
                )
            ),
            comment TEXT,
            PRIMARY KEY (program_id, exercise_id),
            UNIQUE (program_id, position),
            FOREIGN KEY (program_id) REFERENCES program(id) ON DELETE CASCADE,
            FOREIGN KEY (exercise_id) REFERENCES exercise(id) ON DELETE RESTRICT
        );

        CREATE TABLE workout (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            started_at INTEGER NOT NULL,
            duration INTEGER CHECK (duration IS NULL OR duration >= 0),
            notes TEXT
        );

        CREATE TABLE workout_program (
            workout_id INTEGER NOT NULL,
            program_id INTEGER,
            position INTEGER NOT NULL CHECK (position >= 0),
            program_name_snapshot TEXT NOT NULL,
            PRIMARY KEY (workout_id, position),
            FOREIGN KEY (workout_id) REFERENCES workout(id) ON DELETE CASCADE,
            FOREIGN KEY (program_id) REFERENCES program(id) ON DELETE SET NULL
        );

        CREATE TABLE set_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            workout_id INTEGER NOT NULL,
            exercise_id INTEGER NOT NULL,
            program_id INTEGER,
            session_run_id TEXT,
            set_number INTEGER NOT NULL CHECK (set_number > 0),
            weight REAL NOT NULL CHECK (weight >= 0),
            reps INTEGER NOT NULL CHECK (reps > 0),
            rir REAL CHECK (rir IS NULL OR rir >= 0),
            created_at INTEGER NOT NULL,
            FOREIGN KEY (workout_id) REFERENCES workout(id) ON DELETE CASCADE,
            FOREIGN KEY (exercise_id) REFERENCES exercise(id) ON DELETE RESTRICT,
            FOREIGN KEY (program_id) REFERENCES program(id) ON DELETE SET NULL
        );
        """
    )


def _migration_002_grip_and_side(conn) -> None:
    """Ajoute les informations de prise et de côté aux séries."""

    conn.execute(
        """
        ALTER TABLE set_log
        ADD COLUMN side TEXT NOT NULL DEFAULT 'both'
            CHECK (side IN ('both', 'l', 'r'))
        """
    )
    conn.execute(
        """
        ALTER TABLE set_log
        ADD COLUMN grip TEXT NOT NULL DEFAULT 'Normal'
        """
    )


def _migration_003_workout_status(conn) -> None:
    """Ajoute le cycle de vie explicite d'une séance."""

    conn.execute(
        """
        ALTER TABLE workout
        ADD COLUMN finished_at INTEGER
        """
    )
    conn.execute(
        """
        ALTER TABLE workout
        ADD COLUMN status TEXT NOT NULL DEFAULT 'active'
            CHECK (status IN ('active', 'completed', 'cancelled'))
        """
    )
    conn.execute(
        """
        ALTER TABLE set_log
        ADD COLUMN is_warmup INTEGER NOT NULL DEFAULT 0
            CHECK (is_warmup IN (0, 1))
        """
    )


def _migration_004_prescription_ranges_settings_and_indexes(conn) -> None:
    """Complète les prescriptions et ajoute les réglages persistants."""

    conn.execute("ALTER TABLE program_exercise ADD COLUMN rep_min INTEGER")
    conn.execute("ALTER TABLE program_exercise ADD COLUMN rep_max INTEGER")

    conn.execute(
        """
        CREATE TABLE app_setting (
            key TEXT PRIMARY KEY,
            value_json TEXT NOT NULL,
            updated_at INTEGER NOT NULL
        )
        """
    )

    conn.executescript(
        """
        CREATE INDEX idx_exercise_muscle_name
            ON exercise(muscle, name);

        CREATE INDEX idx_program_exercise_order
            ON program_exercise(program_id, position);

        CREATE INDEX idx_workout_started_at
            ON workout(started_at DESC);

        CREATE INDEX idx_workout_status
            ON workout(status);

        CREATE INDEX idx_set_log_workout
            ON set_log(workout_id, set_number);

        CREATE INDEX idx_set_log_exercise_date
            ON set_log(exercise_id, created_at DESC);
        """
    )


MIGRATIONS: tuple[tuple[int, str, Migration], ...] = (
    (1, "initial_tables", _migration_001_initial_tables),
    (2, "set_grip_and_side", _migration_002_grip_and_side),
    (3, "workout_status", _migration_003_workout_status),
    (4, "prescription_ranges_settings_and_indexes", _migration_004_prescription_ranges_settings_and_indexes),
)


def apply_migrations() -> int:
    """Applique toutes les migrations manquantes et retourne la version."""

    with transaction(immediate=True) as conn:
        _create_version_table(conn)
        row = conn.execute(
            "SELECT version FROM schema_version WHERE id = 1"
        ).fetchone()
        current_version = int(row["version"])

        for version, _name, migration in MIGRATIONS:
            if version <= current_version:
                continue

            migration(conn)
            current_version = version
            conn.execute(
                """
                UPDATE schema_version
                SET version = ?, updated_at = ?
                WHERE id = 1
                """,
                (current_version, int(time.time())),
            )

        return current_version
