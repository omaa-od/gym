from core.workout import create_workout, add_set, end_workout_data, end_workout_purge
from core.exercises import load_programs, get_exercise_by_id, load_exercises, ui_to_real_id, real_id_to_ui
from core.progression import should_increase_load, get_last_working_weight, should_increase_load
from ui.exercises_ui import show_exercises
from datetime import datetime



def choice_loop (prompt, size) :
    while True :
        try :
            choice = int(input(prompt))
            if choice == 0  :
                return None
            elif choice in range(size+1) :
                break
            else : 
                print("Hors liste")
        except ValueError:
                print("Entrée invalide")
    return choice



def input_type_with_default(prompt, converter, default=None):
    while True:
        try:
            if default is None:
                value = input(f"{prompt} : ")
            else:
                value = input(f"{prompt} [{default}] : ")
                if value.strip() == "":
                    return default

            return converter(value)

        except ValueError:
            print("Entrée invalide")


def start_workout():
    programs = load_programs()

    print("\nSéances disponibles :\n")

    program_names = list(programs.keys())

    for i, name in enumerate(program_names, 1):
        print(f"{i}) {name}")
    print ("\n")
    

    chosen_prog = choice_loop ("Choix (0 to quit) : ", len(program_names))
    if chosen_prog == None :
        return

    selected_program = program_names[chosen_prog - 1]
    (workout_id, start) = create_workout(selected_program)

    print("\n")
    print("=" * 32) 
    print(f"Début séance : {selected_program}\n{datetime.now().isoformat(sep=" ")}")
    print("=" * 32) 
    print("\n")




    # Démarre la séance
    while True :

        # liste les exo et le programme
        show_exercises ()



        # recommended_ids = programs[selected_program]
        # print (f"{"-"*32}\nProgramme :")

        
        # for id in recommended_ids :
        #     recommended_ex = get_exercise_by_id(id)
        #     print(f"[{recommended_ex['id']}] {recommended_ex['name']}")
        # print (f"\n{"-"*32}")



        recommended_ids = programs[selected_program]

        print (f"{"-"*32}\nProgramme :")

        for real_id in recommended_ids:

            ui_index = real_id_to_ui(real_id)
            recommended_ex = get_exercise_by_id(real_id)
            print(f"[{ui_index}] {recommended_ex['name']}")

        print("-" * 32)








        # chosen ex by ui id
        chosen_ex = choice_loop ("Choix (0 to quit) : ", len(load_exercises()))
        if chosen_ex == None :
            end_workout_data (start, workout_id)
            end_workout_purge (workout_id)
            return

        # converti l'id de l'exo
        chosen_ex = ui_to_real_id (chosen_ex)
        # démarre l'exo choisi
        exercise = get_exercise_by_id(chosen_ex)
        wheight = get_last_working_weight(chosen_ex)

        print("=" * 32) 
        print(f"\nExercice : {exercise['name']} ({exercise['muscle']})")
        print(f"Charge recommandée : {wheight} kg {exercise['rep_range']}")
        if should_increase_load(chosen_ex) : 
            print (">>> SURCHARGE PROGRESSIVE : augmenter la charge")

        
        exercise_loop(chosen_ex=chosen_ex, wheight=wheight, workout_id=workout_id)   
        
        

            

def exercise_loop (chosen_ex, wheight, workout_id) :    
    while True:
            print ("\n")
            weight = input_type_with_default ("Charge", float, wheight)
            reps = input_type_with_default ("Reps (0 to cancel)", int)
            if reps == 0 :
                return
            rir = input_type_with_default ("RIR", float, 0)
            
            add_set(workout_id, chosen_ex, weight, reps, rir)
            if should_increase_load(chosen_ex):
                print(">>> PROGRESSION : augmenter la charge à la prochaine séance")
            print("\n")

            
            
            while True : 
                    
                more = input_type_with_default("Autre série ?", str, "y")
                if more.lower() == "y" :
                    break
                    
                elif more.lower() == "n" or more == "0" :
                    return
                else : 
                    print ("Entrée invalide")

