"""Composant racine de l'application."""

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from app.routes import AppRouter
from app.services import AppServices
from app.state import AppState


@ft.component
def App():
    """Crée une session d'application avec état et services partagés."""

    app_state, _ = ft.use_state(AppState)
    services, _ = ft.use_state(AppServices)

    return AppStateContext(
        app_state,
        lambda: ServicesContext(
            services,
            lambda: AppRouter(),
        ),
    )
