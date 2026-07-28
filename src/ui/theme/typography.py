import flet as ft



class Typography:
    """
    Système typographique.

    L'idée est d'avoir une hiérarchie proche d'un HUD :
    titre > section > information > détail.
    """


    title = ft.TextStyle(
        size=32,
        weight=ft.FontWeight.BOLD,
        letter_spacing=2,
    )


    system_title = ft.TextStyle(
        size=22,
        weight=ft.FontWeight.BOLD,
        letter_spacing=1,
    )


    section = ft.TextStyle(
        size=18,
        weight=ft.FontWeight.W_600,
    )


    body = ft.TextStyle(
        size=14,
    )


    information = ft.TextStyle(
        size=13,
    )


    small = ft.TextStyle(
        size=11,
    )



    # Texte spécial "interface système"

    system = ft.TextStyle(
        size=14,
        weight=ft.FontWeight.BOLD,
        letter_spacing=1.5,
    )