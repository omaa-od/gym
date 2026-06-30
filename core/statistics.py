from core.database import get_connection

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

