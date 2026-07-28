import flet as ft

from gui.pages.home import HomePage
from gui.pages.session import SessionPage


class Navigator:
    """
    Gestionnaire central des pages.

    Les pages ne doivent pas se charger elles-mêmes
    de la navigation.
    """

    def __init__(self, page: ft.Page):

        self.page = page


    def clear(self):

        self.page.views.clear()


    def go_home(self):

        self.clear()

        self.page.views.append(
            HomePage(
                navigator=self
            )
        )

        self.page.update()


    def go_session(self):

        self.clear()

        self.page.views.append(
            SessionPage(
                navigator=self
            )
        )

        self.page.update()