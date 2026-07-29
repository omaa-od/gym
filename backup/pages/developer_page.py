import flet as ft
from backup.pages.shared import PlaceholderView


class DeveloperPage(ft.View):

    route = "/"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Dev")
            ]
        )