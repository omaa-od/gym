
"""Fenêtre système principale du design system."""

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class SystemWindow(ft.Container):
    """Panneau visuel réutilisable pour les fenêtres de l'application."""

    title: str = ""
    show_title: bool = True

    def init(self):
        # Configuration du thème actif
        config = app_theme.system_window

        # Contenu transmis au composant
        body = self.content

        inner_controls: list[ft.Control] = []

        # Titre
        if self.show_title and self.title:
            inner_controls.append(
                ft.Container(
                    width=float("inf"),
                    content=app_theme.typography.text(
                        self.title,
                        align=ft.Alignment.CENTER,
                        size=app_theme.typography.window_title_size,
                        weight=app_theme.typography.window_title_weight,
                        color=app_theme.colors.primary,
                        style=ft.TextStyle(
                            letter_spacing=app_theme.typography.window_title_spacing,
                        ),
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
        if body is not None:
            inner_controls.append(body)

        # Structure principale
        self.content = ft.Column(
            controls=[
                ft.Stack(
                    controls=[
                        # Décoration supérieure
                        ft.Image(
                            top=0,
                            left=0,
                            right=0,
                            src=config.top_image,
                            fit=ft.BoxFit.FIT_WIDTH,
                            width=float("inf"),
                        ),

                        # Zone de contenu
                        ft.Container(
                            margin=config.decoration_margin,
                            alignment=ft.Alignment.CENTER,
                            padding=config.padding,
                            content=ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=inner_controls,
                                spacing=app_theme.dimensions.spacing_md,
                                tight=True,
                            ),
                        ),

                        # Décoration inférieure
                        ft.Image(
                            left=0,
                            right=0,
                            bottom=0,
                            src=config.bottom_image,
                            fit=ft.BoxFit.FIT_WIDTH,
                            width=float("inf"),
                        ),
                    ],
                ),
            ],
            spacing=0,
            tight=True,
        )

        # Dégradé de fond
        self.gradient = ft.RadialGradient(
            center=ft.Alignment.CENTER,
            radius=config.gradient_radius,
            colors=list(config.gradient_colors),
            stops=list(config.gradient_stops),
        )

        # Bordures
        self.border_radius = config.border_radius

        # Ombre
        self.shadow = ft.BoxShadow(
            blur_radius=config.shadow_blur,
            spread_radius=config.shadow_spread,
            color=config.shadow_color,
        )

        # Le padding extérieur reste nul
        self.padding = 0
