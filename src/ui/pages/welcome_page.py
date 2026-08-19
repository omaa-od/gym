"""Page d'accueil de l'application."""

import asyncio
import flet as ft

from ui.pages.shared import page_content_shell
from data.paths import ASSETS_DIR


# =====================================================================
# WELCOME BUTTON
# =====================================================================


def welcome_button(on_click, offset, scale):
    """Retourne le bouton graphique de l'écran d'accueil."""

    return ft.Container(
        content=ft.Button(
            bgcolor=ft.Colors.TRANSPARENT,
            color=ft.Colors.TRANSPARENT,
            style=ft.ButtonStyle(
                enable_feedback=True,
                shape=ft.ContinuousRectangleBorder(radius=0),
                overlay_color=ft.Colors.TRANSPARENT,
            ),
            content=ft.Image(
                src=str(ASSETS_DIR / "images" / "welcome.png"),
                width=500,
                height=500,
            ),
            on_click=on_click,
        ),

        # -----------------------------------------------------------
        # Position
        # -----------------------------------------------------------

        offset=offset,

        animate_offset=ft.Animation(
            duration=300,
            curve=ft.AnimationCurve.EASE_OUT_CUBIC,
        ),

        # -----------------------------------------------------------
        # Taille
        # -----------------------------------------------------------

        scale=scale,

        animate_scale=ft.Animation(
            duration=300,
            curve=ft.AnimationCurve.EASE_OUT_CUBIC,
        ),
    )


# =====================================================================
# WELCOME PAGE
# =====================================================================


@ft.component
def WelcomePage():
    """Écran d'accueil de l'application."""

    page = ft.context.page
    route = ft.use_view_path()

    # ---------------------------------------------------------------
    # Position initiale
    # ---------------------------------------------------------------

    button_offset, set_button_offset = ft.use_state(
        ft.Offset(0, -3)
    )

    # ---------------------------------------------------------------
    # Taille initiale
    # ---------------------------------------------------------------

    button_scale, set_button_scale = ft.use_state(0.50)

    def open_home(e):
        page.navigate("/home")

    # ---------------------------------------------------------------
    # Animation d'entrée
    # ---------------------------------------------------------------

    async def animate_button():
        # Laisse Flet afficher le bouton dans son état initial
        await asyncio.sleep(0.1)

        # Position finale
        set_button_offset(ft.Offset(0, 0))

        # Taille finale
        set_button_scale(1.0)

    ft.use_effect(
        animate_button,
        [],
    )

    # ---------------------------------------------------------------
    # Contenu
    # ---------------------------------------------------------------

    button = welcome_button(
        on_click=open_home,
        offset=button_offset,
        scale=button_scale,
    )

    content = ft.Column(
        controls=[
            button,
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=0,
        tight=True,
    )

    return page_content_shell(
        route=route,
        content=content,
        can_pop=False,
        show_navigation=False,
    )