"""Modèles de données temporaires utilisés par la phase 5.

Ces dataclasses restent côté application/UI ; elles ne remplacent pas encore
SQLite. Leur rôle est de rendre le flux de séance fonctionnel dans le GUI
sans attendre l'intégration au core final.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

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
class HistorySet:
    """Série enregistrée appartenant à une séance historique."""

    id: int
    weight: float
    reps: int
    rir: float | None
    partials: float | None
    eccentrics: float | None
    side: str
    grip: str
    is_warmup: bool
    created_at: int


@dataclass(frozen=True)
class HistoryExercise:
    """Exercice réalisé au cours d'une séance historique."""

    exercise_id: int
    exercise_name: str
    muscle: str
    sets: tuple[HistorySet, ...]
    total_volume: float


@dataclass(frozen=True)
class HistorySessionSummary:
    """Résumé léger d'une séance historique."""

    workout_id: int
    started_at: datetime
    finished_at: datetime | None
    duration_seconds: int
    program_name: str
    exercise_count: int
    set_count: int


@dataclass(frozen=True)
class HistorySession:
    """Détail complet d'une séance historique."""

    workout_id: int
    started_at: datetime
    finished_at: datetime | None
    duration_seconds: int
    program_name: str
    exercises: tuple[HistoryExercise, ...]

@dataclass(frozen=True)
class HistorySetComparison:
    """Comparaison d'une série avec la séance précédente."""

    previous_weight: float
    previous_reps: int
    weight_delta: float
    reps_delta: int


@dataclass(frozen=True)
class HistorySet:
    """Série enregistrée appartenant à une séance historique."""

    id: int
    weight: float
    reps: int
    rir: float | None
    partials: float | None
    eccentrics: float | None
    side: str
    grip: str
    is_warmup: bool
    created_at: int
    comparison: HistorySetComparison | None = None


@dataclass(frozen=True)
class HistoryExercise:
    """Exercice réalisé au cours d'une séance historique."""

    exercise_id: int
    exercise_name: str
    muscle: str
    sets: tuple[HistorySet, ...]
    total_volume: float


@dataclass(frozen=True)
class HistorySessionSummary:
    """Résumé léger d'une séance historique."""

    workout_id: int
    started_at: datetime
    finished_at: datetime | None
    duration_seconds: int
    program_name: str
    exercise_count: int
    set_count: int


@dataclass(frozen=True)
class HistorySession:
    """Détail complet d'une séance historique."""

    workout_id: int
    started_at: datetime
    finished_at: datetime | None
    duration_seconds: int
    program_name: str
    exercises: tuple[HistoryExercise, ...]

        
@dataclass(frozen=True)
class CatalogExercise:
    """Définition d'un exercice dans le catalogue de démonstration."""

    id: int
    name: str
    muscle: str
    rep_range: tuple[int, int]
    select_grip: bool = False


@dataclass(frozen=True)
class ProgramExercisePrescription:
    """Prescription d'un exercice au sein d'un programme."""

    exercise_id: int
    target_sets: int
    rest_seconds: int
    comment: str | None = None


@dataclass(frozen=True)
class ProgramDefinition:
    """Programme de démonstration."""

    id: int
    name: str
    description: str
    exercises: tuple[ProgramExercisePrescription, ...]


@dataclass(frozen=True)
class WorkoutExerciseRun:
    """Instance d'exercice dans une séance en cours.

    Deux programmes peuvent contenir le même exercice :
    chaque occurrence reçoit donc un identifiant de session unique.
    """
    session_run_id: str
    program_id: int | None
    program_name: str | None
    program_position: int | None
    exercise_id: int
    exercise_name: str
    muscle: str
    rep_min: int
    rep_max: int
    target_sets: int
    rest_seconds: int
    comment: str | None
    select_grip: bool = False
    base_weight: float = 0.0
   


@dataclass(frozen=True)
class WorkoutSetRecord:
    """Série enregistrée dans la séance en cours."""

    session_run_id: str
    exercise_id: int
    weight: float
    reps: int
    rir: float
    partials: float
    eccentrics: float
    side: str = "both"
    grip: str = "normal"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat(sep=" "))


@ft.observable
@dataclass
class WorkoutSession:
    """Etat observable d'une séance active.

    L'objet n'écrit pas dans une base. Il garde seulement le contexte
    temporaire de la séance affichée dans l'interface.
    """

    workout_id: int
    started_at: datetime
    selected_program_ids: tuple[int, ...]
    selected_program_names: tuple[str, ...]
    exercise_runs: tuple[WorkoutExerciseRun, ...]

    active_run_id: str | None = None
    completed_run_ids: tuple[str, ...] = ()
    set_records: tuple[WorkoutSetRecord, ...] = ()
    rest_active: bool = False
    rest_seconds_remaining: int = 0
    current_grip: str = "normal"
    current_side: str = "both"
    finished_at: datetime | None = None
    purged: bool = False

    @classmethod
    def create(
        cls,
        selected_programs: tuple[ProgramDefinition, ...],
        exercise_catalog: dict[int, CatalogExercise],
        *,
        workout_id: int | None = None,
        started_at: datetime | None = None,
    ) -> WorkoutSession:
        """Construit une séance en conservant l'ordre des programmes."""

        run_list: list[WorkoutExerciseRun] = []

        for program in selected_programs:
            for position, prescription in enumerate(program.exercises, start=1):
                exercise = exercise_catalog[prescription.exercise_id]
                run_list.append(
                    WorkoutExerciseRun(
                        session_run_id=f"{program.id}-{position}-{exercise.id}",
                        program_id=program.id,
                        program_name=program.name,
                        program_position=position,
                        exercise_id=exercise.id,
                        exercise_name=exercise.name,
                        muscle=exercise.muscle,
                        rep_min=exercise.rep_range[0],
                        rep_max=exercise.rep_range[1],
                        target_sets=prescription.target_sets,
                        rest_seconds=prescription.rest_seconds,
                        comment=prescription.comment,
                        select_grip=exercise.select_grip,
                    )
                )

        now = started_at or datetime.now()

        return cls(
            workout_id=workout_id if workout_id is not None else int(now.timestamp()),
            started_at=now,
            selected_program_ids=tuple(program.id for program in selected_programs),
            selected_program_names=tuple(program.name for program in selected_programs),
            exercise_runs=tuple(run_list),
        )

    def run_by_id(self, session_run_id: str) -> WorkoutExerciseRun | None:
        """Retrouve une occurrence d'exercice dans la séance."""

        for run in self.exercise_runs:
            if run.session_run_id == session_run_id:
                return run
        return None

    def runs_for_program(self, program_id: int) -> tuple[WorkoutExerciseRun, ...]:
        """Retourne les occurrences liées à un programme précis."""

        return tuple(
            run for run in self.exercise_runs if run.program_id == program_id
        )

    def sets_for_run(self, session_run_id: str) -> tuple[WorkoutSetRecord, ...]:
        """Retourne toutes les séries enregistrées pour une occurrence."""

        return tuple(
            record
            for record in self.set_records
            if record.session_run_id == session_run_id
        )

    def last_set_for_run(self, session_run_id: str) -> WorkoutSetRecord | None:
        """Retourne la dernière série enregistrée pour une occurrence."""

        run_sets = self.sets_for_run(session_run_id)
        return run_sets[-1] if run_sets else None

    def add_set(
        self,
        *,
        session_run_id: str,
        exercise_id: int,
        weight: float,
        reps: int,
        rir: float,
        partials: float,
        eccentrics: float,
        side: str = "both",
        grip: str = "normal",
    ) -> None:
        """Ajoute une série à la séance observable."""

        self.set_records = self.set_records + (
            WorkoutSetRecord(
                session_run_id=session_run_id,
                exercise_id=exercise_id,
                weight=weight,
                reps=reps,
                rir=rir,
                partials=partials,
                eccentrics=eccentrics,
                side=side,
                grip=grip,
            ),
        )

        self.active_run_id = session_run_id
        self.current_side = side
        self.current_grip = grip

    def complete_run(self, session_run_id: str) -> None:
        """Marque une occurrence comme terminée."""

        if session_run_id in self.completed_run_ids:
            return

        self.completed_run_ids = self.completed_run_ids + (session_run_id,)

    def is_completed(self, session_run_id: str) -> bool:
        return session_run_id in self.completed_run_ids

    def has_sets(self) -> bool:
        return bool(self.set_records)

    def start_rest(self, seconds: int) -> None:
        """Déclenche l'affichage du repos."""

        self.rest_active = True
        self.rest_seconds_remaining = max(0, seconds)

    def stop_rest(self) -> None:
        """Stoppe le repos."""

        self.rest_active = False
        self.rest_seconds_remaining = 0

    def finish(self) -> None:
        """Termine la séance."""

        self.finished_at = datetime.now()
        self.stop_rest()

    def purge(self) -> None:
        """Marque la séance comme abandonnée."""

        self.purged = True
        self.finish()

    def duration_seconds(self) -> int:
        """Durée en secondes."""

        end = self.finished_at or datetime.now()
        return max(0, int((end - self.started_at).total_seconds()))

    def total_sets(self) -> int:
        return len(self.set_records)

    def total_volume(self) -> float:
        return sum(record.weight * record.reps for record in self.set_records)

    def add_manual_exercises(
        self,
        exercises: tuple[CatalogExercise, ...],
    ) -> None:
        """Ajoute des exercices provenant de la bibliothèque.

        Les exercices manuels appartiennent au groupe virtuel 0.
        Ils ne sont associés à aucun programme SQLite.
        """

        existing_manual_runs = [
            run
            for run in self.exercise_runs
            if run.program_id is None
        ]

        next_position = len(existing_manual_runs) + 1

        new_runs: list[WorkoutExerciseRun] = []

        for offset, exercise in enumerate(exercises):
            position = next_position + offset

            new_runs.append(
                WorkoutExerciseRun(
                    session_run_id=f"0-{position}-{exercise.id}",
                    program_id=None,
                    program_name=None,
                    program_position=position,
                    exercise_id=exercise.id,
                    exercise_name=exercise.name,
                    muscle=exercise.muscle,
                    rep_min=exercise.rep_range[0],
                    rep_max=exercise.rep_range[1],
                    target_sets=3,
                    rest_seconds=90,
                    comment=None,
                    select_grip=exercise.select_grip,
                )
            )

        self.exercise_runs = self.exercise_runs + tuple(new_runs)

    @staticmethod
    def _format_duration(seconds: int) -> str:
        minutes, secs = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        if hours:
            return f"{hours} h {minutes:02d} min"
        if minutes:
            return f"{minutes} min {secs:02d} s"
        return f"{secs} s"

    @staticmethod
    def _format_volume(volume: float) -> str:
        return f"{volume:,.0f} kg".replace(",", " ")

    def summary(self) -> LastWorkoutSummary:
        """Résumé compatible avec le dashboard."""

        return LastWorkoutSummary(
            program=" + ".join(self.selected_program_names),
            date=self.started_at.strftime("%d/%m/%Y"),
            duration=self._format_duration(self.duration_seconds()),
            volume=self._format_volume(self.total_volume()),
            sets=self.total_sets(),
        )


