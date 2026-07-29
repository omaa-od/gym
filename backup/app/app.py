"""Composant racine de l'application."""

import flet as ft

from backup.app.contexts import AppStateContext, ServicesContext
from backup.app.routes import AppRouter
from backup.app.services import AppServices
from backup.app.state import AppState


@ft.component
def App():
    """Crée une seule instance de l'état et des services par session Flet."""

    # Ces objets sont conservés entre les différents rendus déclaratifs.
    app_state, _ = ft.use_state(AppState)
    services, _ = ft.use_state(AppServices)

    return AppStateContext(
        app_state,
        lambda: ServicesContext(
            services,
            lambda: AppRouter(),
        ),
    )