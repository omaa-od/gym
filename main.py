import flet as ft

from gui.navigation.navigator import Navigator




def main(page: ft.Page):

    page.title = "Training System"

    page.padding = 0
    page.spacing = 0


    navigator = Navigator(page)

    navigator.go_home()



ft.app(
    target=main
)