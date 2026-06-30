from core.workout import create_workout, add_set
from core.exercises import load_programs, get_exercise_by_id
from core.progression import should_increase_load, get_recommended_weight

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

    choice = int(input("\nChoix : "))
    selected_program = program_names[choice - 1]

    workout_id = create_workout(selected_program)

    exercise_ids = programs[selected_program]
    
    print("\n")
    print("=" * 32) 
    print(f"Début séance : {selected_program}")

    for ex_id in exercise_ids:

        exercise = get_exercise_by_id(ex_id)
        recommended = get_recommended_weight(ex_id)

        print("=" * 32) 
        print(f"\nExercice : {exercise['name']} ({exercise['muscle']})")
        print(f"Charge recommandée : {recommended} kg")

        while True:
            try:
                weight = float(input_with_default("\nCharge", recommended))
                reps = int(input("Reps : "))
                rir = int(input_with_default("RIR", 0))

                add_set(workout_id, ex_id, weight, reps, rir)

                more = input("Autre série ? (y/n) : ")
                if more.lower() == "n":
                    print (f"\n")
                    break

            except ValueError:
                print("Entrée invalide")
        if should_increase_load(ex_id):
            print(">>> PROGRESSION : augmenter la charge à la prochaine séance\n")