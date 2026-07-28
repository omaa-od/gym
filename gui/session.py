class Session:
    """
    Objet contenant l'état courant de l'application.

    Il ne contient PAS de logique métier.
    Il sert uniquement à stocker ce qui doit survivre
    entre plusieurs pages/widgets.

    Exemple :
    - La page actuelle
    - Le programme choisi
    - L'entraînement en cours
    """
    def __init__(self):
        """
        Initialisation de la session au lancement de l'application.
        """

        # Page affichée actuellement
        self.current_page = "home"


        # Données liées à un entraînement en cours
        # Elles seront remplies lorsque le bouton "Commencer séance"
        # sera utilisé.
        self.workout_id = None
        self.selected_program = None
        self.active_exercise = None


        # Données utilisateur générales
        # Exemple futur :
        # poids, objectifs, préférences graphiques...
        self.user_data = {}



    def reset_workout(self):
        """
        Réinitialise uniquement les données d'une séance.

        Utile après avoir terminé un entraînement.
        """

        self.workout_id = None
        self.selected_program = None
        self.active_exercise = None