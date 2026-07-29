"""Affichage d'une série enregistrée."""

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class SetCard(ft.Container):
    """Carte légère représentant une série."""

    number: int = 1
    weight: float = 0.0
    reps: int = 0
    rir: float = 0.0
    side: str = "both"

    def init(self):
        side_label = {
            "both": "Bilatéral",
            "l": "Gauche",
            "r": "Droite",
        }.get(self.side, self.side)

        self.bgcolor = app_theme.colors.surface_elevated
        self.border = ft.Border.all(
            width=app_theme.dimensions.panel_border_width,
            color=app_theme.colors.border,
        )
        self.border_radius = app_theme.dimensions.button_radius
        self.padding = ft.Padding.all(10)
        self.content = ft.Row(
            controls=[
                ft.Text(
                    value=f"#{self.number}",
                    color=app_theme.colors.primary,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(value=f"{self.weight:g} kg"),
                ft.Text(value=f"× {self.reps}"),
                ft.Text(
                    value=f"RIR {self.rir:g}",
                    color=app_theme.colors.text_secondary,
                ),
                ft.Text(
                    value=side_label,
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_muted,
                    expand=True,
                    text_align=ft.TextAlign.RIGHT,
                ),
            ],
            spacing=10,
        )
