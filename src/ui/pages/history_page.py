import flet as ft

from ui.pages.shared import placeholder_view
from ui.components.system.system_button import SystemButton
from ui.components.system.swipe_navigator import SwipeNavigator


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
                on_click=lambda e: page.navigate("/home/history/1"),
            )
        ],
    )
