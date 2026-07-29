"""Sélecteur de charge."""

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class WeightSelector(ft.Row):
    """Contrôle réutilisable pour augmenter ou diminuer une charge."""

    value: float = 0.0
    step: float = 2.5
    on_change: ft.ControlEventHandler | None = None

    def init(self):
        self._display = ft.Text(
            value=f"{self.value:g} kg",
            size=app_theme.typography.section_size,
            weight=app_theme.typography.section_weight,
            color=app_theme.colors.primary,
            text_align=ft.TextAlign.CENTER,
            expand=True,
        )

        self.controls = [
            ft.IconButton(
                icon=ft.Icons.REMOVE,
                tooltip="Diminuer",
                on_click=self._decrease,
            ),
            self._display,
            ft.IconButton(
                icon=ft.Icons.ADD,
                tooltip="Augmenter",
                on_click=self._increase,
            ),
        ]
        self.alignment = ft.MainAxisAlignment.CENTER
        self.vertical_alignment = ft.CrossAxisAlignment.CENTER
        self.spacing = app_theme.dimensions.spacing_sm

    def _set_value(self, value: float, e=None):
        self.value = max(0.0, round(value, 2))
        self._display.value = f"{self.value:g} kg"
        self.update()
        if self.on_change is not None:
            self.on_change(self.value)

    def _increase(self, e):
        self._set_value(self.value + self.step)

    def _decrease(self, e):
        self._set_value(self.value - self.step)
