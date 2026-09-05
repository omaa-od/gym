"""Popup système du design system."""

from __future__ import annotations

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class SystemPopup(ft.AlertDialog):
    """Dialogue modal reprenant l'apparence visuelle de SystemWindow."""

    popup_title: str = ""
    show_title: bool = True

    def init(self):
        body = self.content

        # ------------------------------------------------------------------
        # Contenu interne de la fenêtre
        # ------------------------------------------------------------------

        inner_controls: list[ft.Control] = []

        # ------------------------------------------------------------------
        # Titre
        # ------------------------------------------------------------------

        if self.show_title and self.popup_title:
            inner_controls.append(
                ft.Container(
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        value=self.popup_title,
                        size=app_theme.typography.window_title_size,
                        weight=app_theme.typography.window_title_weight,
                        color=app_theme.colors.primary,
                        style=ft.TextStyle(
                            letter_spacing=(
                                app_theme.typography.window_title_spacing
                            ),
                        ),
                        text_align=ft.TextAlign.CENTER,
                    ),
                )
            )

            inner_controls.append(
                ft.Divider(
                    height=1,
                    color=app_theme.colors.border,
                )
            )

        # ------------------------------------------------------------------
        # Contenu
        # ------------------------------------------------------------------

        if body is not None:
            inner_controls.append(body)

        # ------------------------------------------------------------------
        # Boutons
        # ------------------------------------------------------------------

        if self.actions:
            inner_controls.append(
                ft.Column(
                    controls=list(self.actions),
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=app_theme.dimensions.spacing_md,
                    tight=True,
                )
            )

        # ------------------------------------------------------------------
        # Colonne interne
        #
        # Même comportement que SystemWindow :
        # la colonne prend uniquement la place nécessaire à son contenu.
        # ------------------------------------------------------------------

        inner_content = ft.Column(
            controls=inner_controls,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=app_theme.dimensions.spacing_md,
            tight=True,
        )

        # ------------------------------------------------------------------
        # Surface visuelle
        # ------------------------------------------------------------------

        surface = ft.Container(
            padding=0,
            border_radius=app_theme.dimensions.panel_radius,
            gradient=ft.RadialGradient(
                center=ft.Alignment.CENTER,
                radius=1.1,
                colors=[
                    "#2b6594",
                    "#2a5391",
                    app_theme.colors.surface,
                    "#000000",
                ],
                stops=[0.0, 0.35, 0.9, 1.0],
            ),
            shadow=ft.BoxShadow(
                blur_radius=14,
                spread_radius=3,
                color="#273692",
            ),
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Column(
                controls=[
                    ft.Stack(
                        fit=ft.StackFit.LOOSE,
                        controls=[
                            # ------------------------------------------------
                            # Décoration supérieure
                            # ------------------------------------------------

                            ft.Image(
                                top=0,
                                left=0,
                                right=0,
                                src=r"images\top.png",
                                fit=ft.BoxFit.FIT_WIDTH,
                            ),

                            # ------------------------------------------------
                            # Fenêtre interne
                            #
                            # Le titre, le contenu et les boutons sont
                            # intégralement contenus dans cette zone.
                            # ------------------------------------------------

                            ft.Container(
                                margin=20,
                                alignment=ft.Alignment.CENTER,
                                padding=app_theme.dimensions.panel_padding,
                                content=inner_content,
                            ),

                            # ------------------------------------------------
                            # Décoration inférieure
                            # ------------------------------------------------

                            ft.Image(
                                left=0,
                                right=0,
                                bottom=0,
                                src=r"images\bot.png",
                                fit=ft.BoxFit.FIT_WIDTH,
                            ),
                        ],
                    ),
                ],
                spacing=0,
                tight=True,
            ),
        )

        # ------------------------------------------------------------------
        # AlertDialog
        # ------------------------------------------------------------------

        self.content = surface
        self.modal = True

        # Désactive l'habillage visuel propre à AlertDialog.
        self.bgcolor = ft.Colors.TRANSPARENT
        self.content_padding = 0

        # Marge minimale entre la popup et les bords de l'écran.
        self.inset_padding = ft.Padding.symmetric(
            vertical=24,
            horizontal=24,
        )

        self.shape = ft.RoundedRectangleBorder(
            radius=app_theme.dimensions.panel_radius,
        )

        self.clip_behavior = ft.ClipBehavior.ANTI_ALIAS

        # Les actions natives du AlertDialog sont désactivées :
        # elles sont déjà intégrées à inner_content.
        self.actions = None
