import flet as ft
from backup.pages.shared import PlaceholderView


@ft.component
def ExercisesPage():

    route = "/exercises"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Exercices")
            ]
        )