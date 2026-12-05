"""Accès SQL aux séries enregistrées."""

from __future__ import annotations

import time

from data.database import connection, transaction
from data.records import (
    SetLogRecord,
    StatisticsExerciseRecord,
    StatisticsMuscleRecord,
    StatisticsSessionRecord,
    StatisticsSummaryRecord,
)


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
        side=row["side"],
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
    side: str = "both",
    grip: str = "normal",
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

    if set_number is not None and set_number < 1:
        raise ValueError("set_number doit être supérieur ou égal à 1.")

    normalized_session_run_id = (
        session_run_id.strip()
        if isinstance(session_run_id, str) and session_run_id.strip()
        else session_run_id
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
                side,
                grip,
                is_warmup
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                workout_id,
                exercise_id,
                program_id,
                normalized_session_run_id,
                number,
                weight,
                reps,
                rir,
                partials,
                eccentrics,
                timestamp,
                side,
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
    side: str | None = None,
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

    if side is not None:
        conditions.append("side = ?")
        parameters.append(side)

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
    side: str | None = None,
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

    if side is not None:
        conditions.append("side = ?")
        parameters.append(side)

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


def statistics_summary(
    *,
    start_at: int | None = None,
    end_at: int | None = None,
) -> StatisticsSummaryRecord:
    """Retourne les principaux indicateurs statistiques."""

    conditions = [
        "w.status = 'completed'",
        "s.is_warmup = 0",
    ]
    parameters: list[object] = []

    if start_at is not None:
        conditions.append("w.started_at >= ?")
        parameters.append(start_at)

    if end_at is not None:
        conditions.append("w.started_at < ?")
        parameters.append(end_at)

    where = " AND ".join(conditions)

    with connection() as conn:
        row = conn.execute(
            f"""
            SELECT
                COUNT(DISTINCT s.workout_id) AS sessions,
                COUNT(*) AS sets,
                COUNT(DISTINCT s.exercise_id) AS exercises,
                COUNT(
                    DISTINCT date(
                        w.started_at,
                        'unixepoch',
                        'localtime'
                    )
                ) AS active_days,
                COALESCE(SUM(s.reps), 0) AS complete_reps,
                COALESCE(SUM(s.partials), 0) AS partial_reps,
                COALESCE(SUM(s.weight * s.reps), 0) AS volume,
                COALESCE(MAX(s.weight), 0) AS max_weight
            FROM set_log s
            INNER JOIN workout w
                ON w.id = s.workout_id
            WHERE {where}
            """,
            parameters,
        ).fetchone()

    return StatisticsSummaryRecord(
        sessions=int(row["sessions"]),
        sets=int(row["sets"]),
        exercises=int(row["exercises"]),
        active_days=int(row["active_days"]),
        complete_reps=int(row["complete_reps"]),
        partial_reps=float(row["partial_reps"]),
        volume=float(row["volume"]),
        max_weight=float(row["max_weight"]),
    )


def statistics_sessions(
    *,
    limit: int = 30,
    start_at: int | None = None,
    end_at: int | None = None,
) -> tuple[StatisticsSessionRecord, ...]:
    """Retourne les statistiques agrégées des dernières séances."""

    conditions = [
        "w.status = 'completed'",
        "s.is_warmup = 0",
    ]
    parameters: list[object] = []

    if start_at is not None:
        conditions.append("w.started_at >= ?")
        parameters.append(start_at)

    if end_at is not None:
        conditions.append("w.started_at < ?")
        parameters.append(end_at)

    where = " AND ".join(conditions)

    with connection() as conn:
        rows = conn.execute(
            f"""
            SELECT
                s.workout_id,
                w.started_at,
                COALESCE(SUM(s.weight * s.reps), 0) AS volume,
                COUNT(*) AS sets,
                COALESCE(SUM(s.reps), 0) AS complete_reps,
                COALESCE(SUM(s.partials), 0) AS partial_reps
            FROM set_log s
            INNER JOIN workout w
                ON w.id = s.workout_id
            WHERE {where}
            GROUP BY s.workout_id, w.started_at
            ORDER BY w.started_at DESC
            LIMIT ?
            """,
            (*parameters, limit),
        ).fetchall()

    return tuple(
        StatisticsSessionRecord(
            workout_id=int(row["workout_id"]),
            started_at=int(row["started_at"]),
            volume=float(row["volume"]),
            sets=int(row["sets"]),
            complete_reps=int(row["complete_reps"]),
            partial_reps=float(row["partial_reps"]),
        )
        for row in rows
    )


def statistics_exercise(
    exercise_id: int,
    *,
    side: str = "both",
    grip: str = "normal",
    limit: int = 12,
) -> tuple[StatisticsExerciseRecord, ...]:
    """Retourne l'évolution d'un exercice pour un contexte précis."""

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT
                s.workout_id,
                w.started_at,
                COALESCE(SUM(s.weight * s.reps), 0) AS volume,
                COUNT(*) AS sets,
                COALESCE(SUM(s.reps), 0) AS complete_reps,
                COALESCE(SUM(s.partials), 0) AS partial_reps,
                COALESCE(MAX(s.weight), 0) AS max_weight
            FROM set_log s
            INNER JOIN workout w
                ON w.id = s.workout_id
            WHERE s.exercise_id = ?
              AND s.side = ?
              AND s.grip = ?
              AND s.is_warmup = 0
              AND w.status = 'completed'
            GROUP BY s.workout_id, w.started_at
            ORDER BY w.started_at DESC
            LIMIT ?
            """,
            (exercise_id, side, grip, limit),
        ).fetchall()

    return tuple(
        StatisticsExerciseRecord(
            workout_id=int(row["workout_id"]),
            started_at=int(row["started_at"]),
            volume=float(row["volume"]),
            sets=int(row["sets"]),
            complete_reps=int(row["complete_reps"]),
            partial_reps=float(row["partial_reps"]),
            max_weight=float(row["max_weight"]),
        )
        for row in reversed(rows)
    )


def statistics_muscles(
    *,
    limit: int = 10,
    start_at: int | None = None,
    end_at: int | None = None,
) -> tuple[StatisticsMuscleRecord, ...]:
    """Retourne la distribution du volume par groupe musculaire."""

    conditions = [
        "w.status = 'completed'",
        "s.is_warmup = 0",
    ]
    parameters: list[object] = []

    if start_at is not None:
        conditions.append("w.started_at >= ?")
        parameters.append(start_at)

    if end_at is not None:
        conditions.append("w.started_at < ?")
        parameters.append(end_at)

    where = " AND ".join(conditions)

    with connection() as conn:
        rows = conn.execute(
            f"""
            SELECT
                e.muscle,
                COALESCE(SUM(s.weight * s.reps), 0) AS volume,
                COUNT(*) AS sets
            FROM set_log s
            INNER JOIN workout w
                ON w.id = s.workout_id
            INNER JOIN exercise e
                ON e.id = s.exercise_id
            WHERE {where}
            GROUP BY e.muscle
            ORDER BY volume DESC
            LIMIT ?
            """,
            (*parameters, limit),
        ).fetchall()

    return tuple(
        StatisticsMuscleRecord(
            muscle=row["muscle"],
            volume=float(row["volume"]),
            sets=int(row["sets"]),
        )
        for row in rows
    )


def update(set_id: int, **fields) -> bool:
    """Modifie les champs autorisés d'une série."""

    allowed = {
        "weight",
        "reps",
        "rir",
        "partials",
        "eccentrics",
        "side",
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
    """Retourne toutes les séries, avec limite de sécurité."""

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