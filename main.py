import flet as ft

from gui.router import Router
from gui.session import Session



def main(page: ft.Page):

    # Création de l'état global
    session = Session()


    # Création du navigateur
    router = Router(
        page,
        session
    )


    # Première page affichée
    router.navigate("home")



ft.run(main)