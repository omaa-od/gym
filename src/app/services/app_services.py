"""Conteneur des services métier accessibles par l'interface."""

from __future__ import annotations

from dataclasses import dataclass

from app.services.catalog_service import CatalogService
from app.services.database_transfer_service import DatabaseTransferService
from app.services.history_service import HistoryService
from app.services.progression_service import ProgressionService
from app.services.statistics_service import StatisticsService
from app.services.workout_service import WorkoutService


@dataclass
class AppServices:
    """Ensemble des services métier de l'application."""

    workout: WorkoutService
    progression: ProgressionService
    history: HistoryService
    statistics: StatisticsService
    catalog: CatalogService
    database_transfer: DatabaseTransferService