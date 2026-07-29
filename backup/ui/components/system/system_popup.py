"""Popup visuel temporaire du design system."""

import flet as ft

from backup.ui.theme.app_theme import app_theme


@ft.control
class SystemPopup(ft.Container):
    """Notification système légère affichable dans un Stack.

    Le composant reste un contrôle visuel en phase 3. Les véritables
    dialogues modaux seront branchés plus tard sur le système déclaratif
    de dialogues de Flet.
    """

    title: str = "System"
    message: str = ""

    def init(self):
        self.content = ft.Column(
            controls=[
                ft.Text(
                    value=self.title,
                    size=app_theme.typography.system_size,
                    weight=app_theme.typography.system_weight,
                    color=app_theme.colors.primary,
                    letter_spacing=app_theme.typography.system_spacing,
                ),
                ft.Text(
                    value=self.message,
                    size=app_theme.typography.body_size,
                    color=app_theme.colors.text_primary,
                ),
            ],
            spacing=app_theme.dimensions.spacing_sm,
            tight=True,
        )

        self.padding = app_theme.dimensions.panel_padding
        self.bgcolor = app_theme.colors.surface_elevated
        self.border = ft.Border.all(
            width=app_theme.dimensions.panel_border_width,
            color=app_theme.colors.primary,
        )
        self.border_radius = app_theme.dimensions.panel_radius
        self.shadow = ft.BoxShadow(
            blur_radius=20,
            color="#6600BFFF",
        )
