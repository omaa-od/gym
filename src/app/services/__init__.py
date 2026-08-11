"""Services métier de l'application."""

from app.services.app_services import AppServices
from app.services.catalog_service import CatalogService
from app.services.container import create_app_services
# from app.services.exercise_service import ExerciseService
from app.services.history_service import HistoryService
from app.services.progression_service import ProgressionService
from app.services.statistics_service import StatisticsService
from app.services.workout_service import WorkoutService

__all__ = [
    "AppServices",
    "CatalogService",
    # "ExerciseService",
    "HistoryService",
    "ProgressionService",
    "StatisticsService",
    "WorkoutService",
    "create_app_services",
]