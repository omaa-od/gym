"""Outils visuels communs aux pages de test de la phase 3."""

from collections.abc import Sequence

import flet as ft

from backup.ui.components.system.app_background import AppBackground
from backup.ui.components.system.system_button import SystemButton
from backup.ui.components.system.system_window import SystemWindow
from backup.ui.theme.app_theme import app_theme


def placeholder_view(
    *,
    title: str,
    route: str,
    description: str,
    actions: Sequence[ft.Control] = (),
    can_pop: bool = True,
) -> ft.View:
    """Construit une View de test avec le nouveau design system.

    ResponsiveRow est volontairement utilisé ici :
    - XS : la fenêtre occupe toute la largeur ;
    - MD : elle occupe 8/12 colonnes ;
    - LG : elle occupe 6/12 colonnes.

    Cela nous donne un premier test réel du responsive sans ajouter encore
    de logique métier.
    """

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

    responsive_content = ft.ResponsiveRow(
        columns=12,
        controls=[
            ft.Container(
                content=window,
                col={
                    ft.ResponsiveRowBreakpoint.XS: 12,
                    ft.ResponsiveRowBreakpoint.SM: 11,
                    ft.ResponsiveRowBreakpoint.MD: 8,
                    ft.ResponsiveRowBreakpoint.LG: 6,
                    ft.ResponsiveRowBreakpoint.XL: 5,
                },
            )
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        run_spacing=app_theme.dimensions.spacing_md,
    )

    return ft.View(
        route=route,
        can_pop=can_pop,
        bgcolor=app_theme.colors.background,
        controls=[
            ft.SafeArea(
                expand=True,
                content=AppBackground(
                    content=ft.Container(
                        expand=True,
                        padding=app_theme.dimensions.page_padding,
                        alignment=ft.Alignment.CENTER,
                        content=responsive_content,
                    ),
                ),
            )
        ],
    )
