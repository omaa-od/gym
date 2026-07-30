"""Navigation bar principale de l'application."""

import flet as ft

from ui.theme.app_theme import app_theme


# Routes de navigation principale.
# Les flux secondaires (séance active, détail d'une séance, édition, etc.)
# ne sont pas des destinations principales et ne figurent donc pas ici.
NAVIGATION_DESTINATIONS = (
    ("/home", "Accueil", ft.Icons.HOME_OUTLINED, ft.Icons.HOME),
    ("/home/history", "Historique", ft.Icons.HISTORY_OUTLINED, ft.Icons.HISTORY),
    ("/home/statistics", "Stats", ft.Icons.QUERY_STATS_OUTLINED, ft.Icons.QUERY_STATS),
    ("/home/library", "Bibliothèque", ft.Icons.FOLDER_OUTLINED, ft.Icons.FOLDER),
    ("/home/settings", "Paramètres", ft.Icons.SETTINGS_OUTLINED, ft.Icons.SETTINGS),
)


def _route_to_index(route: str) -> int:
    """Retourne l'index de destination correspondant à une route.

    Les routes profondes sont rattachées à leur section principale :
    /history/42        -> Historique
    /library/exercises -> Bibliothèque
    /workout/active    -> Accueil

    Le flux de séance masque toutefois la barre sur ses vues actives.
    """

    if route.startswith("/home/history"):
        return 1
    if route.startswith("/home/statistics"):
        return 2
    if route.startswith("/home/library"):
        return 3
    if route.startswith("/home/settings"):
        return 4

    return 0


@ft.control
class SystemNavigationBar(ft.NavigationBar):
    """Navigation principale Material 3, stylisée par le design system."""

    current_route: str = "/home"

    def init(self):
        self.selected_index = _route_to_index(self.current_route)

        self.destinations = [
            ft.NavigationBarDestination(
                icon=icon,
                selected_icon=selected_icon,
                label=label,
            )
            for _, label, icon, selected_icon in NAVIGATION_DESTINATIONS
        ]

        self.bgcolor = app_theme.colors.surface_elevated
        self.indicator_color = app_theme.colors.primary_dark
        self.shadow_color = app_theme.colors.background_deep
        self.elevation = 8
        self.animation_duration = app_theme.animations.normal_ms
        self.on_change = self._handle_change

    def _handle_change(self, e: ft.Event[ft.NavigationBar]):
        """Navigue vers la destination principale choisie."""

        index = e.control.selected_index

        if index is None:
            return

        route = NAVIGATION_DESTINATIONS[index][0]
        ft.context.page.navigate(route)
