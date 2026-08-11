"""Calcul des charges de travail et de la progression."""

from __future__ import annotations

import math
from dataclasses import dataclass

# from app.services.catalog_service import CatalogService
from data.repositories import set_repository


@dataclass(frozen=True)
class ProgressionResult:
    """Résultat du calcul de progression pour une configuration donnée."""

    working_weight: float
    increase_required: bool
    has_increased: bool
    has_history: bool


class ProgressionService:
    """Détermine la progression d'un exercice.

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

    def __init__(self, catalog: CatalogService) -> None:
        self.catalog = catalog

    # ==================================================================
    # API publique
    # ==================================================================

    def get_progression(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        side: str = "both",
        target_sets: int = 3,
    ) -> ProgressionResult:
        """Retourne l'ensemble des informations de progression."""

        history = self._get_history(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return ProgressionResult(
                working_weight=0.0,
                increase_required=False,
                has_increased=False,
                has_history=False,
            )

        exercise = self._get_exercise(exercise_id)
        min_reps, max_reps = exercise.rep_range

        # Cache limité à cet appel public.
        # Il évite de relire plusieurs fois les mêmes séries
        # lorsque plusieurs calculs utilisent les mêmes séances.
        workout_sets_cache = {}

        working_weight = self._calculate_working_weight(
            exercise_id=exercise_id,
            history=history,
            min_reps=min_reps,
            max_reps=max_reps,
            grip=grip,
            side=side,
            target_sets=target_sets,
            workout_sets_cache=workout_sets_cache,
        )

        last_sets = self._get_last_workout_sets_from_history(
            history,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
            workout_sets_cache=workout_sets_cache,
        )

        increase_required = self._calculate_should_increase(
            sets=last_sets,
            min_reps=min_reps,
            max_reps=max_reps,
            target_sets=target_sets,
        )

        has_increased = self._calculate_has_increased(
            exercise_id=exercise_id,
            history=history,
            grip=grip,
            side=side,
            min_reps=min_reps,
            max_reps=max_reps,
            target_sets=target_sets,
            workout_sets_cache=workout_sets_cache,
        )

        return ProgressionResult(
            working_weight=working_weight,
            increase_required=increase_required,
            has_increased=has_increased,
            has_history=True,
        )

    def get_working_weight(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        side: str = "both",
        target_sets: int = 3,
    ) -> float:
        """Retourne uniquement le working weight."""

        history = self._get_history(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return 0.0

        exercise = self._get_exercise(exercise_id)
        min_reps, max_reps = exercise.rep_range

        return self._calculate_working_weight(
            exercise_id=exercise_id,
            history=history,
            min_reps=min_reps,
            max_reps=max_reps,
            grip=grip,
            side=side,
            target_sets=target_sets,
            workout_sets_cache={},
        )

    def should_increase_load(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        side: str = "both",
        target_sets: int = 3,
    ) -> bool:
        """Indique si la dernière séance justifie une augmentation de charge."""

        exercise = self._get_exercise(exercise_id)
        min_reps, max_reps = exercise.rep_range

        sets = self._get_last_workout_sets(
            exercise_id,
            grip=grip,
            side=side,
        )

        return self._calculate_should_increase(
            sets=sets,
            min_reps=min_reps,
            max_reps=max_reps,
            target_sets=target_sets,
        )

    def has_increased(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        side: str = "both",
        target_sets: int = 3,
    ) -> bool:
        """Indique si le working weight a augmenté depuis la séance précédente."""

        history = self._get_history(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return False

        exercise = self._get_exercise(exercise_id)
        min_reps, max_reps = exercise.rep_range

        return self._calculate_has_increased(
            exercise_id=exercise_id,
            history=history,
            grip=grip,
            side=side,
            min_reps=min_reps,
            max_reps=max_reps,
            target_sets=target_sets,
            workout_sets_cache={},
        )

    # ==================================================================
    # Récupération des données
    # ==================================================================

    def _get_exercise(self, exercise_id: int):
        """Retourne l'exercice depuis le catalogue."""

        return self.catalog.get_exercise(exercise_id)

    @staticmethod
    def _get_history(
        exercise_id: int,
        *,
        grip: str,
        side: str,
    ):
        """Retourne l'historique des séries d'un exercice."""

        return set_repository.list_for_exercise(
            exercise_id,
            grip=grip,
            side=side,
        )

    @staticmethod
    def _get_last_workout_sets(
        exercise_id: int,
        *,
        grip: str,
        side: str,
    ):
        """Retourne les séries de la dernière séance."""

        history = set_repository.list_for_exercise(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return ()

        return ProgressionService._get_last_workout_sets_from_history(
            history,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
        )

    @staticmethod
    def _get_last_workout_sets_from_history(
        history,
        *,
        exercise_id: int,
        grip: str,
        side: str,
        workout_sets_cache=None,
    ):
        """Retourne les séries de la dernière séance d'un historique."""

        last_workout_id = history[0].workout_id

        if workout_sets_cache is not None:
            cached = workout_sets_cache.get(last_workout_id)

            if cached is not None:
                return cached

        sets = set_repository.list_for_workout(
            last_workout_id,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
        )

        if workout_sets_cache is not None:
            workout_sets_cache[last_workout_id] = sets

        return sets

    @staticmethod
    def _ordered_workout_ids(records) -> tuple[int, ...]:
        """Retourne les séances dans l'ordre fourni par l'historique."""

        # Le code original faisait :
        #
        #     if record.workout_id not in result
        #
        # avec une liste, ce qui devient O(n²) lorsque l'historique
        # contient beaucoup de séries.
        #
        # Un set permet de conserver le même ordre tout en ayant
        # une recherche en O(1) en moyenne.

        result: list[int] = []
        seen: set[int] = set()

        for record in records:
            workout_id = record.workout_id

            if workout_id not in seen:
                seen.add(workout_id)
                result.append(workout_id)

        return tuple(result)

    @staticmethod
    def _get_workout_sets(
        workout_id: int,
        *,
        exercise_id: int,
        grip: str,
        side: str,
        workout_sets_cache,
    ):
        """Retourne les séries d'une séance avec cache local."""

        cached = workout_sets_cache.get(workout_id)

        if cached is not None:
            return cached

        sets = set_repository.list_for_workout(
            workout_id,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
        )

        workout_sets_cache[workout_id] = sets

        return sets

    # ==================================================================
    # Calcul du working weight
    # ==================================================================

    def _calculate_working_weight(
        self,
        *,
        exercise_id: int,
        history,
        min_reps: int,
        max_reps: int,
        grip: str,
        side: str,
        target_sets: int,
        workout_sets_cache=None,
    ) -> float:
        """Calcule le working weight à partir d'un historique."""

        if workout_sets_cache is None:
            workout_sets_cache = {}

        workout_ids = self._ordered_workout_ids(history)

        failed_weight: float | None = None

        for workout_id in workout_ids:
            sets = self._get_workout_sets(
                workout_id,
                exercise_id=exercise_id,
                grip=grip,
                side=side,
                workout_sets_cache=workout_sets_cache,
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

        Une seule série peut bénéficier de la compensation d'une progression
        échouée pour une charge candidate.
        """

        # Conversion effectuée une seule fois par série.
        # L'ancienne version reconvertissait record.weight pour chaque
        # charge candidate, ce qui pouvait devenir coûteux.
        weighted_sets = [
            (float(record.weight), record.reps)
            for record in sets
        ]

        weights = sorted(
            {weight for weight, _ in weighted_sets}
        )

        valid_weights: list[float] = []

        threshold = None

        if compensate_failed_progression:
            threshold = math.ceil(target_reps * 0.8)

        for weight in weights:
            count = 0
            compensation_used = False

            for record_weight, reps in weighted_sets:
                # Série effectuée exactement à la charge testée.
                if record_weight == weight:
                    if reps >= target_reps:
                        count += 1

                    elif (
                        compensate_failed_progression
                        and threshold is not None
                        and not compensation_used
                        and reps >= threshold
                    ):
                        count += 1
                        compensation_used = True

                # Série effectuée à une charge supérieure.
                elif record_weight > weight:
                    # Une charge supérieure validée valide également
                    # la charge inférieure.
                    if reps >= target_reps:
                        count += 1

                    # Compensation d'une progression échouée.
                    elif (
                        compensate_failed_progression
                        and threshold is not None
                        and not compensation_used
                        and reps >= threshold
                    ):
                        count += 1
                        compensation_used = True

                # Série effectuée à une charge inférieure.
                elif record_weight < weight:
                    # Une série au sommet de la fourchette valide
                    # la charge supérieure.
                    if (
                        top_reps is not None
                        and reps >= top_reps
                    ):
                        count += 1

            if count >= target_sets:
                valid_weights.append(weight)

        if valid_weights:
            return max(valid_weights)

        return None

    # ==================================================================
    # Calcul de l'augmentation
    # ==================================================================

    @staticmethod
    def _calculate_should_increase(
        *,
        sets,
        min_reps: int,
        max_reps: int,
        target_sets: int,
    ) -> bool:
        """Détermine si une séance justifie une augmentation de charge."""

        if not sets:
            return False

        threshold = math.ceil(max_reps * 0.8)

        weights = {
            float(record.weight)
            for record in sets
        }

        for weight in weights:
            valid_sets = 0
            compensation_used = False

            for record in sets:
                if float(record.weight) != weight:
                    continue

                if record.reps >= max_reps:
                    valid_sets += 1
                    continue

                if (
                    not compensation_used
                    and record.reps >= threshold
                    and threshold > min_reps
                ):
                    valid_sets += 1
                    compensation_used = True

            if valid_sets >= target_sets:
                return True

        return False

    # ==================================================================
    # Comparaison des séances
    # ==================================================================

    def _calculate_has_increased(
        self,
        *,
        exercise_id: int,
        history,
        grip: str,
        side: str,
        min_reps: int,
        max_reps: int,
        target_sets: int,
        workout_sets_cache=None,
    ) -> bool:
        """Indique si la dernière séance a naturellement augmenté
        le working weight.

        Une augmentation demandée par `should_increase_load` lors
        de la séance précédente n'est pas considérée comme naturelle.
        """

        if workout_sets_cache is None:
            workout_sets_cache = {}

        workout_ids = self._ordered_workout_ids(history)

        # Il faut au moins deux séances pour comparer.
        if len(workout_ids) < 2:
            return False

        # La dernière séance est celle qui vient d'être ajoutée.
        last_workout_id = workout_ids[0]

        # Historique avant la dernière séance.
        previous_history = tuple(
            record
            for record in history
            if record.workout_id != last_workout_id
        )

        if not previous_history:
            return False

        # Working weight avant la dernière séance.
        previous_weight = self._calculate_working_weight(
            exercise_id=exercise_id,
            history=previous_history,
            min_reps=min_reps,
            max_reps=max_reps,
            grip=grip,
            side=side,
            target_sets=target_sets,
            workout_sets_cache=workout_sets_cache,
        )

        # Si la séance précédente demandait déjà une augmentation,
        # toute augmentation constatée maintenant est volontaire.
        previous_workout_ids = self._ordered_workout_ids(
            previous_history
        )

        previous_workout_id = previous_workout_ids[0]

        previous_sets = self._get_workout_sets(
            previous_workout_id,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
            workout_sets_cache=workout_sets_cache,
        )

        increase_was_required = self._calculate_should_increase(
            sets=previous_sets,
            min_reps=min_reps,
            max_reps=max_reps,
            target_sets=target_sets,
        )

        if increase_was_required:
            return False

        # Working weight après la dernière séance.
        current_weight = self._calculate_working_weight(
            exercise_id=exercise_id,
            history=history,
            min_reps=min_reps,
            max_reps=max_reps,
            grip=grip,
            side=side,
            target_sets=target_sets,
            workout_sets_cache=workout_sets_cache,
        )

        return current_weight > previous_weight

    @staticmethod
    def _working_weight_for_workout(
        *,
        exercise_id: int,
        workout_id: int,
        grip: str,
        side: str,
        target_sets: int,
        min_reps: int,
        max_reps: int,
    ) -> float | None:
        """Détermine le working weight résultant d'une séance."""

        sets = set_repository.list_for_workout(
            workout_id,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
        )

        if not sets:
            return None

        return ProgressionService._best_valid_weight(
            sets=sets,
            target_reps=min_reps,
            target_sets=target_sets,
            top_reps=max_reps,
            compensate_failed_progression=True,
        )