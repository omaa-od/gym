"""Service métier des exercices."""

from __future__ import annotations

from app.models import CatalogExercise
from app.services.catalog_service import CatalogService


class ExerciseService:
    """Opérations métier relatives aux exercices."""

    def __init__(self, catalog: CatalogService) -> None:
        self.catalog = catalog

    def get(self, exercise_id: int) -> CatalogExercise:
        return self.catalog.get_exercise(exercise_id)

    def list(self) -> tuple[CatalogExercise, ...]:
        return self.catalog.list_exercises()