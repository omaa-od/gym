"""Bouton principal du design system."""

import flet as ft

from backup.ui.theme.app_theme import app_theme


@ft.control
class SystemButton(ft.Button):
    """Bouton Flet stylisé selon le thème de l'application.

    Le contrôle conserve les propriétés natives de ft.Button :
    content, icon, on_click, disabled, etc.

    On ajoute simplement le style commun.
    """

    variant: str = "primary"

    def init(self):
        # Deux variantes suffisent pour le socle actuel.
        # Les variantes supplémentaires pourront être ajoutées plus tard.
        if self.variant == "secondary":
            background = app_theme.colors.surface_elevated
            foreground = app_theme.colors.text_primary
            border_color = app_theme.colors.border
        else:
            background = app_theme.colors.surface
            foreground = app_theme.colors.primary
            border_color = app_theme.colors.border_active

        self.bgcolor = background
        self.color = foreground
        self.height = app_theme.dimensions.button_height
        self.style = ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(
                radius=app_theme.dimensions.button_radius,
            ),
            side=ft.BorderSide(
                width=app_theme.dimensions.panel_border_width,
                color=border_color,
            ),
            overlay_color=app_theme.colors.primary_dark,
            padding=ft.Padding.all(12),
        )
