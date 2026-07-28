import flet as ft

from gui.widgets.system_panel import SystemPanel

from gui import theme


class StatCard(SystemPanel):

    """
    Petite carte utilisée pour afficher
    une statistique.
    """

    def __init__(

        self,
        title,
        value,

    ):

        body = ft.Text(

            str(value),
            size=30,
            weight=ft.FontWeight.BOLD,
            color=theme.TEXT,

        )

        super().__init__(

            title,
            body,
            width=180,

        )