from core.database import get_connection
from core.exercises import get_rep_range
import math


def get_workout_sets(workout_id, exercise_id, grip="Normal", side="both"):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT weight, reps
        FROM set_log
        WHERE workout_id = ?
        AND exercise_id = ?
        AND grip = ?
        AND side = ?
        ORDER BY id
    """, (workout_id, exercise_id, grip, side))

    rows = cur.fetchall()
    conn.close()

    return rows


# sets de l'exo pour seulement le dernier workout
def get_last_sets_by_exercise(exercise_id, grip="Normal", side="both"):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT workout_id
        FROM set_log
        WHERE exercise_id = ?
        AND grip = ?
        AND side = ?
        ORDER BY workout_id DESC
        LIMIT 1
    """, (exercise_id, grip, side))

    workout = cur.fetchone()
    conn.close()

    if workout is None:
        return []

    return get_workout_sets(
        workout["workout_id"],
        exercise_id,
        grip=grip,
        side=side
    )


def get_last_working_weight(exercise_id, grip= "Normal", side="both", target_sets=3):
    rep_range = get_rep_range(exercise_id)


    if not rep_range:
        return 0

    min_rep, top_rep = rep_range
   
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT workout_id
        FROM set_log
        WHERE exercise_id = ?
        AND grip = ?
        AND side = ?
        ORDER BY workout_id DESC
    """, (exercise_id, grip, side))

    workouts = cur.fetchall()
    conn.close()

    if not workouts:
        return 0

    failed_weight = None

    for workout in workouts:
        sets = get_workout_sets(workout["workout_id"], exercise_id, grip=grip, side=side)

        if not sets:
            continue

        best = get_best_valid_weight(
            sets=sets,
            target_reps=min_rep,
            target_sets=target_sets,
            top_reps=top_rep,
            compensate_failed_progression=True
        )
        if best is None:
            if failed_weight is None:
                failed_weight = max(s["weight"] for s in sets)
            continue

        if failed_weight is None or best < failed_weight:
            return best

    return 0



def get_best_valid_weight(
    sets,
    target_reps,
    target_sets,
    top_reps=None,
    compensate_failed_progression=False
):

    weights = sorted({s["weight"] for s in sets})

    valid_weights = []

    threshold = None

    if compensate_failed_progression:
        threshold = math.ceil(target_reps * 0.8)


    for weight in weights:

        count = 0

        for s in sets:

            # Série effectuée à la charge testée
            if s["weight"] == weight:

                if s["reps"] >= target_reps:
                    count += 1


            # Charge supérieure testée
            elif s["weight"] > weight:

                # La charge supérieure valide aussi la charge inférieure
                if s["reps"] >= target_reps:
                    count += 1

                # Compensation d'un échec proche
                elif (
                    compensate_failed_progression
                    and s["reps"] >= threshold
                ):
                    count += 1


            # Charge inférieure testée
            elif s["weight"] < weight:

                # Une série au maximum de la fourchette valide
                # la charge supérieure
                if (
                    top_reps is not None
                    and s["reps"] >= top_reps
                ):
                    count += 1


        if count >= target_sets:
            valid_weights.append(weight)


    if valid_weights:
        return max(valid_weights)

    return None



# def get_best_valid_weight(sets, target_reps, target_sets):

#     weights = set()

#     for s in sets:
#         weights.add(s["weight"])

#     weights = sorted(weights)

#     valid_weights = []

#     for weight in weights:
        
#         count = sum(
#             1
#             for s in sets
#             if s["weight"] >= weight and s["reps"] >= target_reps
#         )
        
#         if count >= target_sets:
#             valid_weights.append(weight)

#     print("Test charge :", weight)
#     print("Séries valides :", count)

#     if valid_weights:
#         return max(valid_weights)

#     return None






def get_increase_trigger_weight(exercise_id, target_sets=3, grip="Normal", side = "both"):
    rep_range = get_rep_range(exercise_id)

    if not rep_range:
        return None

    min_rep, top = rep_range


    sets = get_last_sets_by_exercise(exercise_id, grip=grip, side=side)
    print (sets)

    return get_best_valid_weight(
        sets=sets,
        target_reps=min_rep,
        target_sets=target_sets,
        top_reps=top,
        compensate_failed_progression=False
    )


def should_increase_load(
    exercise_id,
    grip="Normal",
    side="both",
    target_sets=3
):

    return get_increase_trigger_weight(
    exercise_id=exercise_id,
    grip=grip,
    side=side,
    target_sets=target_sets) is not None

