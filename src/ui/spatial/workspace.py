"""Primitives de composition de l'espace spatial."""

from __future__ import annotations

import flet as ft


def window(
    content: ft.Control,
    *,
    left: float,
    top: float,
    width: float,
    height: float,
) -> ft.Control:
    """
    Positionne une fenêtre directement dans une scène.
    """

    return ft.Container(
        left=left,
        top=top,
        width=width,
        height=height,
        content=content,
    )


def scene(*windows: ft.Control) -> ft.Control:
    """
    Construit une scène spatiale.

    Les fenêtres sont directement placées dans le Stack afin que
    left/top fonctionnent correctement.
    """

    return ft.Container(
        expand=True,
        bgcolor=ft.Colors.BLACK,
        padding=0,

        content=ft.Stack(
            expand=True,
            controls=list(windows),
        ),
    )


def workspace(*scenes: ft.Control) -> ft.Control:
    """
    Workspace vertical.

    Un workspace contient plusieurs scènes parcourues verticalement.
    """

    return ft.PageView(
        expand=True,
        horizontal=False,
        selected_index=0,
        snap=True,
        pad_ends=False,
        keep_page=True,
        controls=list(scenes),
    )