from core.workout import get_all_workouts, get_sets_by_workout
from core.exercises import get_exercise_by_id
from core.progression import should_increase_load
from ui.workout_ui import choice_loop
from datetime import datetime, timedelta


def show_history():
    workouts = get_all_workouts()

    print("\nHistorique des séances\n")

    for i, w in enumerate(workouts, 1):
        duration = timedelta (seconds=w['duration'])
        date = datetime.fromtimestamp(w['date']).strftime("%d/%m/%Y %H:%M")
        print(f"{i}) {date} — {duration} {w['program']} (id={w['id']})")
    
    print ("\n")



    choice = choice_loop ("Séance à afficher (0 to quit) [0] : ", len (workouts))
    if choice == None :
        return

                   
    # choice = input_type_with_default("Séance à afficher (0 to quit)", int, "quit")
    # if choice == "quit" or choice == 0 :
    #     return



    selected = workouts[choice - 1]

    workout_id = selected["id"]

    print("\n====================")
    print(f"Séance du {datetime.fromtimestamp(selected['date']).strftime("%d/%m/%Y %H:%M")}")
    print(f"Programme : {selected['program']}")
    print(f"Durée : {timedelta (seconds=selected['duration'])}")
    print("====================\n")

    sets = get_sets_by_workout(workout_id)

    current_exercise = None

    for s in sets:

        exercise = get_exercise_by_id(s["exercise_id"])

        if current_exercise != exercise["name"]:
            current_exercise = exercise["name"]
            print(f"\n{exercise['name']}\n")

        if should_increase_load (s["exercise_id"]) :
            print(f"- {s['weight']} kg x {s['reps']} (RIR {s['rir']}) >>> augmenter")
        else :
            print(f"- {s['weight']} kg x {s['reps']} (RIR {s['rir']})")
        