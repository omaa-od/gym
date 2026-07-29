import flet as ft

from backup.theme.theme import app_theme



class SystemPopup(ft.Container):
    """
    Popup animé.

    Exemple :

    popup = SystemPopup(
        "Progression validée"
    )

    """


    def __init__(
        self,
        message
    ):


        super().__init__(

            content=ft.Text(
                message,
                style=
                    app_theme.typography.system,
                color=
                    app_theme.colors.text_primary
            ),


            padding=
                app_theme.dimensions.padding_medium,


            bgcolor=
                app_theme.colors.panel_background,


            border=
                ft.border.all(
                    1,
                    app_theme.colors.primary
                ),


            border_radius=
                app_theme.dimensions.panel_radius,


            opacity=0,


            animate_opacity=
                app_theme.animations.fade_duration,


            animate_offset=
                app_theme.animations.slide_duration,


            offset=
                ft.Offset(
                    0,
                    1
                )
        )



    def show(self):

        """
        Déclenche l'apparition.

        L'appel se fera depuis une page :

        popup.show()
        """

        self.opacity = 1

        self.offset = ft.Offset(
            0,
            0
        )


    def hide(self):

        """
        Cache le popup.
        """

        self.opacity = 0

        self.offset = ft.Offset(
            0,
            1
        )