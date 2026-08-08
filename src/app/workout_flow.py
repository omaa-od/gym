"""Orchestration du flux de séance entre l'état Flet et SQLite."""

from __future__ import annotations

from datetime import datetime

from app.catalog import get_program, list_exercises, ordered_program_ids
from app.models import LastWorkoutSummary, WorkoutSession
from app.state import AppState
from data.repositories import set_repository, workout_repository


def start_workout_from_selection(state: AppState) -> WorkoutSession:
    """Crée la séance en base puis son état observable pour le GUI."""

    selected_ids = ordered_program_ids(state.selected_program_ids)
    if not selected_ids:
        raise ValueError("Aucun programme sélectionné")

    selected_programs = tuple(get_program(program_id) for program_id in selected_ids)
    exercise_catalog = {exercise.id: exercise for exercise in list_exercises()}
    started_at = datetime.now()

    workout_id = workout_repository.create_with_programs(
        tuple((program.id, program.name) for program in selected_programs),
        started_at=int(started_at.timestamp()),
    )

    session = WorkoutSession.create(
        selected_programs,
        exercise_catalog,
        workout_id=workout_id,
        started_at=started_at,
    )

    state.active_workout_id = workout_id
    state.selected_program_ids = selected_ids
    state.current_workout = session
    state.status_message = f"Séance créée : {' + '.join(session.selected_program_names)}"
    return session


def add_set_to_current_workout(
    state: AppState,
    *,
    session_run_id: str,
    exercise_id: int,
    weight: float,
    reps: int,
    rir: float,
    partials=float,
    eccentrics=float,
    execution_side: str = "both",
    grip: str = "Normal",
    is_warmup: bool = False,
) -> int:
    """Persiste une série puis met à jour l'état observable."""

    session = state.current_workout
    if session is None:
        raise RuntimeError("Aucune séance active")

    run = session.run_by_id(session_run_id)
    if run is None:
        raise KeyError(f"Occurrence d'exercice inconnue : {session_run_id}")

    set_id = set_repository.insert(
        workout_id=session.workout_id,
        exercise_id=exercise_id,
        program_id=run.program_id,
        session_run_id=session_run_id,
        weight=weight,
        reps=reps,
        rir=rir,
        partials=partials,
        eccentrics=eccentrics,
        execution_side=execution_side,
        grip=grip,
        is_warmup=is_warmup,
    )

    session.add_set(
        session_run_id=session_run_id,
        exercise_id=exercise_id,
        weight=weight,
        reps=reps,
        rir=rir,
        partials=partials,
        eccentrics=eccentrics,
        execution_side=execution_side,
        grip=grip,
    )
    state.current_workout = session
    state.selected_exercise_id = exercise_id
    state.status_message = f"Série #{set_id} enregistrée."
    return set_id


def finish_or_purge_workout(state: AppState) -> LastWorkoutSummary | None:
    """Termine une séance non vide ou supprime entièrement une séance vide."""

    session = state.current_workout
    if session is None:
        state.status_message = "Aucune séance en cours."
        return None

    session.finish()
    summary = session.summary()

    if session.has_sets():
        workout_repository.finish(
            session.workout_id,
            finished_at=int((session.finished_at or datetime.now()).timestamp()),
        )
        state.last_workout = summary
        state.progression_items = session.progression_items()
        state.status_message = "Séance terminée et conservée dans SQLite."
    else:
        workout_repository.delete(session.workout_id)
        state.status_message = "Séance vide purgée de SQLite."

    state.reset_workout()
    return summary


def cancel_workout(state: AppState) -> None:
    """Supprime la séance et toutes ses séries via ON DELETE CASCADE."""

    session = state.current_workout
    if session is not None:
        session.purge()
        workout_repository.delete(session.workout_id)

    state.reset_workout()
    state.status_message = "Séance annulée et supprimée."


def update_dashboard_from_workout(state: AppState) -> None:
    """Prévisualise le résumé de la séance active sur l'accueil."""

    session = state.current_workout
    if session is None:
        return

    state.last_workout = session.summary()
    state.progression_items = session.progression_items()
