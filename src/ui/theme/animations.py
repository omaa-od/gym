import flet as ft



class Animations:
    """
    Paramètres d'animation.

    Centraliser ici permet d'avoir une identité
    cohérente dans toute l'application.
    """


    # Durées

    fast = 150

    normal = 300

    slow = 600



    # Courbes

    appear = ft.AnimationCurve.EASE_OUT

    disappear = ft.AnimationCurve.EASE_IN


    popup = ft.AnimationCurve.DECELERATED


    smooth = ft.AnimationCurve.EASE_IN_OUT



    # Animations de widgets

    fade_duration = normal

    slide_duration = normal
