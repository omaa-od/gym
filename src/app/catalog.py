"""Catalogue de démonstration pour la phase 5.

Cette couche remplace temporairement les futures données SQLite.
Elle permet de tester tout le flux de séance dans le GUI avant la phase
futuriste de persistance.
"""

from __future__ import annotations

from app.models import (
    CatalogExercise,
    ProgramDefinition,
    ProgramExercisePrescription,
)


EXERCISE_CATALOG: tuple[CatalogExercise, ...] = (
    CatalogExercise(
        id=1,
        name="Bench Press",
        muscle="Chest",
        rep_range=(6, 10),
        base_weight=40,
    ),
    CatalogExercise(
        id=2,
        name="Incline Dumbbell Press",
        muscle="Chest",
        rep_range=(8, 12),
        base_weight=20,
    ),
    CatalogExercise(
        id=3,
        name="Lat Pulldown",
        muscle="Back",
        rep_range=(8, 12),
        select_grip=True,
        base_weight=35,
    ),
    CatalogExercise(
        id=4,
        name="Chest Supported Row",
        muscle="Back",
        rep_range=(8, 12),
        select_grip=True,
        base_weight=30,
    ),
    CatalogExercise(
        id=5,
        name="Lateral Raise",
        muscle="Shoulders",
        rep_range=(12, 20),
        sides=2,
        base_weight=6,
    ),
    CatalogExercise(
        id=6,
        name="Triceps Pushdown",
        muscle="Arms",
        rep_range=(10, 15),
        base_weight=20,
    ),
    CatalogExercise(
        id=7,
        name="Biceps Curl",
        muscle="Arms",
        rep_range=(10, 15),
        sides=2,
        select_grip=True,
        base_weight=10,
    ),
    CatalogExercise(
        id=8,
        name="Leg Press",
        muscle="Legs",
        rep_range=(10, 15),
        base_weight=120,
    ),
    CatalogExercise(
        id=9,
        name="Romanian Deadlift",
        muscle="Legs",
        rep_range=(6, 10),
        base_weight=50,
    ),
    CatalogExercise(
        id=10,
        name="Shoulder Press",
        muscle="Shoulders",
        rep_range=(6, 10),
        base_weight=18,
    ),
)


PROGRAM_CATALOG: tuple[ProgramDefinition, ...] = (
    ProgramDefinition(
        id=1,
        name="Upper A",
        description="Routine orientée poitrine / tirage horizontal.",
        exercises=(
            ProgramExercisePrescription(1, 3, 120, "Contrôle et amplitude"),
            ProgramExercisePrescription(3, 3, 90, "Prise neutre conseillée"),
            ProgramExercisePrescription(5, 4, 75, "Partials autorisés en fin de série"),
            ProgramExercisePrescription(6, 3, 60, None),
        ),
    ),
    ProgramDefinition(
        id=2,
        name="Lower A",
        description="Séance jambes avec travail dominant sur les bases.",
        exercises=(
            ProgramExercisePrescription(8, 4, 150, "Pieds largeur épaules"),
            ProgramExercisePrescription(9, 3, 120, "Dos neutre"),
            ProgramExercisePrescription(7, 3, 75, "Concentration"),
        ),
    ),
    ProgramDefinition(
        id=3,
        name="Pull B",
        description="Volume dos / biceps avec accent sur la technique.",
        exercises=(
            ProgramExercisePrescription(4, 3, 90, "Coude proche du buste"),
            ProgramExercisePrescription(3, 4, 90, "Amplitude complète"),
            ProgramExercisePrescription(7, 3, 60, None),
        ),
    ),
    ProgramDefinition(
        id=4,
        name="Push B",
        description="Développés et deltoïdes avec progression simple.",
        exercises=(
            ProgramExercisePrescription(2, 3, 120, "Inclinaison modérée"),
            ProgramExercisePrescription(10, 3, 90, "Gainage strict"),
            ProgramExercisePrescription(6, 3, 60, None),
        ),
    ),
)


EXERCISE_BY_ID = {exercise.id: exercise for exercise in EXERCISE_CATALOG}
PROGRAM_BY_ID = {program.id: program for program in PROGRAM_CATALOG}


def list_programs() -> tuple[ProgramDefinition, ...]:
    return PROGRAM_CATALOG


def list_exercises() -> tuple[CatalogExercise, ...]:
    return EXERCISE_CATALOG


def get_program(program_id: int) -> ProgramDefinition:
    return PROGRAM_BY_ID[program_id]


def get_exercise(exercise_id: int) -> CatalogExercise:
    return EXERCISE_BY_ID[exercise_id]


def ordered_program_ids(selected_ids: tuple[int, ...]) -> tuple[int, ...]:
    """Replace sélection order by catalogue order.

    This matches the requirement: the session must follow the initial
    program list order, not the order in which the user clicked them.
    """

    selected = set(selected_ids)
    return tuple(program.id for program in PROGRAM_CATALOG if program.id in selected)
