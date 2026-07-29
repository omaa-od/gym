import flet as ft
from src.ui.pages.shared import PlaceholderView


class StatisticsPage(ft.View):

    route = "/statistics"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Statistiques")
            ]
        )