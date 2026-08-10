"""Accès SQL aux programmes et à leurs prescriptions."""

from __future__ import annotations

import time
from collections.abc import Iterable

from src.data.database import connection, transaction
from src.data.records import ProgramExerciseRecord, ProgramRecord


def _map_program(row) -> ProgramRecord:
    return ProgramRecord(
        id=row["id"],
        name=row["name"],
        description=row["description"],
        active=bool(row["active"]),
    )


def _map_prescription(row) -> ProgramExerciseRecord:
    return ProgramExerciseRecord(
        program_id=row["program_id"],
        exercise_id=row["exercise_id"],
        position=row["position"],
        target_sets=row["target_sets"],
        rep_min=row["rep_min"],
        rep_max=row["rep_max"],
        rest_min=row["rest_min"],
        rest_max=row["rest_max"],
        comment=row["comment"],
    )


def list_all(*, active_only: bool = True) -> tuple[ProgramRecord, ...]:
    where = "WHERE active = 1" if active_only else ""
    with connection() as conn:
        rows = conn.execute(
            f"""
            SELECT id, name, description, active
            FROM program
            {where}
            ORDER BY id
            """
        ).fetchall()
    return tuple(_map_program(row) for row in rows)


def get_by_id(program_id: int) -> ProgramRecord | None:
    with connection() as conn:
        row = conn.execute(
            "SELECT id, name, description, active FROM program WHERE id = ?",
            (program_id,),
        ).fetchone()
    return _map_program(row) if row else None


def list_exercises(program_id: int) -> tuple[ProgramExerciseRecord, ...]:
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT program_id, exercise_id, position, target_sets,
                   rep_min, rep_max, rest_min, rest_max, comment
            FROM program_exercise
            WHERE program_id = ?
            ORDER BY position
            """,
            (program_id,),
        ).fetchall()
    return tuple(_map_prescription(row) for row in rows)




# Modifications




def create(*, name: str, description: str | None = None) -> int:
    now = int(time.time())
    with transaction() as conn:
        cursor = conn.execute(
            """
            INSERT INTO program (name, description, active, created_at, updated_at)
            VALUES (?, ?, 1, ?, ?)
            """,
            (name.strip(), description, now, now),
        )
        return int(cursor.lastrowid)


def update(program_id: int, **fields) -> bool:
    allowed = {"name", "description", "active"}
    values = {key: value for key, value in fields.items() if key in allowed}
    if not values:
        return False

    values["updated_at"] = int(time.time())
    assignments = ", ".join(f"{column} = ?" for column in values)
    parameters = [int(value) if isinstance(value, bool) else value for value in values.values()]
    parameters.append(program_id)

    with transaction() as conn:
        cursor = conn.execute(
            f"UPDATE program SET {assignments} WHERE id = ?",
            parameters,
        )
        return cursor.rowcount > 0


def replace_exercises(program_id: int, prescriptions: Iterable[dict]) -> None:
    """Remplace atomiquement les associations d'un programme."""

    with transaction(immediate=True) as conn:
        conn.execute("DELETE FROM program_exercise WHERE program_id = ?", (program_id,))
        for position, item in enumerate(prescriptions):
            conn.execute(
                """
                INSERT INTO program_exercise (
                    program_id, exercise_id, position, target_sets,
                    rep_min, rep_max, rest_min, rest_max, comment
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    program_id,
                    item["exercise_id"],
                    item.get("position", position),
                    item.get("target_sets", 3),
                    item.get("rep_min"),
                    item.get("rep_max"),
                    item.get("rest_min"),
                    item.get("rest_max"),
                    item.get("comment"),
                ),
            )


def delete(program_id: int) -> bool:
    with transaction() as conn:
        cursor = conn.execute("DELETE FROM program WHERE id = ?", (program_id,))
        return cursor.rowcount > 0
