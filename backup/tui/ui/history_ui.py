from datetime import datetime, timedelta

from core.exercises import get_exercise_by_id
from core.progression import get_increase_trigger_weight
from core.workout import get_all_workouts, get_sets_by_workout
from ui.workout_ui import choice_loop


def show_history():
    workouts = get_all_workouts()

    print("\nHistorique des séances\n")

    for i, w in enumerate(workouts, 1):
        if w["duration"] != None :
            duration = timedelta(seconds=w["duration"])
        else : 
            duration = 0
        date = datetime.fromtimestamp(w["date"]).strftime("%d/%m/%Y %H:%M")
        print(f"{i}) {date} - {duration} {w['program']} (id={w['id']})")

    print("\n")

    choice = choice_loop("Séance à afficher (0 to quit) : ", len(workouts))
    if choice is None:
        return

    selected = workouts[choice - 1]
    workout_id = selected["id"]

    date = datetime.fromtimestamp(selected["date"]).strftime("%d/%m/%Y %H:%M")
    if selected["duration"] != None :
        duration = timedelta(seconds=selected["duration"])
    else :
        duration = 0

    print(f"\n{'=' * 32}")
    print(f"Séance du {date}")
    print(f"Programme : {selected['program']}")
    print(f"Durée : {duration}")
    print(f"{'=' * 32}\n")

    sets = get_sets_by_workout(workout_id)
    sets_by_exercise = {}

    for s in sets:
        exercise_id = s["exercise_id"]

        if exercise_id not in sets_by_exercise:
            sets_by_exercise[exercise_id] = []

        sets_by_exercise[exercise_id].append(s)

    for exercise_id, exercise_sets in sets_by_exercise.items():
        exercise = get_exercise_by_id(exercise_id)
        trigger_weight = get_increase_trigger_weight(exercise_id, exercise_sets)

        if trigger_weight is None:
            print(f"\n{exercise['name']}\n")
        else:
            print(f"\n{exercise['name']} >>> augmenter (validé à {trigger_weight} kg)\n")

        for s in exercise_sets:
            print(f"- {s['weight']} kg x {s['reps']} (RIR {s['rir']})")
