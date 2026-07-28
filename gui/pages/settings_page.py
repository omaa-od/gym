import flet as ft

from widgets.base.system_window import SystemWindow


class SettingsPage:


    def __init__(self, session):
        self.session=session


    def build(self):

        return SystemWindow(

            title="SETTINGS",

            content=ft.Column(
                [

                    ft.Switch(
                        label="Dark mode"
                    ),

                    ft.Switch(
                        label="Animations"
                    )

                ]
            )
        )