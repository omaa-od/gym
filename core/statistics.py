from core.database import get_connection
from core.exercises import get_sides


def get_set_volume(set_row):
    return set_row["weight"] * set_row["reps"]


def get_total_volume():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT exercise_id, weight, reps FROM set_log
    """)

    rows = cur.fetchall()
    conn.close()

    total = 0

    for r in rows:
        total += get_set_volume(r)

    return total

def get_total_sets():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT workout_id, exercise_id FROM set_log")

    rows = cur.fetchall()
    conn.close()

    sets_by_exercise = {}

    for r in rows:
        key = (r["workout_id"], r["exercise_id"])

        if key not in sets_by_exercise:
            sets_by_exercise[key] = 0

        sets_by_exercise[key] += 1

    total = 0

    for (_, exercise_id), set_count in sets_by_exercise.items():
        total += set_count // get_sides(exercise_id)

    return total

def get_volume_by_exercise():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT exercise_id, weight, reps
        FROM set_log
    """)

    rows = cur.fetchall()
    conn.close()

    result = {}

    for r in rows:
        ex_id = r["exercise_id"]
        volume = get_set_volume(r)

        if ex_id not in result:
            result[ex_id] = 0

        result[ex_id] += volume

    return result

def get_pr_by_exercise():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT exercise_id, MAX(weight) as max_weight
        FROM set_log
        GROUP BY exercise_id
    """)

    rows = cur.fetchall()
    conn.close()

    return rows

