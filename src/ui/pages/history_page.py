import flet as ft

from widgets.base.system_window import SystemWindow
from widgets.workout.set_card import SetCard


class HistoryPage:


    def __init__(self, session):
        self.session = session


    def build(self):

        history = []
        # core.workout.get_history()


        return SystemWindow(
            title="HISTORY",
            content=ft.Column(
                [
                    ft.Text(
                        "Historique des séances"
                    )
                ]
            )
        )