from core.exercises import get_rep_range
from core.database import get_connection





def get_last_sets_by_exercise(exercise_id):
    conn = get_connection()
    cur = conn.cursor()

    # Recherche de la dernière séance contenant cet exercice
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
        return 0

    workout_id = workout["workout_id"]

    # Récupération de toutes les séries de cette séance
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






def get_last_working_weight(exercise_id):
   
    sets = get_last_sets_by_exercise (exercise_id)

    if len(sets) < 3:
        return 0

    rep_range = get_rep_range(exercise_id)
    if not rep_range:
        return sets[-1]["weight"]

    min_rep, top = rep_range
    # 3. regrouper par poids
    groups = {}

    for s in sets:
        w = s["weight"]

        if w not in groups:
            groups[w] = []

        groups[w].append(s["reps"])

    # 4. chercher une charge valide (>= 3 séries, toutes >= min reps)
    valid_weights = []

    for weight, reps_list in groups.items():

        if len(reps_list) < 3:
            continue
        if all(r >= min_rep for r in reps_list):
            valid_weights.append(weight)

    if not valid_weights:
        return 0

    # 5. retourner la plus lourde charge valide
    return max(valid_weights)






def should_increase_load(exercise_id):

    rep_range = get_rep_range(exercise_id)

    if not rep_range:
        return False

    min_rep, top = rep_range

    sets = get_last_sets_by_exercise(exercise_id)

    if len(sets) == 0:
        return False

    groups = {}

    for s in sets:
        w = s["weight"]

        if w not in groups:
            groups[w] = []

        groups[w].append(s["reps"])


    for weight, reps_list in groups.items():

        if len(reps_list) < 3:
            continue
        if all(r >= top for r in reps_list):
            return True
    return False