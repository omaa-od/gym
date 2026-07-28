import flet as ft

from ui.pages.shared import placeholder_view


@ft.component
def HistoryDetailPage():
    params = ft.use_route_params()

    workout_id = params.get(
        "workout_id",
        "?",
    )

    return placeholder_view(
        title=f"Séance #{workout_id}",
        route=ft.use_view_path(),
        description="Future vue détaillée d'une séance passée.",
    )