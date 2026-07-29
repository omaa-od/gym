"""Affichage simple d'un repos chronométré."""

from __future__ import annotations

import asyncio

import flet as ft

from ui.theme.app_theme import app_theme


@ft.control
class RestCountdown(ft.Text):
    """Compteur visuel de repos qui s'auto-met à jour.

    Le contrôle suit le pattern documenté par Flet pour les composants
    qui se rafraîchissent eux-mêmes en tâche de fond.
    """

    seconds: int = 0
    finished_label: str = "Repos terminé"

    def did_mount(self):
        self._running = True
        self.page.run_task(self._countdown)

    def will_unmount(self):
        self._running = False

    def _format(self, seconds: int) -> str:
        minutes, secs = divmod(max(0, seconds), 60)
        return f"{minutes:02d}:{secs:02d}"

    async def _countdown(self):
        remaining = int(self.seconds)
        while self._running and remaining >= 0:
            self.value = (
                self.finished_label if remaining == 0 else f"Repos {self._format(remaining)}"
            )
            self.size = app_theme.typography.section_size
            self.weight = app_theme.typography.section_weight
            self.color = app_theme.colors.warning if remaining > 0 else app_theme.colors.success
            self.update()
            if remaining == 0:
                break
            await asyncio.sleep(1)
            remaining -= 1
