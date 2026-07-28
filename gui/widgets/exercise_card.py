import flet as ft

from gui.widgets.system_panel import SystemPanel

from gui import theme


class ExerciseCard(SystemPanel):

    """
    Affiche un exercice.

    Les informations proviennent du Core.
    """

    def __init__(

        self,
        exercise,
        weight,
        callback,

    ):

        body = ft.Column(

            spacing=8,
            controls=[

                ft.Text(

                    f"Charge : {weight} kg",
                    color=theme.TEXT,

                ),

                ft.Text(

                    f"Répétitions : {exercise['rep_range']}",
                    color=theme.TEXT,

                ),

                ft.FilledButton(

                    "Commencer",
                    on_click=callback,

                ),

            ],

        )

        super().__init__(

            title=exercise["name"],
            content=body,

        )