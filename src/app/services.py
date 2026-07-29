"""Services de l'application.

La phase 5 utilise un service de démonstration en mémoire afin de rendre le
flux de séance fonctionnel immédiatement. Il sera remplacé plus tard par les
services connectés au core/SQLite, sans modifier les pages.
"""

from dataclasses import dataclass, field
from datetime import datetime
import math
from typing import Any


@dataclass(frozen=True)
class ExerciseDefinition:
    id: int
    name: str
    muscle: str
    rep_range: tuple[int, int]
    select_grip: bool = False
    sides: int = 1


@dataclass(frozen=True)
class ProgramExercise:
    exercise_id: int
    sets: int
    rest: int | tuple[int, int]
    comment: str | None = None


@dataclass(frozen=True)
class ProgramDefinition:
    id: int
    name: str
    exercises: tuple[ProgramExercise, ...]


@dataclass
class LoggedSet:
    weight: float
    reps: int
    rir: float
    side: str = "both"
    grip: str = "Normal"


@dataclass
class ActiveWorkout:
    id: int
    program_ids: tuple[int, ...]
    started_at: datetime
    sets: list[tuple[int, LoggedSet]] = field(default_factory=list)
    finished: bool = False


class DemoWorkoutService:
    """Implémentation en mémoire du flux métier de la phase 5.

    La classe reproduit volontairement les règles essentielles du moteur
    actuel de progression. Elle sera remplacée par un service utilisant les
    fonctions réelles de core.progression/core.workout lorsque la persistance
    sera branchée.
    """

    def __init__(self) -> None:
        self._next_workout_id = 1
        self._active_workouts: dict[int, ActiveWorkout] = {}

        self.exercises = {
            1: ExerciseDefinition(1, "Bench Press", "Chest", (6, 12)),
            2: ExerciseDefinition(2, "Lat Pulldown", "Back", (8, 12), True),
            3: ExerciseDefinition(3, "Chest Supported Row", "Back", (6, 12), True),
            4: ExerciseDefinition(4, "Lateral Raise", "Shoulders", (10, 15)),
            5: ExerciseDefinition(5, "Cable Curl", "Biceps", (8, 12), True),
            6: ExerciseDefinition(6, "Triceps Pushdown", "Triceps", (8, 12), True),
        }

        self.programs = {
            1: ProgramDefinition(
                1,
                "Upper A",
                (
                    ProgramExercise(1, 3, (90, 120), "Contrôlé, pas d'échec."),
                    ProgramExercise(2, 3, (60, 120), "Chercher la progression double."),
                    ProgramExercise(6, 3, 90, None),
                ),
            ),
            2: ProgramDefinition(
                2,
                "Pull B",
                (
                    ProgramExercise(3, 3, (90, 150), "Dernière série proche de l'échec."),
                    ProgramExercise(5, 3, 90, None),
                    ProgramExercise(4, 3, 60, "Strict."),
                ),
            ),
            3: ProgramDefinition(
                3,
                "Upper B",
                (
                    ProgramExercise(1, 4, (120, 180), None),
                    ProgramExercise(3, 3, (90, 150), None),
                    ProgramExercise(6, 3, 90, "To failure."),
                ),
            ),
        }

        # Charges de départ utilisées tant que l'historique réel n'est pas
        # branché sur le core.
        self._working_weights = {
            (1, "Normal", "both"): 60.0,
            (2, "Neutre", "both"): 50.0,
            (2, "Supination", "both"): 45.0,
            (2, "Pronation", "both"): 42.5,
            (3, "Neutre", "both"): 40.0,
            (3, "Supination", "both"): 37.5,
            (3, "Pronation", "both"): 35.0,
            (4, "Normal", "both"): 10.0,
            (5, "Neutre", "both"): 15.0,
            (5, "Supination", "both"): 12.5,
            (5, "Pronation", "both"): 12.5,
            (6, "Neutre", "both"): 30.0,
            (6, "Supination", "both"): 27.5,
            (6, "Pronation", "both"): 25.0,
        }

    # ------------------------------------------------------------------
    # Programme / exercice
    # ------------------------------------------------------------------

    def list_programs(self) -> list[ProgramDefinition]:
        """Retourne les programmes dans leur ordre initial."""

        return list(self.programs.values())

    def get_program(self, program_id: int) -> ProgramDefinition:
        return self.programs[program_id]

    def get_exercise(self, exercise_id: int) -> ExerciseDefinition:
        return self.exercises[exercise_id]

    def get_program_exercise_data(
        self,
        workout_id: int,
        exercise_id: int,
    ) -> tuple[ProgramDefinition, ProgramExercise] | None:
        """Retourne la première prescription correspondant à l'exercice."""

        workout = self._active_workouts.get(workout_id)
        if workout is None:
            return None

        for program_id in workout.program_ids:
            program = self.get_program(program_id)
            for exercise_data in program.exercises:
                if exercise_data.exercise_id == exercise_id:
                    return program, exercise_data

        return None

    def get_workout_plan(
        self,
        workout_id: int,
    ) -> list[tuple[ProgramDefinition, ProgramExercise, ExerciseDefinition]]:
        """Aplati le plan en respectant l'ordre des programmes sélectionnés."""

        workout = self._active_workouts[workout_id]
        result: list[tuple[ProgramDefinition, ProgramExercise, ExerciseDefinition]] = []

        for program_id in workout.program_ids:
            program = self.get_program(program_id)
            for exercise_data in program.exercises:
                result.append(
                    (
                        program,
                        exercise_data,
                        self.get_exercise(exercise_data.exercise_id),
                    )
                )

        return result

    # ------------------------------------------------------------------
    # Cycle de vie de la séance
    # ------------------------------------------------------------------

    def start_workout(self, program_ids: tuple[int, ...]) -> int:
        """Crée une séance en mémoire et retourne son identifiant."""

        if not program_ids:
            raise ValueError("Au moins un programme doit être sélectionné.")

        workout_id = self._next_workout_id
        self._next_workout_id += 1

        self._active_workouts[workout_id] = ActiveWorkout(
            id=workout_id,
            program_ids=tuple(program_ids),
            started_at=datetime.now(),
        )

        return workout_id

    def get_active_workout(self, workout_id: int) -> ActiveWorkout:
        return self._active_workouts[workout_id]

    def mark_exercise_completed(self, workout_id: int, exercise_id: int) -> bool:
        return bool(self.get_logged_sets(workout_id, exercise_id))

    def finish_workout(self, workout_id: int) -> dict[str, Any] | None:
        """Termine la séance ; une séance vide est purgée."""

        workout = self._active_workouts.get(workout_id)
        if workout is None:
            return None

        if not workout.sets:
            # Purge : aucune trace d'une séance annulée vide.
            del self._active_workouts[workout_id]
            return None

        workout.finished = True
        duration_seconds = int(
            (datetime.now() - workout.started_at).total_seconds()
        )
        volume = sum(item.weight * item.reps for _, item in workout.sets)

        program_name = " + ".join(
            self.get_program(pid).name for pid in workout.program_ids
        )

        return {
            "workout_id": workout_id,
            "program": program_name,
            "duration_seconds": duration_seconds,
            "sets": len(workout.sets),
            "volume": volume,
        }

    # ------------------------------------------------------------------
    # Séries
    # ------------------------------------------------------------------

    def add_set(
        self,
        workout_id: int,
        exercise_id: int,
        weight: float,
        reps: int,
        rir: float,
        side: str = "both",
        grip: str = "Normal",
    ) -> None:
        workout = self.get_active_workout(workout_id)
        workout.sets.append(
            (
                exercise_id,
                LoggedSet(
                    weight=weight,
                    reps=reps,
                    rir=rir,
                    side=side,
                    grip=grip,
                ),
            )
        )

    def get_logged_sets(
        self,
        workout_id: int,
        exercise_id: int,
        grip: str = "Normal",
        side: str = "both",
    ) -> list[LoggedSet]:
        workout = self.get_active_workout(workout_id)
        return [
            item
            for ex_id, item in workout.sets
            if ex_id == exercise_id
            and item.grip == grip
            and item.side == side
        ]

    # ------------------------------------------------------------------
    # Progression
    # ------------------------------------------------------------------

    @staticmethod
    def get_best_valid_weight(
        sets: list[LoggedSet],
        target_reps: int,
        target_sets: int,
        top_reps: int | None = None,
        compensate_failed_progression: bool = False,
    ) -> float | None:
        """Réplique la logique de progression définie dans le projet.

        - Une charge candidate est validée par les séries à cette charge.
        - Une charge plus lourde réussie valide aussi les charges inférieures.
        - En mode compensation, un échec proche vaut pour la charge inférieure.
        - Atteindre le haut de fourchette sur une charge plus basse peut valider
          une charge plus haute, sans tolérance.
        """

        if not sets:
            return None

        weights = sorted({item.weight for item in sets})
        valid_weights: list[float] = []
        threshold = math.ceil(target_reps * 0.8)

        for weight in weights:
            count = 0

            for item in sets:
                if item.weight == weight:
                    if item.reps >= target_reps:
                        count += 1
                    elif (
                        compensate_failed_progression
                        and item.reps >= threshold
                    ):
                        count += 1

                elif item.weight > weight:
                    if item.reps >= target_reps:
                        count += 1
                    elif (
                        compensate_failed_progression
                        and item.reps >= threshold
                    ):
                        count += 1

                elif item.weight < weight:
                    if top_reps is not None and item.reps >= top_reps:
                        count += 1

            if count >= target_sets:
                valid_weights.append(weight)

        return max(valid_weights) if valid_weights else None

    def get_recommended_weight(
        self,
        exercise_id: int,
        grip: str = "Normal",
        side: str = "both",
    ) -> float:
        return self._working_weights.get(
            (exercise_id, grip, side),
            self._working_weights.get(
                (exercise_id, "Normal", "both"),
                0.0,
            ),
        )

    def get_progression_status(
        self,
        workout_id: int,
        exercise_id: int,
        grip: str,
        side: str,
        target_sets: int,
    ) -> dict[str, Any]:
        exercise = self.get_exercise(exercise_id)
        sets = self.get_logged_sets(workout_id, exercise_id, grip, side)
        min_rep, top_rep = exercise.rep_range

        working = self.get_best_valid_weight(
            sets=sets,
            target_reps=min_rep,
            target_sets=target_sets,
            top_reps=top_rep,
            compensate_failed_progression=True,
        )

        trigger = self.get_best_valid_weight(
            sets=sets,
            target_reps=min_rep,
            target_sets=target_sets,
            top_reps=top_rep,
            compensate_failed_progression=False,
        )

        if trigger is not None:
            return {
                "kind": "success",
                "title": "SURCHARGE VALIDÉE",
                "message": f"La charge {trigger:g} kg remplit le critère de progression.",
                "validated_weight": trigger,
                "sets": len(sets),
            }

        if working is not None:
            return {
                "kind": "info",
                "title": "CHARGE DE TRAVAIL VALIDÉE",
                "message": f"Charge de travail actuelle : {working:g} kg.",
                "validated_weight": working,
                "sets": len(sets),
            }

        return {
            "kind": "warning",
            "title": "EN COURS",
            "message": f"{len(sets)}/{target_sets} série(s) valide(s) pour l'instant.",
            "validated_weight": None,
            "sets": len(sets),
        }

    def get_rest_seconds(
        self,
        exercise_id: int,
        workout_id: int,
    ) -> int:
        data = self.get_program_exercise_data(workout_id, exercise_id)
        if data is None:
            return 0

        _, exercise_data = data
        rest = exercise_data.rest

        if isinstance(rest, tuple):
            # Par défaut, on utilise la borne basse du repos recommandé.
            return rest[0]

        return rest


@dataclass
class AppServices:
    """Services injectés dans l'interface."""

    workout: DemoWorkoutService = field(default_factory=DemoWorkoutService)
    history: Any | None = None
    statistics: Any | None = None
    exercises: Any | None = None
    programs: Any | None = None
