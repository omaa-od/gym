import flet as ft

from gui.widgets.background import Background


class SessionPage(ft.View):

    def __init__(self, navigator):

        super().__init__()

        self.route = "/session"

        self.navigator = navigator


        self.controls = [

            Background(

                content=ft.Column(

                    controls=[

                        ft.Text(
                            "SESSION",
                            size=40,
                            weight=ft.FontWeight.BOLD
                        ),


                        ft.Button(
                            content=ft.Text("Retour"),
                            on_click=self.back_home
                        )

                    ],

                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                )
            )
        ]


    def back_home(self, e):

        self.navigator.go_home()