from datetime import datetime

from core.database import get_connection


# Start of workout

def create_workout(program_name):
    conn = get_connection()
    cur = conn.cursor()

    start = int(datetime.now().timestamp())

    cur.execute(
        """
        INSERT INTO workout (date, duration, program)
        VALUES (?, ?, ?)
        """,
        (start, None, program_name)
    )

    workout_id = cur.lastrowid

    conn.commit()
    conn.close()

    return workout_id, start


def add_set(workout_id, exercise_id, weight, reps, rir, execution_side, grip):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO set_log (workout_id, exercise_id, weight, reps, rir, execution_side, grip)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (workout_id, exercise_id, weight, reps, rir, execution_side, grip)
    )

    conn.commit()
    conn.close()





    

# End of workout

def end_workout_data(start, workout_id):

    end = int(datetime.now().timestamp())

    duration = end - start

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE workout
        SET duration = ?
        WHERE id = ?
    """, (duration, workout_id))

    conn.commit()
    conn.close()


def end_workout_purge(workout_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT COUNT(*)
        FROM set_log
        WHERE workout_id = ?
    """, (workout_id,))

    count = cur.fetchone()[0]

    if count == 0:

        cur.execute("""
            DELETE FROM workout
            WHERE id = ?
        """, (workout_id,))

        conn.commit()

    conn.close()










# stats

def get_all_workouts():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT * FROM workout
        ORDER BY date ASC
    """)

    rows = cur.fetchall()
    conn.close()

    return rows

def get_sets_by_workout(workout_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT * FROM set_log
        WHERE workout_id = ?
        ORDER BY id ASC
    """, (workout_id,))

    rows = cur.fetchall()
    conn.close()

    return rows

def get_workout(workout_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT * FROM workout
        WHERE id = ?
    """, (workout_id,))

    row = cur.fetchone()
    conn.close()

    return row

