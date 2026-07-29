"""
shared.py

Ce fichier contient les composants réutilisables par plusieurs pages.

Pour la Phase 2 il contient uniquement PlaceholderView.
Il sera enrichi plus tard avec :
    - titres de pages
    - layouts communs
    - barres d'actions
    - widgets réutilisables
"""

import flet as ft


class PlaceholderView(ft.Container):
    """
    Widget temporaire utilisé pendant le développement.

    Il permet de vérifier que :
        - le Router fonctionne ;
        - la navigation fonctionne ;
        - chaque route ouvre la bonne page.

    Plus tard il sera remplacé par le vrai contenu.
    """

    def __init__(self, title: str):

        super().__init__(

            expand=True,

            alignment=ft.Alignment.CENTER,

            content=ft.Column(

                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,

                controls=[

                    ft.Icon(
                        ft.Icons.CONSTRUCTION,
                        size=64,
                    ),

                    ft.Text(
                        title,
                        size=28,
                        weight=ft.FontWeight.BOLD,
                    ),

                    ft.Text(
                        "Cette page n'est pas encore implémentée.",
                        color=ft.Colors.GREY_500,
                    ),

                ],

            ),
        )