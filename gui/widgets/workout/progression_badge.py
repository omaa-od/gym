import flet as ft

from backup.theme.theme import app_theme



class ProgressionBadge(ft.Container):
    """
    Badge indiquant l'état de progression.
    """


    def __init__(
        self,
        text,
        state="success"
    ):


        colors = {

            "success":
                app_theme.colors.success,

            "warning":
                app_theme.colors.warning,

            "danger":
                app_theme.colors.danger

        }


        super().__init__(

            content=ft.Text(

                text,

                color=
                    app_theme.colors.text_primary,

                style=
                    app_theme.typography.system

            ),


            bgcolor=
                colors.get(
                    state,
                    app_theme.colors.primary
                ),


            padding=
                app_theme.dimensions.padding_small,


            border_radius=
                app_theme.dimensions.button_radius

        )