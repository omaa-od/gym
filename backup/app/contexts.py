"""Contextes déclaratifs accessibles dans tout l'arbre de composants."""

import flet as ft

from backup.app.services import AppServices
from backup.app.state import AppState


# None permet de détecter une page montée hors du composant App.
AppStateContext: ft.ContextProvider[AppState | None] = ft.create_context(None)

ServicesContext: ft.ContextProvider[AppServices | None] = ft.create_context(None)