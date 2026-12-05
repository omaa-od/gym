"""Fenêtre système du thème bleu."""

import flet as ft


@ft.control
class SystemWindow(ft.Container):
    """Panneau visuel du thème bleu avec décorations supérieure et inférieure."""

    title: str = ""
    show_title: bool = True

    def init(self):
        from ui.theme.app_theme import app_theme

        body = self.content
        inner_controls: list[ft.Control] = []

        if self.show_title and self.title:
            inner_controls.append(
                ft.Container(
                    width=float("inf"),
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

        if body is not None:
            inner_controls.append(body)

        self.content = ft.Column(
            controls=[
                ft.Stack(
                    controls=[
                        ft.Image(
                            top=0,
                            left=0,
                            right=0,
                            src="images/top.png",
                            fit=ft.BoxFit.FIT_WIDTH,
                            width=float("inf"),
                        ),
                        ft.Container(
                            margin=20,
                            alignment=ft.Alignment.CENTER,
                            padding=app_theme.dimensions.panel_padding,
                            content=ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=inner_controls,
                                spacing=app_theme.dimensions.spacing_md,
                                tight=True,
                            ),
                        ),
                        ft.Image(
                            left=0,
                            right=0,
                            bottom=0,
                            src="images/bot.png",
                            fit=ft.BoxFit.FIT_WIDTH,
                            width=float("inf"),
                        ),
                    ],
                ),
            ],
            spacing=0,
            tight=True,
        )

        self.gradient = ft.RadialGradient(
            center=ft.Alignment.CENTER,
            radius=1.1,
            colors=[
                "#2b6594",
                "#2a5391",
                app_theme.colors.surface,
                "#000000",
            ],
            stops=[0.0, 0.35, 0.9, 1.0],
        )

        self.border_radius = app_theme.dimensions.panel_radius
        self.shadow = ft.BoxShadow(
            blur_radius=14,
            spread_radius=3,
            color="#273692",
        )
        self.padding = 0