"""Sélecteur de charge avec boutons +/-.

Le composant est volontairement simple afin de rester utilisable aussi bien
sur ordinateur que sur mobile.
"""

from __future__ import annotations

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class WeightSelector(ft.Row):
    weight: float = 0.0
    step: float = 2.5
    on_change: callable | None = None

    def _fmt(self, value: float) -> str:
        text = f"{value:.1f}"
        return text.rstrip("0").rstrip(".")

    def init(self):
        print("WeightSelector init", self.weight)

        self._current_weight = self.weight

        self.display = ft.Text(
            value=f"{self._fmt(self._current_weight)} kg",
            size=app_theme.typography.section_size,
            color=app_theme.colors.primary,
        )

        self.controls = [
            ft.IconButton(
                icon=ft.Icons.REMOVE,
                tooltip="Diminuer",
                on_click=self.decrease,
            ),
            self.display,
            ft.IconButton(
                icon=ft.Icons.ADD,
                tooltip="Augmenter",
                on_click=self.increase,
            ),
        ]

        self.alignment = ft.MainAxisAlignment.CENTER
        self.vertical_alignment = ft.CrossAxisAlignment.CENTER
        self.spacing = app_theme.dimensions.spacing_sm

    def _emit(self):
        if callable(self.on_change):
            self.on_change(self._current_weight)

    def set_weight(self, value: float):
        self._current_weight = max(0.0, float(value))
        self.display.value = f"{self._fmt(self._current_weight)} kg"
        self._emit()
        self.update()

    def increase(self, e):
        self.set_weight(self._current_weight + self.step)

    def decrease(self, e):
        self.set_weight(self._current_weight - self.step)