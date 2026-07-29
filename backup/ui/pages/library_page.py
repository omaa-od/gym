import flet as ft

from backup.pages.shared import placeholder_view
from backup.ui.components.system.system_button import SystemButton


@ft.component
def LibraryPage():
    page = ft.context.page

    return placeholder_view(
        title="Bibliothèque",
        route=ft.use_view_path(),
        description="Point d'entrée commun des exercices et programmes.",
        actions=[
            SystemButton(
                content="Exercice de test #1",
                on_click=lambda e: page.navigate("/library/exercises/1"),
            ),
            SystemButton(
                content="Éditeur du programme #1",
                on_click=lambda e: page.navigate("/library/programs/1/edit"),
            ),
        ],
    )
