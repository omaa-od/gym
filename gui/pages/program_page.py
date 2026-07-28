import flet as ft

from widgets.base.system_window import SystemWindow
from widgets.base.system_button import SystemButton


class ProgramsPage:


    def __init__(self, session):
        self.session = session


    def build(self):

        programs = []

        buttons = [

            SystemButton(
                text=p,
                on_click=lambda e:
                    self.session.router.go("/workout")
            )

            for p in programs
        ]


        return SystemWindow(

            title="PROGRAMS",

            content=ft.Column(buttons)

        )