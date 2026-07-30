"""Composants et helpers communs à toutes les pages."""

from collections.abc import Sequence

import flet as ft

from ui.components.system.app_background import AppBackground
from ui.components.system.system_button import SystemButton
from ui.components.system.system_navigation import SystemNavigationBar
from ui.components.system.system_window import SystemWindow
from ui.theme.app_theme import app_theme


def page_content_shell(
    *,
    route: str,
    content: ft.Control,
    show_navigation: bool = True,
    can_pop: bool = True,
) -> ft.View:
    """Construit la View commune de l'application.

    La View assure quatre responsabilités purement visuelles :
    - SafeArea pour les zones système Android/iOS ;
    - background global ;
    - largeur responsive du contenu ;
    - navigation principale persistante sur les pages concernées.
    """

    responsive_content = ft.ResponsiveRow(
        columns=12,
        controls=[
            ft.Container(
                content=content,
                col={
                    ft.ResponsiveRowBreakpoint.XS: 12,
                    ft.ResponsiveRowBreakpoint.SM: 11,
                    ft.ResponsiveRowBreakpoint.MD: 10,
                    ft.ResponsiveRowBreakpoint.LG: 9,
                    ft.ResponsiveRowBreakpoint.XL: 8,
                },
            )
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        run_spacing=app_theme.dimensions.spacing_md,
    )

    return ft.View(
        route=route,
        scroll=ft.ScrollMode.HIDDEN,
        can_pop=can_pop,
        #fullscreen_dialog=True,
        bgcolor=app_theme.colors.background,
        navigation_bar=(
            SystemNavigationBar(current_route=route)
            if show_navigation
            else None
        ),
        controls=[
            ft.SafeArea(
                expand=True,
                content=AppBackground(
                    content=ft.Container(
                        expand=True,
                        padding=app_theme.dimensions.page_padding,
                        content=responsive_content,
                    ),
                ),
            )
        ],
    )


def placeholder_view(
    *,
    title: str,
    route: str,
    description: str,
    actions: Sequence[ft.Control] = (),
    can_pop: bool = True,
    show_navigation: bool = True,
) -> ft.View:
    """Construit une page temporaire avec le design system actuel."""

    action_controls = list(actions)

    content = ft.Column(
        controls=[
            ft.Text(
                value=title,
                size=app_theme.typography.title_size,
                weight=app_theme.typography.title_weight,
                color=app_theme.colors.text_primary,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                value=description,
                size=app_theme.typography.body_size,
                color=app_theme.colors.text_secondary,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                value=f"Route résolue : {route}",
                size=app_theme.typography.small_size,
                color=app_theme.colors.text_muted,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Container(
                height=1,
                bgcolor=app_theme.colors.border,
            ),
            ft.Column(
                controls=action_controls,
                spacing=app_theme.dimensions.spacing_sm,
            ),
        ],
        spacing=app_theme.dimensions.spacing_md,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        tight=True,
    )

    window = SystemWindow(
        title=title,
        content=content,
    )

    return page_content_shell(
        route=route,
        content=window,
        can_pop=can_pop,
        show_navigation=show_navigation,
    )
