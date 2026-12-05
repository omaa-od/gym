import flet as ft

from ui.theme.themes import blue, yellow


class AppTheme:

    themes = {
        "blue": blue,
        "yellow": yellow,
    }

    def __init__(self):
        self.current_name = "yellow"
        self.current = self.themes[self.current_name]

    @property
    def colors(self):
        return self.current.Colors

    @property
    def dimensions(self):
        return self.current.Dimensions

    @property
    def typography(self):
        return self.current.Typography

    @property
    def animations(self):
        return self.current.Animations

    @property
    def system_window_class(self):
        return self.current.SystemWindow

    def set_theme(self, name: str):
        if name not in self.themes:
            raise ValueError(f"Thème inconnu : {name}")

        self.current_name = name
        self.current = self.themes[name]

    def page_theme(self) -> ft.Theme:
        return ft.Theme(
            color_scheme_seed=self.colors.primary,
            font_family=self.typography.font_family,
        )

    def dark_page_theme(self) -> ft.Theme:
        return ft.Theme(
            color_scheme_seed=self.colors.primary,
            font_family=self.typography.font_family,
        )


app_theme = AppTheme()