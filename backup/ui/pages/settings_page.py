import flet as ft

from backup.app.contexts import AppStateContext
from backup.pages.shared import placeholder_view
from backup.ui.components.system.system_button import SystemButton


@ft.component
def SettingsPage():
    state = ft.use_context(AppStateContext)
    if state is None:
        raise RuntimeError("AppStateContext n'est pas disponible.")

    def toggle_animations(e) -> None:
        state.animations_enabled = not state.animations_enabled

    return placeholder_view(
        title="Paramètres",
        route=ft.use_view_path(),
        description=(
            "Animations activées"
            if state.animations_enabled
            else "Animations désactivées"
        ),
        actions=[
            SystemButton(
                content="Basculer les animations",
                on_click=toggle_animations,
            )
        ],
    )
