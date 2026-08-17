"""Shell spatial principal de l'application."""

from __future__ import annotations

import flet as ft

from ui.components.system.system_window import SystemWindow
from ui.spatial.window import SpatialWindow
from ui.theme.app_theme import app_theme


class SpatialWorkspace:
    """Workspace contenant ses propres scènes verticales."""

    def __init__(self, name: str):
        self.name = name

        self.page_view = ft.PageView(
            expand=True,
            horizontal=False,
            selected_index=0,
            snap=True,
            pad_ends=False,
            keep_page=True,
        )

    def add_scene(self, scene: ft.Control) -> None:
        self.page_view.controls.append(scene)

    def build(self) -> ft.Control:
        return ft.Container(
            expand=True,
            bgcolor="#000000",
            content=self.page_view,
        )


@ft.control
class SpatialShell(ft.Container):
    """Shell spatial principal de l'application."""

    def init(self):

        self.expand = True
        self.padding = 0
        self.bgcolor = "#000000"

        # =========================================================
        # WORKSPACES
        # =========================================================

        self.workspaces: list[SpatialWorkspace] = []

        self._create_workspaces()

        # =========================================================
        # NAVIGATION HORIZONTALE
        # =========================================================

        self.page_view = ft.PageView(
            expand=True,
            horizontal=True,
            snap=True,
            selected_index=0,
            viewport_fraction=1.0,
            pad_ends=False,
            keep_page=True,
            controls=[
                workspace.build()
                for workspace in self.workspaces
            ],
        )

        # =========================================================
        # RACINE
        # =========================================================

        self.content = self.page_view

    # =============================================================
    # CRÉATION DES WORKSPACES
    # =============================================================

    def _create_workspaces(self) -> None:

        self._create_home()
        self._create_workout()
        self._create_library()
        self._create_statistics()

    # =============================================================
    # HELPERS
    # =============================================================

    @staticmethod
    def _scene(*controls: ft.Control) -> ft.Control:
        """
        Crée une scène verticale indépendante.

        Chaque workspace possède son propre PageView vertical.
        Chaque scène contient ses propres SpatialWindow.
        """

        return ft.Container(
            expand=True,
            bgcolor="#000000",
            padding=0,
            content=ft.Stack(
                expand=True,
                controls=list(controls),
            ),
        )

    @staticmethod
    def _window(
        content: ft.Control,
        *,
        left: float,
        top: float,
        width: float,
        height: float,
        title: str,
    ) -> ft.Control:
        """
        Crée une fenêtre interactive.

        SystemWindow = apparence.
        SpatialWindow = comportement.
        """

        return SpatialWindow(
            content=content,
            left=left,
            top=top,
            width=width,
            height=height,
            title=title,
        )

    # =============================================================
    # HOME
    # =============================================================

    def _create_home(self):

        workspace = SpatialWorkspace("home")

        # ---------------------------------------------------------
        # SCÈNE 1
        # ---------------------------------------------------------

        workspace.add_scene(
            self._scene(

                self._window(
                    SystemWindow(
                        title="GYM TRACKER",
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=16,
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.Text(
                                    "ACCUEIL",
                                    size=30,
                                    color=app_theme.colors.primary,
                                ),

                                ft.Text(
                                    "Votre espace d'entraînement",
                                    size=17,
                                    text_align=ft.TextAlign.CENTER,
                                ),

                                ft.Button(
                                    "DÉMARRER",
                                    on_click=self._start_workout,
                                ),
                            ],
                        ),
                    ),
                    left=20,
                    top=35,
                    width=300,
                    height=330,
                    title="GYM TRACKER",
                ),

                self._window(
                    SystemWindow(
                        title="DERNIÈRE SÉANCE",
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=12,
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.Text(
                                    "Upper A",
                                    size=25,
                                ),

                                ft.Text(
                                    "58 min",
                                    size=18,
                                ),

                                ft.Text(
                                    "8 420 kg",
                                    size=18,
                                ),

                                ft.Text(
                                    "18 séries",
                                    size=18,
                                ),
                            ],
                        ),
                    ),
                    left=20,
                    top=390,
                    width=290,
                    height=280,
                    title="DERNIÈRE SÉANCE",
                ),
            )
        )

        # ---------------------------------------------------------
        # SCÈNE 2
        # ---------------------------------------------------------

        workspace.add_scene(
            self._scene(

                self._window(
                    SystemWindow(
                        title="QUICK ACTIONS",
                        content=ft.Column(
                            spacing=14,
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.Button("Nouvelle séance"),
                                ft.Button("Dernière séance"),
                                ft.Button("Progression"),
                            ],
                        ),
                    ),
                    left=25,
                    top=80,
                    width=280,
                    height=300,
                    title="QUICK ACTIONS",
                ),
            )
        )

        self.workspaces.append(workspace)

    # =============================================================
    # WORKOUT
    # =============================================================

    def _create_workout(self):

        workspace = SpatialWorkspace("workout")

        workspace.add_scene(
            self._scene(

                self._window(
                    SystemWindow(
                        title="ENTRAÎNEMENT",
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=14,
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.Text(
                                    "SÉANCE ACTIVE",
                                    size=27,
                                ),

                                ft.Text(
                                    "Aucun exercice sélectionné",
                                    size=16,
                                    text_align=ft.TextAlign.CENTER,
                                ),

                                ft.Button(
                                    "EXERCICES",
                                    on_click=self._open_exercises,
                                ),
                            ],
                        ),
                    ),
                    left=20,
                    top=80,
                    width=300,
                    height=340,
                    title="ENTRAÎNEMENT",
                ),
            )
        )

        self.workspaces.append(workspace)

    # =============================================================
    # LIBRARY
    # =============================================================

    def _create_library(self):

        workspace = SpatialWorkspace("library")

        # ---------------------------------------------------------
        # SCÈNE 1
        # ---------------------------------------------------------

        workspace.add_scene(
            self._scene(

                self._window(
                    SystemWindow(
                        title="BIBLIOTHÈQUE",
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=12,
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.Text(
                                    "EXERCICES",
                                    size=27,
                                ),

                                ft.Button(
                                    "PARCOURIR",
                                    on_click=self._library_action,
                                ),

                                ft.Divider(),

                                ft.Text(
                                    "Développé couché",
                                    size=18,
                                ),

                                ft.Text(
                                    "Squat",
                                    size=18,
                                ),

                                ft.Text(
                                    "Tractions",
                                    size=18,
                                ),

                                ft.Text(
                                    "Rowing",
                                    size=18,
                                ),

                                ft.Text(
                                    "Développé militaire",
                                    size=18,
                                ),

                                ft.Text(
                                    "Curl incliné",
                                    size=18,
                                ),

                                ft.Text(
                                    "Extension triceps",
                                    size=18,
                                ),
                            ],
                        ),
                    ),
                    left=16,
                    top=30,
                    width=300,
                    height=350,
                    title="BIBLIOTHÈQUE",
                ),

                self._window(
                    SystemWindow(
                        title="PROGRAMMES",
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=12,
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.Text(
                                    "PROGRAMMES",
                                    size=25,
                                ),

                                ft.Text(
                                    "Vos programmes d'entraînement",
                                    size=16,
                                    text_align=ft.TextAlign.CENTER,
                                ),

                                ft.Button("UPPER A"),
                                ft.Button("UPPER B"),
                                ft.Button("LOWER A"),
                                ft.Button("LOWER B"),
                            ],
                        ),
                    ),
                    left=20,
                    top=400,
                    width=290,
                    height=300,
                    title="PROGRAMMES",
                ),
            )
        )

        # ---------------------------------------------------------
        # SCÈNE 2
        # ---------------------------------------------------------

        workspace.add_scene(
            self._scene(

                self._window(
                    SystemWindow(
                        title="EXERCICES",
                        content=ft.Column(
                            spacing=14,
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.Text(
                                    "Bench Press",
                                    size=24,
                                ),

                                ft.Button(
                                    "Sélectionner",
                                ),

                                ft.Divider(),

                                ft.Text(
                                    "Incline Dumbbell Press",
                                    size=22,
                                ),

                                ft.Button(
                                    "Sélectionner",
                                ),

                                ft.Divider(),

                                ft.Text(
                                    "Pull Up",
                                    size=22,
                                ),

                                ft.Button(
                                    "Sélectionner",
                                ),

                                ft.Divider(),

                                ft.Text(
                                    "Barbell Row",
                                    size=22,
                                ),

                                ft.Button(
                                    "Sélectionner",
                                ),
                            ],
                        ),
                    ),
                    left=16,
                    top=45,
                    width=300,
                    height=500,
                    title="EXERCICES",
                ),
            )
        )

        self.workspaces.append(workspace)

    # =============================================================
    # STATISTICS
    # =============================================================

    def _create_statistics(self):

        workspace = SpatialWorkspace("statistics")

        workspace.add_scene(
            self._scene(

                self._window(
                    SystemWindow(
                        title="STATISTIQUES",
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=14,
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.Text(
                                    "PROGRESSION",
                                    size=27,
                                ),

                                ft.Text(
                                    "Volume",
                                    size=18,
                                ),

                                ft.Text(
                                    "8 420 kg",
                                    size=30,
                                    color=app_theme.colors.primary,
                                ),

                                ft.Divider(),

                                ft.Text(
                                    "Force",
                                    size=18,
                                ),

                                ft.Text(
                                    "+12.4 %",
                                    size=27,
                                    color=app_theme.colors.primary,
                                ),
                            ],
                        ),
                    ),
                    left=20,
                    top=80,
                    width=300,
                    height=350,
                    title="STATISTIQUES",
                ),
            )
        )

        self.workspaces.append(workspace)

    # =============================================================
    # NAVIGATION HORIZONTALE
    # =============================================================

    async def next_workspace(self) -> None:

        await self.page_view.next_page(
            animation_duration=420,
            animation_curve=ft.AnimationCurve.EASE_OUT_CUBIC,
        )

    async def previous_workspace(self) -> None:

        await self.page_view.previous_page(
            animation_duration=420,
            animation_curve=ft.AnimationCurve.EASE_OUT_CUBIC,
        )

    # =============================================================
    # ACTIONS
    # =============================================================

    def _start_workout(self, e) -> None:

        self.page.run_task(
            self.next_workspace,
        )

    def _open_exercises(self, e) -> None:

        self.page.run_task(
            self.next_workspace,
        )

    def _library_action(self, e) -> None:

        print("Bibliothèque")