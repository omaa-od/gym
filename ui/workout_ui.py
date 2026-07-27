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


def get_program_exercise_data(selected_programs, programs, exercise_id):
    for program in selected_programs:
        for ex_data in programs[program]:
            if ex_data["id"] == exercise_id:
                return ex_data
            
    return None

def start_workout():
    programs = load_programs()

    program_names = list(programs.keys())

    selected_indices = []

    while True:
        print("\nSéances disponibles :\n")
        count = 0
        for i, name in enumerate(program_names, 1):
            marker = "✓ " if i in selected_indices else "  "
            print(f"{marker}{i}) {name}")


        print("\n[0] Terminer la sélection")

        choice = choice_loop("Ajouter un programme : ", len(program_names))

        if choice is None:
            break

        if choice not in selected_indices:
            selected_indices.append(choice)
        else:
            print("Programme déjà sélectionné")

    if not selected_indices:
        return

    # Conserver l’ordre initial des programmes
    selected_programs = [
        name
        for i, name in enumerate(program_names, 1)
        if i in selected_indices
    ]



    session_name = " + ".join(selected_programs)
    (workout_id, start) = create_workout(session_name)

    done_exercise_ids = set()

    start_label = datetime.now().isoformat(sep=" ")
    print("\n")
    print("=" * 32)
    print(f"Début séance : {session_name}\n{start_label}")
    print("=" * 32)
    print("\n")

    while True:
        show_exercises(done_exercise_ids)

        recommended_groups = []

        for program in selected_programs:
            recommended_groups.append((program, programs[program]))

        print("-" * 32)
        print("Programme :")

        for program_name, exercises in recommended_groups:
            print(f"\n====== {program_name} ======\n")

            for ex_data in exercises:
                real_id = ex_data["id"]
                ui_index = real_id_to_ui(real_id)
                recommended_ex = get_exercise_by_id(real_id)

                marker = ">" if real_id in done_exercise_ids else " "

                print(
                    f" {marker}  [{ui_index}] {recommended_ex['name']} "
                    f"({ex_data['sets']} set(s), {ex_data['rest']}s rest)"
            )

        print("\n" + "-" * 32)

        chosen_ex = choice_loop("Choix (0 to quit) : ", len(load_exercises()))
        if chosen_ex is None:
            end_workout_data(start, workout_id)
            end_workout_purge(workout_id)
            return

        chosen_ex = ui_to_real_id(chosen_ex)

        exercise = get_exercise_by_id(chosen_ex)
        program_data = get_program_exercise_data(
            selected_programs,
            programs,
            chosen_ex
        )
        



# Unilatéral
        unilateral = 0

        while True : 
            uni = input_type_with_default("Unilatéral ? (y/N)", str, "N")
            if uni.lower() == "y" :
                unilateral = 1
                break
            elif uni.lower() == "n" : 
                unilateral = 0
                break
            print ("Entrée invalide")
# Prise
        if exercise['select_grip'] : 
            grips = ["Supination", "Neutre", "Pronation"]
            count = 1 
            for grip in grips : 
                print (f"     [{count}] {grip}")
                count += 1
            grip = grips[choice_loop("Prise : ", 3)-1]
        else :
            grip = "Normal"




# affichage programme
        print("=" * 32)
        print(f"\nExercice : {exercise['name']} ({exercise['muscle']})")

        if program_data:
            target_sets=program_data['sets']
            print(f"\n\nSéries : {target_sets}")
            print(f"Repos : {program_data['rest']} secondes")
            
            if program_data.get("comment"):
                print(f"Commentaire : {program_data['comment']}")
    
        else :
            target_sets = 3
    
        if grip != "Normal": 
            print (f"Prise : {grip}")
               


        if unilateral : 

            weight_right = get_last_working_weight(chosen_ex, grip, side="r", target_sets=target_sets) 
            weight_left =  get_last_working_weight(chosen_ex, grip, side="l",  target_sets=target_sets) 
            print("Type : unilatéral")
            print(f"Charge recommandée : droite : {weight_right} kg, gauche {weight_left} kg {exercise['rep_range']}")
            if should_increase_load(exercise_id=chosen_ex, grip=grip, side="r", target_sets=target_sets):
                print(f">>> SURCHARGE PROGRESSIVE Droite : Validé à {get_increase_trigger_weight(exercise_id=chosen_ex, target_sets=target_sets, grip=grip, side="r")} kg")
            if should_increase_load(exercise_id=chosen_ex, grip=grip, side="l", target_sets=target_sets):
                print(f">>> SURCHARGE PROGRESSIVE Gauche : Validé à {get_increase_trigger_weight(exercise_id=chosen_ex, target_sets=target_sets, grip=grip, side="l")} kg")
            has_logged_set = exercise_loop_uni(chosen_ex, weight_right, weight_left, workout_id, grip, target_sets)
            if has_logged_set:
                done_exercise_ids.add(chosen_ex)

        else : 
            weight = get_last_working_weight(chosen_ex, grip, target_sets=target_sets) 

            print(f"Charge recommandée : {weight} kg {exercise['rep_range']}")
            if should_increase_load(exercise_id=chosen_ex, grip=grip, side="both", target_sets=target_sets):
                print(f">>> SURCHARGE PROGRESSIVE : Validé à {get_increase_trigger_weight(exercise_id=chosen_ex, target_sets=target_sets, grip=grip, side="both")} kg")
            has_logged_set = exercise_loop(chosen_ex, weight, workout_id, grip, target_sets)
            if has_logged_set:
                done_exercise_ids.add(chosen_ex)




def exercise_loop_uni (chosen_ex, weight_right, wheight_left, workout_id, grip, target_sets) :
        set_weight_right = weight_right
        set_weight_left = wheight_left
        has_logged_set = False


        while True : 


            print("\nDroite")
            set_weight_right = input_type_with_default("Charge", float, set_weight_right)
            reps_right = input_type_with_default("Reps (0 to cancel)", int)
            if reps_right == 0:
                return has_logged_set
            rir_right = input_type_with_default("RIR", float, 0)
            add_set(
                workout_id=workout_id,
                exercise_id=chosen_ex,
                weight=set_weight_right,
                reps=reps_right,
                rir=rir_right,
                side="r",
                grip=grip
            )

            has_logged_set = True
            if should_increase_load(chosen_ex, grip=grip, side="r", target_sets=target_sets):
                print(">>> PROGRESSION : augmenter la charge à la prochaine séance")
            print("\n")






            print("Gauche")
            set_weight_left = input_type_with_default("Charge", float, set_weight_left)
            reps_left = input_type_with_default("Reps (0 to cancel)", int)
            if reps_left == 0:
                return has_logged_set
            rir_left = input_type_with_default("RIR", float, 0)            
            add_set(
                workout_id=workout_id,
                exercise_id=chosen_ex,
                weight=set_weight_left,
                reps=reps_left,
                rir=rir_left,
                side="l",
                grip=grip
            )

            has_logged_set = True
            if should_increase_load(chosen_ex, grip=grip, side="l", target_sets=target_sets):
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




def exercise_loop(chosen_ex, weight, workout_id, grip, target_sets):
    has_logged_set = False
    set_weight = weight

    while True:
        print("\n")
        set_weight = input_type_with_default("Charge", float, set_weight)
    
    
        reps = input_type_with_default("Reps (0 to cancel)", int)
        if reps == 0:
            return has_logged_set
        rir = input_type_with_default("RIR", float, 0)

        add_set(
            workout_id=workout_id,
            exercise_id=chosen_ex,
            weight=set_weight,
            reps=reps,
            rir=rir,
            side="both",
            grip=grip
        )

        has_logged_set = True
        if should_increase_load(exercise_id=chosen_ex, grip=grip, side="both", target_sets= target_sets) :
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
