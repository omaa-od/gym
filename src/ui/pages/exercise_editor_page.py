import flet as ft
from src.ui.pages.shared import PlaceholderView


class ExerciseEditorPage(ft.View):

    route = "/"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("éditer les exo")
            ]
        )