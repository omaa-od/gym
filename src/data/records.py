"""Enregistrements immuables retournés par les repositories."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExerciseRecord:
    id: int
    name: str
    muscle: str
    rep_min: int
    rep_max: int
    # sides: int
    select_grip: bool
    # base_weight: float
    active: bool


@dataclass(frozen=True)
class ProgramRecord:
    id: int
    name: str
    description: str | None
    active: bool


@dataclass(frozen=True)
class ProgramExerciseRecord:
    program_id: int
    exercise_id: int
    position: int
    target_sets: int
    rep_min: int | None
    rep_max: int | None
    rest_min: int | None
    rest_max: int | None
    comment: str | None


@dataclass(frozen=True)
class WorkoutRecord:
    id: int
    started_at: int
    finished_at: int | None
    duration: int | None
    status: str
    notes: str | None


@dataclass(frozen=True)
class SetLogRecord:
    id: int
    workout_id: int
    exercise_id: int
    program_id: int | None
    session_run_id: str | None
    set_number: int
    weight: float
    reps: int
    rir: float | None
    # partials : float | None
    # eccentric : float |None
    side: str
    grip: str
    is_warmup: bool
    created_at: int
