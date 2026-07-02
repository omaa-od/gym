from core.workout import get_all_workouts, get_sets_by_workout
from core.exercises import get_exercise_by_id
from core.progression import should_increase_load
from ui.workout_ui import choice_loop, input_type_with_default

def show_history():
    workouts = get_all_workouts()

    print("\nHistorique des séances\n")

    for i, w in enumerate(workouts, 1):
        print(f"{i}) {w['date']} — {w['program']} (id={w['id']})")
    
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
    print(f"Séance du {selected['date']}")
    print(f"Programme : {selected['program']}")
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
        