from core.exercises import load_exercises, save_exercises


def show_exercises () : 
    # exercises = load_exercises()
    # for exercise in exercises:
    #     print(f"[{exercise['id']}] {exercise['name']}")

    exercises = load_exercises()
    exercises = sorted(exercises, key=lambda e: (e["muscle"], e["name"]))

    current_muscle = None
    for i, exercise in enumerate(exercises, start=1):
        muscle = exercise["muscle"]

        if muscle != current_muscle:
            current_muscle = muscle
            print(f"\n{muscle.upper()}")
        print(f"    [{i}] {exercise['name']}")




def add_exercise():
    exercises = load_exercises()

    # récupération du dernier id
    if exercises:
        last_id = max(e["id"] for e in exercises)
    else:
        last_id = 0

    new_id = last_id + 1

    print("=== AJOUT EXERCICE ===")

    name = input("Nom exercice : ")

    print ("1) Back\n2) Chest\n3) Shoulders")
    muscle = input("Muscle cible : ")

    min_rep = int(input("Rep min : "))
    max_rep = int(input("Rep max : "))

    new_exercise = {
        "id": new_id,
        "name": name,
        "muscle": muscle,
        "rep_range": [min_rep, max_rep]
    }

    exercises.append(new_exercise)

    save_exercises(exercises)

    print("Exercice ajouté.")