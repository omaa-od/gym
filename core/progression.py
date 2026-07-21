from core.database import get_connection
from core.exercises import get_rep_range, get_sides


def get_workout_sets(workout_id, exercise_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT weight, reps
        FROM set_log
        WHERE workout_id = ?
        AND exercise_id = ?
        ORDER BY id
    """, (workout_id, exercise_id))

    rows = cur.fetchall()
    conn.close()

    return rows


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
    conn.close()

    if workout is None:
        return []

    return get_workout_sets(workout["workout_id"], exercise_id)


def count_valid_work_units(sets, candidate_weight, target_reps, sides):
    valid_units = 0

    if sides == 1:
        return sum(
            1
            for s in sets
            if s["weight"] >= candidate_weight and s["reps"] >= target_reps
        )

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
    weights = sorted({s["weight"] for s in sets})

    valid_weights = [
        weight
        for weight in weights
        if count_valid_work_units(sets, weight, target_reps, sides) >= 3
    ]

    return max(valid_weights) if valid_weights else None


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
    conn.close()

    if not workouts:
        return 0

    failed_weight = None

    for workout in workouts:
        sets = get_workout_sets(workout["workout_id"], exercise_id)

        if not sets:
            continue

        best = get_best_valid_weight(sets, min_rep, sides)

        if best is None:
            if failed_weight is None:
                failed_weight = max(s["weight"] for s in sets)
            continue

        if failed_weight is None or best < failed_weight:
            return best

    return 0


def get_increase_trigger_weight(exercise_id, sets=None):
    rep_range = get_rep_range(exercise_id)

    if not rep_range:
        return None

    _, top = rep_range
    sides = get_sides(exercise_id)

    if sets is None:
        sets = get_last_sets_by_exercise(exercise_id)

    return get_best_valid_weight(sets, top, sides)


def should_increase_load(exercise_id):
    return get_increase_trigger_weight(exercise_id) is not None