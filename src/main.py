import flet as ft

from app.app import App
from ui.theme.app_theme import app_theme


def main(page: ft.Page) -> None:

    page.title = "Gym Tracker"

    page.theme_mode = ft.ThemeMode.DARK
    page.theme = app_theme.page_theme()
    page.dark_theme = app_theme.dark_page_theme()

    page.padding = 0
    page.spacing = 0

    page.fonts = {
        "Might": r"fonts\might\Might.ttf",
        "Karantina-Regular": r"fonts\Karantina\Karantina-Regular.ttf",
        "Karantina-Light": r"fonts\Karantina\Karantina-Light.ttf",
        "PF-Venue-Bold": r"fonts\pf-venue-font\pfvenue-bold-subset.otf",
    }

    page.render_views(App)


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")




# scp -P 8022 /home/omjay/gym/build/apk/gym.apk u0_a527@192.168.1.2:/storage/emulated/0/Download/
