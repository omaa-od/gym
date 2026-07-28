import flet as ft

from gui import theme


class TitleBar(ft.Row):

    """
    Bandeau supérieur.
    """

    def __init__(self, title):

        super().__init__()

        self.alignment = ft.MainAxisAlignment.CENTER

        self.controls = [

            ft.Text(

                title,

                size=32,

                color=theme.PRIMARY,

                weight=ft.FontWeight.BOLD,

            )

        ]