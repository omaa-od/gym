"""Calcul et préparation des statistiques d'entraînement."""

from __future__ import annotations

import time

from data.repositories import exercise_repository, set_repository


class StatisticsService:
    """Calcule les statistiques à partir des agrégations SQL."""

    DEFAULT_HISTORY_SESSIONS = 30
    DEFAULT_EXERCISE_SESSIONS = 12
    DEFAULT_MUSCLE_COUNT = 8
    DEFAULT_PERIOD_DAYS = 84

    def summary(self):
        """Résumé global de l'entraînement."""

        return set_repository.statistics_summary()

    def period_summary(self, days: int = DEFAULT_PERIOD_DAYS):
        """Résumé limité à une période récente."""

        start_at, end_at = self._period(days)
        return set_repository.statistics_summary(
            start_at=start_at,
            end_at=end_at,
        )

    def session_history(
        self,
        *,
        limit: int = DEFAULT_HISTORY_SESSIONS,
        days: int | None = None,
    ):
        """Retourne l'évolution agrégée des séances."""

        if days is None:
            return set_repository.statistics_sessions(
                limit=limit,
            )

        start_at, end_at = self._period(days)

        return set_repository.statistics_sessions(
            limit=limit,
            start_at=start_at,
            end_at=end_at,
        )

    def exercise_history(
        self,
        exercise_id: int,
        *,
        side: str = "both",
        grip: str = "normal",
        limit: int = DEFAULT_EXERCISE_SESSIONS,
    ):
        """Retourne l'évolution d'un exercice dans son contexte."""

        return set_repository.statistics_exercise(
            exercise_id,
            side=side,
            grip=grip,
            limit=limit,
        )

    def muscle_distribution(
        self,
        *,
        days: int | None = DEFAULT_PERIOD_DAYS,
        limit: int = DEFAULT_MUSCLE_COUNT,
    ):
        """Retourne la répartition du volume par muscle."""

        if days is None:
            return set_repository.statistics_muscles(
                limit=limit,
            )

        start_at, end_at = self._period(days)

        return set_repository.statistics_muscles(
            limit=limit,
            start_at=start_at,
            end_at=end_at,
        )

    def exercises(self):
        """Retourne les exercices disponibles pour le sélecteur."""

        return exercise_repository.list_all(active_only=True)

    @staticmethod
    def _period(days: int) -> tuple[int, int]:
        end_at = int(time.time())
        start_at = end_at - days * 24 * 60 * 60
        return start_at, end_at