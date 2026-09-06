"""Service de consultation de l'historique des séances."""

from __future__ import annotations

from datetime import datetime

from app.models import (
    HistoryExercise,
    HistorySession,
    HistorySessionSummary,
    HistorySet,
    HistorySetComparison,
    LastWorkoutSummary,
)
from data.repositories import (
    history_repository,
    set_repository,
    workout_repository,
)


PROGRAM_CYCLE = (
    "Dos A",
    "Pecs A",
    "Jambes A",
    "Dos B",
    "Pecs B",
    "Jambes B",
    "Pecs C",
)


class HistoryService:
    """Accès métier à l'historique des entraînements."""

    # ------------------------------------------------------------------
    # Historique
    # ------------------------------------------------------------------

    def list_sessions(
        self,
        limit: int = 100,
    ) -> tuple[HistorySessionSummary, ...]:
        """Retourne les séances terminées sous forme de résumés."""

        rows = history_repository.list_session_summaries(limit)

        return tuple(
            HistorySessionSummary(
                workout_id=int(row["workout_id"]),
                started_at=datetime.fromtimestamp(
                    int(row["started_at"])
                ),
                finished_at=(
                    datetime.fromtimestamp(
                        int(row["finished_at"])
                    )
                    if row["finished_at"] is not None
                    else None
                ),
                duration_seconds=int(
                    row["duration_seconds"] or 0
                ),
                program_name=str(row["program_name"]),
                exercise_count=int(
                    row["exercise_count"] or 0
                ),
                set_count=int(
                    row["set_count"] or 0
                ),
            )
            for row in rows
        )

    def get_session(
        self,
        workout_id: int,
    ) -> HistorySession | None:
        """Retourne le détail complet d'une séance."""

        rows = history_repository.get_session(workout_id)

        if not rows:
            return None

        previous_rows = history_repository.list_previous_sets(
            workout_id
        )

        previous_sets = self._group_previous_sets(
            previous_rows
        )

        exercises = self._build_history_exercises(
            rows,
            previous_sets,
        )

        first = rows[0]

        return HistorySession(
            workout_id=int(first["workout_id"]),
            started_at=datetime.fromtimestamp(
                int(first["started_at"])
            ),
            finished_at=(
                datetime.fromtimestamp(
                    int(first["finished_at"])
                )
                if first["finished_at"] is not None
                else None
            ),
            duration_seconds=int(
                first["duration_seconds"] or 0
            ),
            program_name=str(first["program_name"]),
            exercises=tuple(exercises),
        )

    @staticmethod
    def _group_previous_sets(
        rows: tuple[dict, ...],
    ) -> dict[tuple[int, str, str], list[dict]]:
        """Regroupe les séries précédentes par exercice/côté/prise."""

        grouped: dict[
            tuple[int, str, str],
            list[dict],
        ] = {}

        for row in rows:
            key = (
                int(row["exercise_id"]),
                str(row["side"]),
                str(row["grip"]),
            )

            grouped.setdefault(key, []).append(row)

        return grouped

    def _build_history_exercises(
        self,
        rows: tuple[dict, ...],
        previous_sets: dict[tuple[int, str, str], list[dict]],
    ) -> list[HistoryExercise]:
        """Construit les exercices historiques et leurs comparaisons."""

        grouped: dict[
            tuple[int | None, str | None, int],
            list[dict],
        ] = {}

        for row in rows:
            key = (
                row["program_id"],
                row["session_run_id"],
                int(row["exercise_id"]),
            )

            grouped.setdefault(key, []).append(row)

        exercises: list[HistoryExercise] = []

        for group_rows in grouped.values():
            first = group_rows[0]

            comparison_key = (
                int(first["exercise_id"]),
                str(first["side"]),
                str(first["grip"]),
            )

            reference_sets = previous_sets.get(
                comparison_key,
                [],
            )

            comparison_pool = list(reference_sets)

            history_sets: list[HistorySet] = []

            for row in group_rows:
                comparison = None

                if not bool(row["is_warmup"]):
                    reference = self._find_best_reference_set(
                        current_weight=float(row["weight"]),
                        current_reps=int(row["reps"]),
                        candidates=comparison_pool,
                    )

                    if reference is not None:
                        comparison_pool.remove(reference)

                        previous_weight = float(
                            reference["weight"]
                        )
                        previous_reps = int(
                            reference["reps"]
                        )

                        comparison = HistorySetComparison(
                            previous_weight=previous_weight,
                            previous_reps=previous_reps,
                            weight_delta=(
                                float(row["weight"])
                                - previous_weight
                            ),
                            reps_delta=(
                                int(row["reps"])
                                - previous_reps
                            ),
                        )

                history_sets.append(
                    HistorySet(
                        id=int(row["set_id"]),
                        weight=float(row["weight"]),
                        reps=int(row["reps"]),
                        rir=(
                            float(row["rir"])
                            if row["rir"] is not None
                            else None
                        ),
                        partials=(
                            float(row["partials"])
                            if row["partials"] is not None
                            else None
                        ),
                        eccentrics=(
                            float(row["eccentrics"])
                            if row["eccentrics"] is not None
                            else None
                        ),
                        side=str(row["side"]),
                        grip=str(row["grip"]),
                        is_warmup=bool(row["is_warmup"]),
                        created_at=int(row["created_at"]),
                        comparison=comparison,
                    )
                )

            total_volume = sum(
                record.weight * record.reps
                for record in history_sets
                if not record.is_warmup
            )

            exercises.append(
                HistoryExercise(
                    exercise_id=int(first["exercise_id"]),
                    exercise_name=str(
                        first["exercise_name"]
                    ),
                    muscle=str(first["muscle"]),
                    sets=tuple(history_sets),
                    total_volume=total_volume,
                )
            )

        return exercises

    @staticmethod
    def _find_best_reference_set(
        *,
        current_weight: float,
        current_reps: int,
        candidates: list[dict],
    ) -> dict | None:
        """Trouve la série précédente la plus comparable.

        Priorité :
        1. distance de charge ;
        2. distance de répétitions ;
        3. numéro de série ;
        4. identifiant SQL, pour rendre le résultat déterministe.
        """

        if not candidates:
            return None

        return min(
            candidates,
            key=lambda candidate: (
                abs(
                    float(candidate["weight"])
                    - current_weight
                ),
                abs(
                    int(candidate["reps"])
                    - current_reps
                ),
                int(candidate["set_number"]),
                int(candidate["set_id"]),
            ),
        )

    # ------------------------------------------------------------------
    # API historique existante
    # ------------------------------------------------------------------

    def list_workouts(self):
        """Retourne toutes les séances, de la plus récente à la plus ancienne."""

        return workout_repository.list_all()

    def get_workout(self, workout_id: int):
        """Retourne une séance précise."""

        return workout_repository.get_by_id(workout_id)

    def get_workout_sets(self, workout_id: int):
        """Retourne toutes les séries d'une séance."""

        return set_repository.list_for_workout(workout_id)

    # ------------------------------------------------------------------
    # Cycle des programmes
    # ------------------------------------------------------------------

    @staticmethod
    def _cycle_program_from_snapshot(
        program_name: str | None,
    ) -> str | None:
        """Identifie le programme du cycle correspondant à un snapshot."""

        if not program_name:
            return None

        normalized_name = program_name.casefold().strip()

        for cycle_program in PROGRAM_CYCLE:
            if normalized_name.startswith(
                cycle_program.casefold()
            ):
                return cycle_program

        return None

    def _cycle_state(
        self,
    ) -> tuple[int, frozenset[str]]:
        """Calcule le nombre de cycles terminés et le cycle courant."""

        completed_cycle_count = 0
        current_cycle: set[str] = set()

        for program in workout_repository.list_completed_program_snapshots():
            cycle_program = self._cycle_program_from_snapshot(
                program.get("program_name_snapshot")
            )

            if cycle_program is None:
                continue

            current_cycle.add(cycle_program)

            if len(current_cycle) == len(PROGRAM_CYCLE):
                completed_cycle_count += 1
                current_cycle.clear()

        return (
            completed_cycle_count,
            frozenset(current_cycle),
        )

    def completed_cycle_programs(self) -> frozenset[str]:
        """Retourne les programmes déjà réalisés dans le cycle courant."""

        _, current_cycle = self._cycle_state()

        return current_cycle

    def completed_cycle_count(self) -> int:
        """Retourne le nombre de cycles entièrement terminés."""

        completed_count, _ = self._cycle_state()

        return completed_count

    def current_cycle_number(self) -> int:
        """Retourne le numéro du cycle actuellement en cours."""

        return self.completed_cycle_count() + 1

    def cycle_progress(
        self,
    ) -> tuple[frozenset[str], str, int]:
        """Retourne l'état actuel du cycle."""

        completed = self.completed_cycle_programs()

        for index, program in enumerate(PROGRAM_CYCLE):
            if program not in completed:
                return completed, program, index

        return (
            frozenset(),
            PROGRAM_CYCLE[0],
            0,
        )

    # ------------------------------------------------------------------
    # Dernière séance
    # ------------------------------------------------------------------

    def last_workout_summary(
        self,
    ) -> LastWorkoutSummary | None:
        """Construit le résumé de la dernière séance terminée."""

        workouts = workout_repository.list_all()

        workout = next(
            (
                item
                for item in workouts
                if item.status == "completed"
            ),
            None,
        )

        if workout is None:
            return None

        sets = set_repository.list_for_workout(workout.id)

        if not sets:
            return None

        started_at = datetime.fromtimestamp(
            workout.started_at
        )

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
            program=self._program_name(workout.id),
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
    def _program_name(workout_id: int) -> str:
        """Construit le nom affichable des programmes d'une séance."""

        programs = workout_repository.list_programs(workout_id)

        if programs:
            return " + ".join(
                program["program_name_snapshot"]
                for program in programs
            )

        return "Séance"

    # ------------------------------------------------------------------
    # Formatage
    # ------------------------------------------------------------------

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