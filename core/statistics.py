from core.database import get_connection
from core.exercises import get_rep_range

def get_total_volume():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT weight, reps FROM set_log
    """)

    rows = cur.fetchall()
    conn.close()

    total = 0

    for r in rows:
        total += r["weight"] * r["reps"]

    return total

def get_total_sets():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) as count FROM set_log")

    result = cur.fetchone()
    conn.close()

    return result["count"]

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
        volume = r["weight"] * r["reps"]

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

## Evolution de la charge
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