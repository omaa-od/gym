"""Service métier responsable de l'orchestration des séances."""

from __future__ import annotations

from datetime import datetime

from app.models import LastWorkoutSummary, WorkoutSession
from app.services.catalog_service import CatalogService
from app.services.progression_service import ProgressionService
from app.state import AppState
from data.repositories import set_repository, workout_repository


class WorkoutService:
    """Orchestre le cycle de vie complet d'une séance."""

    def __init__(
        self,
        catalog: CatalogService,
        progression: ProgressionService,
    ) -> None:
        self.catalog = catalog
        self.progression = progression

    def start(self, state: AppState) -> WorkoutSession:
        """Crée une séance SQLite et son état métier temporaire."""

        selected_ids = self.catalog.ordered_program_ids(
            state.selected_program_ids
        )

        if not selected_ids:
            raise ValueError("Aucun programme sélectionné")

        selected_programs = tuple(
            self.catalog.get_program(program_id)
            for program_id in selected_ids
        )

        exercise_catalog = {
            exercise.id: exercise
            for exercise in self.catalog.list_exercises()
        }

        started_at = datetime.now()

        workout_id = workout_repository.create_with_programs(
            tuple(
                (program.id, program.name)
                for program in selected_programs
            ),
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
        state.selected_exercise_id = None
        state.status_message = (
            f"Séance créée : "
            f"{' + '.join(session.selected_program_names)}"
        )

        return session
    def add_manual_exercises(
        self,
        state: AppState,
        exercise_ids: tuple[int, ...],
    ) -> None:
        """Ajoute des exercices du catalogue à la séance active."""

        session = self._require_session(state)

        if not exercise_ids:
            return

        exercises = tuple(
            self.catalog.get_exercise(exercise_id)
            for exercise_id in exercise_ids
        )

        session.add_manual_exercises(exercises)

        state.current_workout = session
        state.status_message = (
            f"{len(exercises)} exercice(s) ajouté(s) à la séance."
        )

    def add_set(
        self,
        state: AppState,
        *,
        session_run_id: str,
        exercise_id: int,
        weight: float,
        reps: int,
        rir: float | None,
        partials: float | None,
        eccentrics: float | None,
        side: str = "both",
        grip: str = "normal",
        is_warmup: bool = False,
    ) -> int:
        """Enregistre une série en SQLite et dans la séance active."""

        session = self._require_session(state)

        run = session.run_by_id(session_run_id)

        if run is None:
            raise KeyError(
                f"Occurrence d'exercice inconnue : {session_run_id}"
            )

        if run.exercise_id != exercise_id:
            raise ValueError(
                "L'exercice fourni ne correspond pas à l'occurrence "
                "de séance."
            )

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
            side=side,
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
            side=side,
            grip=grip,
        )

        state.current_workout = session
        state.selected_exercise_id = exercise_id
        state.status_message = f"Série #{set_id} enregistrée."

        return set_id

    def complete_exercise(
        self,
        state: AppState,
        *,
        session_run_id: str,
    ) -> None:
        """Marque une occurrence d'exercice comme terminée."""

        session = self._require_session(state)

        if session.run_by_id(session_run_id) is None:
            raise KeyError(
                f"Occurrence d'exercice inconnue : {session_run_id}"
            )

        session.complete_run(session_run_id)
        state.current_workout = session

    def finish(
        self,
        state: AppState,
    ) -> LastWorkoutSummary | None:
        """Termine ou purge la séance active."""

        session = state.current_workout

        if session is None:
            state.status_message = "Aucune séance en cours."
            return None

        session.finish()
        summary = session.summary()

        if session.has_sets():
            workout_repository.finish(
                session.workout_id,
                finished_at=int(
                    (session.finished_at or datetime.now()).timestamp()
                ),
            )

            state.last_workout = summary

            state.status_message = (
                "Séance terminée et conservée dans SQLite."
            )
        else:
            workout_repository.delete(session.workout_id)
            state.status_message = "Séance vide purgée de SQLite."

        state.reset_workout()

        return summary

    def cancel(self, state: AppState) -> None:
        """Annule et supprime la séance active."""

        session = state.current_workout

        if session is not None:
            session.purge()
            workout_repository.delete(session.workout_id)

        state.reset_workout()
        state.status_message = "Séance annulée et supprimée."

    def update_dashboard(self, state: AppState) -> None:
        """Actualise le résumé de la séance active."""

        session = state.current_workout

        if session is None:
            return

        state.last_workout = session.summary()


    @staticmethod
    def _require_session(state: AppState) -> WorkoutSession:
        session = state.current_workout

        if session is None:
            raise RuntimeError("Aucune séance active")

        return session