"""Point d'entrée unique pour les fenêtres système du design system."""

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class SystemWindow(ft.Container):
    """Délègue la construction visuelle à la SystemWindow du thème choisi."""

    title: str = ""
    show_title: bool = True
    theme_name: str | None = None

    def init(self):
        target_name = self.theme_name or app_theme.current_name
        target_theme = app_theme.themes[target_name]

        # On construit directement le contenu via la classe du thème cible
        # sans instancier ni appeler init() sur un second contrôle Flet.
        impl = target_theme.SystemWindow(
            title=self.title,
            show_title=self.show_title,
            content=self.content,
        )
        # Empêche Flet de ré-exécuter init() une seconde fois si impl est monté
        impl.init = lambda: None

        self.content = impl.content
        self.bgcolor = impl.bgcolor
        self.gradient = impl.gradient
        self.border = impl.border
        self.border_radius = impl.border_radius
        self.shadow = impl.shadow
        self.padding = impl.padding
        self.clip_behavior = impl.clip_behavior