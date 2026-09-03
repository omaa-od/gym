"""Construction des services et de leurs dépendances."""

from __future__ import annotations

from app.services.app_services import AppServices
from app.services.catalog_service import CatalogService
from app.services.database_transfer_service import DatabaseTransferService
from app.services.history_service import HistoryService
from app.services.progression_service import ProgressionService
from app.services.statistics_service import StatisticsService
from app.services.workout_service import WorkoutService


def create_app_services() -> AppServices:
    """Construit le graphe complet des services."""

    catalog = CatalogService()
    progression = ProgressionService(catalog)

    return AppServices(
        workout=WorkoutService(
            catalog=catalog,
            progression=progression,
        ),
        progression=progression,
        history=HistoryService(),
        statistics=StatisticsService(),
        catalog=catalog,
        database_transfer=DatabaseTransferService(),
    )