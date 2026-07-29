"""Fenêtre système principale du design system."""

import flet as ft

from backup.ui.theme.app_theme import app_theme


@ft.control
class SystemWindow(ft.Container):
    """Panneau visuel réutilisable pour les fenêtres de l'application.

    Le composant n'impose aucune largeur fixe : la page parente décide
    de sa largeur avec ResponsiveRow. Cela permet d'utiliser le même
    widget sur téléphone et sur écran de bureau.
    """

    title: str = ""
    show_title: bool = True

    def init(self):
        # Le contenu transmis au Container est récupéré avant de construire
        # la structure interne du panneau.
        body = self.content

        controls: list[ft.Control] = []

        if self.show_title and self.title:
            controls.append(
                ft.Text(
                    value=self.title,
                    size=app_theme.typography.window_title_size,
                    weight=app_theme.typography.window_title_weight,
                    color=app_theme.colors.primary,
                    style= ft.TextStyle(
                        letter_spacing= app_theme.typography.window_title_spacing,
                    ) 
                )
            )

            controls.append(
                ft.Divider(
                    height=1,
                    color=app_theme.colors.border,
                )
            )

        controls.append(
            ft.Container(
                content=body,
                padding=0,
            )
        )

        self.content = ft.Column(
            controls=controls,
            spacing=app_theme.dimensions.spacing_md,
            tight=True,
        )

        self.bgcolor = app_theme.colors.surface_transparent
        self.border = ft.Border.all(
            width=app_theme.dimensions.panel_border_width,
            color=app_theme.colors.border_active,
        )
        self.border_radius = app_theme.dimensions.panel_radius
        self.padding = app_theme.dimensions.panel_padding
        self.shadow = ft.BoxShadow(
            blur_radius=24,
            spread_radius=0,
            color="#5500BFFF",
        )
