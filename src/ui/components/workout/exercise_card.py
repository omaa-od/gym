"""Carte d'un exercice dans le plan de séance."""

import flet as ft

from ui.theme.app_theme import app_theme
from ui.components.system.system_window import SystemWindow


@ft.control
class ExerciseCard(SystemWindow):
    """Fenêtre compacte représentant un exercice sélectionnable."""

    exercise_name: str = ""
    muscle: str = ""
    prescription: str = ""
    comment: str = ""
    done: bool = False

    init: None

    def init(self):
        body = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            value=self.exercise_name,
                            size=app_theme.typography.section_size,
                            weight=app_theme.typography.section_weight,
                            color=app_theme.colors.text_primary,
                            expand=True,
                        ),
                        ft.Icon(
                            ft.Icons.CHECK_CIRCLE,
                            color=app_theme.colors.success,
                            visible=self.done,
                        ),
                    ],
                ),
                ft.Text(
                    value=self.muscle,
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_secondary,
                ),
                ft.Text(
                    value=self.prescription,
                    color=app_theme.colors.primary,
                ),
            ],
            spacing=app_theme.dimensions.spacing_sm,
        )

        if self.comment:
            body.controls.append(
                ft.Text(
                    value=self.comment,
                    italic=True,
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.warning,
                )
            )

        self.content = body
        super().init()
