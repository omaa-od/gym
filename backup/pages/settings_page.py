import flet as ft
from backup.pages.shared import PlaceholderView


class SettingsPage(ft.View):

    route = "/settings"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("Paramètres")
            ]
        )