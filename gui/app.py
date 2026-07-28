import flet as ft

from gui.navigator import Navigator
from gui.session import WorkoutSession
from gui.pages.home import HomePage



def main(page: ft.Page):

    page.title = "Gym Tracker"

    page.padding = 0

    page.theme_mode = ft.ThemeMode.DARK


    # Création du navigateur
    navigator = Navigator(page)


    # Création de l'état de séance
    session = WorkoutSession()


    # Première page
    navigator.go_to(
        HomePage(
            navigator=navigator,
            session=session
        )
    )



ft.app(target=main)