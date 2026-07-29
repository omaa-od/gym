import flet as ft

from backup.pages.shared import placeholder_view


@ft.component
def StatisticsPage():
    return placeholder_view(
        title="Statistiques",
        route=ft.use_view_path(),
        description="Future synthèse des volumes, records et progressions.",
    )
