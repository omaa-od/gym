import flet as ft

from backup.pages.shared import placeholder_view
from backup.ui.components.system.system_button import SystemButton


@ft.component
def WorkoutSelectPage():
    page = ft.context.page

    return placeholder_view(
        title="Choix de la séance",
        route=ft.use_view_path(),
        description="Sélection future des programmes.",
        actions=[
            SystemButton(
                content="Simuler le lancement",
                on_click=lambda e: page.navigate("/workout/active"),
            )
        ],
    )
