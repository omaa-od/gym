import flet as ft

from widgets.base.system_window import SystemWindow
from widgets.workout.progression_badge import ProgressionBadge


class ExercisePage:


    def __init__(self, session):
        self.session = session


    def build(self):

        exercise = self.session.selected_exercise


        return SystemWindow(

            title="EXERCISE",

            content=ft.Column(
                [

                    ft.Text(
                        exercise["name"]
                        if exercise
                        else "Aucun exercice"
                    ),

                    ProgressionBadge()

                ]
            )
        )