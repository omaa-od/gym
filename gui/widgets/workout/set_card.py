import flet as ft

from gui.widgets.base.system_window import SystemWindow
from backup.theme.theme import app_theme



class SetCard(SystemWindow):
    """
    Affichage d'une série.

    Représente une ligne de l'historique
    d'entraînement.
    """


    def __init__(
        self,
        number,
        weight,
        reps,
        rir=None
    ):


        controls = [

            ft.Text(
                f"SET {number}",
                style=app_theme.typography.system,
                color=app_theme.colors.primary
            ),


            ft.Text(
                f"{weight} kg × {reps}",
                style=app_theme.typography.section
            )

        ]


        if rir is not None:

            controls.append(

                ft.Text(
                    f"RIR : {rir}",
                    color=app_theme.colors.text_secondary
                )

            )


        super().__init__(

            content=ft.Column(
                controls,
                spacing=5
            )

        )