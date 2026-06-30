from core.exercises import get_rep_range
from core.database import get_connection


def get_last_sets_by_exercise(exercise_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT reps
        FROM set_log
        WHERE exercise_id = ?
        ORDER BY id DESC
        LIMIT 3
    """, (exercise_id,))

    rows = cur.fetchall()
    conn.close()

    return [r["reps"] for r in rows]

def should_increase_load(exercise_id):

    rep_range = get_rep_range(exercise_id)
    if not rep_range:
        return False

    _, top = rep_range

    last_sets = get_last_sets_by_exercise(exercise_id)

    if len(last_sets) < 3:
        return False

    for reps in last_sets:
        if reps < top:
            return False

    return True

def get_last_weight(exercise_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT weight
        FROM set_log
        WHERE exercise_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (exercise_id,))

    row = cur.fetchone()
    conn.close()

    if not row:
        return 0

    return row["weight"]

def get_last_reps(exercise_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT reps
        FROM set_log
        WHERE exercise_id = ?
        ORDER BY id DESC
        LIMIT 3
    """, (exercise_id,))

    rows = cur.fetchall()
    conn.close()

    return [r["reps"] for r in rows]


def get_recommended_weight(exercise_id):
    last_weight = get_last_weight(exercise_id)
    rep_range = get_rep_range(exercise_id)
    last_reps = get_last_reps(exercise_id)

    if not rep_range:
        return last_weight

    _, top = rep_range

    if len(last_reps) < 3:
        return last_weight

    # condition de progression
    if all(r >= top for r in last_reps):
        return last_weight + 2.5

    return last_weight