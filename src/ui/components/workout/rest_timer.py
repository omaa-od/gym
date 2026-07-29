"""Affichage du minuteur de repos."""

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class RestTimer(ft.Container):
    """Affichage visuel d'un repos entre deux séries."""

    remaining: int = 0
    total: int = 0
    active: bool = False

    def init(self):
        progress = 0.0
        if self.total > 0:
            progress = max(0.0, min(1.0, self.remaining / self.total))

        mins, secs = divmod(self.remaining, 60)
        label = f"Repos {mins:02d}:{secs:02d}"

        self.visible = self.active
        self.padding = ft.Padding.all(12)
        self.bgcolor = app_theme.colors.surface_elevated
        self.border = ft.Border.all(1, app_theme.colors.primary)
        self.border_radius = app_theme.dimensions.button_radius
        self.content = ft.Column(
            controls=[
                ft.Text(
                    value=label,
                    color=app_theme.colors.primary,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.ProgressBar(
                    value=progress,
                    color=app_theme.colors.primary,
                    bgcolor=app_theme.colors.surface,
                ),
            ],
            spacing=8,
        )
