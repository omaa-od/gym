import flet as ft


class Background(ft.Container):

    def __init__(self, content=None):

        super().__init__(

            content=content,

            bgcolor="#050505",

            expand=True,

            alignment=ft.Alignment(0, 0)

        )