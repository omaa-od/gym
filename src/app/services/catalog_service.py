"""Service d'accès au catalogue des exercices et programmes."""

from __future__ import annotations

from app.models import (
    CatalogExercise,
    ProgramDefinition,
    ProgramExercisePrescription,
)
from data.repositories import exercise_repository, program_repository


class CatalogService:
    """Fournit les exercices et programmes utilisables par l'application."""

    def list_exercises(self) -> tuple[CatalogExercise, ...]:
        records = exercise_repository.list_all(active_only=True)

        return tuple(
            self._exercise_from_record(record)
            for record in records
        )

    def get_exercise(self, exercise_id: int) -> CatalogExercise:
        record = exercise_repository.get_by_id(exercise_id)

        if record is None:
            raise KeyError(f"Exercice inconnu : {exercise_id}")

        return self._exercise_from_record(record)

    def list_programs(self) -> tuple[ProgramDefinition, ...]:
        return tuple(
            self._program_from_record(record)
            for record in program_repository.list_all(active_only=True)
        )

    def get_program(self, program_id: int) -> ProgramDefinition:
        record = program_repository.get_by_id(program_id)

        if record is None:
            raise KeyError(f"Programme inconnu : {program_id}")

        return self._program_from_record(record)

    def ordered_program_ids(
        self,
        selected_ids: tuple[int, ...],
    ) -> tuple[int, ...]:
        """Replace une sélection dans l'ordre persistant du catalogue."""

        selected = set(selected_ids)

        return tuple(
            program.id
            for program in self.list_programs()
            if program.id in selected
        )

    @staticmethod
    def _exercise_from_record(record) -> CatalogExercise:
        return CatalogExercise(
            id=record.id,
            name=record.name,
            muscle=record.muscle,
            rep_range=(record.rep_min, record.rep_max),
            sides=record.sides,
            select_grip=record.select_grip,
        )

    def _program_from_record(self, record) -> ProgramDefinition:
        prescriptions = program_repository.list_exercises(record.id)

        return ProgramDefinition(
            id=record.id,
            name=record.name,
            description=record.description or "",
            exercises=tuple(
                self._prescription_from_record(item)
                for item in prescriptions
            ),
        )

    @staticmethod
    def _prescription_from_record(
        item,
    ) -> ProgramExercisePrescription:
        if item.rest_max is not None:
            rest_seconds = item.rest_max
        elif item.rest_min is not None:
            rest_seconds = item.rest_min
        else:
            rest_seconds = 90

        return ProgramExercisePrescription(
            exercise_id=item.exercise_id,
            target_sets=item.target_sets,
            rest_seconds=rest_seconds,
            comment=item.comment,
        )