import flet as ft

from backup.pages.shared import placeholder_view


@ft.component
def ExerciseEditorPage():
    params = ft.use_route_params()
    exercise_id = params.get("exercise_id", "?")

    return placeholder_view(
        title=f"Modifier l'exercice #{exercise_id}",
        route=ft.use_view_path(),
        description="Future édition du nom, du muscle et des paramètres.",
    )
