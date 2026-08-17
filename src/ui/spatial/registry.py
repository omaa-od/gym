"""Registre spatial de l'application."""

from __future__ import annotations

import flet as ft

from ui.components.system.system_window import SystemWindow
from ui.spatial.window import SpatialWindow
from ui.spatial.workspace import scene, window, workspace


def demo_button(
    label: str,
    *,
    message: str | None = None,
) -> ft.Control:
    """Bouton de démonstration pour les interactions internes."""

    def on_click(_):
        print(
            message
            if message is not None
            else f"[SPATIAL] {label}"
        )

    return ft.Button(
        label,
        on_click=on_click,
    )


# ============================================================
# HOME
# ============================================================

def home_workspace() -> ft.Control:

    return workspace(

        # -----------------------------------------------------
        # Scène principale
        # -----------------------------------------------------

        scene(

            SpatialWindow(
                left=16,
                top=35,
                width=300,
                height=330,
                title="WORKOUT",

                content=SystemWindow(
                    title="WORKOUT",

                    content=ft.Column(
                        tight=True,
                        spacing=12,
                        controls=[
                            ft.Text(
                                "UPPER A",
                                size=26,
                            ),

                            ft.Text(
                                "Bench Press",
                                size=18,
                            ),

                            ft.Text(
                                "80 kg × 8",
                                size=24,
                            ),

                            demo_button(
                                "Continuer",
                                message="[WORKOUT] Continuer",
                            ),
                        ],
                    ),
                ),
            ),

            SpatialWindow(
                left=34,
                top=395,
                width=266,
                height=210,
                title="PROGRESSION",

                content=SystemWindow(
                    title="PROGRESSION",

                    content=ft.Column(
                        tight=True,
                        spacing=10,
                        controls=[
                            ft.Text(
                                "+2.5 kg",
                                size=34,
                            ),

                            ft.Text(
                                "Prochaine charge",
                                size=16,
                            ),
                        ],
                    ),
                ),
            ),
        ),

        # -----------------------------------------------------
        # Scène secondaire accessible par swipe vertical
        # -----------------------------------------------------

        scene(

            SpatialWindow(
                left=25,
                top=80,
                width=280,
                height=300,
                title="QUICK ACTIONS",

                content=SystemWindow(
                    title="QUICK ACTIONS",

                    content=ft.Column(
                        tight=True,
                        spacing=12,
                        controls=[
                            demo_button("Nouvelle séance"),
                            demo_button("Dernière séance"),
                            demo_button("Progression"),
                        ],
                    ),
                ),
            ),
        ),
    )


# ============================================================
# STATISTICS
# ============================================================

def statistics_workspace() -> ft.Control:

    return workspace(

        scene(

            SpatialWindow(
                left=16,
                top=35,
                width=300,
                height=330,
                title="STATISTICS",

                content=SystemWindow(
                    title="STATISTICS",

                    content=ft.Column(
                        tight=True,
                        spacing=12,
                        controls=[
                            ft.Text(
                                "8 420 kg",
                                size=34,
                            ),

                            ft.Text(
                                "Volume total",
                                size=18,
                            ),

                            ft.Divider(),

                            ft.Text(
                                "18 séries",
                                size=24,
                            ),
                        ],
                    ),
                ),
            ),

            SpatialWindow(
                left=34,
                top=395,
                width=266,
                height=210,
                title="TREND",

                content=SystemWindow(
                    title="TREND",

                    content=ft.Column(
                        tight=True,
                        spacing=12,
                        controls=[
                            ft.Text(
                                "Progression",
                                size=22,
                            ),

                            demo_button("Détails"),
                        ],
                    ),
                ),
            ),
        ),

        scene(

            SpatialWindow(
                left=25,
                top=70,
                width=280,
                height=430,
                title="VOLUME",

                content=SystemWindow(
                    title="VOLUME",

                    content=ft.Column(
                        tight=True,
                        spacing=14,
                        controls=[
                            ft.Text(
                                "Cette semaine",
                                size=18,
                            ),

                            ft.Text(
                                "24 850 kg",
                                size=34,
                            ),

                            ft.Text(
                                "+8.4 %",
                                size=24,
                            ),

                            demo_button("Historique"),
                        ],
                    ),
                ),
            ),
        ),
    )


# ============================================================
# HISTORY
# ============================================================

def history_workspace() -> ft.Control:

    return workspace(

        scene(

            SpatialWindow(
                left=16,
                top=35,
                width=300,
                height=380,
                title="HISTORY",

                content=SystemWindow(
                    title="HISTORY",

                    content=ft.Column(
                        tight=True,
                        spacing=12,
                        controls=[
                            ft.Text(
                                "29/07/2026",
                                size=20,
                            ),

                            ft.Text(
                                "UPPER A",
                                size=28,
                            ),

                            ft.Text(
                                "58 min",
                                size=20,
                            ),

                            ft.Divider(),

                            ft.Text(
                                "8 420 kg",
                                size=26,
                            ),

                            demo_button(
                                "Voir la séance",
                                message="[HISTORY] Details",
                            ),
                        ],
                    ),
                ),
            ),
        ),

        scene(

            SpatialWindow(
                left=25,
                top=60,
                width=280,
                height=460,
                title="WORKOUT DETAILS",

                content=SystemWindow(
                    title="WORKOUT DETAILS",

                    content=ft.Column(
                        tight=True,
                        spacing=12,
                        controls=[
                            ft.Text(
                                "Bench Press",
                                size=24,
                            ),

                            ft.Text(
                                "80 kg × 8",
                                size=22,
                            ),

                            ft.Text(
                                "80 kg × 7",
                                size=22,
                            ),

                            ft.Text(
                                "77.5 kg × 9",
                                size=22,
                            ),
                        ],
                    ),
                ),
            ),
        ),
    )


# ============================================================
# LIBRARY
# ============================================================

def library_workspace() -> ft.Control:

    return workspace(

        scene(

            SpatialWindow(
                left=16,
                top=35,
                width=300,
                height=280,
                title="LIBRARY",

                content=SystemWindow(
                    title="LIBRARY",

                    content=ft.Column(
                        tight=True,
                        spacing=12,
                        controls=[
                            ft.Text(
                                "EXERCISES",
                                size=26,
                            ),

                            ft.Text(
                                "124 exercices",
                                size=18,
                            ),

                            demo_button(
                                "Ouvrir",
                                message="[LIBRARY] Exercises",
                            ),
                        ],
                    ),
                ),
            ),

            SpatialWindow(
                left=34,
                top=340,
                width=266,
                height=240,
                title="PROGRAMS",

                content=SystemWindow(
                    title="PROGRAMS",

                    content=ft.Column(
                        tight=True,
                        spacing=12,
                        controls=[
                            ft.Text(
                                "6 programmes",
                                size=26,
                            ),

                            demo_button(
                                "Ouvrir",
                                message="[LIBRARY] Programs",
                            ),
                        ],
                    ),
                ),
            ),
        ),

        scene(

            SpatialWindow(
                left=16,
                top=45,
                width=300,
                height=500,
                title="EXERCISES",

                content=SystemWindow(
                    title="EXERCISES",

                    content=ft.Column(
                        tight=True,
                        spacing=12,
                        controls=[
                            ft.Text(
                                "Bench Press",
                                size=24,
                            ),

                            demo_button("Sélectionner"),

                            ft.Divider(),

                            ft.Text(
                                "Incline Dumbbell Press",
                                size=22,
                            ),

                            demo_button("Sélectionner"),

                            ft.Divider(),

                            ft.Text(
                                "Pull Up",
                                size=22,
                            ),

                            demo_button("Sélectionner"),
                        ],
                    ),
                ),
            ),
        ),
    )


WORKSPACES = (
    home_workspace,
    statistics_workspace,
    history_workspace,
    library_workspace,
)