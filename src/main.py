"""Point d'entrée de l'application Flet."""

import flet as ft

from backup.app.app import App


def main(page: ft.Page) -> None:
    """Configure la Page Flet puis monte l'arbre déclaratif de Views."""

    page.title = "Gym Tracker"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0

    # AppRouter utilise manage_views=True.
    # Il faut donc render_views(), et non render() ou page.add().
    page.render_views(App)


if __name__ == "__main__":
    ft.run(main)