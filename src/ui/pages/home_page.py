import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.pages.shared import placeholder_view


@ft.component
def HomePage():
    """Vue racine ; elle ne doit jamais être retirée de la pile."""

    page = ft.context.page

    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None or services is None:
        raise RuntimeError(
            "Les contextes de App() ne sont pas disponibles."
        )

    return placeholder_view(
        title="Accueil",
        route="/",
        description=(
            "Socle déclaratif actif. "
            "Toutes les routes sont testables."
        ),
        can_pop=False,
        actions=[
            ft.Text(
                f"Compteur global : {state.debug_counter}",
                color=ft.Colors.CYAN_300,
            ),
            ft.Button(
                "Tester AppState",
                on_click=state.increment_debug_counter,
            ),
            ft.Button(
                "Choisir une séance",
                on_click=lambda: page.navigate("/workout/select"),
            ),
            ft.Button(
                "Séance active",
                on_click=lambda: page.navigate("/workout/active"),
            ),
            ft.Button(
                "Historique",
                on_click=lambda: page.navigate("/history"),
            ),
            ft.Button(
                "Statistiques",
                on_click=lambda: page.navigate("/statistics"),
            ),
            ft.Button(
                "Bibliothèque",
                on_click=lambda: page.navigate("/library"),
            ),
            ft.Button(
                "Paramètres",
                on_click=lambda: page.navigate("/settings"),
            ),
            ft.Button(
                "Développeur",
                on_click=lambda: page.navigate("/developer"),
            ),
        ],
    )