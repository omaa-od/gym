import flet as ft
from src.ui.pages.shared import PlaceholderView


class WorkoutExercisePage(ft.View):

    route = "/"

    def __init__(self):

        super().__init__(
            route=self.route,
            controls=[
                PlaceholderView("workout_exercise_page")
            ]
        )