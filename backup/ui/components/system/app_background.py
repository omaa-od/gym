"""Fond global de l'application."""

import flet as ft

from backup.ui.theme.app_theme import app_theme


@ft.control
class AppBackground(ft.Container):
    """Couche de fond réutilisable pour toutes les Views.

    Le composant reste volontairement simple en phase 3.
    Plus tard, il pourra accueillir une image, un overlay ou des effets.

    Le contenu fourni par le parent est conservé dans un Stack afin de
    pouvoir ajouter des couches visuelles sans modifier les pages.
    """

    def init(self):
        # Le contenu passé au Container devient la couche supérieure.
        page_content = self.content

        # Le fond est constitué de plusieurs couches simples.
        self.content = ft.Stack(
            expand=True,
            controls=[
                # Couche de fond uniforme.
                ft.Container(
                    expand=True,
                    bgcolor=app_theme.colors.background,
                ),
                # Halo discret pour éviter un écran totalement plat.
                ft.Container(
                    expand=True,
                    bgcolor=app_theme.colors.background_deep,
                    opacity=0.22,
                ),
                # Contenu réel de la page.
                ft.Container(
                    expand=True,
                    content=page_content,
                ),
            ],
        )

        self.bgcolor = app_theme.colors.background
        self.expand = True
        self.padding = 0
        self.alignment = ft.Alignment.CENTER
