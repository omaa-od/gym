"""Point d'entrée du design system."""

import flet as ft

from ui.theme.animations import Animations
from ui.theme.colors import Colors
from ui.theme.dimensions import Dimensions
from ui.theme.typography import Typography


class AppTheme:
    """Regroupe les quatre briques du design system."""

    colors = Colors
    dimensions = Dimensions
    typography = Typography
    animations = Animations

    @staticmethod
    def page_theme() -> ft.Theme:
        """Thème Material de base utilisé par les contrôles Flet natifs."""

        return ft.Theme(
            color_scheme_seed=Colors.primary,
            font_family=Typography.font_family
        )

    @staticmethod
    def dark_page_theme() -> ft.Theme:
        """Thème Material sombre utilisé dans l'application."""

        return ft.Theme(
            color_scheme_seed=Colors.primary,
            font_family=Typography.font_family
        )


app_theme = AppTheme()
