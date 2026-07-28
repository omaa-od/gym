from datetime import datetime


class WorkoutSession:
    """
    Représente une séance actuellement en cours.

    Cette classe ne parle pas à Flet.
    Elle ne parle pas directement à SQLite.

    Elle stocke simplement l'état temporaire.
    """

    def __init__(self):

        # Identifiant SQLite de la séance
        self.workout_id = None


        # Heure de début
        self.start_time = None


        # Nom du programme
        self.program_name = None


        # Liste des programmes sélectionnés
        self.programs = []


        # Exercices déjà effectués
        #
        # Exemple :
        # {
        #     12,
        #     25,
        #     31
        # }
        #
        self.completed_exercises = set()


        # Exercice actuellement sélectionné
        self.current_exercise = None


        # Paramètres temporaires
        self.grip = None
        self.side = "both"



    def start(self, workout_id, programs):
        """
        Initialise une nouvelle séance.
        """

        self.workout_id = workout_id

        self.programs = programs

        self.program_name = " + ".join(programs)

        self.start_time = datetime.now()



    def finish(self):
        """
        Nettoyage de la session.

        La suppression de la séance vide
        reste gérée par core.workout.
        """

        self.current_exercise = None



    def mark_exercise_done(self, exercise_id):
        """
        Marque un exercice comme terminé.
        """

        self.completed_exercises.add(exercise_id)



    def is_exercise_done(self, exercise_id):
        """
        Vérifie si un exercice est terminé.
        """

        return exercise_id in self.completed_exercises



    def reset(self):
        """
        Réinitialise complètement l'état.
        """

        self.__init__()