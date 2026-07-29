import flet as ft

from backup.pages.shared import placeholder_view


@ft.component
def DeveloperPage():
    return placeholder_view(
        title="Développeur",
        route=ft.use_view_path(),
        description="Future inspection et correction des données locales.",
    )
