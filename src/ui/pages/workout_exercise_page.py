import flet as ft

from ui.pages.shared import placeholder_view


@ft.component
def WorkoutExercisePage():
    params = ft.use_route_params()
    exercise_id = params.get("exercise_id", "?")

    return placeholder_view(
        title=f"Exercice #{exercise_id}",
        route=ft.use_view_path(),
        description="Future saisie des séries, répétitions, charge et RIR.",
        show_navigation=False,
    )
