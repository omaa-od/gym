"""Accès SQL aux séances et à leurs programmes."""

from __future__ import annotations

import time

from data.database import connection, transaction
from data.records import WorkoutRecord


def _map(row) -> WorkoutRecord:
    return WorkoutRecord(
        id=row["id"],
        started_at=row["started_at"],
        finished_at=row["finished_at"],
        duration=row["duration"],
        status=row["status"],
        notes=row["notes"],
    )


def create(
    *,
    started_at: int | None = None,
    notes: str | None = None,
) -> int:
    timestamp = started_at if started_at is not None else int(time.time())

    with transaction() as conn:
        cursor = conn.execute(
            """
            INSERT INTO workout (
                started_at,
                duration,
                notes,
                finished_at,
                status
            )
            VALUES (?, NULL, ?, NULL, 'active')
            """,
            (timestamp, notes),
        )

        return int(cursor.lastrowid)


def add_program(
    workout_id: int,
    *,
    program_id: int | None,
    position: int,
    program_name_snapshot: str,
) -> None:
    with transaction() as conn:
        conn.execute(
            """
            INSERT INTO workout_program (
                workout_id,
                program_id,
                position,
                program_name_snapshot
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                workout_id,
                program_id,
                position,
                program_name_snapshot,
            ),
        )


def get_by_id(workout_id: int) -> WorkoutRecord | None:
    with connection() as conn:
        row = conn.execute(
            """
            SELECT
                id,
                started_at,
                finished_at,
                duration,
                status,
                notes
            FROM workout
            WHERE id = ?
            """,
            (workout_id,),
        ).fetchone()

    return _map(row) if row else None


def get_active() -> WorkoutRecord | None:
    with connection() as conn:
        row = conn.execute(
            """
            SELECT
                id,
                started_at,
                finished_at,
                duration,
                status,
                notes
            FROM workout
            WHERE status = 'active'
            ORDER BY started_at DESC
            LIMIT 1
            """
        ).fetchone()

    return _map(row) if row else None


def list_all() -> tuple[WorkoutRecord, ...]:
    """Retourne toutes les séances, de la plus récente à la plus ancienne."""

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                started_at,
                finished_at,
                duration,
                status,
                notes
            FROM workout
            ORDER BY started_at DESC
            """
        ).fetchall()

    return tuple(_map(row) for row in rows)

def list_completed_program_snapshots() -> tuple[dict, ...]:
    """Retourne les programmes des séances terminées, dans l'ordre chronologique."""
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT
                wp.workout_id,
                wp.program_name_snapshot
            FROM workout_program AS wp
            JOIN workout AS w
                ON w.id = wp.workout_id
            WHERE w.status = 'completed'
            ORDER BY w.started_at ASC, wp.position ASC
            """
        ).fetchall()

    return tuple(dict(row) for row in rows)


def list_recent(limit: int = 50) -> tuple[WorkoutRecord, ...]:
    """Retourne les dernières séances."""

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                started_at,
                finished_at,
                duration,
                status,
                notes
            FROM workout
            ORDER BY started_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return tuple(_map(row) for row in rows)


def list_programs(workout_id: int) -> tuple[dict, ...]:
    """Retourne les programmes associés à une séance."""

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT
                workout_id,
                program_id,
                position,
                program_name_snapshot
            FROM workout_program
            WHERE workout_id = ?
            ORDER BY position
            """,
            (workout_id,),
        ).fetchall()

    return tuple(dict(row) for row in rows)


def finish(
    workout_id: int,
    *,
    finished_at: int | None = None,
) -> bool:
    end = (
        finished_at
        if finished_at is not None
        else int(time.time())
    )

    with transaction() as conn:
        cursor = conn.execute(
            """
            UPDATE workout
            SET
                finished_at = ?,
                duration = MAX(0, ? - started_at),
                status = 'completed'
            WHERE id = ?
              AND status = 'active'
            """,
            (end, end, workout_id),
        )

        return cursor.rowcount > 0


def update_duration(
    workout_id: int,
    duration: int,
) -> bool:
    with transaction() as conn:
        cursor = conn.execute(
            """
            UPDATE workout
            SET duration = ?
            WHERE id = ?
            """,
            (duration, workout_id),
        )

        return cursor.rowcount > 0


def cancel(
    workout_id: int,
    *,
    delete_empty: bool = True,
) -> bool:
    with transaction(immediate=True) as conn:
        if delete_empty:
            count = conn.execute(
                """
                SELECT COUNT(*) AS count
                FROM set_log
                WHERE workout_id = ?
                """,
                (workout_id,),
            ).fetchone()["count"]

            if count == 0:
                cursor = conn.execute(
                    "DELETE FROM workout WHERE id = ?",
                    (workout_id,),
                )
                return cursor.rowcount > 0

        now = int(time.time())

        cursor = conn.execute(
            """
            UPDATE workout
            SET
                status = 'cancelled',
                finished_at = COALESCE(finished_at, ?),
                duration = COALESCE(
                    duration,
                    MAX(0, ? - started_at)
                )
            WHERE id = ?
            """,
            (now, now, workout_id),
        )

        return cursor.rowcount > 0


def delete(workout_id: int) -> bool:
    with transaction() as conn:
        cursor = conn.execute(
            """
            DELETE FROM workout
            WHERE id = ?
            """,
            (workout_id,),
        )

        return cursor.rowcount > 0


def create_with_programs(
    programs: tuple[tuple[int | None, str], ...],
    *,
    started_at: int | None = None,
    notes: str | None = None,
) -> int:
    """Crée atomiquement une séance et les snapshots de ses programmes."""

    timestamp = (
        started_at
        if started_at is not None
        else int(time.time())
    )

    with transaction(immediate=True) as conn:
        cursor = conn.execute(
            """
            INSERT INTO workout (
                started_at,
                duration,
                notes,
                finished_at,
                status
            )
            VALUES (?, NULL, ?, NULL, 'active')
            """,
            (timestamp, notes),
        )

        workout_id = int(cursor.lastrowid)

        for position, (program_id, program_name) in enumerate(programs):
            conn.execute(
                """
                INSERT INTO workout_program (
                    workout_id,
                    program_id,
                    position,
                    program_name_snapshot
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    workout_id,
                    program_id,
                    position,
                    program_name,
                ),
            )

        return workout_id