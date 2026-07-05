from core.exercises import load_exercises, save_exercises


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


def add_exercise():
    exercises = load_exercises()

    if exercises:
        last_id = max(e["id"] for e in exercises)
    else:
        last_id = 0

    new_id = last_id + 1

    print("=== AJOUT EXERCICE ===")

    name = input("Nom exercice : ")

    print("1) Back\n2) Chest\n3) Shoulders")
    muscle = input("Muscle cible : ")
    #ajouter unilatéral
    min_rep = int(input("Rep min : "))
    max_rep = int(input("Rep max : "))

    new_exercise = {
        "id": new_id,
        "name": name,
        "muscle": muscle,
        "rep_range": [min_rep, max_rep],
        "sides": 1
    }

    exercises.append(new_exercise)

    save_exercises(exercises)

    print("Exercice ajouté.")
