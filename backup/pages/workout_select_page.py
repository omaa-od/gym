import flet as ft
from backup.pages.shared import PlaceholderView


class WorkoutSelectPage(ft.View):

    route = "/"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("sélection des programmes")
            ]
        )