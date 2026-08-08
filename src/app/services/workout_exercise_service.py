"""Services métier liés à la saisie d'un exercice pendant une séance."""

from __future__ import annotations

from dataclasses import dataclass

from app.models import WorkoutExerciseRun, WorkoutSession
from app.state import AppState
from app.workout_flow import add_set_to_current_workout
from core.progression import should_increase_load


@dataclass(frozen=True)
class ExerciseInput:
    """Données saisies pour une série."""

    weight: float
    reps: int
    rir: float
    partials: float
    eccentrics: float
    side: str = "both"
    grip: str = "Normal"


@dataclass(frozen=True)
class LoadStatus:
    """Etat de la charge calculée pour un contexte d'exercice."""

    weight: float
    should_increase: bool
    message: str
    kind: str


def get_exercise_run(
    state: AppState,
    session_run_id: str,
) -> WorkoutExerciseRun:
    """Récupère l'occurrence d'exercice actuellement demandée."""

    workout = state.current_workout

    if workout is None:
        raise RuntimeError("Aucune séance active.")

    run = workout.run_by_id(session_run_id)

    if run is None:
        raise KeyError(
            f"Occurrence d'exercice inconnue : {session_run_id}"
        )

    return run


def get_last_weight(
    workout: WorkoutSession,
    run: WorkoutExerciseRun,
) -> float:
    """Retourne la dernière charge utilisée pour cette occurrence."""

    last_set = workout.last_set_for_run(run.session_run_id)

    if last_set is not None:
        return last_set.weight

    return run.base_weight


def get_default_reps(run: WorkoutExerciseRun) -> int:
    """Retourne le nombre de répétitions prérempli."""

    return run.rep_max if run.rep_max else run.rep_min


def get_sets_count(
    workout: WorkoutSession,
    run: WorkoutExerciseRun,
) -> int:
    """Retourne le nombre de séries enregistrées."""

    return len(workout.sets_for_run(run.session_run_id))


def get_load_status(
    state: AppState,
    run: WorkoutExerciseRun,
    *,
    weight: float,
    reps: int,
    side: str = "both",
    grip: str = "Normal",
) -> LoadStatus:
    """
    Détermine l'état de la charge pour le contexte courant.

    `side` et `grip` font partie du contexte de calcul de progression.

    RIR, partials et eccentrics ne sont volontairement pas transmis :
    ils n'interviennent pas dans la décision de charge.
    """

    increase = should_increase_load(
        state,
        exercise_id=run.exercise_id,
        weight=weight,
        reps=reps,
        execution_side=execution_side,
        grip=grip,
    )

    if increase:
        return LoadStatus(
            weight=weight,
            should_increase=True,
            message="Charge à augmenter selon votre progression.",
            kind="success",
        )

    if reps < run.rep_min:
        return LoadStatus(
            weight=weight,
            should_increase=False,
            message="Charge trop élevée.",
            kind="danger",
        )

    return LoadStatus(
        weight=weight,
        should_increase=False,
        message="Maintenir la charge.",
        kind="warning",
    )


def get_initial_load_context(
    state: AppState,
    run: WorkoutExerciseRun,
    *,
    side: str = "both",
    grip: str = "Normal",
) -> LoadStatus:
    """
    Détermine la charge à préremplir à l'ouverture de l'exercice.

    La charge reste affichée même lorsqu'une augmentation est recommandée.
    La notification est représentée par `should_increase`.
    """

    workout = state.current_workout

    if workout is None:
        raise RuntimeError("Aucune séance active.")

    weight = get_last_weight(workout, run)
    reps = get_default_reps(run)

    return get_load_status(
        state,
        run,
        weight=weight,
        reps=reps,
        execution_side=execution_side,
        grip=grip,
    )


def validate_set_input(
    exercise_input: ExerciseInput,
    *,
    unilateral: bool,
) -> str | None:
    """Valide les données avant leur enregistrement."""

    if exercise_input.weight <= 0:
        return "La charge doit être positive."

    if exercise_input.reps <= 0:
        return "Les répétitions doivent être supérieures à 0."

    if unilateral and exercise_input.side == "both":
        return "Choisissez la droite ou la gauche pour l'unilatéral."

    if exercise_input.rir < 0:
        return "Le RIR ne peut pas être négatif."

    if exercise_input.partials < 0:
        return "Le nombre de répétitions partielles ne peut pas être négatif."

    if exercise_input.eccentrics < 0:
        return "Le nombre de répétitions excentriques ne peut pas être négatif."

    return None


def add_exercise_set(
    state: AppState,
    run: WorkoutExerciseRun,
    exercise_input: ExerciseInput,
    *,
    unilateral: bool,
) -> int:
    """
    Enregistre une série.

    Le RIR, les partials et les eccentrics sont conservés comme
    informations statistiques. Ils n'interviennent pas dans le calcul
    de progression.
    """

    error = validate_set_input(
        exercise_input,
        unilateral=unilateral,
    )

    if error is not None:
        raise ValueError(error)

    side = exercise_input.side if unilateral else "both"

    return add_set_to_current_workout(
        state,
        session_run_id=run.session_run_id,
        exercise_id=run.exercise_id,
        weight=exercise_input.weight,
        reps=exercise_input.reps,
        rir=exercise_input.rir,
        partials=exercise_input.partials,
        eccentrics=exercise_input.eccentrics,
        execution_side=execution_side,
        grip=exercise_input.grip,
    )


def finish_exercise(
    state: AppState,
    run: WorkoutExerciseRun,
) -> None:
    """Marque l'exercice comme terminé."""

    workout = state.current_workout

    if workout is None:
        raise RuntimeError("Aucune séance active.")

    workout.complete_run(run.session_run_id)
    state.current_workout = workout