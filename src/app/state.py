"""Etat réactif partagé par l'application."""

from dataclasses import dataclass

import flet as ft

from app.models import LastWorkoutSummary, WorkoutSession
from ui.theme.app_theme import app_theme


@ft.observable
@dataclass
class AppState:
    """Etat réactif partagé par les composants déclaratifs.

    L'objet stocke uniquement les données temporaires ou mises en cache
    nécessaires à l'interface :

- sélection courante des programmes ;
- séance en cours ;
- résumé de la dernière séance ;
- préférences d'interface ;
- petite zone de message status.
    """

    active_workout_id: int | None = None

    selected_exercise_id: int | None = None

    selected_program_ids: tuple[int, ...] = ()

    current_workout: WorkoutSession | None = None

    last_workout: LastWorkoutSummary | None = None

    theme_name: str = "blue"

    animations_enabled: bool = True

    sound_enabled: bool = False

    is_loading: bool = False

    status_message: str | None = None

    def set_theme(self, name: str) -> None:
        """Met à jour le thème global et déclenche le re-rendu réactif."""

        app_theme.set_theme(name)
        self.theme_name = name

    def increment_debug_counter(self, e=None) -> None:
        """Petit test réactif utilisé sur l'accueil."""

        self.debug_counter += 1

    def reset_workout(self) -> None:
        """Réinitialise l'état temporaire d'une séance."""

        self.active_workout_id = None
        self.selected_exercise_id = None
        self.selected_program_ids = ()
        self.current_workout = None