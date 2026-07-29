import flet as ft

from backup.theme.theme import app_theme



class SystemWindow(ft.Container):
    """
    Fenêtre système type HUD.

    Utilisation :

    SystemWindow(
        title="Stats",
        content=Text(...)
    )

    """


    def __init__(
        self,
        content,
        title=None,
        width=None,
        height=None
    ):


        children = []


        # Ajout du titre si nécessaire
        if title:

            children.append(
                ft.Text(
                    title,
                    style=app_theme.typography.system,
                    color=app_theme.colors.primary
                )
            )


        children.append(content)



        super().__init__(

            content=ft.Column(
                children=children,
                spacing=app_theme.dimensions.spacing_medium
            ),


            width=width,

            height=height,


            padding=app_theme.dimensions.padding_medium,


            bgcolor=app_theme.colors.panel_background,


            border=ft.border.all(
                app_theme.dimensions.panel_border_width,
                app_theme.colors.border_active
            ),


            border_radius=
                app_theme.dimensions.panel_radius,


            # Préparation pour animations futures
            animate=ft.Animation(
                app_theme.animations.normal,
                app_theme.animations.smooth
            )
        )