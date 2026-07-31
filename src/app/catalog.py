"""Adaptateur entre les repositories SQLite et les modèles utilisés par l'UI."""

from __future__ import annotations

from app.models import CatalogExercise, ProgramDefinition, ProgramExercisePrescription
from data.repositories import exercise_repository, program_repository


def list_exercises() -> tuple[CatalogExercise, ...]:
    records = exercise_repository.list_all(active_only=True)
    return tuple(
        CatalogExercise(
            id=record.id,
            name=record.name,
            muscle=record.muscle,
            rep_range=(record.rep_min, record.rep_max),
            sides=record.sides,
            select_grip=record.select_grip,
            base_weight=record.base_weight,
        )
        for record in records
    )


def get_exercise(exercise_id: int) -> CatalogExercise:
    record = exercise_repository.get_by_id(exercise_id)
    if record is None:
        raise KeyError(f"Exercice inconnu : {exercise_id}")
    return CatalogExercise(
        id=record.id,
        name=record.name,
        muscle=record.muscle,
        rep_range=(record.rep_min, record.rep_max),
        sides=record.sides,
        select_grip=record.select_grip,
        base_weight=record.base_weight,
    )


def list_programs() -> tuple[ProgramDefinition, ...]:
    programs: list[ProgramDefinition] = []

    for record in program_repository.list_all(active_only=True):
        prescriptions = program_repository.list_exercises(record.id)
        programs.append(
            ProgramDefinition(
                id=record.id,
                name=record.name,
                description=record.description or "",
                exercises=tuple(
                    ProgramExercisePrescription(
                        exercise_id=item.exercise_id,
                        target_sets=item.target_sets,
                        rest_seconds=(
                            item.rest_max
                            if item.rest_max is not None
                            else item.rest_min
                            if item.rest_min is not None
                            else 90
                        ),
                        comment=item.comment,
                    )
                    for item in prescriptions
                ),
            )
        )

    return tuple(programs)


def get_program(program_id: int) -> ProgramDefinition:
    record = program_repository.get_by_id(program_id)
    if record is None:
        raise KeyError(f"Programme inconnu : {program_id}")

    prescriptions = program_repository.list_exercises(program_id)
    return ProgramDefinition(
        id=record.id,
        name=record.name,
        description=record.description or "",
        exercises=tuple(
            ProgramExercisePrescription(
                exercise_id=item.exercise_id,
                target_sets=item.target_sets,
                rest_seconds=(
                    item.rest_max
                    if item.rest_max is not None
                    else item.rest_min
                    if item.rest_min is not None
                    else 90
                ),
                comment=item.comment,
            )
            for item in prescriptions
        ),
    )


def ordered_program_ids(selected_ids: tuple[int, ...]) -> tuple[int, ...]:
    """Replace la sélection dans l'ordre persistant des programmes."""

    selected = set(selected_ids)
    return tuple(program.id for program in list_programs() if program.id in selected)
