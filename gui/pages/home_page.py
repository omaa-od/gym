import flet as ft

from widgets.base.system_window import SystemWindow
from widgets.base.system_button import SystemButton


class HomePage:

    def __init__(self, session):
        self.session = session


    def build(self):
        """
        Retourne le contenu affiché par le router.
        """

        return ft.Column(
            controls=[

                SystemWindow(
                    title="SYSTEM",
                    content=ft.Text(
                        "Bienvenue dans votre espace d'entraînement"
                    )
                ),

                SystemButton(
                    text="Nouvelle séance",
                    on_click=lambda e:
                        self.session.router.go("/workout")
                ),

                SystemButton(
                    text="Historique",
                    on_click=lambda e:
                        self.session.router.go("/history")
                ),

                SystemButton(
                    text="Statistiques",
                    on_click=lambda e:
                        self.session.router.go("/statistics")
                ),

            ],
            spacing=20
        )