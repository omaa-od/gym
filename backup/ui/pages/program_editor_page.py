import flet as ft

from backup.pages.shared import placeholder_view


@ft.component
def ProgramEditorPage():
    params = ft.use_route_params()
    program_id = params.get("program_id", "?")

    return placeholder_view(
        title=f"Modifier le programme #{program_id}",
        route=ft.use_view_path(),
        description="Future édition ordonnée des exercices du programme.",
    )
