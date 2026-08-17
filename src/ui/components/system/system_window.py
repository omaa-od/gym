"""Fenêtre système principale du design system."""

from __future__ import annotations

import flet as ft
import math

from ui.theme.app_theme import app_theme


@ft.control
class SystemWindow(ft.Container):
    """Panneau visuel réutilisable pour les fenêtres de l'application."""

    title: str = ""
    show_title: bool = True

    # Dimensions de la fenêtre.
    window_width: float = 300
    window_height: float = 360

    def init(self):
        # Contenu transmis au composant
        body = self.content

        inner_controls: list[ft.Control] = []
        title_gradient: list[ft.Control] = []

        # -------------------------------------------------------------
        # Barre de titre
        # -------------------------------------------------------------

        if self.show_title and self.title:

            inner_controls.append(
                ft.Container(
                    width=float("inf"),
                    height=32,
                    alignment=ft.Alignment.CENTER,
                    # gradient=ft.LinearGradient(
                    #     rotation=math.pi / 2,
                    #     tile_mode=ft.GradientTileMode.REPEATED,
                    #     colors=[
                    #         "#A3A3C0", 
                    #         "#00000000",
                    #         "#A3A3C0"
                    #     ],
                    #     stops=[0.4, 0.5, 0.6]
                    # ),
                    content=ft.Text(
                        align=ft.Alignment.CENTER,
                        value=self.title,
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

        # -------------------------------------------------------------
        # Contenu
        # -------------------------------------------------------------

        inner_controls.append(
            ft.Container(
                expand=True,
                width=float("inf"),
                content=ft.ListView(
                    expand=True,
                    spacing=app_theme.dimensions.spacing_md,
                    controls=[
                        body,
                    ],
                ),
            )
        )

        # -------------------------------------------------------------
        # Structure principale
        # -------------------------------------------------------------

        self.content = ft.Column(
            expand=True,
            controls=[
                
                ft.Stack(
                    expand=True,
                    controls=[
                        
                        # ft.Image(
                        #     top=0,
                        #     left=0,
                        #     right=0,
                        #     src=r"images\top.png",
                        #     fit=ft.BoxFit.FIT_WIDTH,
                        #     width=float("inf"),
                        # ),

                        # Zone avec padding
                        ft.Container(
                            expand=True,
                            margin=20,
                            alignment=ft.Alignment.CENTER,
                            padding=app_theme.dimensions.panel_padding,
                            content=ft.Column(
                                expand=True,
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=inner_controls,
                                spacing=app_theme.dimensions.spacing_md,
                                tight=True,
                            ),
                        ),

                        # ft.Image(
                        #     left=0,
                        #     right=0,
                        #     bottom=0,
                        #     src=r"images\bot.png",
                        #     fit=ft.BoxFit.FIT_WIDTH,
                        #     width=float("inf"),
                        # ),
                    ],
                ),
                
            ],
            spacing=0,
            tight=True,
        )

        # -------------------------------------------------------------
        # Dimensions
        # -------------------------------------------------------------

        self.width = self.window_width
        self.height = self.window_height

        # -------------------------------------------------------------
        # Style de la fenêtre
        # -------------------------------------------------------------

        # self.bgcolor = app_theme.colors.surface_transparent
        self.gradient = ft.RadialGradient(
            center=ft.Alignment.CENTER,
            radius=1.1,
            colors=[
                "#2b6594",
                "#2a5391",
                app_theme.colors.surface,
                "#000000"
            ],
            stops=[0.0, 0.35, 0.9, 1.0],
        )

        # self.border = ft.Border.all(
        #     width=app_theme.dimensions.panel_border_width,
        #     color=app_theme.colors.border_active,
        # )

        self.border_radius = app_theme.dimensions.panel_radius

        # self.blend_mode = ft.BlendMode.MULTIPLY

        self.shadow = ft.BoxShadow(
            blur_radius=14,
            spread_radius=3,
            color="#273692",
        )

        # IMPORTANT : plus de padding ici !
        self.padding = 0