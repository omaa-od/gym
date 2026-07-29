import flet as ft

from backup.pages.shared import placeholder_view
from backup.ui.components.system.system_button import SystemButton


@ft.component
def ExerciseDetailPage():
    page = ft.context.page
    params = ft.use_route_params()
    exercise_id = params.get("exercise_id", "?")

    return placeholder_view(
        title=f"Exercice #{exercise_id}",
        route=ft.use_view_path(),
        description="Future fiche détaillée de l'exercice.",
        actions=[
            SystemButton(
                content="Modifier cet exercice",
                on_click=lambda e: page.navigate(
                    f"/library/exercises/{exercise_id}/edit"
                ),
            )
        ],
    )
