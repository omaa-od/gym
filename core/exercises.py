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



