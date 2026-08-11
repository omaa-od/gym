"""Conteneur des services métier accessibles par l'interface."""

from __future__ import annotations

from dataclasses import dataclass

# from app.services.exercise_service import ExerciseService
from app.services.history_service import HistoryService
from app.services.progression_service import ProgressionService
from app.services.statistics_service import StatisticsService
from app.services.workout_service import WorkoutService
from app.services.catalog_service import CatalogService


@dataclass
class AppServices:
    """Services métier partagés par l'application."""

    workout: WorkoutService
    progression: ProgressionService
    history: HistoryService
    statistics: StatisticsService
    catalog: CatalogService
    # exercises: ExerciseService