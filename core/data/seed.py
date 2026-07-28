import json
import time

from core.data.database import get_connection
from core.data.paths import (
    EXERCISES_SEED_PATH,
    PROGRAMS_SEED_PATH,
)


INITIAL_SEED_NAME = (
    "initial_json_seed_v1"
)


def load_json(path):

    with open(
        path,
        encoding="utf-8"
    ) as file:

        return json.load(file)


def normalize_rest(rest):
    """
    Convertit les deux formats possibles :

    120
    ou
    [60, 180]

    en :

    (rest_min, rest_max)
    """

    if rest is None:
        return None, None


    if isinstance(rest, list):

        if len(rest) != 2:
            raise ValueError(
                f"Rest invalide : {rest}"
            )

        return (
            rest[0],
            rest[1]
        )


    return (
        rest,
        rest
    )


def seed_exercises(
    conn,
    exercises
):

    for exercise in exercises:

        rep_min, rep_max = (
            exercise["rep_range"]
        )


        conn.execute(
            """
            INSERT OR IGNORE INTO exercise (

                id,
                name,
                muscle,
                rep_min,
                rep_max,
                select_grip,
                sides

            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,

            (
                exercise["id"],
                exercise["name"],
                exercise["muscle"],
                rep_min,
                rep_max,
                int(
                    exercise.get(
                        "select_grip",
                        False
                    )
                ),
                exercise.get(
                    "sides",
                    1
                )
            )
        )


        # Cas important :
        #
        # Une ancienne DB contient déjà l'exercice,
        # mais pas encore les nouvelles métadonnées.
        #
        # On complète uniquement les valeurs NULL.
        conn.execute(
            """
            UPDATE exercise

            SET
                rep_min =
                    COALESCE(
                        rep_min,
                        ?
                    ),

                rep_max =
                    COALESCE(
                        rep_max,
                        ?
                    )

            WHERE id = ?
            """,

            (
                rep_min,
                rep_max,
                exercise["id"]
            )
        )


def seed_programs(
    conn,
    programs
):

    for program_name, exercises in (
        programs.items()
    ):

        conn.execute(
            """
            INSERT OR IGNORE INTO program(name)
            VALUES (?)
            """,
            (program_name,)
        )


        program = conn.execute(
            """
            SELECT id
            FROM program
            WHERE name = ?
            """,
            (program_name,)
        ).fetchone()


        program_id = program["id"]


        for position, exercise in enumerate(
            exercises
        ):

            exercise_id = (
                exercise["id"]
            )


            # Vérification utile :
            # l'exercice doit exister avant
            # d'être associé au programme.
            exists = conn.execute(
                """
                SELECT 1
                FROM exercise
                WHERE id = ?
                """,
                (exercise_id,)
            ).fetchone()


            if exists is None:

                raise ValueError(
                    f"L'exercice {exercise_id} "
                    f"du programme "
                    f"'{program_name}' "
                    f"n'existe pas."
                )


            rest_min, rest_max = (
                normalize_rest(
                    exercise.get("rest")
                )
            )


            conn.execute(
                """
                INSERT OR IGNORE INTO
                program_exercise (

                    program_id,
                    exercise_id,
                    position,
                    target_sets,
                    rest_min,
                    rest_max,
                    comment

                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,

                (
                    program_id,
                    exercise_id,
                    position,
                    exercise.get(
                        "sets",
                        3
                    ),
                    rest_min,
                    rest_max,
                    exercise.get(
                        "comment"
                    )
                )
            )


def seed_database():
    """
    Exécute le seed initial une seule fois.
    """

    conn = get_connection()

    try:

        already_seeded = conn.execute(
            """
            SELECT 1
            FROM seed_history
            WHERE name = ?
            """,
            (INITIAL_SEED_NAME,)
        ).fetchone()


        if already_seeded:

            return


        exercises = load_json(
            EXERCISES_SEED_PATH
        )

        programs = load_json(
            PROGRAMS_SEED_PATH
        )


        seed_exercises(
            conn,
            exercises
        )


        seed_programs(
            conn,
            programs
        )


        conn.execute(
            """
            INSERT INTO seed_history (
                name,
                applied_at
            )
            VALUES (?, ?)
            """,
            (
                INITIAL_SEED_NAME,
                int(time.time())
            )
        )


        conn.commit()


    finally:

        conn.close()