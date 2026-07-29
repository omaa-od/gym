"""Etat global temporaire de l'application."""

from dataclasses import dataclass

import flet as ft


@ft.observable
@dataclass
class AppState:
    """Etat réactif partagé par les composants déclaratifs.

    Cet objet ne remplace pas SQLite. Il contient uniquement les données
    temporaires nécessaires à l'interface pendant l'exécution.
    """

    active_workout_id: int | None = None
    selected_exercise_id: int | None = None
    selected_program_ids: tuple[int, ...] = ()

    animations_enabled: bool = True
    sound_enabled: bool = False
    is_loading: bool = False
    status_message: str | None = None

    # Champ temporaire utilisé pour vérifier que le Context et @observable
    # fonctionnent avant de brancher le véritable métier.
    debug_counter: int = 0

    def increment_debug_counter(self, e=None) -> None:
        """Modifie l'état ; les composants qui le lisent sont recalculés."""
        self.debug_counter += 1

    def reset_workout(self) -> None:
        """Réinitialise uniquement l'état temporaire d'une séance."""
        self.active_workout_id = None
        self.selected_exercise_id = None
        self.selected_program_ids = ()
