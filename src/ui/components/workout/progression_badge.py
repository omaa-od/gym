"""Badge de progression."""

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class ProgressionBadge(ft.Container):
    """Petit indicateur de l'état de progression courant."""

    title: str = "EN COURS"
    message: str = ""
    kind: str = "warning"

    def init(self):
        color_map = {
            "success": app_theme.colors.success,
            "info": app_theme.colors.primary,
            "warning": app_theme.colors.warning,
            "danger": app_theme.colors.danger,
        }
        color = color_map.get(self.kind, app_theme.colors.primary)

        self.bgcolor = app_theme.colors.surface_elevated
        self.border = ft.Border.all(1, color)
        self.border_radius = app_theme.dimensions.button_radius
        self.padding = ft.Padding.all(12)
        self.content = ft.Column(
            controls=[
                ft.Text(
                    value=self.title,
                    color=color,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    value=self.message,
                    color=app_theme.colors.text_secondary,
                ),
            ],
            spacing=4,
        )
