from ui.workout_ui import start_workout


def main_menu():
    while True:
        print("\n" + "=" * 32)
        print("GYM TRACKER")
        print("=" * 32)

        print("\n1) Nouvelle séance")
        print("2) Historique")
        print("3) Exercices")
        print("4) Statistiques")
        print("5) Quitter\n")

        choice = input("Choix : ")

        if choice == "1":
            start_workout()
        elif choice == "2":
            print("Historique (non implémenté)")
        elif choice == "3":
            print("Exercices (non implémenté)")
        elif choice == "4":
            print("Statistiques (non implémenté)")
        elif choice == "5":
            break
        else:
            print("Choix invalide")
