"""Composant racine de l'application."""

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from app.routes import AppRouter
from app.services import AppServices
from app.state import AppState


@ft.component
def App():
    """Crée une seule instance de l'état et des services par session Flet."""

    # use_state() conserve ces objets entre les nouveaux rendus déclaratifs.
    app_state, _ = ft.use_state(AppState)
    services, _ = ft.use_state(AppServices)

    # Les Context Providers rendent ces objets accessibles aux pages sans
    # devoir les transmettre manuellement à chaque niveau de l'arbre.
    return AppStateContext(
        app_state,
        lambda: ServicesContext(
            services,
            lambda: AppRouter(),
        ),
    )
