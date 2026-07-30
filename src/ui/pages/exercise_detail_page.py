import flet as ft

from ui.pages.shared import placeholder_view
from ui.components.system.system_button import SystemButton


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
                    f"/home/library/exercises/{exercise_id}/edit"
                ),
            )
        ],
    )
