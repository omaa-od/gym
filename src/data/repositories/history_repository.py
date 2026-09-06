"""Accès SQL spécialisé à l'historique des séances."""

from __future__ import annotations

from data.database import connection


def list_session_summaries(
    limit: int = 100,
) -> tuple[dict, ...]:
    """Retourne les résumés des séances terminées."""

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT
                w.id AS workout_id,
                w.started_at,
                w.finished_at,
                COALESCE(w.duration, 0) AS duration_seconds,

                COALESCE(
                    (
                        SELECT GROUP_CONCAT(
                            ordered_program.program_name_snapshot,
                            ' + '
                        )
                        FROM (
                            SELECT program_name_snapshot
                            FROM workout_program
                            WHERE workout_id = w.id
                            ORDER BY position
                        ) AS ordered_program
                    ),
                    'Séance libre'
                ) AS program_name,

                COUNT(
                    DISTINCT
                    CASE
                        WHEN sl.session_run_id IS NOT NULL
                             AND sl.session_run_id <> ''
                        THEN 'run:' || sl.session_run_id

                        ELSE
                            'fallback:'
                            || COALESCE(CAST(sl.program_id AS TEXT), '')
                            || ':'
                            || sl.exercise_id
                    END
                ) AS exercise_count,

                COALESCE(
                    SUM(
                        CASE
                            WHEN sl.is_warmup = 0 THEN 1
                            ELSE 0
                        END
                    ),
                    0
                ) AS set_count

            FROM workout AS w

            LEFT JOIN set_log AS sl
                ON sl.workout_id = w.id

            WHERE w.status = 'completed'

            GROUP BY
                w.id,
                w.started_at,
                w.finished_at,
                w.duration

            ORDER BY
                w.started_at DESC,
                w.id DESC

            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return tuple(dict(row) for row in rows)


def get_session(
    workout_id: int,
) -> tuple[dict, ...]:
    """Retourne les séries d'une séance avec ses métadonnées."""

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT
                w.id AS workout_id,
                w.started_at,
                w.finished_at,
                COALESCE(w.duration, 0) AS duration_seconds,

                COALESCE(
                    (
                        SELECT GROUP_CONCAT(
                            ordered_program.program_name_snapshot,
                            ' + '
                        )
                        FROM (
                            SELECT program_name_snapshot
                            FROM workout_program
                            WHERE workout_id = w.id
                            ORDER BY position
                        ) AS ordered_program
                    ),
                    'Séance libre'
                ) AS program_name,

                sl.id AS set_id,
                sl.exercise_id,
                sl.session_run_id,
                sl.program_id,
                sl.set_number,
                sl.weight,
                sl.reps,
                sl.rir,
                sl.partials,
                sl.eccentrics,
                sl.side,
                sl.grip,
                sl.is_warmup,
                sl.created_at,

                e.name AS exercise_name,
                e.muscle AS muscle,

                (
                    SELECT wp.position
                    FROM workout_program AS wp
                    WHERE wp.workout_id = sl.workout_id
                      AND wp.program_id = sl.program_id
                    LIMIT 1
                ) AS program_position

            FROM workout AS w

            JOIN set_log AS sl
                ON sl.workout_id = w.id

            JOIN exercise AS e
                ON e.id = sl.exercise_id

            WHERE w.id = ?
              AND w.status = 'completed'

            ORDER BY
                COALESCE(
                    (
                        SELECT wp.position
                        FROM workout_program AS wp
                        WHERE wp.workout_id = sl.workout_id
                          AND wp.program_id = sl.program_id
                        LIMIT 1
                    ),
                    999999
                ),
                COALESCE(
                    NULLIF(sl.session_run_id, ''),
                    'exercise:' || sl.exercise_id
                ),
                sl.set_number,
                sl.id
            """,
            (workout_id,),
        ).fetchall()

    return tuple(dict(row) for row in rows)


def list_previous_sets(
    workout_id: int,
) -> tuple[dict, ...]:
    """Retourne les séries de référence de la séance précédente.

    Pour chaque combinaison exercice + côté + prise de la séance actuelle,
    on recherche la dernière séance terminée antérieure contenant cette
    même combinaison.

    Les séries d'échauffement sont exclues de la comparaison.
    """

    with connection() as conn:
        rows = conn.execute(
            """
            WITH current_workout AS (
                SELECT started_at
                FROM workout
                WHERE id = ?
            ),

            current_keys AS (
                SELECT DISTINCT
                    exercise_id,
                    side,
                    grip
                FROM set_log
                WHERE workout_id = ?
                  AND is_warmup = 0
            ),

            previous_workouts AS (
                SELECT
                    ck.exercise_id,
                    ck.side,
                    ck.grip,

                    (
                        SELECT previous_workout.id
                        FROM workout AS previous_workout

                        JOIN set_log AS previous_set
                            ON previous_set.workout_id =
                               previous_workout.id

                        WHERE previous_workout.status = 'completed'
                          AND previous_workout.started_at <
                              (
                                  SELECT started_at
                                  FROM current_workout
                              )

                          AND previous_set.exercise_id =
                              ck.exercise_id

                          AND previous_set.side = ck.side
                          AND previous_set.grip = ck.grip
                          AND previous_set.is_warmup = 0

                        ORDER BY
                            previous_workout.started_at DESC,
                            previous_workout.id DESC

                        LIMIT 1
                    ) AS previous_workout_id

                FROM current_keys AS ck
            )

            SELECT
                pw.exercise_id,
                pw.side,
                pw.grip,

                sl.id AS set_id,
                sl.set_number,
                sl.weight,
                sl.reps,
                sl.created_at

            FROM previous_workouts AS pw

            JOIN set_log AS sl
                ON sl.workout_id = pw.previous_workout_id
               AND sl.exercise_id = pw.exercise_id
               AND sl.side = pw.side
               AND sl.grip = pw.grip
               AND sl.is_warmup = 0

            WHERE pw.previous_workout_id IS NOT NULL

            ORDER BY
                pw.exercise_id,
                pw.side,
                pw.grip,
                sl.set_number,
                sl.id
            """,
            (workout_id, workout_id),
        ).fetchall()

    return tuple(dict(row) for row in rows)