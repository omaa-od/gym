import flet as ft

from gui import theme


class SystemPanel(ft.Container):
    """
    Fenêtre principale du système.

    Tous les autres widgets seront placés dedans.

    Exemple :

    +------------------------+
    |      TITRE             |
    |------------------------|
    |                        |
    | contenu                |
    |                        |
    +------------------------+
    """

    def __init__(
        self,
        title: str,
        content: ft.Control,
        width=None,
        height=None,
    ):

        super().__init__()

        self.width = width
        self.height = height

        self.bgcolor = theme.PANEL

        self.border = ft.border.all(
            theme.BORDER_WIDTH,
            theme.PRIMARY,
        )

        self.border_radius = theme.RADIUS

        self.padding = theme.PADDING

        self.shadow = theme.GLOW

        self.content = ft.Column(

            spacing=15,

            controls=[

                ft.Text(
                    title,
                    size=22,
                    weight=ft.FontWeight.BOLD,
                    color=theme.PRIMARY,
                ),

                ft.Divider(),

                content,

            ],
        )