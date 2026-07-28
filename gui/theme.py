import flet as ft


# =====================================================
# COULEURS
# =====================================================

BACKGROUND = "#05070C"

PANEL = "#0D1320"

PRIMARY = "#41C8FF"

SECONDARY = "#1F8FFF"

TEXT = "#E6F5FF"

TEXT_SECONDARY = "#9EB7C7"

SUCCESS = "#4AE66B"

WARNING = "#FFD54F"

DANGER = "#FF6666"


# =====================================================
# DIMENSIONS
# =====================================================

RADIUS = 12

BORDER_WIDTH = 2

PADDING = 20

SPACING = 15


# =====================================================
# OMBRES
# =====================================================

GLOW = [
    ft.BoxShadow(
        blur_radius=20,
        spread_radius=1,
        color=PRIMARY,
        blur_style=ft.ShadowBlurStyle.OUTER,
    )
]