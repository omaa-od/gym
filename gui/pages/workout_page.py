import flet as ft

from widgets.base.system_window import SystemWindow
from widgets.workout.exercise_card import ExerciseCard


class WorkoutPage:


    def __init__(self, session):
        self.session = session


    def build(self):

        exercises = [] 
        # plus tard :
        # exercises = core.workout.get_current_exercises()


        cards = [
            ExerciseCard(ex)
            for ex in exercises
        ]


        return ft.Column(
            controls=[

                SystemWindow(
                    title="ACTIVE QUEST",
                    content=ft.Column(cards)
                )

            ]
        )