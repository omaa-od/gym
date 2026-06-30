from core.workout import create_workout, add_set
from core.exercises import get_exercises

def start_workout():
    workout_id = create_workout()

    exercises = get_exercises()

    print("\nSéance démarrée\n")

    for ex in exercises:
        print(f"\nExercice : {ex['name']} ({ex['muscle']})")

        while True:
            try:
                weight = float(input("Poids : "))
                reps = int(input("Reps : "))
                rir = int(input("RIR : "))

                add_set(workout_id, ex["id"], weight, reps, rir)

                more = input("Autre série ? (y/n) : ")
                if more.lower() != "y":
                    break

            except ValueError:
                print("Entrée invalide")
