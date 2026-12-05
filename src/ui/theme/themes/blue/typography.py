
"""Hiérarchie typographique du design system."""

import flet as ft


class Typography:
    """Paramètres et transformations typographiques."""

    font_family = "Karantina-extended"

    uppercase = True

    # Transformation globale
    uppercase = True

    title_size = 52
    title_weight = ft.FontWeight.W_100
    title_spacing = 1.5

    window_title_size = 60
    window_title_weight = ft.FontWeight.W_100
    window_title_spacing = 1.0

    section_size = 45
    section_weight = ft.FontWeight.W_100

    body_size = 38
    body_weight = ft.FontWeight.W_100

    small_size = 20
    small_weight = ft.FontWeight.W_100

    system_size = 30
    system_weight = ft.FontWeight.W_100
    system_spacing = 1.2

    @classmethod
    def transform(cls, value: str) -> str:
        """Applique les transformations typographiques."""
        if cls.uppercase:
            return value.upper()
        return value

    @classmethod
    def text(cls, value: str, **kwargs) -> ft.Text:
        """Construit un texte selon le thème actif."""
        kwargs.setdefault("font_family", cls.font_family)

        return ft.Text(
            value=cls.transform(value),
            **kwargs,
        )
