"""Service de consultation de l'historique des séances."""

from __future__ import annotations

from datetime import datetime

from app.models import LastWorkoutSummary
from data.repositories import set_repository, workout_repository


class HistoryService:
    """Accès métier à l'historique des entraînements."""

    def list_workouts(self):
        """Retourne les séances enregistrées, de la plus récente à la plus ancienne."""

        return workout_repository.list_all()

    def get_workout(self, workout_id: int):
        """Retourne une séance précise."""

        return workout_repository.get_by_id(workout_id)

    def get_workout_sets(self, workout_id: int):
        """Retourne toutes les séries d'une séance."""

        return set_repository.list_for_workout(workout_id)

    def last_workout_summary(self) -> LastWorkoutSummary | None:
        """Construit le résumé de la dernière séance terminée."""

        workouts = workout_repository.list_completed(limit=1)

        if not workouts:
            return None

        workout = workouts[0]
        sets = set_repository.list_for_workout(workout.id)

        if not sets:
            return None

        started_at = datetime.fromtimestamp(workout.started_at)

        if workout.finished_at is not None:
            duration = max(
                0,
                workout.finished_at - workout.started_at,
            )
        else:
            duration = 0

        volume = sum(
            record.weight * record.reps
            for record in sets
            if not record.is_warmup
        )

        return LastWorkoutSummary(
            program=self._program_name(workout),
            date=started_at.strftime("%d/%m/%Y"),
            duration=self._format_duration(duration),
            volume=self._format_volume(volume),
            sets=sum(
                1
                for record in sets
                if not record.is_warmup
            ),
        )

    @staticmethod
    def _program_name(workout) -> str:
        programs = getattr(workout, "programs", ())

        if programs:
            return " + ".join(
                program.program_name_snapshot
                for program in programs
            )

        return "Séance"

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