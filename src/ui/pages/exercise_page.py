import flet as ft
from src.ui.pages.shared import PlaceholderView


class ExercisesPage(ft.View):

    route = "/exercisest"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Exercices")
            ]
        )