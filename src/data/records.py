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
    select_grip: bool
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
    partials: float | None
    eccentrics: float | None
    side: str
    grip: str
    is_warmup: bool
    created_at: int


@dataclass(frozen=True)
class StatisticsSummaryRecord:
    sessions: int
    sets: int
    exercises: int
    active_days: int
    complete_reps: int
    partial_reps: float
    volume: float
    max_weight: float


@dataclass(frozen=True)
class StatisticsSessionRecord:
    workout_id: int
    started_at: int
    volume: float
    sets: int
    complete_reps: int
    partial_reps: float


@dataclass(frozen=True)
class StatisticsExerciseRecord:
    workout_id: int
    started_at: int
    volume: float
    sets: int
    complete_reps: int
    partial_reps: float
    max_weight: float


@dataclass(frozen=True)
class StatisticsMuscleRecord:
    muscle: str
    volume: float
    sets: int