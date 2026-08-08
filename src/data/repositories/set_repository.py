"""Accès SQL aux séries enregistrées."""

from __future__ import annotations

import time

from src.data.database import connection, transaction
from src.data.records import SetLogRecord


def _map(row) -> SetLogRecord:
    return SetLogRecord(
        id=row["id"],
        workout_id=row["workout_id"],
        exercise_id=row["exercise_id"],
        program_id=row["program_id"],
        session_run_id=row["session_run_id"],
        set_number=row["set_number"],
        weight=float(row["weight"]),
        reps=row["reps"],
        rir=float(row["rir"]) if row["rir"] is not None else None,
        partials=(
            float(row["partials"])
            if row["partials"] is not None
            else None
        ),
        eccentrics=(
            float(row["eccentrics"])
            if row["eccentrics"] is not None
            else None
        ),
        execution_side=row["execution_side"],
        grip=row["grip"],
        is_warmup=bool(row["is_warmup"]),
        created_at=row["created_at"],
    )


def insert(
    *,
    workout_id: int,
    exercise_id: int,
    weight: float,
    reps: int,
    rir: float | None,
    partials: float | None,
    eccentrics: float | None,
    execution_side: str = "bilateral",
    grip: str = "Normal",
    program_id: int | None = None,
    session_run_id: str | None = None,
    set_number: int | None = None,
    is_warmup: bool = False,
    created_at: int | None = None,
) -> int:
    """Insère une série et retourne son identifiant."""

    timestamp = (
        created_at
        if created_at is not None
        else int(time.time())
    )

    with transaction(immediate=True) as conn:
        number = set_number

        if number is None:
            row = conn.execute(
                """
                SELECT COALESCE(MAX(set_number), 0) + 1 AS next_number
                FROM set_log
                WHERE workout_id = ?
                  AND COALESCE(session_run_id, '') = COALESCE(?, '')
                """,
                (workout_id, session_run_id),
            ).fetchone()

            number = int(row["next_number"])

        cursor = conn.execute(
            """
            INSERT INTO set_log (
                workout_id,
                exercise_id,
                program_id,
                session_run_id,
                set_number,
                weight,
                reps,
                rir,
                partials,
                eccentrics,
                created_at,
                execution_side,
                grip,
                is_warmup
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                workout_id,
                exercise_id,
                program_id,
                session_run_id,
                number,
                weight,
                reps,
                rir,
                partials,
                eccentrics,
                timestamp,
                execution_side,
                grip,
                int(is_warmup),
            ),
        )

        return int(cursor.lastrowid)


def get_by_id(set_id: int) -> SetLogRecord | None:
    """Retourne une série par son identifiant."""

    with connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM set_log
            WHERE id = ?
            """,
            (set_id,),
        ).fetchone()

    return _map(row) if row else None


def list_for_workout(
    workout_id: int,
    *,
    exercise_id: int | None = None,
    grip: str | None = None,
    execution_side: str | None = None,
) -> tuple[SetLogRecord, ...]:
    """Retourne les séries d'une séance avec filtres optionnels."""

    conditions = ["workout_id = ?"]
    parameters: list[object] = [workout_id]

    if exercise_id is not None:
        conditions.append("exercise_id = ?")
        parameters.append(exercise_id)

    if grip is not None:
        conditions.append("grip = ?")
        parameters.append(grip)

    if execution_side is not None:
        conditions.append("execution_side = ?")
        parameters.append(execution_side)

    where = " AND ".join(conditions)

    with connection() as conn:
        rows = conn.execute(
            f"""
            SELECT *
            FROM set_log
            WHERE {where}
            ORDER BY set_number, id
            """,
            parameters,
        ).fetchall()

    return tuple(_map(row) for row in rows)


def list_for_exercise(
    exercise_id: int,
    *,
    grip: str | None = None,
    execution_side: str | None = None,
    limit: int = 100,
) -> tuple[SetLogRecord, ...]:
    """Retourne l'historique d'un exercice.

    Les séries sont retournées de la plus récente à la plus ancienne.
    """

    conditions = ["exercise_id = ?"]
    parameters: list[object] = [exercise_id]

    if grip is not None:
        conditions.append("grip = ?")
        parameters.append(grip)

    if execution_side is not None:
        conditions.append("execution_side = ?")
        parameters.append(execution_side)

    where = " AND ".join(conditions)

    with connection() as conn:
        rows = conn.execute(
            f"""
            SELECT *
            FROM set_log
            WHERE {where}
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (*parameters, limit),
        ).fetchall()

    return tuple(_map(row) for row in rows)


def update(set_id: int, **fields) -> bool:
    """Modifie les champs autorisés d'une série."""

    allowed = {
        "weight",
        "reps",
        "rir",
        "partials",
        "eccentrics",
        "execution_side",
        "grip",
        "is_warmup",
        "set_number",
    }

    values = {
        key: value
        for key, value in fields.items()
        if key in allowed
    }

    if not values:
        return False

    assignments = ", ".join(
        f"{column} = ?"
        for column in values
    )

    parameters = [
        int(value) if isinstance(value, bool) else value
        for value in values.values()
    ]
    parameters.append(set_id)

    with transaction() as conn:
        cursor = conn.execute(
            f"""
            UPDATE set_log
            SET {assignments}
            WHERE id = ?
            """,
            parameters,
        )

        return cursor.rowcount > 0


def delete(set_id: int) -> bool:
    """Supprime une série."""

    with transaction() as conn:
        cursor = conn.execute(
            """
            DELETE FROM set_log
            WHERE id = ?
            """,
            (set_id,),
        )

        return cursor.rowcount > 0

def list_all(limit: int = 100_000) -> tuple[SetLogRecord, ...]:
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM set_log
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return tuple(_map(row) for row in rows)