"""Badge de progression du flux de séance."""

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class ProgressionBadge(ft.Container):
    """Badge coloré indiquant l'état de progression d'un exercice."""

    label: str = ""
    kind: str = "info"

    def init(self):
        palette = {
            "success": app_theme.colors.success,
            "warning": app_theme.colors.warning,
            "danger": app_theme.colors.danger,
            "info": app_theme.colors.primary,
        }

        background = palette.get(self.kind, app_theme.colors.primary)

        self.content = ft.Text(
            value=self.label,
            size=app_theme.typography.small_size,
            weight=app_theme.typography.system_weight,
            color=app_theme.colors.text_primary,
        )
        self.padding = ft.Padding.symmetric(
            horizontal=12,
            vertical=8,
        )
        self.border_radius = app_theme.dimensions.button_radius
        self.bgcolor = background
