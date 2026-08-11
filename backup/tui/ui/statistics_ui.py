from core.statistics import (
    get_total_volume,
    get_total_sets,
    get_volume_by_exercise,
    get_pr_by_exercise
)

from core.exercises import get_exercise_by_id

def show_statistics():
    print("\n====================")
    print("STATISTIQUES")
    print("====================\n")

    total_volume = get_total_volume()
    total_sets = get_total_sets()

    print(f"Volume total : {total_volume:.0f}")
    print(f"Nombre de séries de travail : {total_sets}\n")
    print("Volume par exercice\n")

    volumes = get_volume_by_exercise()

    for ex_id, vol in volumes.items():
        ex = get_exercise_by_id(ex_id)
        print(f" - {ex['name']} : {vol:.0f}")
    print("\nRecords (PR)\n")

    prs = get_pr_by_exercise()

    for p in prs:
        ex = get_exercise_by_id(p["exercise_id"])
        print(f" - {ex['name']} : {p['max_weight']} kg")
