"""Helpers de flux de séance.

Cette couche relie l'état réactif de l'UI au catalogue de démonstration.
Aucune base de données n'est utilisée pendant la phase 5.
"""

from __future__ import annotations

from app.catalog import get_program, list_exercises, ordered_program_ids
from app.models import LastWorkoutSummary, ProgressionItem, WorkoutSession
from app.state import AppState


def start_workout_from_selection(state: AppState) -> WorkoutSession:
    """Crée la séance active à partir de la sélection actuelle."""

    selected_ids = ordered_program_ids(state.selected_program_ids)

    if not selected_ids:
        raise ValueError("Aucun programme sélectionné")

    selected_programs = tuple(get_program(pid) for pid in selected_ids)
    exercise_catalog = {exercise.id: exercise for exercise in list_exercises()}
    session = WorkoutSession.create(selected_programs, exercise_catalog)

    state.selected_program_ids = selected_ids
    state.current_workout = session
    state.status_message = f"Séance créée : {' + '.join(session.selected_program_names)}"

    return session


def finish_or_purge_workout(state: AppState) -> LastWorkoutSummary | None:
    """Termine la séance et, si elle contient des séries, met à jour le dashboard.

    Si aucune série n'a été enregistrée, la séance est simplement purgée.
    """

    session = state.current_workout
    if session is None:
        state.status_message = "Aucune séance en cours."
        return None

    session.finish()
    summary = session.summary()

    if session.has_sets():
        state.last_workout = summary
        state.progression_items = session.progression_items()
        state.status_message = "Séance terminée et synthèse mise à jour."
    else:
        state.status_message = "Séance annulée : aucune série enregistrée."

    state.reset_workout()
    return summary


def cancel_workout(state: AppState) -> None:
    """Abandonne la séance en cours sans la conserver."""

    session = state.current_workout
    if session is not None:
        session.purge()

    state.reset_workout()
    state.status_message = "Séance annulée."


def update_dashboard_from_workout(state: AppState) -> None:
    """Recalcule les données d'accueil depuis la séance active.

    Utile pour les tests si l'on veut prévisualiser le résultat sans
    terminer complètement la séance.
    """

    session = state.current_workout
    if session is None:
        return

    state.last_workout = session.summary()
    state.progression_items = session.progression_items()
