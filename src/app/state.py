"""Etat réactif partagé par l'application."""

from dataclasses import dataclass, field

import flet as ft

from app.models import LastWorkoutSummary, ProgressionItem, WorkoutSession


@ft.observable
@dataclass
class AppState:
    """Etat réactif partagé par les composants déclaratifs.

    L'objet stocke uniquement des données temporaires de l'interface :
    - sélection courante des programmes
    - séance en cours
    - résumé affiché sur le dashboard
    - petite zone de message status
    """

    active_workout_id: int | None = None
    selected_exercise_id: int | None = None
    selected_program_ids: tuple[int, ...] = ()
    current_workout: WorkoutSession | None = None

    animations_enabled: bool = True
    sound_enabled: bool = False
    is_loading: bool = False
    status_message: str | None = None

    last_workout: LastWorkoutSummary = field(
        default_factory=lambda: LastWorkoutSummary(
            program="Upper A",
            date="29/07/2026",
            duration="58 min",
            volume="8 420 kg",
            sets=18,
        )
    )

    progression_items: tuple[ProgressionItem, ...] = field(
        default_factory=lambda: (
            ProgressionItem(
                exercise="Lat Pulldown",
                current_weight="50 kg",
                status="Augmenter à la prochaine séance",
                status_kind="success",
            ),
            ProgressionItem(
                exercise="Chest Supported Row",
                current_weight="40 kg",
                status="Maintenir la charge",
                status_kind="warning",
            ),
            ProgressionItem(
                exercise="Lateral Raise",
                current_weight="10 kg",
                status="Charge de travail stable",
                status_kind="success",
            ),
        )
    )

    debug_counter: int = 0

    def increment_debug_counter(self, e=None) -> None:
        """Petit test réactif utilisé sur l'accueil."""

        self.debug_counter += 1

    def reset_workout(self) -> None:
        """Réinitialise l'état temporaire d'une séance."""

        self.active_workout_id = None
        self.selected_exercise_id = None
        self.selected_program_ids = ()
        self.current_workout = None
