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
        return []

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


def get_valid_working_weight(sets, target_reps):
    """
    Retourne la plus lourde charge de travail valide d'une séance.

    Une charge est valide si :
        - elle apparaît au moins 3 fois
        - toutes les séries atteignent min_rep
    """

    groups = {}

    for s in sets:
        weight = s["weight"]

        if weight not in groups:
            groups[weight] = []

        groups[weight].append(s["reps"])

    valid_weights = []

    for weight, reps in groups.items():

        if len(reps) < 3:
            continue

        if all(r >= target_reps for r in reps):
            valid_weights.append(weight)

    if not valid_weights:
        return None

    return max(valid_weights)

#VERSION 2

# def get_last_working_weight(exercise_id):

#     rep_range = get_rep_range(exercise_id)

#     if not rep_range:
#         return 0

#     min_rep, _ = rep_range

#     conn = get_connection()
#     cur = conn.cursor()

#     # Toutes les séances de cet exercice, de la plus récente à la plus ancienne
#     cur.execute("""
#         SELECT DISTINCT workout_id
#         FROM set_log
#         WHERE exercise_id = ?
#         ORDER BY workout_id DESC
#     """, (exercise_id,))

#     workouts = cur.fetchall()

#     if not workouts:
#         conn.close()
#         return 0

#     failed_weight = None

#     for workout in workouts:

#         workout_id = workout["workout_id"]

#         cur.execute("""
#             SELECT weight, reps
#             FROM set_log
#             WHERE workout_id = ?
#             AND exercise_id = ?
#             ORDER BY id
#         """, (workout_id, exercise_id))

#         sets = cur.fetchall()

#         if not sets:
#             continue

#         valid_weight = get_valid_working_weight(sets, min_rep)

#         # Première séance (la plus récente)
#         if failed_weight is None:

#             if valid_weight is not None:
#                 conn.close()
#                 return valid_weight

#             # Charge la plus lourde tentée
#             failed_weight = max(s["weight"] for s in sets)
#             continue

#         # Séances précédentes
#         if valid_weight is not None and valid_weight < failed_weight:
#             conn.close()
#             return valid_weight

#     conn.close()
#     return 0


# VERSION 1

# def get_last_working_weight(exercise_id):
   
#     sets = get_last_sets_by_exercise (exercise_id)

#     if len(sets) < 3:
#         return 0

#     rep_range = get_rep_range(exercise_id)
#     if not rep_range:
#         return sets[-1]["weight"]

#     min_rep, top = rep_range
#     # 3. regrouper par poids
#     groups = {}

#     for s in sets:
#         w = s["weight"]

#         if w not in groups:
#             groups[w] = []

#         groups[w].append(s["reps"])

#     # 4. chercher une charge valide (>= 3 séries, toutes >= min reps)
#     valid_weights = []

#     for weight, reps_list in groups.items():

#         if len(reps_list) < 3:
#             continue
#         if all(r >= min_rep for r in reps_list):
#             valid_weights.append(weight)

#     if not valid_weights:
#         return 0

#     # 5. retourner la plus lourde charge valide
#     return max(valid_weights)




# def get_last_working_weight(exercise_id):

#     rep_range = get_rep_range(exercise_id)

#     if not rep_range:
#         return 0

#     min_rep, _ = rep_range

#     sets = get_last_sets_by_exercise(exercise_id)

#     if len(sets) < 3:
#         return 0

#     # Charges utilisées pendant la séance
#     weights = sorted({s["weight"] for s in sets})

#     mastered_weights = []

#     # Test de chaque charge candidate
#     for candidate_weight in weights:

#         reps = [
#             s["reps"]
#             for s in sets
#             if s["weight"] >= candidate_weight and s["reps"] >= min_rep
#         ]

#         if len(reps) >= 3:
#             mastered_weights.append(candidate_weight)

#     if mastered_weights:
#         return max(mastered_weights)

#     return 0








def get_last_working_weight(exercise_id):

    rep_range = get_rep_range(exercise_id)

    if not rep_range:
        return 0

    min_rep, _ = rep_range

    conn = get_connection()
    cur = conn.cursor()

    # Séances de la plus récente à la plus ancienne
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

        workout_id = w["workout_id"]

        cur.execute("""
            SELECT weight, reps
            FROM set_log
            WHERE workout_id = ?
            AND exercise_id = ?
            ORDER BY id
        """, (workout_id, exercise_id))

        sets = cur.fetchall()

        if not sets:
            continue

        # Toutes les charges présentes dans la séance
        weights = sorted({s["weight"] for s in sets})

        # Détection de la meilleure charge maîtrisée dans cette séance
        mastered_weights = []

        for candidate_weight in weights:

            reps = [
                s["reps"]
                for s in sets
                if s["weight"] >= candidate_weight
                and s["reps"] >= min_rep
            ]

            if len(reps) >= 3:
                mastered_weights.append(candidate_weight)

        if not mastered_weights:
            # séance échouée → on mémorise la charge max tentée
            if failed_weight is None:
                failed_weight = max(s["weight"] for s in sets)

            continue

        best = max(mastered_weights)

        # cas 1 : première séance analysée
        if failed_weight is None:
            conn.close()
            return best

        # cas 2 : séances précédentes
        if best < failed_weight:
            conn.close()
            return best

    conn.close()
    return 0


















def should_increase_load(exercise_id):

    rep_range = get_rep_range(exercise_id)

    if not rep_range:
        return False

    _, top = rep_range

    sets = get_last_sets_by_exercise(exercise_id)

    if len(sets) < 3:
        return False

    # Toutes les charges utilisées pendant la séance
    weights = sorted({s["weight"] for s in sets})

    # On teste chaque charge comme charge de travail potentielle
    for candidate_weight in weights:

        reps = [
            s["reps"]
            for s in sets
            if s["weight"] >= candidate_weight and s["reps"] >= top
        ]

        if len(reps) >= 3:
            return True

    return False

