"""Gestionnaire des fenêtres flottantes du shell spatial."""

from __future__ import annotations

from dataclasses import dataclass, field

import flet as ft


@dataclass
class WindowEntry:
    """Fenêtre persistante appartenant à un workspace."""

    control: ft.Control
    visible: bool = True
    minimized: bool = False


@dataclass
class Workspace:
    """Ensemble cohérent de fenêtres affiché comme une page spatiale."""

    name: str
    windows: list[WindowEntry] = field(default_factory=list)


class WindowManager:
    """
    Gestionnaire central des fenêtres spatiales.

    Les contrôles sont créés une seule fois et restent dans l'arbre Flet.
    On ne remplace donc jamais le Stack racine après son montage.
    """

    def __init__(self):
        self.workspaces: list[Workspace] = []
        self.current_index: int = 0

    # ------------------------------------------------------------------
    # Workspaces
    # ------------------------------------------------------------------

    @property
    def current_workspace(self) -> Workspace:
        if not self.workspaces:
            raise RuntimeError("Aucun workspace n'est enregistré.")

        return self.workspaces[self.current_index]

    def add_workspace(self, workspace: Workspace) -> None:
        self.workspaces.append(workspace)

    def set_workspace(self, index: int) -> None:
        if not self.workspaces:
            return

        self.current_index = max(
            0,
            min(index, len(self.workspaces) - 1),
        )

    def next_workspace(self) -> None:
        if not self.workspaces:
            return

        self.current_index = min(
            self.current_index + 1,
            len(self.workspaces) - 1,
        )

    def previous_workspace(self) -> None:
        if not self.workspaces:
            return

        self.current_index = max(
            self.current_index - 1,
            0,
        )

    # ------------------------------------------------------------------
    # Fenêtres
    # ------------------------------------------------------------------

    def add_window(
        self,
        control: ft.Control,
        *,
        workspace: int | None = None,
        visible: bool = True,
    ) -> WindowEntry:

        if workspace is None:
            workspace = self.current_index

        entry = WindowEntry(
            control=control,
            visible=visible,
        )

        self.workspaces[workspace].windows.append(entry)

        return entry

    def show(self, entry: WindowEntry) -> None:
        entry.visible = True
        entry.minimized = False

        self._set_state(
            entry.control,
            visible=True,
            minimized=False,
        )

    def hide(self, entry: WindowEntry) -> None:
        entry.visible = False
        entry.minimized = False

        self._set_state(
            entry.control,
            visible=False,
            minimized=False,
        )

    def minimize(self, entry: WindowEntry) -> None:
        entry.visible = True
        entry.minimized = True

        self._set_state(
            entry.control,
            visible=True,
            minimized=True,
        )

    def restore(self, entry: WindowEntry) -> None:
        entry.visible = True
        entry.minimized = False

        self._set_state(
            entry.control,
            visible=True,
            minimized=False,
        )

    def toggle(self, entry: WindowEntry) -> None:
        if entry.minimized or not entry.visible:
            self.restore(entry)
        else:
            self.minimize(entry)

    @staticmethod
    def _set_state(
        control: ft.Control,
        *,
        visible: bool,
        minimized: bool,
    ) -> None:
        """
        Modifie l'état visuel d'une fenêtre sans la retirer
        de l'arbre Flet.
        """

        control.visible = visible
        control.disabled = not visible

        if minimized:
            control.opacity = 0
        else:
            control.opacity = 1

    # ------------------------------------------------------------------
    # Rendu
    # ------------------------------------------------------------------

    def build_controls(self) -> list[ft.Control]:
        """
        Retourne les contrôles du workspace courant.

        Important :
        cette méthode ne crée aucune fenêtre.
        Elle retourne uniquement les contrôles déjà existants.
        """

        if not self.workspaces:
            return []

        return [
            entry.control
            for entry in self.current_workspace.windows
        ]