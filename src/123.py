from __future__ import annotations

import flet as ft


# ================================================================
# TOPOLOGIE SPATIALE
#
#                         LIBRARY
#                            ↑
#                            │
#        WORKOUT ←──────── MENU ────────→ STATS
#                            │
#                            ↓
#                         HISTORY
#
# Chaque workspace possède sa propre pile persistante.
# ================================================================


class WorkspaceStack:
    """Pile persistante de vues appartenant à un workspace."""

    def __init__(
        self,
        name: str,
        root: ft.Control,
    ) -> None:
        self.name = name
        self.stack: list[ft.Control] = [root]

    @property
    def current(self) -> ft.Control:
        """Retourne la vue située au sommet de la pile."""

        return self.stack[-1]

    @property
    def depth(self) -> int:
        """Retourne la profondeur actuelle de la pile."""

        return len(self.stack)

    def push(self, control: ft.Control) -> None:
        """Ajoute une vue au sommet de la pile."""

        self.stack.append(control)

    def pop(self) -> bool:
        """
        Retire la vue située au sommet.

        La vue racine ne peut jamais être retirée.
        """

        if len(self.stack) <= 1:
            return False

        self.stack.pop()
        return True


class SpatialDemo:
    """
    Démonstration du système de navigation spatiale.

    Deux niveaux sont complètement indépendants :

    1. navigation spatiale entre les workspaces ;
    2. navigation interne dans la pile d'un workspace.
    """

    # ============================================================
    # INITIALISATION
    # ============================================================

    def __init__(self, page: ft.Page) -> None:

        self.page = page

        # --------------------------------------------------------
        # PAGE
        # --------------------------------------------------------

        self.page.title = "Gym Tracker — Spatial Demo"
        self.page.bgcolor = ft.Colors.BLACK
        self.page.padding = 0

        # --------------------------------------------------------
        # WORKSPACE COURANT
        # --------------------------------------------------------

        self.current_workspace = "menu"

        # --------------------------------------------------------
        # WORKSPACES
        # --------------------------------------------------------

        self.workspaces: dict[str, WorkspaceStack] = {}

        # --------------------------------------------------------
        # SURFACE D'AFFICHAGE
        # --------------------------------------------------------

        self.surface = ft.Container(
            expand=True,
            bgcolor=ft.Colors.BLACK,
            padding=0,
        )

        # --------------------------------------------------------
        # COUCHE GESTUELLE
        # --------------------------------------------------------

        self.gesture_layer = ft.GestureDetector(
            expand=True,
            on_horizontal_drag_end=self._on_horizontal_drag_end,
            on_vertical_drag_end=self._on_vertical_drag_end,
            content=self.surface,
        )

        # --------------------------------------------------------
        # CONSTRUCTION
        # --------------------------------------------------------

        self._create_workspaces()

        self.page.add(
            ft.SafeArea(
                expand=True,
                content=self.gesture_layer,
            )
        )

        self._render()

    # ============================================================
    # WORKSPACES
    # ============================================================

    def _create_workspaces(self) -> None:
        """Crée les cinq workspaces persistants."""

        self.workspaces["menu"] = WorkspaceStack(
            name="menu",
            root=self._create_menu(),
        )

        self.workspaces["workout"] = WorkspaceStack(
            name="workout",
            root=self._create_program_select(),
        )

        self.workspaces["stats"] = WorkspaceStack(
            name="stats",
            root=self._create_stats(),
        )

        self.workspaces["library"] = WorkspaceStack(
            name="library",
            root=self._create_library(),
        )

        self.workspaces["history"] = WorkspaceStack(
            name="history",
            root=self._create_history(),
        )

    # ============================================================
    # GENERIC SCREEN
    # ============================================================

    def _screen(
        self,
        title: str,
        content: ft.Control,
    ) -> ft.Control:
        """
        Construit une vue applicative.

        Il s'agit volontairement d'un Control classique et non
        d'un ft.View : ces écrans sont gérés par notre propre
        navigateur spatial.
        """

        return ft.Container(
            expand=True,
            bgcolor=ft.Colors.BLACK,
            padding=20,
            content=ft.Column(
                expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text(
                        title,
                        size=30,
                        weight=ft.FontWeight.BOLD,
                    ),

                    ft.Divider(),

                    ft.Container(
                        expand=True,
                        content=content,
                    ),
                ],
            ),
        )

    # ============================================================
    # MENU
    # ============================================================

    def _create_menu(self) -> ft.Control:

        return self._screen(
            "MENU",

            ft.Column(
                expand=True,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=24,
                controls=[
                    ft.Text(
                        "HUB SPATIAL",
                        size=25,
                        weight=ft.FontWeight.BOLD,
                    ),

                    ft.Text(
                        "←  WORKOUT        STATS  →",
                        size=18,
                        text_align=ft.TextAlign.CENTER,
                    ),

                    ft.Text(
                        "↑  LIBRARY        HISTORY  ↓",
                        size=18,
                        text_align=ft.TextAlign.CENTER,
                    ),

                    ft.Divider(),

                    ft.Text(
                        "Point central de navigation",
                        size=17,
                    ),

                    ft.Text(
                        "Les workspaces périphériques "
                        "conservent leur état.",
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
            ),
        )

    # ============================================================
    # WORKOUT — PROGRAM SELECT
    # ============================================================

    def _create_program_select(self) -> ft.Control:

        return self._screen(
            "WORKOUT",

            ft.Column(
                expand=True,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
                controls=[
                    ft.Text(
                        "PROGRAM SELECT",
                        size=24,
                    ),

                    ft.Text(
                        "UPPER A",
                        size=20,
                    ),

                    ft.Text(
                        "UPPER B",
                        size=20,
                    ),

                    ft.Text(
                        "LOWER A",
                        size=20,
                    ),

                    ft.Button(
                        "DÉMARRER UPPER A",
                        on_click=self._open_active_workout,
                    ),
                ],
            ),
        )

    # ============================================================
    # WORKOUT — ACTIVE WORKOUT
    # ============================================================

    def _create_active_workout(self) -> ft.Control:

        return self._screen(
            "WORKOUT",

            ft.Column(
                expand=True,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
                controls=[
                    ft.Text(
                        "SÉANCE ACTIVE",
                        size=24,
                    ),

                    ft.Text(
                        "Développé couché",
                        size=25,
                    ),

                    ft.Text(
                        "100 kg × 8",
                        size=30,
                    ),

                    ft.Text(
                        "Série 3 / 4",
                    ),

                    ft.Button(
                        "OUVRIR L'EXERCICE",
                        on_click=self._open_exercise,
                    ),
                ],
            ),
        )

    # ============================================================
    # WORKOUT — EXERCISE
    # ============================================================

    def _create_exercise(self) -> ft.Control:

        return self._screen(
            "WORKOUT",

            ft.Column(
                expand=True,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
                controls=[
                    ft.Text(
                        "EXERCICE",
                        size=24,
                    ),

                    ft.Text(
                        "Développé couché",
                        size=25,
                    ),

                    ft.Text(
                        "100 kg × 8",
                        size=30,
                    ),

                    ft.Text(
                        "Vue située au sommet "
                        "de la pile WORKOUT",
                        text_align=ft.TextAlign.CENTER,
                    ),

                    ft.Button(
                        "RETOUR À LA SÉANCE",
                        on_click=self._back_to_active_workout,
                    ),
                ],
            ),
        )

    # ============================================================
    # WORKOUT ACTIONS
    # ============================================================

    def _open_active_workout(
        self,
        e: ft.ControlEvent,
    ) -> None:
        """
        Program Select → Active Workout.

        La position spatiale reste WORKOUT.
        """

        self.workspaces["workout"].push(
            self._create_active_workout()
        )

        self._render()

    def _open_exercise(
        self,
        e: ft.ControlEvent,
    ) -> None:
        """
        Active Workout → Exercise.
        """

        self.workspaces["workout"].push(
            self._create_exercise()
        )

        self._render()

    def _back_to_active_workout(
        self,
        e: ft.ControlEvent,
    ) -> None:
        """
        Exercise → Active Workout.
        """

        self.workspaces["workout"].pop()

        self._render()

    # ============================================================
    # STATS
    # ============================================================

    def _create_stats(self) -> ft.Control:

        return self._screen(
            "STATS",

            ft.Column(
                expand=True,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
                controls=[
                    ft.Text(
                        "VOLUME",
                        size=18,
                    ),

                    ft.Text(
                        "8 420 kg",
                        size=36,
                    ),

                    ft.Divider(),

                    ft.Text(
                        "PROGRESSION",
                        size=18,
                    ),

                    ft.Text(
                        "+12,4 %",
                        size=30,
                    ),
                ],
            ),
        )

    # ============================================================
    # LIBRARY
    # ============================================================

    def _create_library(self) -> ft.Control:

        return self._screen(
            "LIBRARY",

            ft.Column(
                expand=True,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=15,
                controls=[
                    ft.Text(
                        "Développé couché",
                        size=19,
                    ),

                    ft.Text(
                        "Squat",
                        size=19,
                    ),

                    ft.Text(
                        "Tractions",
                        size=19,
                    ),

                    ft.Text(
                        "Rowing",
                        size=19,
                    ),

                    ft.Divider(),

                    ft.Button(
                        "AJOUTER EXERCICE",
                        on_click=self._open_editor,
                    ),
                ],
            ),
        )

    # ============================================================
    # LIBRARY — EDITOR
    # ============================================================

    def _create_editor(self) -> ft.Control:

        return self._screen(
            "LIBRARY",

            ft.Column(
                expand=True,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
                controls=[
                    ft.Text(
                        "AJOUTER EXERCICE",
                        size=24,
                    ),

                    ft.TextField(
                        label="Nom de l'exercice",
                        width=280,
                    ),

                    ft.Button(
                        "ENREGISTRER",
                        on_click=self._close_editor,
                    ),
                ],
            ),
        )

    def _open_editor(
        self,
        e: ft.ControlEvent,
    ) -> None:

        self.workspaces["library"].push(
            self._create_editor()
        )

        self._render()

    def _close_editor(
        self,
        e: ft.ControlEvent,
    ) -> None:

        self.workspaces["library"].pop()

        self._render()

    # ============================================================
    # HISTORY
    # ============================================================

    def _create_history(self) -> ft.Control:

        return self._screen(
            "HISTORY",

            ft.Column(
                expand=True,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
                controls=[
                    ft.Text(
                        "UPPER A",
                        size=25,
                    ),

                    ft.Text(
                        "58 min",
                    ),

                    ft.Text(
                        "8 420 kg",
                    ),

                    ft.Text(
                        "18 séries",
                    ),

                    ft.Divider(),

                    ft.Text(
                        "Historique consultable "
                        "pendant une séance active.",
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
            ),
        )

    # ============================================================
    # SPATIAL NAVIGATION
    # ============================================================

    def _navigate(
        self,
        destination: str,
    ) -> None:
        """
        Change de workspace.

        IMPORTANT :
        aucune pile n'est modifiée ici.
        """

        if destination not in self.workspaces:
            return

        if destination == self.current_workspace:
            return

        self.current_workspace = destination

        self._render()

    # ============================================================
    # RENDER
    # ============================================================

    def _render(self) -> None:
        """
        Affiche le sommet de la pile du workspace courant.

        Les workspaces ne sont jamais reconstruits.
        """

        workspace = self.workspaces[
            self.current_workspace
        ]

        self.surface.content = workspace.current

        self.surface.update()

    # ============================================================
    # HORIZONTAL SWIPE
    # ============================================================

    def _on_horizontal_drag_end(
        self,
        e: ft.DragEndEvent,
    ) -> None:

        velocity_x = e.velocity.x

        # Seuil minimal pour éviter les petits mouvements.
        if abs(velocity_x) < 250:
            return

        # --------------------------------------------------------
        # SWIPE GAUCHE
        # --------------------------------------------------------

        if velocity_x < 0:

            if self.current_workspace == "menu":
                self._navigate("workout")

            elif self.current_workspace == "stats":
                self._navigate("menu")

        # --------------------------------------------------------
        # SWIPE DROITE
        # --------------------------------------------------------

        else:

            if self.current_workspace == "workout":
                self._navigate("menu")

            elif self.current_workspace == "menu":
                self._navigate("stats")

    # ============================================================
    # VERTICAL SWIPE
    # ============================================================

    def _on_vertical_drag_end(
        self,
        e: ft.DragEndEvent,
    ) -> None:

        velocity_y = e.velocity.y

        if abs(velocity_y) < 250:
            return

        # --------------------------------------------------------
        # SWIPE HAUT
        # --------------------------------------------------------

        if velocity_y < 0:

            if self.current_workspace == "menu":
                self._navigate("library")

            elif self.current_workspace == "history":
                self._navigate("menu")

        # --------------------------------------------------------
        # SWIPE BAS
        # --------------------------------------------------------

        else:

            if self.current_workspace == "menu":
                self._navigate("history")

            elif self.current_workspace == "library":
                self._navigate("menu")


# ================================================================
# MAIN
# ================================================================


def main(page: ft.Page) -> None:
    SpatialDemo(page)


if __name__ == "__main__":
    ft.run(main)