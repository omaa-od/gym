import flet as ft

from backup.pages.shared import PlaceholderView


@ft.component
def HistoryDetailPage():
    params = ft.use_route_params()

    workout_id = params.get(
        "workout_id",
        "?",
    )

    return PlaceholderView(
        title=f"Séance #{workout_id}",
        route=ft.use_view_path(),
        description="Future vue détaillée d'une séance passée.",
    )