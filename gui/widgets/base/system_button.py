import flet as ft

from backup.theme.theme import app_theme



class SystemButton(ft.ElevatedButton):
    """
    Bouton HUD.

    Tous les boutons de l'application
    utiliseront cette classe.
    """


    def __init__(
        self,
        text,
        on_click=None
    ):


        super().__init__(

            text=text,


            on_click=on_click,


            height=
                app_theme.dimensions.button_height,


            style=ft.ButtonStyle(

                bgcolor=
                    app_theme.colors.panel_background,


                color=
                    app_theme.colors.primary,


                side=ft.BorderSide(
                    1,
                    app_theme.colors.border_active
                ),


                shape=ft.RoundedRectangleBorder(
                    radius=
                    app_theme.dimensions.button_radius
                )

            )
        )