"""Test de navigation spatiale directionnelle."""

from __future__ import annotations

import flet as ft


ANIMATION = ft.Animation(
    duration=350,
    curve=ft.AnimationCurve.EASE_OUT_CUBIC,
)


class SpatialNode:
    """Nœud du graphe spatial."""

    def __init__(
        self,
        name: str,
        content: ft.Control,
        *,
        left: str | None = None,
        right: str | None = None,
        up: str | None = None,
        down: str | None = None,
    ):
        self.name = name
        self.content = content

        self.left = left
        self.right = right
        self.up = up
        self.down = down


@ft.component
def SpatialTestWindow(
    content: ft.Control,
    *,
    title: str,
):
    """Fenêtre visuelle de test."""

    return ft.Container(
        width=320,
        height=420,
        border_radius=14,
        bgcolor="#111827",
        border=ft.Border.all(
            width=1,
            color="#374151",
        ),
        shadow=ft.BoxShadow(
            blur_radius=18,
            spread_radius=2,
            color="#273692",
        ),
        content=ft.Column(
            spacing=0,
            controls=[
                ft.Container(
                    height=42,
                    padding=ft.Padding.symmetric(horizontal=14),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        title,
                        size=17,
                        weight=ft.FontWeight.BOLD,
                    ),
                ),

                ft.Divider(
                    height=1,
                    color="#374151",
                ),

                ft.Container(
                    expand=True,
                    padding=20,
                    content=content,
                ),
            ],
        ),
    )


@ft.component
def SpatialShell():
    """Test du graphe spatial."""

    current, set_current = ft.use_state("menu")

    # ---------------------------------------------------------
    # Contenu des différentes pages
    # ---------------------------------------------------------

    menu_content = ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=16,
        controls=[
            ft.Text(
                "MENU",
                size=32,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(
                "← PROGRAMMES",
                size=18,
            ),
            ft.Text(
                "STATS →",
                size=18,
            ),
            ft.Text(
                "↓ STATS",
                size=18,
            ),
        ],
    )

    programs_content = ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=16,
        controls=[
            ft.Text(
                "PROGRAMMES",
                size=30,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(
                "Cette page est accessible\n"
                "uniquement depuis la gauche du MENU.",
                text_align=ft.TextAlign.CENTER,
                size=16,
            ),
        ],
    )

    stats_content = ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=16,
        controls=[
            ft.Text(
                "STATS",
                size=30,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(
                "↑ MENU",
                size=18,
            ),
            ft.Text(
                "→ STATS AVANCÉES",
                size=18,
            ),
            ft.Text(
                "Cette branche est indépendante.",
                text_align=ft.TextAlign.CENTER,
                size=16,
            ),
        ],
    )

    stats_advanced_content = ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=16,
        controls=[
            ft.Text(
                "STATS AVANCÉES",
                size=30,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(
                "← STATS",
                size=18,
            ),
            ft.Text(
                "Cette page ne peut être atteinte\n"
                "qu'en allant à droite depuis STATS.",
                text_align=ft.TextAlign.CENTER,
                size=16,
            ),
        ],
    )

    # ---------------------------------------------------------
    # Graphe spatial
    # ---------------------------------------------------------

    nodes = {
        "menu": SpatialNode(
            "MENU",
            SpatialTestWindow(
                menu_content,
                title="MENU",
            ),
            left="programs",
            down="stats",
        ),

        "programs": SpatialNode(
            "PROGRAMMES",
            SpatialTestWindow(
                programs_content,
                title="PROGRAMMES",
            ),
            right="menu",
        ),

        "stats": SpatialNode(
            "STATS",
            SpatialTestWindow(
                stats_content,
                title="STATS",
            ),
            up="menu",
            right="stats_advanced",
        ),

        "stats_advanced": SpatialNode(
            "STATS AVANCÉES",
            SpatialTestWindow(
                stats_advanced_content,
                title="STATS AVANCÉES",
            ),
            left="stats",
        ),
    }

    node = nodes[current]

    # ---------------------------------------------------------
    # Navigation
    # ---------------------------------------------------------

    def navigate(direction: str):
        target = getattr(node, direction)

        if target is None:
            return

        set_current(target)

    # ---------------------------------------------------------
    # Détection des gestes
    # ---------------------------------------------------------

    def on_vertical_drag(e: ft.DragEndEvent):
        if e.primary_velocity is None:
            return

        velocity = e.primary_velocity

        if velocity < -200:
            navigate("down")

        elif velocity > 200:
            navigate("up")

    def on_horizontal_drag(e: ft.DragEndEvent):
        if e.primary_velocity is None:
            return

        velocity = e.primary_velocity

        if velocity < -200:
            navigate("right")

        elif velocity > 200:
            navigate("left")

    # ---------------------------------------------------------
    # Zone de navigation
    # ---------------------------------------------------------

    return ft.GestureDetector(
        on_horizontal_drag_end=on_horizontal_drag,
        on_vertical_drag_end=on_vertical_drag,
        content=ft.Container(
            expand=True,
            bgcolor="#000000",
            alignment=ft.Alignment.CENTER,
            content=ft.AnimatedSwitcher(
                content=node.content,
                duration=350,
                reverse_duration=350,
                transition=ft.AnimatedSwitcherTransition.FADE,
            ),
        ),
    )