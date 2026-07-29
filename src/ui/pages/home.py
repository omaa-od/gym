import flet as ft
from src.ui.pages.shared import PlaceholderView


class HomePage(ft.View):

    route = "/"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Accueil")
            ]
        )