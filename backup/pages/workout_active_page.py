import flet as ft
from backup.pages.shared import PlaceholderView


class WorkoutActivePage(ft.View):

    route = "/"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("workout active (jsp)")
            ]
        )