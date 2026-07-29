import flet as ft
from src.ui.pages.shared import PlaceholderView


class ProgramsPage(ft.View):

    route = "/programs"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Programmes")
            ]
        )