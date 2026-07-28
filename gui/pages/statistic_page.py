import flet as ft

from widgets.base.system_window import SystemWindow


class StatisticsPage:


    def __init__(self, session):
        self.session = session


    def build(self):

        return SystemWindow(
            title="PLAYER STATS",

            content=ft.Column(
                [

                    ft.Text(
                        "Volume total : --"
                    ),

                    ft.Text(
                        "Force moyenne : --"
                    ),

                    ft.Text(
                        "Progression : --"
                    )

                ]
            )
        )