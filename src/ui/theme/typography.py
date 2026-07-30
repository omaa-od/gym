"""Hiérarchie typographique du design system."""

import flet as ft


class Typography:
    """Paramètres typographiques communs.

    On conserve ici uniquement les propriétés de texte utilisées par
    les composants. Le nom de police pourra être remplacé plus tard
    quand les fonts finales seront ajoutées dans assets/fonts.
    """

    font_family = "Karantina-Light"
    # "Karantina-Regular"
   

    title_size = 30
    title_weight = ft.FontWeight.W_100
    title_spacing = 1.5

    window_title_size = 35
    window_title_weight = ft.FontWeight.BOLD
    window_title_spacing = 1.0

    section_size = 18
    section_weight = ft.FontWeight.W_600

    body_size = 14
    body_weight = ft.FontWeight.W_400

    small_size = 12
    small_weight = ft.FontWeight.W_400

    system_size = 12
    system_weight = ft.FontWeight.BOLD
    system_spacing = 1.2
