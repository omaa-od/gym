from core.exercises import load_exercises, save_exercises
from ui.utils_ui import choice_loop, input_type_with_default


def show_exercises(done_exercise_ids=None):
    if done_exercise_ids is None:
        done_exercise_ids = set()

    exercises = load_exercises()
    exercises = sorted(exercises, key=lambda e: (e["muscle"], e["name"]))

    current_muscle = None
    for i, exercise in enumerate(exercises, start=1):
        muscle = exercise["muscle"]

        if muscle != current_muscle:
            current_muscle = muscle
            print(f"\n{muscle.upper()}")

        marker = ">" if exercise["id"] in done_exercise_ids else " "
        sides_label = "unilatéral" if exercise.get("sides", 1) == 2 else "bilatéral"
        print(f" {marker}  [{i}] {exercise['name']} ({sides_label})")


# def add_exercise():
#     exercises = load_exercises()

#     if exercises:
#         last_id = max(e["id"] for e in exercises)
#     else:
#         last_id = 0

#     new_id = last_id + 1

#     print("=== AJOUT EXERCICE ===\n")

#     name = input("Nom exercice : ")

#     muscles = sorted({e["muscle"] for e in exercises})

#     for i, group in enumerate(muscles, start=1):
#         print(f"{i}) {group}")

#     choice = choice_loop("Muscle cible : ", len(muscles))
#     muscle = muscles[choice - 1]
    
#     while True :
        
#         sides = input_type_with_default("Bilatéral ? ", str, "y")
#         if sides == "y" :
#             s = 1
#             break
#         elif sides == "n" or sides == "0" :
#             s = 2
#             break
#         else :
#             print ("Entrée invalide")

#     min_rep = input_type_with_default("Rep min : ", int)
#     max_rep = input_type_with_default("Rep max : ", int)

#     new_exercise = {
#         "id": new_id,
#         "name": name,
#         "muscle": muscle,
#         "rep_range": [min_rep, max_rep],
#         "sides": s
#     }

#     exercises.append(new_exercise)

#     save_exercises(exercises)

#     print("Exercice ajouté.")
