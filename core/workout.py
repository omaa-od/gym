from datetime import datetime
from core.database import get_connection

def create_workout():
    conn = get_connection()
    cur = conn.cursor()

    date = datetime.now().isoformat()

    cur.execute(
        "INSERT INTO workout (date, duration) VALUES (?, ?)",
        (date, None)
    )

    workout_id = cur.lastrowid

    conn.commit()
    conn.close()

    return workout_id


def add_set(workout_id, exercise_id, weight, reps, rir):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO set_log (workout_id, exercise_id, weight, reps, rir)
        VALUES (?, ?, ?, ?, ?)
        """,
        (workout_id, exercise_id, weight, reps, rir)
    )

    conn.commit()
    conn.close()
