import flet as ft

from backup.pages.shared import placeholder_view
from backup.ui.components.system.system_button import SystemButton


@ft.component
def NotFoundPage():
    page = ft.context.page

    return placeholder_view(
        title="Route introuvable",
        route=ft.use_view_path(),
        description="Aucune page ne correspond à cette adresse.",
        actions=[
            SystemButton(
                content="Retour à l'accueil",
                on_click=lambda e: page.navigate("/"),
            )
        ],
    )
