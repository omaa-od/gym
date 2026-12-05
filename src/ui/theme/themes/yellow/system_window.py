"""Fenêtre système du thème jaune / doré (inspirée de l'écran d'item)."""

import flet as ft
import flet.canvas as cv

from ui.theme.themes.yellow.colors import Colors as YellowColors


@ft.control
class SystemWindow(ft.Container):
    """Panneau visuel du thème jaune avec cadre et reflets dorés."""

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
                        value=app_theme.typography.transform(self.title),
                        font_family=app_theme.typography.font_family,
                        size=app_theme.typography.window_title_size,
                        weight=app_theme.typography.window_title_weight,
                        color=YellowColors.primary,
                        style=ft.TextStyle(
                            letter_spacing=app_theme.typography.window_title_spacing,
                        ),
                    ),
                )
            )

            inner_controls.append(
                ft.Divider(
                    height=1,
                    color=YellowColors.border,
                )
            )

        if body is not None:
            inner_controls.append(body)

        accents_canvas = cv.Canvas(
            shapes=[
                cv.Line(
                    x1=220,
                    y1=0,
                    x2=420,
                    y2=220,
                    paint=ft.Paint(
                        color="#26F5B82E",
                        stroke_width=2,
                    ),
                ),
                cv.Line(
                    x1=260,
                    y1=0,
                    x2=450,
                    y2=190,
                    paint=ft.Paint(
                        color="#40FFD24C",
                        stroke_width=1.5,
                    ),
                ),
                cv.Line(
                    x1=295,
                    y1=0,
                    x2=460,
                    y2=165,
                    paint=ft.Paint(
                        color="#1AF5B82E",
                        stroke_width=3,
                    ),
                ),
            ],
        )

        self.width = float("inf")
        self.content = ft.Stack(
            controls=[
                ft.Container(
                    content=accents_canvas,
                ),
                ft.Container(
                    width=float("inf"),
                    padding=app_theme.dimensions.panel_padding,
                    content=ft.Column(
                        controls=inner_controls,
                        horizontal_alignment=ft.CrossAxisAlignment.START,
                        spacing=app_theme.dimensions.spacing_md,
                        tight=True,
                    ),
                ),
            ],
        )

        self.bgcolor = YellowColors.surface
        self.gradient = ft.LinearGradient(
            begin=ft.Alignment.TOP_LEFT,
            end=ft.Alignment.BOTTOM_RIGHT,
            colors=[
                "#23211C",
                "#151412",
                "#0A0A0A",
            ],
            stops=[0.0, 0.55, 1.0],
        )
        self.border = ft.Border.all(
            width=1.5,
            color=YellowColors.border,
        )
        self.border_radius = 0
        self.shadow = ft.BoxShadow(
            blur_radius=12,
            spread_radius=1,
            color="#33F5B82E",
        )
        self.padding = 0
        self.clip_behavior = ft.ClipBehavior.ANTI_ALIAS