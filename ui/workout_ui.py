from core.workout import create_workout, add_set
from core.exercises import load_programs, get_exercise_by_id
from core.progression import should_increase_load, get_last_working_weight, should_increase_load
from ui.exercises_ui import show_exercises
from datetime import datetime

def input_with_default(prompt, default):
    value = input(f"{prompt} [{default}] : ")

    if value.strip() == "":
        return default

    return value






def start_workout():
    programs = load_programs()

    print("\nSéances disponibles :\n")

    program_names = list(programs.keys())

    for i, name in enumerate(program_names, 1):
        print(f"{i}) {name}")

    choice = int(input("\nChoix (0 to quit): "))
    if choice == 0 :
        return
    selected_program = program_names[choice - 1]

    workout_id = create_workout(selected_program)

    print("\n")
    print("=" * 32) 
    print(f"Début séance : {selected_program}\n{datetime.now().isoformat(sep=" ")}")
    print("=" * 32) 
    print("\n")


    while True :

        # liste les exo et le programme
        show_exercises ()
        recommended_ids = programs[selected_program]
        print (f"{"-"*32}\nProgramme :")
        for id in recommended_ids :
            recommended_ex = get_exercise_by_id(id)
            print(f"[{recommended_ex['id']}] {recommended_ex['name']}")
        print (f"\n{"-"*32}")

        chosen_ex = int(input("Choix (0 to end) :"))

        if chosen_ex == 0 :
            break
        
               
        # démarre l'exo choisi
        exercise = get_exercise_by_id(chosen_ex)
        wheight = get_last_working_weight(chosen_ex)

        print("=" * 32) 
        print(f"\nExercice : {exercise['name']} ({exercise['muscle']})")
        print(f"Charge recommandée : {wheight} kg {exercise['rep_range']}")
        if should_increase_load(chosen_ex) : 
            print (">>> SURCHARGE PROGRESSIVE : augmenter la charge")

        while True:
            try:
                weight = float(input_with_default("\nCharge", wheight))
                reps = int(input("Reps : "))
                rir = int(input_with_default("RIR", 0))
                
                while True : 
                    confirmation = input ("\nValider ? (y/n) : ")
                    if confirmation.lower() == "n":
                        break
                    elif confirmation.lower() == "y" :
                        add_set(workout_id, chosen_ex, weight, reps, rir)
                        break
                    else :
                        print("Entrée invalide")


                more = input("Autre série ? (Y/n) : ")
                if more.lower() == "n":
                    print (f"\n")
                    break

            except ValueError:
                print("Entrée invalide")
        if should_increase_load(chosen_ex):
            print(">>> PROGRESSION : augmenter la charge à la prochaine séance\n")