"""Point d'entrée de l'application Flet."""

import flet as ft

from app.app import App
from ui.theme.app_theme import app_theme
from ui.theme.typography import Typography


def main(page: ft.Page) -> None:
    """Configure la Page Flet puis monte l'arbre déclaratif de Views."""

    page.title = "Gym Tracker"
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = app_theme.page_theme()
    page.dark_theme = app_theme.dark_page_theme()
    page.padding = 0
    page.spacing = 0
    page.window.width = 333
    page.window.height = 741
    page.fonts = {
        "Might" : r"fonts\might\Might.ttf",
        "Karantina-Regular" : r"fonts\Karantina\Karantina-Regular.ttf",
        "Karantina-Light" : r"fonts\Karantina\Karantina-Light.ttf",
        "PF-Venue-Bold" : r"fonts\pf-venue-font\pfvenue-bold-subset.otf"
    }

    # Le Router officiel gère la pile des Views et la navigation mobile.
    page.render_views(App)


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
