import flet as ft
from src.ui.pages.shared import PlaceholderView


class WorkoutPage(ft.View):

    route = "/workout"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Entraînement")
            ]
        )