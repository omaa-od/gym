"""Etat global temporaire de l'application."""

from dataclasses import dataclass, field

import flet as ft


@dataclass(frozen=True)
class LastWorkoutSummary:
    """Résumé affiché sur le dashboard."""

    program: str
    date: str
    duration: str
    volume: str
    sets: int


@dataclass(frozen=True)
class ProgressionItem:
    """Une recommandation de progression affichée sur l'accueil."""

    exercise: str
    current_weight: str
    status: str
    status_kind: str = "success"


@ft.observable
@dataclass
class AppState:
    """État réactif partagé par les composants déclaratifs.

    L'état contient uniquement ce qui doit être conservé pendant la session
    de l'application. La persistance définitive viendra plus tard du core/DB.
    """

    active_workout_id: int | None = None
    selected_exercise_id: int | None = None
    selected_program_ids: tuple[int, ...] = ()
    completed_exercise_ids: tuple[int, ...] = ()

    animations_enabled: bool = True
    sound_enabled: bool = False
    is_loading: bool = False
    status_message: str | None = None

    # Préférences temporaires de l'exercice actuellement affiché.
    active_grip: str = "Normal"
    active_unilateral: bool = False

    # Etat du repos entre deux séries.
    rest_active: bool = False
    rest_remaining: int = 0
    rest_total: int = 0

    last_finished_summary: str | None = None

    # Données du dashboard. Elles resteront ici jusqu'à la connexion au core.
    last_workout: LastWorkoutSummary = field(
        default_factory=lambda: LastWorkoutSummary(
            program="Aucune séance",
            date="—",
            duration="—",
            volume="—",
            sets=0,
        )
    )

    progression_items: tuple[ProgressionItem, ...] = ()

    # Champ conservé pour tester le caractère réactif du socle.
    debug_counter: int = 0

    def increment_debug_counter(self, e=None) -> None:
        self.debug_counter += 1

    def reset_workout(self) -> None:
        """Réinitialise l'état temporaire d'une séance."""

        self.active_workout_id = None
        self.selected_exercise_id = None
        self.selected_program_ids = ()
        self.completed_exercise_ids = ()
        self.active_grip = "Normal"
        self.active_unilateral = False
        self.rest_active = False
        self.rest_remaining = 0
        self.rest_total = 0
