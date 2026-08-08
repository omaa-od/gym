"""Calcul des charges de travail et de la progression."""

from __future__ import annotations

import math
from dataclasses import dataclass

from app.catalog import get_exercise
from data.repositories import set_repository


@dataclass(frozen=True)
class ProgressionResult:
    """Résultat du calcul de progression pour une configuration donnée."""

    working_weight: float
    increase_required: bool
    has_history: bool


class ProgressionService:
    """Détermine la charge de travail à utiliser pour un exercice.

    La progression est indépendante de :
    - RIR ;
    - répétitions partielles ;
    - répétitions excentriques.

    Elle dépend uniquement de :
    - l'exercice ;
    - sa fourchette de répétitions ;
    - le nombre de séries prescrites ;
    - la prise ;
    - le mode d'exécution ;
    - l'historique des séries.
    """

    def get_working_weight(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        execution_side: str = "bilateral",
        target_sets: int = 3,
    ) -> float:
        """Retourne la dernière charge de travail validée.

        Si aucune charge n'a encore été validée, retourne 0.
        """

        exercise = get_exercise(exercise_id)
        min_reps, max_reps = exercise.rep_range

        history = set_repository.list_for_exercise(
            exercise_id,
            grip=grip,
            execution_side=execution_side,
        )

        if not history:
            return 0.0

        workout_ids = self._ordered_workout_ids(history)

        failed_weight: float | None = None

        for workout_id in workout_ids:
            sets = set_repository.list_for_workout(
                workout_id,
                exercise_id=exercise_id,
                grip=grip,
                execution_side=execution_side,
            )

            if not sets:
                continue

            best = self._best_valid_weight(
                sets=sets,
                target_reps=min_reps,
                target_sets=target_sets,
                top_reps=max_reps,
                compensate_failed_progression=True,
            )

            if best is None:
                current_max = max(
                    float(record.weight)
                    for record in sets
                )

                if failed_weight is None:
                    failed_weight = current_max

                continue

            if failed_weight is None or best < failed_weight:
                return best

        return 0.0

    def should_increase_load(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        execution_side: str = "bilateral",
        target_sets: int = 3,
    ) -> bool:
        """Indique si la dernière séance valide une progression."""

        exercise = get_exercise(exercise_id)
        min_reps, max_reps = exercise.rep_range

        sets = self._last_workout_sets(
            exercise_id,
            grip=grip,
            execution_side=execution_side,
        )

        if not sets:
            return False

        return (
            self._best_valid_weight(
                sets=sets,
                target_reps=min_reps,
                target_sets=target_sets,
                top_reps=max_reps,
                compensate_failed_progression=False,
            )
            is not None
        )

    def get_progression(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        execution_side: str = "bilateral",
        target_sets: int = 3,
    ) -> ProgressionResult:
        """Retourne toutes les informations nécessaires à l'interface."""

        history = set_repository.list_for_exercise(
            exercise_id,
            grip=grip,
            execution_side=execution_side,
        )

        if not history:
            return ProgressionResult(
                working_weight=0.0,
                increase_required=False,
                has_history=False,
            )

        return ProgressionResult(
            working_weight=self.get_working_weight(
                exercise_id,
                grip=grip,
                execution_side=execution_side,
                target_sets=target_sets,
            ),
            increase_required=self.should_increase_load(
                exercise_id,
                grip=grip,
                execution_side=execution_side,
                target_sets=target_sets,
            ),
            has_history=True,
        )

    @staticmethod
    def _ordered_workout_ids(records) -> tuple[int, ...]:
        """Retourne les séances présentes dans l'ordre chronologique inverse."""

        result: list[int] = []

        for record in records:
            if record.workout_id not in result:
                result.append(record.workout_id)

        return tuple(result)

    @staticmethod
    def _best_valid_weight(
        *,
        sets,
        target_reps: int,
        target_sets: int,
        top_reps: int | None = None,
        compensate_failed_progression: bool = False,
    ) -> float | None:
        """Retourne la charge maximale validée par les séries fournies.

        La logique est volontairement identique au moteur de progression
        historique du projet.
        """

        weights = sorted(
            {float(record.weight) for record in sets}
        )

        valid_weights: list[float] = []

        threshold = None

        if compensate_failed_progression:
            threshold = math.ceil(target_reps * 0.8)

        for weight in weights:
            count = 0

            for record in sets:
                record_weight = float(record.weight)

                # Série effectuée exactement à la charge testée.
                if record_weight == weight:
                    if record.reps >= target_reps:
                        count += 1

                # Série effectuée à une charge supérieure.
                elif record_weight > weight:
                    # Une charge supérieure validée valide également
                    # la charge inférieure.
                    if record.reps >= target_reps:
                        count += 1

                    # Compensation d'une progression échouée.
                    elif (
                        compensate_failed_progression
                        and threshold is not None
                        and record.reps >= threshold
                    ):
                        count += 1

                # Série effectuée à une charge inférieure.
                elif record_weight < weight:
                    # Une série au sommet de la fourchette valide
                    # la charge supérieure.
                    if (
                        top_reps is not None
                        and record.reps >= top_reps
                    ):
                        count += 1

            if count >= target_sets:
                valid_weights.append(weight)

        if valid_weights:
            return max(valid_weights)

        return None

    @staticmethod
    def _last_workout_sets(
        exercise_id: int,
        *,
        grip: str,
        execution_side: str,
    ):
        """Retourne uniquement les séries de la dernière séance pertinente."""

        history = set_repository.list_for_exercise(
            exercise_id,
            grip=grip,
            execution_side=execution_side,
        )

        if not history:
            return ()

        last_workout_id = history[0].workout_id

        return set_repository.list_for_workout(
            last_workout_id,
            exercise_id=exercise_id,
            grip=grip,
            execution_side=execution_side,
        )