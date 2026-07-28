import json
from pathlib import Path

EXERCISES_PATH = Path("data/exercises.json")
PROGRAMS_PATH = Path("data/programs.json")

def load_exercises():

    with open(EXERCISES_PATH, encoding="utf-8") as file:
        return json.load(file)

def load_programs():
    with open(PROGRAMS_PATH, encoding="utf-8") as file:
        return json.load(file)

def get_exercise_by_id(exercise_id):

    exercises = load_exercises()

    for exercise in exercises:

        if exercise["id"] == exercise_id:
            return exercise

    return None

def get_sorted_exercises():
    exercises = load_exercises()
    return sorted(exercises, key=lambda e: (e["muscle"], e["name"]))

def ui_to_real_id(display_id):
    exercises = get_sorted_exercises()
    return exercises[display_id - 1]["id"]

def real_id_to_ui(real_id):
    exercises = get_sorted_exercises()

    for i, ex in enumerate(exercises, start=1):
        if ex["id"] == real_id:
            return i

    return None


## Evolution de la charge

def get_rep_range(exercise_id):
    exercises = load_exercises()

    for e in exercises:
        if e["id"] == exercise_id:
            return e["rep_range"]

    return None


# def get_sides(exercise_id):
#     exercise = get_exercise_by_id(exercise_id)
#     if exercise is None:
#         return 1

#     return exercise.get("sides", 1)


# ajout d'exo


def save_exercises(exercises):
    with open(EXERCISES_PATH, "w", encoding="utf-8") as f:
        json.dump(exercises, f, indent=4, ensure_ascii=False)

