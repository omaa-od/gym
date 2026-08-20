"""Calcul des statistiques d'entraînement."""

from __future__ import annotations

from data.repositories import set_repository


class StatisticsService:
    """Calcule les statistiques à partir des séries persistées."""

    def exercise_sets(
        self,
        exercise_id: int,
        *,
        limit: int = 100,
    ):
        return set_repository.list_for_exercise(
            exercise_id,
            limit=limit,
        )

    def total_volume(
        self,
        exercise_id: int | None = None,
        *,
        include_warmups: bool = False,
    ) -> float:
        if exercise_id is None:
            records = self._all_sets()
        else:
            records = set_repository.list_for_exercise(
                exercise_id,
                limit=100_000,
            )

        return sum(
            record.weight * record.reps
            for record in records
            if include_warmups or not record.is_warmup
        )

    def total_sets(
        self,
        exercise_id: int | None = None,
        *,
        include_warmups: bool = False,
    ) -> int:
        if exercise_id is None:
            records = self._all_sets()
        else:
            records = set_repository.list_for_exercise(
                exercise_id,
                limit=100_000,
            )

        return sum(
            1
            for record in records
            if include_warmups or not record.is_warmup
        )

    def best_weight(
        self,
        exercise_id: int,
        *,
        grip: str = "normal",
        side: str = "both",
    ) -> float:
        records = (
            record
            for record in set_repository.list_for_exercise(
                exercise_id,
                limit=100_000,
            )
            if record.grip == grip
            and record.side == side
            and not record.is_warmup
        )

        weights = [record.weight for record in records]

        return max(weights, default=0.0)

    def _all_sets(self):
        return set_repository.list_all()