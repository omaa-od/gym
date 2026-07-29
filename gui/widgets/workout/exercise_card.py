import flet as ft

from gui.widgets.base.system_window import SystemWindow
from backup.theme.theme import app_theme



class ExerciseCard(SystemWindow):
    """
    Carte représentant un exercice.

    Cette carte affiche :
    - nom
    - groupe musculaire
    - charge recommandée
    - informations programme
    """


    def __init__(
        self,
        name,
        muscle,
        weight=None,
        sets=None,
        rest=None,
        comment=None,
        on_click=None
    ):


        content = ft.Column(
            spacing=5,
            controls=[

                ft.Text(
                    name,
                    style=app_theme.typography.section,
                    color=app_theme.colors.text_primary
                ),


                ft.Text(
                    muscle,
                    style=app_theme.typography.information,
                    color=app_theme.colors.text_secondary
                )

            ]
        )


        if sets is not None:

            content.controls.append(

                ft.Text(
                    f"{sets} séries • {rest}s repos",
                    style=app_theme.typography.small
                )

            )


        if weight is not None:

            content.controls.append(

                ft.Text(
                    f"Charge : {weight} kg",
                    color=app_theme.colors.primary
                )

            )


        if comment:

            content.controls.append(

                ft.Text(
                    comment,
                    italic=True,
                    color=app_theme.colors.warning
                )

            )


        super().__init__(
            content=content
        )


        self.on_click = on_click

        if on_click:

            self.on_click = on_click