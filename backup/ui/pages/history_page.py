import flet as ft

from backup.pages.shared import placeholder_view
from backup.ui.components.system.system_button import SystemButton


@ft.component
def HistoryPage():
    page = ft.context.page

    return placeholder_view(
        title="Historique",
        route=ft.use_view_path(),
        description="Future liste des séances enregistrées.",
        actions=[
            SystemButton(
                content="Ouvrir la séance de test #1",
                on_click=lambda e: page.navigate("/history/1"),
            )
        ],
    )
