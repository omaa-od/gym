"""Fenêtre interactive de l'espace spatial."""

from __future__ import annotations

import flet as ft


WINDOW_ANIMATION = ft.Animation(
    duration=350,
    curve=ft.AnimationCurve.EASE_OUT_CUBIC,
)

@ft.component
def SpatialWindow(
    content: ft.Control,
    *,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str = "",
):
    """Fenêtre spatiale interactive."""

    visible, set_visible = ft.use_state(True)
    minimized, set_minimized = ft.use_state(False)

    def close():
        set_visible(False)
        set_minimized(False)

    def minimize():
        set_minimized(True)

    def restore():
        set_minimized(False)

    def reopen():
        set_visible(True)
        set_minimized(False)

    is_open = visible and not minimized
    is_minimized = visible and minimized
    is_closed = not visible

    # =========================================================
    # FENÊTRE NORMALE
    # =========================================================

    normal_window = ft.Container(
        left=left,
        top=top,
        width=width,
        height=height,
        opacity=1 if is_open else 0,
        scale=1 if is_open else 0.88,
        ignore_interactions=not is_open,
        animate_opacity=WINDOW_ANIMATION,
        animate_scale=WINDOW_ANIMATION,
        content=ft.Stack(
            expand=True,
            controls=[
                content,

                ft.Container(
                    top=6,
                    right=6,
                    height=32,
                    content=ft.Row(
                        spacing=0,
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.REMOVE,
                                icon_size=18,
                                tooltip="Réduire",
                                on_click=lambda e: minimize(),
                            ),

                            ft.IconButton(
                                icon=ft.Icons.CLOSE,
                                icon_size=18,
                                tooltip="Fermer",
                                on_click=lambda e: close(),
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )

    # =========================================================
    # FENÊTRE RÉDUITE
    # =========================================================

    minimized_window = ft.Container(
        left=left,
        top=top,
        width=width,
        height=44,
        opacity=1 if is_minimized else 0,
        scale=1 if is_minimized else 0.92,
        ignore_interactions=not is_minimized,
        animate_opacity=WINDOW_ANIMATION,
        animate_scale=WINDOW_ANIMATION,
        bgcolor="#111827",
        border_radius=8,
        content=ft.Row(
            expand=True,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    expand=True,
                    padding=ft.Padding.only(left=12),
                    content=ft.Text(
                        title,
                        size=14,
                        color=ft.Colors.WHITE,
                    ),
                ),

                ft.IconButton(
                    icon=ft.Icons.OPEN_IN_FULL,
                    icon_size=17,
                    tooltip="Restaurer",
                    on_click=lambda e: restore(),
                ),
            ],
        ),
    )

    # =========================================================
    # FENÊTRE FERMÉE
    # =========================================================

    launcher = ft.Container(
        left=left,
        top=top,
        width=width,
        height=44,
        opacity=1 if is_closed else 0,
        scale=1 if is_closed else 0.85,
        ignore_interactions=not is_closed,
        animate_opacity=WINDOW_ANIMATION,
        animate_scale=WINDOW_ANIMATION,
        alignment=ft.Alignment.CENTER,
        content=ft.IconButton(
            icon=ft.Icons.ADD,
            icon_size=28,
            tooltip=f"Ouvrir {title}",
            on_click=lambda e: reopen(),
        ),
    )

    # =========================================================
    # COMPOSITION
    # =========================================================

    return ft.Stack(
        expand=True,
        controls=[
            launcher,
            minimized_window,
            normal_window,
        ],
    )