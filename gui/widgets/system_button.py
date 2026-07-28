import flet as ft

from gui import theme


class SystemButton(ft.ElevatedButton):

    """
    Bouton standard de l'application.

    Tous les boutons passeront par cette classe.
    """

    def __init__(

        self,
        text,
        on_click,
        icon=None,
        width=220,

    ):

        super().__init__()

        self.text = text
        self.icon = icon
        self.width = width
        self.height = 45
        self.on_click = on_click

        self.style = ft.ButtonStyle(

            bgcolor=theme.PANEL,
            color=theme.PRIMARY,
            side=ft.BorderSide(
                2,
                theme.PRIMARY,
            ),

            shape=ft.RoundedRectangleBorder(
                radius=theme.RADIUS
            ),
        )