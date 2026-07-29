import flet as ft
from src.ui.pages.shared import PlaceholderView


class HistoryPage(ft.View):

    route = "/history"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Historique")
            ]
        )