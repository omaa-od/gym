"""Hiérarchie typographique du design system."""

import flet as ft


class Typography:
    """Paramètres typographiques communs.

    On conserve ici uniquement les propriétés de texte utilisées par
    les composants. Le nom de police pourra être remplacé plus tard
    quand les fonts finales seront ajoutées dans assets/fonts.
    """

    font_family = "Karantina-extended"
    # font_family = "pf-venue-font"
    # "Karantina-Regular"
   

    title_size = 52
    title_weight = ft.FontWeight.NORMAL
    title_spacing = 1.5

    window_title_size = 60
    window_title_weight = ft.FontWeight.NORMAL
    window_title_spacing = 1.0

    section_size = 45
    section_weight = ft.FontWeight.NORMAL

    body_size = 38
    body_weight = ft.FontWeight.NORMAL

    small_size = 20
    small_weight = ft.FontWeight.NORMAL

    system_size = 30
    system_weight = ft.FontWeight.NORMAL
    system_spacing = 1.2
