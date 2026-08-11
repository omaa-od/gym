from ui.workout_ui import start_workout
from ui.history_ui import show_history
from ui.statistics_ui import show_statistics
from ui.exercises_ui import show_exercises #, add_exercise

def main_menu():
    while True:
        print("\n" + "=" * 32)
        print("GYM TRACKER")
        print("=" * 32)

        print("\n1) Nouvelle séance")
        print("2) Historique")
        print("3) Exercices")
        print("4) Statistiques")
        # print("5) Ajout exercice")
        print("0) Quitter\n")

        choice = input("Choix : ")

        if choice == "1":
            start_workout()
        elif choice == "2":
            show_history()
        elif choice == "3":
            show_exercises()
        elif choice == "4":
            show_statistics()
        # elif choice == "5" :
        #     add_exercise()
        elif choice == "0":
            break
        else:
            print("Choix invalide")
