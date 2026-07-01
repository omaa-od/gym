from core.exercises import load_exercises


def show_exercises () : 
    exercises = load_exercises()
    for exercise in exercises:
        print(f"[{exercise['id']}] {exercise['name']}")