"""Fenêtre système principale du design system."""

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class SystemWindow(ft.Container):
    """Panneau visuel réutilisable pour les fenêtres de l'application."""

    title: str = ""
    show_title: bool = True

    def init(self):
        # Contenu transmis au composant
        body = self.content

        inner_controls: list[ft.Control] = []

        # Titre
        if self.show_title and self.title:
            inner_controls.append(
                ft.Text(
                    value=self.title,
                    size=app_theme.typography.window_title_size,
                    weight=app_theme.typography.window_title_weight,
                    color=app_theme.colors.primary,
                    style=ft.TextStyle(
                        letter_spacing=app_theme.typography.window_title_spacing,
                    ),
                )
            )

            inner_controls.append(
                ft.Divider(
                    height=1,
                    color=app_theme.colors.border,
                )
            )

        # Contenu
        inner_controls.append(body)

        # Structure principale
        self.content = ft.Column(
            controls=[
                # Image décorative (sans padding)
                ft.Image(
                    src=r"images\top.png",
                    fit=ft.BoxFit.FILL,
                    width=float("inf"),
                ),

                # Zone avec padding
                ft.Container(
                    padding=app_theme.dimensions.panel_padding,
                    content=ft.Column(
                        controls=inner_controls,
                        spacing=app_theme.dimensions.spacing_md,
                        tight=True,
                    ),
                ),
            ],
            spacing=0,
            tight=True,
        )

        # Style de la fenêtre
        self.bgcolor = app_theme.colors.surface_transparent

        # self.border = ft.Border.all(
        #     width=app_theme.dimensions.panel_border_width,
        #     color=app_theme.colors.border_active,
        # )

        self.border_radius = app_theme.dimensions.panel_radius
        
        self.shadow = ft.BoxShadow(
            blur_radius=14,
            spread_radius=3,
            color="#273692",
        )

        # IMPORTANT : plus de padding ici !
        self.padding = 0