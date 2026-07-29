import flet as ft

from backup.theme.theme import app_theme



class Background(ft.Container):
    """
    Fond général de l'application.

    Toutes les pages seront placées par-dessus.

    Hérite de Container pour pouvoir être utilisé
    directement comme un élément Flet.
    """


    def __init__(self, content=None):

        super().__init__(
            
            # Contenu placé au-dessus du fond
            content=content,


            # Prend tout l'écran
            expand=True,


            bgcolor=app_theme.colors.background,


            # Permet de superposer des éléments
            # lorsque nous utiliserons Stack()
            alignment=ft.alignment.center
        )