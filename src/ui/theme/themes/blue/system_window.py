
"""Configuration visuelle des fenêtres système du thème bleu."""


class SystemWindowStyle:
    # --------------------------------------------------
    # Décorations
    # --------------------------------------------------

    top_image = r"images\top.png"
    bottom_image = r"images\bot.png"

    # --------------------------------------------------
    # Dégradé
    # --------------------------------------------------

    gradient_radius = 1.1

    gradient_colors = (
        "#2B8FBA",
        "#123E58",
        "#0B1220",
        "#000000",
    )

    gradient_stops = (0.0, 0.35, 0.9, 1.0)

    # --------------------------------------------------
    # Ombre
    # --------------------------------------------------

    shadow_blur = 14
    shadow_spread = 3
    shadow_color = "#273592"

    # --------------------------------------------------
    # Conteneur
    # --------------------------------------------------

    decoration_margin = 20
    border_radius = 0
    padding = 18

    # --------------------------------------------------
    # Titre
    # --------------------------------------------------

    title_gradient_enabled = False

    title_gradient_colors = (
        "#A3A3C0",
        "#00000000",
        "#A3A3C0",
    )

    title_gradient_stops = (0.4, 0.5, 0.6)

    # --------------------------------------------------
    # Popup
    # --------------------------------------------------

    class Popup:
        inset_vertical = 24
        inset_horizontal = 24
