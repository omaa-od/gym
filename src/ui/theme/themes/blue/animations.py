"""Paramètres d'animation communs."""

import flet as ft


class Animations:
    """Durées et courbes centralisées.

    Les animations ne sont pas encore exploitées partout en phase 3,
    mais leurs valeurs sont déjà stabilisées pour éviter les nombres
    dispersés dans les widgets.
    """

    fast_ms = 120
    normal_ms = 220
    slow_ms = 420

    ease_out = ft.AnimationCurve.EASE_OUT_CUBIC
    ease_in_out = ft.AnimationCurve.EASE_IN_OUT
    decelerated = ft.AnimationCurve.DECELERATE
