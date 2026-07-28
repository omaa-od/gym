import flet as ft

from gui.widgets.background import Background


class HomePage(ft.View):

    def __init__(self, navigator):

        super().__init__()

        self.route = "/"

        self.navigator = navigator


        self.controls = [

            Background(

                content=ft.Column(

                    controls=[

                        ft.Text(
                            "SYSTEM",
                            size=40,
                            weight=ft.FontWeight.BOLD
                        ),

                        ft.Button(
                            content=ft.Text("Commencer"),
                            on_click=self.open_session
                        )

                    ],

                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                )
            )
        ]


    def open_session(self, e):

        self.navigator.go_session()