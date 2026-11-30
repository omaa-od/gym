"""Migrations versionnées du schéma SQLite."""

from __future__ import annotations

import time

from collections.abc import Callable

from data.database import transaction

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
            status TEXT NOT NULL DEFAULT 'active'
                CHECK (status IN ('active', 'completed', 'cancelled')),
            finished_at INTEGER,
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
            FOREIGN KEY (workout_id) REFERENCES workout(id) ON DELETE CASCADE,
            FOREIGN KEY (exercise_id) REFERENCES exercise(id) ON DELETE RESTRICT,
            FOREIGN KEY (program_id) REFERENCES program(id) ON DELETE SET NULL
        );

        CREATE TABLE app_setting (
            key TEXT PRIMARY KEY,
            value_json TEXT NOT NULL,
            updated_at INTEGER NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_exercise_muscle_name
            ON exercise(muscle, name);

        CREATE INDEX IF NOT EXISTS idx_program_exercise_order
            ON program_exercise(program_id, position);

        CREATE INDEX IF NOT EXISTS idx_workout_started_at
            ON workout(started_at DESC);

        CREATE INDEX IF NOT EXISTS idx_workout_status
            ON workout(status);

        CREATE INDEX IF NOT EXISTS idx_set_log_workout
            ON set_log(workout_id, set_number);

        CREATE INDEX IF NOT EXISTS idx_set_log_exercise_date
            ON set_log(exercise_id, created_at DESC);
        """
    )


def _migration_002(conn) -> None:
    """Ajoute les informations de la prochaine migration."""

    pass


def _migration_003_statistics_indexes(conn) -> None:
    """Ajoute les index nécessaires aux statistiques."""

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_set_log_exercise_context_date
        ON set_log(exercise_id, side, grip, created_at DESC)
        """
    )

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_set_log_workout_exercise
        ON set_log(workout_id, exercise_id)
        """
    )


MIGRATIONS: tuple[tuple[int, str, Migration], ...] = (
    (1, "initial_tables", _migration_001_initial_tables),
    (2, "description", _migration_002),
    (3, "statistics_indexes", _migration_003_statistics_indexes),
)


def apply_migrations_to_connection(conn) -> int:
    """Applique les migrations manquantes sur une connexion SQLite existante.

    La transaction est gérée par l'appelant.

    Cette fonction peut donc être utilisée aussi bien pour :
    - la base principale ;
    - une base temporaire pendant une importation.

    Retourne la version finale du schéma.
    """

    _create_version_table(conn)

    row = conn.execute(
        "SELECT version FROM schema_version WHERE id = 1"
    ).fetchone()

    current_version = int(row["version"])

    latest_version = max(
        version for version, _name, _migration in MIGRATIONS
    )

    if current_version > latest_version:
        raise RuntimeError(
            f"La base est en version {current_version}, "
            f"mais cette application ne connaît que la version "
            f"{latest_version}."
        )

    for version, name, migration in MIGRATIONS:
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


def apply_migrations() -> int:
    """Applique les migrations à la base principale."""

    with transaction(immediate=True) as conn:
        return apply_migrations_to_connection(conn)
