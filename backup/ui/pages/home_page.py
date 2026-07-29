import flet as ft

from backup.app.contexts import AppStateContext, ServicesContext
from backup.pages.shared import placeholder_view
from backup.ui.components.system.system_button import SystemButton


@ft.component
def HomePage():
    """Vue racine ; elle ne doit jamais pouvoir être retirée de la pile."""

    page = ft.context.page
    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None or services is None:
        raise RuntimeError("Les contextes de App() ne sont pas disponibles.")

    return placeholder_view(
        title="Accueil",
        route="/",
        description="Socle déclaratif actif. Toutes les routes sont testables.",
        can_pop=False,
        actions=[
            ft.Text(
                f"Compteur global : {state.debug_counter}",
                color=ft.Colors.CYAN_300,
            ),
            SystemButton(
                content="Tester AppState",
                on_click=state.increment_debug_counter,
            ),
            SystemButton(
                content="Choisir une séance",
                on_click=lambda e: page.navigate("/workout/select"),
            ),
            SystemButton(
                content="Séance active",
                on_click=lambda e: page.navigate("/workout/active"),
            ),
            SystemButton(
                content="Historique",
                on_click=lambda e: page.navigate("/history"),
            ),
            SystemButton(
                content="Statistiques",
                on_click=lambda e: page.navigate("/statistics"),
            ),
            SystemButton(
                content="Bibliothèque",
                on_click=lambda e: page.navigate("/library"),
            ),
            SystemButton(
                content="Paramètres",
                on_click=lambda e: page.navigate("/settings"),
            ),
            SystemButton(
                content="Développeur",
                on_click=lambda e: page.navigate("/developer"),
            ),
        ],
    )
