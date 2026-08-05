"""Carte de série du flux de séance."""

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class SetCard(ft.Container):
    """Affiche une série enregistrée."""

    number: int = 1
    weight: float = 0.0
    reps: int = 0
    rir: float = 0.0
    partials: float = 0
    eccentrics: float = 0
    side: str = "both"
    grip: str = "Normal"

    def init(self):
        side_label = {
            "both": "Bilatéral",
            "r": "Droite",
            "l": "Gauche",
        }.get(self.side, self.side)

        body = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            value=f"Série {self.number}",
                            size=app_theme.typography.window_title_size,
                            weight=app_theme.typography.window_title_weight,
                            color=app_theme.colors.primary,
                        ),
                        ft.Text(
                            value=side_label,
                            size=app_theme.typography.small_size,
                            color=app_theme.colors.text_muted,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Text(
                    value=f"{self.weight:g} kg × {self.reps}",
                    size=app_theme.typography.section_size,
                    weight=app_theme.typography.section_weight,
                    color=app_theme.colors.text_primary,
                ),
                ft.Text(
                    value=f"RIR {self.rir:g} · Prise {self.grip}",
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_secondary,
                ),
                ft.Text(
                    value=f"Partials {self.partials:g} · Eccentrics {self.eccentrics:g}",
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_secondary,
                ),
            ],
            spacing=app_theme.dimensions.spacing_xs,
            tight=True,
        )

        self.content = body
        self.padding = app_theme.dimensions.panel_padding
        self.border_radius = app_theme.dimensions.panel_radius
        self.bgcolor = app_theme.colors.surface_elevated
        self.border = ft.Border.all(
            width=app_theme.dimensions.panel_border_width,
            color=app_theme.colors.border,
        )
