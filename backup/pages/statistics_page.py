import flet as ft
from backup.pages.shared import PlaceholderView


class StatisticsPage(ft.View):

    route = "/statistics"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Statistiques")
            ]
        )