"""Import initial des données statiques empaquetées dans assets/seed."""

from __future__ import annotations

import json
import time
from pathlib import Path

from src.data.database import transaction
from src.data.paths import EXERCISES_SEED_PATH, PROGRAMS_SEED_PATH

SEED_SETTING_KEY = "seed.initial.version"
SEED_VERSION = 1


def _load_json(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"Fichier de seed introuvable : {path}")
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def seed_initial_data() -> bool:
    """Importe les exercices et programmes une seule fois.

    Retourne ``True`` lorsqu'un import a été effectué.
    """

    exercises = _load_json(EXERCISES_SEED_PATH)
    programs = _load_json(PROGRAMS_SEED_PATH)
    now = int(time.time())

    with transaction(immediate=True) as conn:
        marker = conn.execute(
            "SELECT value_json FROM app_setting WHERE key = ?",
            (SEED_SETTING_KEY,),
        ).fetchone()
        if marker is not None:
            return False

        for exercise in exercises:
            rep_min, rep_max = exercise.get("rep_range", [8, 12])
            conn.execute(
                """
                INSERT INTO exercise (
                    id, name, muscle, rep_min, rep_max, sides,
                    select_grip, base_weight, active, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
                ON CONFLICT(id) DO NOTHING
                """,
                (
                    exercise.get("id"),
                    exercise["name"],
                    exercise["muscle"],
                    rep_min,
                    rep_max,
                    exercise.get("sides", 1),
                    int(exercise.get("select_grip", False)),
                    exercise.get("base_weight", 20.0),
                    now,
                    now,
                ),
            )

        for program in programs:
            conn.execute(
                """
                INSERT INTO program (
                    id, name, description, active, created_at, updated_at
                ) VALUES (?, ?, ?, 1, ?, ?)
                ON CONFLICT(id) DO NOTHING
                """,
                (
                    program.get("id"),
                    program["name"],
                    program.get("description"),
                    now,
                    now,
                ),
            )

            for position, prescription in enumerate(program.get("exercises", [])):
                rest = prescription.get("rest", 90)
                if isinstance(rest, list):
                    rest_min, rest_max = rest
                else:
                    rest_min = rest_max = rest

                conn.execute(
                    """
                    INSERT INTO program_exercise (
                        program_id, exercise_id, position, target_sets,
                        rep_min, rep_max, rest_min, rest_max, comment
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(program_id, exercise_id) DO NOTHING
                    """,
                    (
                        program["id"],
                        prescription["exercise_id"],
                        prescription.get("position", position),
                        prescription.get("target_sets", 3),
                        prescription.get("rep_min"),
                        prescription.get("rep_max"),
                        rest_min,
                        rest_max,
                        prescription.get("comment"),
                    ),
                )

        conn.execute(
            """
            INSERT INTO app_setting (key, value_json, updated_at)
            VALUES (?, ?, ?)
            """,
            (SEED_SETTING_KEY, json.dumps(SEED_VERSION), now),
        )

    return True
