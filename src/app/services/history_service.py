"""Service de consultation de l'historique des séances."""

from __future__ import annotations

from datetime import datetime

from app.models import LastWorkoutSummary

from data.repositories import set_repository, workout_repository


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
        """Identifie le programme du cycle correspondant à un snapshot.

        Les programmes réellement enregistrés peuvent avoir un nom composé.

        Exemples :
            "Dos A" -> "Dos A"
            "Dos A - Hypertrophie" -> "Dos A"
            "Pecs B - Cycle 2" -> "Pecs B"

        Un programme qui ne correspond à aucun élément du cycle est ignoré.
        """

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
        """Calcule le nombre de cycles terminés et le cycle courant.

        L'historique est parcouru dans l'ordre chronologique.

        Chaque programme reconnu est ajouté au cycle courant. Lorsque les
        sept programmes sont présents, un cycle est considéré comme terminé
        et le cycle courant est immédiatement réinitialisé.

        Returns:
            Un tuple contenant :
                - le nombre de cycles entièrement terminés ;
                - les programmes déjà réalisés dans le cycle courant.
        """

        completed_cycle_count = 0
        current_cycle: set[str] = set()

        workouts = workout_repository.list_all()

        # list_all() retourne les séances de la plus récente à la plus
        # ancienne. Le calcul du cycle doit au contraire suivre le temps.
        for workout in reversed(workouts):
            if workout.status != "completed":
                continue

            programs = workout_repository.list_programs(workout.id)

            for program in programs:
                cycle_program = self._cycle_program_from_snapshot(
                    program.get("program_name_snapshot")
                )

                if cycle_program is None:
                    continue

                current_cycle.add(cycle_program)

                # Le cycle est entièrement réalisé.
                if len(current_cycle) == len(PROGRAM_CYCLE):
                    completed_cycle_count += 1
                    current_cycle.clear()

        return (
            completed_cycle_count,
            frozenset(current_cycle),
        )

    def completed_cycle_programs(self) -> frozenset[str]:
        """Retourne les programmes déjà réalisés dans le cycle courant.

        Seules les séances terminées valident un programme.

        Les cycles précédemment terminés ne sont pas pris en compte dans
        le résultat : ils ont été réinitialisés lors du calcul historique.
        """

        _, current_cycle = self._cycle_state()

        return current_cycle

    def completed_cycle_count(self) -> int:
        """Retourne le nombre de cycles entièrement terminés."""

        completed_count, _ = self._cycle_state()

        return completed_count

    def current_cycle_number(self) -> int:
        """Retourne le numéro du cycle actuellement en cours.

        Le premier cycle est le cycle 1, même lorsqu'aucun cycle n'est
        encore entièrement terminé.
        """

        return self.completed_cycle_count() + 1

    def cycle_progress(
        self,
    ) -> tuple[frozenset[str], str, int]:
        """Retourne l'état actuel du cycle.

        Returns:
            Un tuple contenant :

            - les programmes déjà réalisés dans le cycle courant ;
            - le prochain programme recommandé ;
            - l'index de ce programme dans PROGRAM_CYCLE.

        Lorsque les sept programmes du cycle ont été réalisés, le cycle
        précédent est considéré comme terminé et la progression repart
        automatiquement avec le premier programme du nouveau cycle.
        """

        completed = self.completed_cycle_programs()

        for index, program in enumerate(PROGRAM_CYCLE):
            if program not in completed:
                return completed, program, index

        # Cas théoriquement impossible : _cycle_state() réinitialise
        # immédiatement un cycle dès qu'il atteint les sept programmes.
        return frozenset(), PROGRAM_CYCLE[0], 0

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