"""Calcul des charges de travail et de la progression."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum


from app.services.catalog_service import CatalogService
from data.repositories import set_repository

# ------------------------------------------------------------------
# Paramètres de validation des progressions
# ------------------------------------------------------------------

# Au-delà de cette différence relative entre la charge candidate
# et la charge effectivement réalisée, la compensation classique
# de 90 % des max reps n'est plus autorisée pour faire valider
# la charge supérieure.
#
# Exemple :
# 20 -> 22.5 = +12.5 %  : compensation autorisée
# 20 -> 25   = +25 %    : selon la convention choisie ci-dessous,
#                          encore autorisée si <= seuil
# 20 -> 40   = +100 %   : compensation interdite
MAX_JUMP_FOR_PROGRESSION_COMPENSATION = 0.25

# Seuil secondaire servant uniquement à préserver une charge
# inférieure lorsqu'une série a été effectuée beaucoup plus lourd.
#
# Il ne peut JAMAIS contribuer à valider la charge supérieure.
#
# Pour une fourchette 8-12 :
# ceil(8 * 0.25) = 2 reps
FALLBACK_REPS_RATIO = 0.25





class IncreaseType(str, Enum):
    """Origine d'une augmentation du working weight."""

    NONE = "none"
    NATURAL = "natural"
    PLANNED = "planned"


@dataclass(frozen=True)
class ProgressionResult:
    """Résultat du calcul de progression pour une configuration donnée."""

    working_weight: float
    increase_required: bool

    # Compatibilité avec l'ancienne API.
    has_increased: bool

    # Détail de l'évolution du working weight.
    previous_working_weight: float
    current_working_weight: float
    increase_type: IncreaseType
    increase_was_planned: bool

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
                previous_working_weight=0.0,
                current_working_weight=0.0,
                increase_type=IncreaseType.NONE,
                increase_was_planned=False,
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

        increase_info = self._calculate_increase_info(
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
            has_increased=increase_info["has_increased"],
            previous_working_weight=increase_info["previous_working_weight"],
            current_working_weight=increase_info["current_working_weight"],
            increase_type=increase_info["increase_type"],
            increase_was_planned=increase_info["increase_was_planned"],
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

        info = self._calculate_increase_info(
            exercise_id=exercise_id,
            history=history,
            grip=grip,
            side=side,
            min_reps=min_reps,
            max_reps=max_reps,
            target_sets=target_sets,
            workout_sets_cache={},
        )

        return info["has_increased"]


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
    def _relative_load_jump(
        lower_weight: float,
        higher_weight: float,
    ) -> float:
        """Retourne l'augmentation relative entre deux charges."""

        if lower_weight <= 0:
            return float("inf")

        return (higher_weight - lower_weight) / lower_weight


    @staticmethod
    def _can_use_progression_compensation(
        *,
        lower_weight: float,
        higher_weight: float,
    ) -> bool:
        """Indique si la compensation classique reste autorisée.

        La compensation sert ici uniquement à faire valider la charge
        supérieure par une série effectuée à une charge inférieure.

        Un saut trop important désactive cette compensation.
        """

        jump = ProgressionService._relative_load_jump(
            lower_weight,
            higher_weight,
        )

        return jump <= MAX_JUMP_FOR_PROGRESSION_COMPENSATION

    @staticmethod
    def _can_use_fallback_threshold(
        *,
        lower_weight: float,
        higher_weight: float,
    ) -> bool:
        """Indique si le fallback est autorisé.

        La compensation sert ici uniquement à faire valider la charge
        inférieure par une série effectuée à une charge supérieure.

        Un saut très important est nécessaire pour activer cette compensation.
        """

        jump = ProgressionService._relative_load_jump(
            lower_weight,
            higher_weight,
        )

        return jump > MAX_JUMP_FOR_PROGRESSION_COMPENSATION


    @staticmethod
    def _fallback_reps_threshold(
        *,
        min_reps: int,
    ) -> int:
        """Seuil secondaire de préservation d'une charge inférieure.

        Ce seuil ne peut jamais servir à valider la charge supérieure.
        """

        return max(
            1,
            math.ceil(min_reps * FALLBACK_REPS_RATIO),
        )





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

        Trois mécanismes sont distingués :

        1. Validation normale :
        une série atteint target_reps à la charge candidate.

        2. Validation d'une charge supérieure par une charge inférieure :
        une série à la charge inférieure doit atteindre top_reps.
        La compensation à 90 % de top_reps reste possible pour les
        petits sauts de charge, mais est désactivée pour les gros sauts.

        3. Préservation d'une charge inférieure :
        une série effectuée beaucoup plus lourd peut compter pour une
        charge inférieure via un seuil secondaire.
        Ce mécanisme ne peut JAMAIS valider la charge supérieure.
        """

        weighted_sets = [
            (float(record.weight), record.reps)
            for record in sets
        ]

        weights = sorted(
            {weight for weight, _ in weighted_sets},
            reverse=True
        )


        if compensate_failed_progression:
            exact_compensation_threshold = math.ceil(
                target_reps * 0.8
            )
        else:
            exact_compensation_threshold = None

        fallback_threshold = ProgressionService._fallback_reps_threshold(
            min_reps=target_reps,
        )

        for weight in weights:
            count = 0

            # Compensation utilisée pour cette candidate.
            compensation_used = False

            for record_weight, reps in weighted_sets:

                # ==========================================================
                # 1. Série effectuée exactement à la charge candidate
                # ==========================================================

                if record_weight == weight:

                    if reps >= target_reps:
                        count += 1
                        continue

                    if (
                        compensate_failed_progression
                        and exact_compensation_threshold is not None
                        and not compensation_used
                        and reps >= exact_compensation_threshold
                    ):
                        count += 1
                        compensation_used = True

                    continue

                # ==========================================================
                # 2. Série effectuée à une charge supérieure
                # ==========================================================

                if record_weight > weight:

                    # Une série suffisamment bonne à une charge supérieure
                    # valide normalement la charge inférieure.
                    if reps >= target_reps:
                        count += 1
                        continue

                    # Compensation
                    
                    if (
                        compensate_failed_progression
                        and exact_compensation_threshold is not None
                        and not compensation_used
                        and reps >= exact_compensation_threshold
                        and ProgressionService._can_use_progression_compensation(
                        lower_weight=weight,
                        higher_weight=record_weight,
                        )
                    ):
                        count += 1
                        compensation_used = True
                        continue


                    # Seuil secondaire :
                    # cette série peut préserver la charge inférieure,
                    # mais elle ne peut jamais valider record_weight.
                    # Seulement si elle est beaucoup plus élevée.


                    if (
                        reps >= fallback_threshold
                        and ProgressionService._can_use_fallback_threshold(
                        lower_weight=weight,
                        higher_weight=record_weight,
                        )
                    ):
                        
                        count += 1

                    continue

                # ==========================================================
                # 3. Série effectuée à une charge inférieure
                # ==========================================================

                # Une série au sommet de la fourchette peut contribuer
                # à valider la charge supérieure.
                if (
                    top_reps is not None
                    and reps >= top_reps
                ):
                    count += 1
                    continue

                # La compensation classique de progression est conditionnée
                # par l'importance du saut.
                if (
                    compensate_failed_progression
                    and top_reps is not None
                    and not compensation_used
                    and reps >= math.ceil(top_reps * 0.9)
                    and ProgressionService._can_use_progression_compensation(
                        lower_weight=record_weight,
                        higher_weight=weight,
                    )
                ):
                    count += 1
                    compensation_used = True

            if count >= target_sets:
                return weight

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

        threshold = math.ceil(max_reps * 0.9)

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

def _calculate_increase_info(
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
) -> dict:
    """Détermine l'évolution du working weight lors de la dernière séance.

    Une augmentation est :
    - NATURAL si elle n'était pas demandée avant la séance ;
    - PLANNED si la séance précédente justifiait déjà une augmentation.

    Le calcul compare toujours le working weight avant et après
    la dernière séance.
    """

    if workout_sets_cache is None:
        workout_sets_cache = {}

    workout_ids = self._ordered_workout_ids(history)

    if len(workout_ids) < 2:
        return {
            "has_increased": False,
            "previous_working_weight": 0.0,
            "current_working_weight": 0.0,
            "increase_type": IncreaseType.NONE,
            "increase_was_planned": False,
        }

    last_workout_id = workout_ids[0]

    previous_history = tuple(
        record
        for record in history
        if record.workout_id != last_workout_id
    )

    if not previous_history:
        return {
            "has_increased": False,
            "previous_working_weight": 0.0,
            "current_working_weight": 0.0,
            "increase_type": IncreaseType.NONE,
            "increase_was_planned": False,
        }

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

    increase_was_planned = self._calculate_should_increase(
        sets=previous_sets,
        min_reps=min_reps,
        max_reps=max_reps,
        target_sets=target_sets,
    )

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

    has_increased = (
        previous_weight > 0
        and current_weight > previous_weight
    )

    if not has_increased:
        increase_type = IncreaseType.NONE
        increase_was_planned = False
    elif increase_was_planned:
        increase_type = IncreaseType.PLANNED
    else:
        increase_type = IncreaseType.NATURAL

    return {
        "has_increased": has_increased,
        "previous_working_weight": previous_weight,
        "current_working_weight": current_weight,
        "increase_type": increase_type,
        "increase_was_planned": increase_was_planned,
    }