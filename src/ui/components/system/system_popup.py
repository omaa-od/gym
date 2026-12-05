"""Popup système du design system."""

from __future__ import annotations

import flet as ft

from ui.components.system.system_window import SystemWindow
from ui.theme.app_theme import app_theme


@ft.control
class SystemPopup(ft.AlertDialog):
    """Dialogue modal reprenant SystemWindow et le thème actif."""

    popup_title: str = ""
    show_title: bool = True
    theme_name: str | None = None

    def init(self):
        body = self.content
        window_parts: list[ft.Control] = []

        if body is not None:
            window_parts.append(body)

        if self.actions:
            window_parts.append(
                ft.Column(
                    controls=list(self.actions),
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=app_theme.dimensions.spacing_md,
                    tight=True,
                )
            )

        window_body: ft.Control | None = None
        if len(window_parts) == 1:
            window_body = window_parts[0]
        elif len(window_parts) > 1:
            window_body = ft.Column(
                controls=window_parts,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=app_theme.dimensions.spacing_md,
                tight=True,
            )

        self.content = SystemWindow(
            title=self.popup_title,
            show_title=self.show_title,
            theme_name=self.theme_name,
            content=window_body,
        )

        self.modal = True
        self.bgcolor = ft.Colors.TRANSPARENT
        self.content_padding = 0
        self.inset_padding = ft.Padding.symmetric(
            vertical=24,
            horizontal=24,
        )
        self.shape = ft.RoundedRectangleBorder(
            radius=app_theme.dimensions.panel_radius,
        )
        self.clip_behavior = ft.ClipBehavior.ANTI_ALIAS
        self.actions = None