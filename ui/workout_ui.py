from datetime import datetime

from core.exercises import (
    get_exercise_by_id,
    load_exercises,
    load_programs,
    real_id_to_ui,
    ui_to_real_id,
)
from core.progression import get_last_working_weight, should_increase_load, get_increase_trigger_weight
from core.workout import add_set, create_workout, end_workout_data, end_workout_purge
from ui.exercises_ui import show_exercises
from ui.utils_ui import choice_loop, input_type_with_default


def start_workout():
    programs = load_programs()

    print("\nSéances disponibles :\n")

    program_names = list(programs.keys())

    for i, name in enumerate(program_names, 1):
        print(f"{i}) {name}")
    print("\n")

    chosen_prog = choice_loop("Choix (0 to quit) : ", len(program_names))
    if chosen_prog is None:
        return

    selected_program = program_names[chosen_prog - 1]
    (workout_id, start) = create_workout(selected_program)
    done_exercise_ids = set()

    start_label = datetime.now().isoformat(sep=" ")
    print("\n")
    print("=" * 32)
    print(f"Début séance : {selected_program}\n{start_label}")
    print("=" * 32)
    print("\n")

    while True:
        show_exercises(done_exercise_ids)

        recommended_ids = programs[selected_program]

        print("-" * 32)
        print("Programme :")

        for real_id in recommended_ids:
            ui_index = real_id_to_ui(real_id)
            recommended_ex = get_exercise_by_id(real_id)
            marker = ">" if real_id in done_exercise_ids else " "
            print(f"{marker} [{ui_index}] {recommended_ex['name']}")

        print("-" * 32)

        chosen_ex = choice_loop("Choix (0 to quit) : ", len(load_exercises()))
        if chosen_ex is None:
            end_workout_data(start, workout_id)
            end_workout_purge(workout_id)
            return

        chosen_ex = ui_to_real_id(chosen_ex)

        exercise = get_exercise_by_id(chosen_ex)
        weight = get_last_working_weight(chosen_ex)

        print("=" * 32)
        print(f"\nExercice : {exercise['name']} ({exercise['muscle']})")
        if exercise.get("sides", 1) == 2:
            print("Type : unilatéral (saisie par côté, progression par paires gauche/droite)")
            print("Saisie conseillée : alterner gauche/droite, une série par côté")
        print(f"Charge recommandée : {weight} kg {exercise['rep_range']}")
        if should_increase_load(chosen_ex):
            print(f">>> SURCHARGE PROGRESSIVE : Validé à {get_increase_trigger_weight(chosen_ex)} kg")

        has_logged_set = exercise_loop(chosen_ex=chosen_ex, weight=weight, workout_id=workout_id)
        if has_logged_set:
            done_exercise_ids.add(chosen_ex)


def exercise_loop(chosen_ex, weight, workout_id):
    has_logged_set = False
    set_weight = None
    while True:
        print("\n")
        
        if set_weight :
            set_weight = input_type_with_default("Charge", float, set_weight)
        else : 
            set_weight = input_type_with_default("Charge", float, weight)
    
    
        reps = input_type_with_default("Reps (0 to cancel)", int)
        if reps == 0:
            return has_logged_set
        rir = input_type_with_default("RIR", float, 0)

        add_set(workout_id, chosen_ex, set_weight, reps, rir)
        has_logged_set = True
        if should_increase_load(chosen_ex):
            print(">>> PROGRESSION : augmenter la charge à la prochaine séance")
        print("\n")

        while True:
            more = input_type_with_default("Autre série ?", str, "y")
            if more.lower() == "y":
                break

            elif more.lower() == "n" or more == "0":
                return has_logged_set
            else:
                print("Entrée invalide")
