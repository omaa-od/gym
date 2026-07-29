import flet as ft

from ui.pages.shared import placeholder_view
from ui.components.system.system_button import SystemButton


@ft.component
def WorkoutActivePage():
    page = ft.context.page

    return placeholder_view(
        title="Séance active",
        route=ft.use_view_path(),
        description="La saisie des exercices sera branchée dans une phase ultérieure.",
        show_navigation=False,
        actions=[
            SystemButton(
                content="Ouvrir l'exercice de test #1",
                on_click=lambda e: page.navigate("/workout/active/exercise/1"),
            )
        ],
    )
