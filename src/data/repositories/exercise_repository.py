"""Accès SQL aux exercices."""

from __future__ import annotations

import time

from src.data.database import connection, transaction
from src.data.records import ExerciseRecord


def _map(row) -> ExerciseRecord:
    return ExerciseRecord(
        id=row["id"],
        name=row["name"],
        muscle=row["muscle"],
        rep_min=row["rep_min"],
        rep_max=row["rep_max"],
        # sides=row["sides"],
        select_grip=bool(row["select_grip"]),
        # base_weight=float(row["base_weight"]),
        active=bool(row["active"]),
    )


def list_all(*, active_only: bool = True) -> tuple[ExerciseRecord, ...]:
    where = "WHERE active = 1" if active_only else ""
    with connection() as conn:
        rows = conn.execute(
            f"""
            SELECT id, name, muscle, rep_min, rep_max, sides,
                   select_grip, base_weight, active
            FROM exercise
            {where}
            ORDER BY muscle COLLATE NOCASE, name COLLATE NOCASE
            """
        ).fetchall()
    return tuple(_map(row) for row in rows)


def get_by_id(exercise_id: int) -> ExerciseRecord | None:
    with connection() as conn:
        row = conn.execute(
            """
            SELECT id, name, muscle, rep_min, rep_max, sides,
                   select_grip, base_weight, active
            FROM exercise
            WHERE id = ?
            """,
            (exercise_id,),
        ).fetchone()
    return _map(row) if row else None


def create(
    *,
    name: str,
    muscle: str,
    rep_min: int,
    rep_max: int,
    sides: int = 1,
    select_grip: bool = False,
    base_weight: float = 20.0,
) -> int:
    now = int(time.time())
    with transaction() as conn:
        cursor = conn.execute(
            """
            INSERT INTO exercise (
                name, muscle, rep_min, rep_max, sides,
                select_grip, base_weight, active, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
            """,
            (
                name.strip(), muscle.strip(), rep_min, rep_max, sides,
                int(select_grip), base_weight, now, now,
            ),
        )
        return int(cursor.lastrowid)


def update(exercise_id: int, **fields) -> bool:
    allowed = {
        "name", "muscle", "rep_min", "rep_max", "sides",
        "select_grip", "base_weight", "active",
    }
    values = {key: value for key, value in fields.items() if key in allowed}
    if not values:
        return False

    values["updated_at"] = int(time.time())
    assignments = ", ".join(f"{column} = ?" for column in values)
    parameters = [int(value) if isinstance(value, bool) else value for value in values.values()]
    parameters.append(exercise_id)

    with transaction() as conn:
        cursor = conn.execute(
            f"UPDATE exercise SET {assignments} WHERE id = ?",
            parameters,
        )
        return cursor.rowcount > 0


def delete(exercise_id: int) -> bool:
    """Supprime physiquement l'exercice si aucune FK ne l'interdit."""

    with transaction() as conn:
        cursor = conn.execute("DELETE FROM exercise WHERE id = ?", (exercise_id,))
        return cursor.rowcount > 0
