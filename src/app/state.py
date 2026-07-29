"""Etat global temporaire de l'application."""

from dataclasses import dataclass, field

import flet as ft


@dataclass(frozen=True)
class LastWorkoutSummary:
    """Résumé minimal affiché sur le dashboard.

    Ces données sont temporaires pour la phase 4.
    Elles seront remplacées par les données provenant du core.
    """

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

    # Données temporaires de démonstration de la phase 4.
    # Dans la phase de connexion au core, elles seront alimentées
    # par les services réels de l'application.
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
