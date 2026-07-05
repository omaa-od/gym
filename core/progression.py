from core.database import get_connection
from core.exercises import get_rep_range, get_sides


def get_last_sets_by_exercise(exercise_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT workout_id
        FROM set_log
        WHERE exercise_id = ?
        ORDER BY workout_id DESC
        LIMIT 1
    """, (exercise_id,))

    workout = cur.fetchone()

    if workout is None:
        conn.close()
        return []

    cur.execute("""
        SELECT weight, reps
        FROM set_log
        WHERE workout_id = ?
        AND exercise_id = ?
        ORDER BY id
    """, (workout["workout_id"], exercise_id))

    rows = cur.fetchall()
    conn.close()

    return rows


def count_valid_work_units(sets, candidate_weight, target_reps, sides):
    valid_units = 0

    if sides == 1:
        for s in sets:
            if s["weight"] >= candidate_weight and s["reps"] >= target_reps:
                valid_units += 1

        return valid_units

    complete_units = len(sets) // sides

    for i in range(complete_units):
        unit_sets = sets[i * sides:(i + 1) * sides]

        if all(
            s["weight"] >= candidate_weight and s["reps"] >= target_reps
            for s in unit_sets
        ):
            valid_units += 1

    return valid_units


def get_best_valid_weight(sets, target_reps, sides):
    valid_weights = []
    weights = sorted({s["weight"] for s in sets})

    for candidate_weight in weights:
        if count_valid_work_units(sets, candidate_weight, target_reps, sides) >= 3:
            valid_weights.append(candidate_weight)

    if not valid_weights:
        return None

    return max(valid_weights)


def get_last_working_weight(exercise_id):
    rep_range = get_rep_range(exercise_id)

    if not rep_range:
        return 0

    min_rep, _ = rep_range
    sides = get_sides(exercise_id)

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT workout_id
        FROM set_log
        WHERE exercise_id = ?
        ORDER BY workout_id DESC
    """, (exercise_id,))

    workouts = cur.fetchall()

    if not workouts:
        conn.close()
        return 0

    failed_weight = None

    for w in workouts:
        cur.execute("""
            SELECT weight, reps
            FROM set_log
            WHERE workout_id = ?
            AND exercise_id = ?
            ORDER BY id
        """, (w["workout_id"], exercise_id))

        sets = cur.fetchall()

        if not sets:
            continue

        best = get_best_valid_weight(sets, min_rep, sides)

        if best is None:
            if failed_weight is None:
                failed_weight = max(s["weight"] for s in sets)
            continue

        if failed_weight is None:
            conn.close()
            return best

        if best < failed_weight:
            conn.close()
            return best

    conn.close()
    return 0


def get_increase_trigger_weight(exercise_id, sets=None):
    rep_range = get_rep_range(exercise_id)

    if not rep_range:
        return None

    _, top = rep_range
    sides = get_sides(exercise_id)

    if sets is None:
        sets = get_last_sets_by_exercise(exercise_id)

    if len(sets) < 3 * sides:
        return None

    return get_best_valid_weight(sets, top, sides)


def should_increase_load(exercise_id):
    return get_increase_trigger_weight(exercise_id) is not None
