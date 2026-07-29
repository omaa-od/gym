import flet as ft

from backup.theme.theme import app_theme



class WeightSelector(ft.Row):
    """
    Sélecteur de charge.

    Permet d'augmenter ou diminuer
    la charge sans clavier.
    """


    def __init__(
        self,
        initial_weight,
        step=2.5
    ):


        self.weight = initial_weight

        self.step = step


        self.display = ft.Text(

            f"{self.weight} kg",

            style=
                app_theme.typography.section,

            color=
                app_theme.colors.primary

        )


        super().__init__(

            alignment=
                ft.MainAxisAlignment.CENTER,


            controls=[

                ft.IconButton(

                    icon=ft.Icons.REMOVE,

                    on_click=
                        self.decrease

                ),


                self.display,


                ft.IconButton(

                    icon=ft.Icons.ADD,

                    on_click=
                        self.increase

                )

            ]

        )



    def increase(self, e):

        self.weight += self.step

        self.update_display()



    def decrease(self, e):

        self.weight -= self.step

        if self.weight < 0:

            self.weight = 0


        self.update_display()



    def update_display(self):

        self.display.value = f"{self.weight} kg"

        self.update()



    def get_value(self):

        """
        Permet à la page de récupérer
        la charge choisie.
        """

        return self.weight