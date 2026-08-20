"""Calcul des charges de travail et de la progression."""
from __future__ import annotations
from bisect import bisect_left, bisect_right
import math
from dataclasses import dataclass
from enum import Enum
from data.records import SetLogRecord
from app.services.catalog_service import CatalogService
from data.repositories import set_repository



FALLBACK_REPS_RATIO = 0.35
COMPENSATION_REPS_RATIO = 0.80
MAX_WEIGHT_JUMP_RATIO = 0.25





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
    recommended_increase: float | None
    validated_weight: float | None

    has_increased: bool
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


        exercise = self._get_exercise(exercise_id)

        history = self._get_history(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return ProgressionResult(
                working_weight=0.0,
                increase_required=False,
                recommended_increase=None,
                validated_weight=None,
                has_increased=False,
                previous_working_weight=0.0,
                current_working_weight=0.0,
                increase_type=IncreaseType.NONE,
                increase_was_planned=False,
                has_history=False,
            )

        
        min_reps, top_reps = exercise.rep_range

        # Cache limité à cet appel public.
        # Il évite de relire plusieurs fois les mêmes séries
        # lorsque plusieurs calculs utilisent les mêmes séances.
        workout_sets_cache = {}

        working_weight = self._calculate_working_weight(
            exercise_id=exercise_id,
            history=history,
            min_reps=min_reps,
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

        increase_required, recommended, validated = self._calculate_should_increase(
            sets=last_sets,
            min_reps=min_reps,
            top_reps=top_reps,
            target_sets=target_sets,
            compensate_failed_progression=True
        )

        increase_info = self._calculate_increase_info(
            exercise_id=exercise_id,
            history=history,
            grip=grip,
            side=side,
            min_reps=min_reps,
            top_reps=top_reps,
            target_sets=target_sets,
            workout_sets_cache=workout_sets_cache,
        )

        return ProgressionResult(
            working_weight=working_weight,
            increase_required=increase_required,
            recommended_increase=recommended,
            validated_weight=validated,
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

        exercise = self._get_exercise(exercise_id)


        history = self._get_history(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return 0.0

        min_reps, top_reps = exercise.rep_range

        return self._calculate_working_weight(
            exercise_id=exercise_id,
            history=history,
            min_reps=min_reps,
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
    ) -> tuple[bool, float | None, float | None]:
        """Indique si la dernière séance justifie une augmentation de charge."""

        exercise = self._get_exercise(exercise_id)
        min_reps, top_reps = exercise.rep_range

        sets = self._get_last_workout_sets(
            exercise_id,
            grip=grip,
            side=side,
        )

        return self._calculate_should_increase(
            sets=sets,
            min_reps=min_reps,
            top_reps=top_reps,
            target_sets=target_sets,
        )

    def has_increased_info(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        side: str = "both",
        target_sets: int = 3,
    ) :
        """Indique si le working weight a augmenté depuis la séance précédente."""

        exercise = self._get_exercise(exercise_id)


        history = self._get_history(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return False

        min_reps, top_reps = exercise.rep_range

        return self._calculate_increase_info(
            exercise_id=exercise_id,
            history=history,
            grip=grip,
            side=side,
            min_reps=min_reps,
            top_reps=top_reps,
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

        history: tuple[SetLogRecord, ...] = set_repository.list_for_exercise(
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

        sets: tuple[SetLogRecord, ...] = set_repository.list_for_workout(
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

        sets: tuple[SetLogRecord, ...] = set_repository.list_for_workout(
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
        grip: str,
        side: str,
        target_sets: int,
        workout_sets_cache=None,
    ) -> float:
        """Calcule le working weight à partir d'un historique."""

        if workout_sets_cache is None:
            workout_sets_cache = {}

        workout_ids: tuple[int, ...] = self._ordered_workout_ids(history)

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

            best: float | None = self._best_valid_weight(
                sets=sets,
                min_reps=min_reps,
                target_sets=target_sets,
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

    def _analyse(
        self,
        *,
        sets,
        target_sets: int,
        min_reps: int,
        top_reps: int | None = None,
        compensate_failed_progression: bool = False,
    ):
        print("\n" + "=" * 80)
        print("DÉBUT _analyse")
        print("=" * 80)

        print("\n[PARAMÈTRES]")
        print(f"min_reps                      = {min_reps}")
        print(f"target_sets                   = {target_sets}")
        print(f"top_reps                      = {top_reps}")
        print(
            "compensate_failed_progression = "
            f"{compensate_failed_progression}"
        )

        # ==================================================================
        # 1. Préparation des séries par charge
        # ==================================================================

        print("\n" + "-" * 80)
        print("1. PRÉPARATION DES SÉRIES PAR CHARGE")
        print("-" * 80)

        sets_by_weight: dict[float, list[int]] = {}

        for record in sets:
            weight = float(record.weight)

            print(
                f"Série reçue : "
                f"id={record.id}, "
                f"weight={weight}, "
                f"reps={record.reps}, "
                f"exercise_id={record.exercise_id}, "
                f"warmup={record.is_warmup}"
            )

            sets_by_weight.setdefault(weight, []).append(record.reps)

        print("\nraw :", sets_by_weight)

        if not sets or not sets_by_weight:
            print("\nAucune série.")

            empty: list[int] = []

            return (
                [],
                empty.copy(),
                empty.copy(),
                empty.copy(),
                empty.copy(),
                empty.copy(),
                [0],
                [0],
                [0],
                [0],
                [0],
                empty.copy(),
            )



        weights = sorted(sets_by_weight)

        print("\nweights triés :")
        print(weights)

        # ==================================================================
        # 2. Seuils
        # ==================================================================

        print("\n" + "-" * 80)
        print("2. CALCUL DES SEUILS")
        print("-" * 80)

        preservation_threshold = max(
            1,
            math.ceil(min_reps * FALLBACK_REPS_RATIO),
        )

        print(
            f"preservation_threshold = "
            f"{preservation_threshold}"
        )

        if compensate_failed_progression:
            min_compensation_threshold = math.ceil(
                min_reps * COMPENSATION_REPS_RATIO
            )
        else:
            min_compensation_threshold = None

        print(
            "min_compensation_threshold = "
            f"{min_compensation_threshold}"
        )

        if top_reps is not None:
            top_compensation_threshold = math.ceil(
                top_reps * 0.9
            )
        else:
            top_compensation_threshold = None

        print(
            "top_compensation_threshold = "
            f"{top_compensation_threshold}"
        )

        # ==================================================================
        # 3. Statistiques par charge
        # ==================================================================

        print("\n" + "-" * 80)
        print("3. CLASSIFICATION DES SÉRIES PAR CHARGE")
        print("-" * 80)

        min_counts: list[int] = []
        preservation_counts: list[int] = []
        compensation_counts: list[int] = []
        top_counts: list[int] = []
        top_compensation_counts: list[int] = []
        fail_counts: list[int] = []

        for weight in weights:
            reps_list = sets_by_weight[weight]

            print(f"\n>>> CHARGE {weight} kg")
            print(f"reps présentes : {reps_list}")

            min_count = 0
            preservation_count = 0
            compensation_count = 0
            top_count = 0
            top_compensation_count = 0
            fail_count = 0

            for reps in reps_list:

                print(f"\n  Analyse de {weight} kg / {reps} reps")

                # ----------------------------------------------------------
                # Validation normale
                # ----------------------------------------------------------

                if reps >= min_reps:
                    min_count += 1

                    print(
                        f"    ✓ TARGET : "
                        f"{reps} >= {min_reps}"
                    )
                else:
                    fail_count += 1
                    print(
                        f"    ✗ FAIL : "
                        f"{reps} < {min_reps}"
                    )

                # ----------------------------------------------------------
                # Fallback
                # ----------------------------------------------------------

                if (
                    reps < min_reps
                    and reps >= preservation_threshold
                ):
                    preservation_count += 1

                    print(
                        f"    ✓ FALLBACK : "
                        f"{preservation_threshold} <= "
                        f"{reps} < {min_reps}"
                    )

                # ----------------------------------------------------------
                # Compensation min
                # ----------------------------------------------------------

                if (
                    min_compensation_threshold is not None
                    and min_compensation_threshold <= reps < min_reps
                ):
                    compensation_count += 1

                    print(
                        f"    ✓ COMPENSATION : "
                        f"{min_compensation_threshold} <= "
                        f"{reps} < {min_reps}"
                    )

                # ----------------------------------------------------------
                # Top reps
                # ----------------------------------------------------------

                if top_reps is not None:

                    if reps >= top_reps:
                        top_count += 1

                        print(
                            f"    ✓ TOP : "
                            f"{reps} >= {top_reps}"
                        )

                    elif (
                        top_compensation_threshold is not None
                        and top_compensation_threshold > min_reps
                        and reps >= top_compensation_threshold
                    ):
                        top_compensation_count += 1

                        print(
                            f"    ✓ TOP Compensation : "
                            f"{reps} >= "
                            f"{top_compensation_threshold}"
                        )

            min_counts.append(min_count)
            preservation_counts.append(preservation_count)
            compensation_counts.append(compensation_count)
            top_counts.append(top_count)
            top_compensation_counts.append(
                top_compensation_count
            )
            fail_counts.append(fail_count)

            print("\n  RÉSULTAT POUR CETTE CHARGE :")
            print(f"    min_count              = {min_count}")
            print(
                f"    preservation_count     = "
                f"{preservation_count}"
            )
            print(
                f"    compensation_count     = "
                f"{compensation_count}"
            )
            print(f"    top_count              = {top_count}")
            print(
                f"    top_compensation_count = "
                f"{top_compensation_count}"
            )
            print(
                f"    fail_count = "
                f"{fail_count}"
            )

        # ==================================================================
        # 4. Préfixes
        # ==================================================================

        print("\n" + "-" * 80)
        print("4. CONSTRUCTION DES PRÉFIXES")
        print("-" * 80)

        min_prefix = self._prefix(min_counts)
        preservation_prefix = self._prefix(
            preservation_counts
        )
        compensation_prefix = self._prefix(
            compensation_counts
        )
        top_prefix = self._prefix(top_counts)
        top_compensation_prefix = self._prefix(
            top_compensation_counts
        )

        print(f"min_prefix              = {min_prefix}")
        print(
            f"preservation_prefix     = "
            f"{preservation_prefix}"
        )
        print(
            f"compensation_prefix     = "
            f"{compensation_prefix}"
        )
        print(f"top_prefix              = {top_prefix}")
        print(
            f"top_compensation_prefix = "
            f"{top_compensation_prefix}"
        )

        # IMPORTANT :
        # On retourne aussi weights et les counts.
        # Ils sont nécessaires dans _best_valid_weight.

        return (
            weights,
            min_counts,
            preservation_counts,
            compensation_counts,
            top_counts,
            top_compensation_counts,
            min_prefix,
            preservation_prefix,
            compensation_prefix,
            top_prefix,
            top_compensation_prefix,
            fail_counts
        )

    # ======================================================================
    # PREFIX
    # ======================================================================

    @staticmethod
    def _prefix(values: list[int]) -> list[int]:
        result = [0]
        total = 0

        for value in values:
            total += value
            result.append(total)

        return result

    # ======================================================================
    # RANGE SUM
    # ======================================================================

    @staticmethod
    def _range_sum(
        prefix: list[int],
        start: int,
        end: int,
    ) -> int:

        result = prefix[end] - prefix[start]

        print(
            f"    _range_sum("
            f"start={start}, end={end}"
            f") -> {result}"
        )

        return result

    # ======================================================================
    # BEST VALID WEIGHT
    # ======================================================================

    def _best_valid_weight(
        self,
        *,
        sets,
        target_sets: int,
        min_reps: int,
        compensate_failed_progression: bool = False,
    ) -> float | None:

        (
            weights,
            min_counts,
            preservation_counts,
            compensation_counts,
            _,
            _,
            min_prefix,
            preservation_prefix,
            compensation_prefix,
            _,
            _,
            _,
        ) = self._analyse(
            sets=sets,
            target_sets=target_sets,
            min_reps=min_reps,
            compensate_failed_progression=(
                compensate_failed_progression
            ),
        )

        if not weights:
            return None

        print("\n" + "=" * 80)
        print("5. ÉVALUATION DES CANDIDATES")
        print("=" * 80)

        # CORRECTION :
        # Tu avais MAX_JUMP_FOR_PROGRESSION_COMPENSATION,
        # mais cette constante n'existe pas.
        max_jump = MAX_WEIGHT_JUMP_RATIO
        jump_factor = 1.0 + max_jump

        print(f"\nmax_jump    = {max_jump}")
        print(f"jump_factor = {jump_factor}")

        for candidate_index in range(
            len(weights) - 1,
            -1,
            -1,
        ):

            candidate_weight = weights[candidate_index]

            print("\n" + "#" * 80)
            print(
                f"CANDIDATE : {candidate_weight} kg "
                f"(index={candidate_index})"
            )
            print("#" * 80)

            # --------------------------------------------------------------
            # 1. Séries exactement à cette charge
            # --------------------------------------------------------------

            count = min_counts[candidate_index]

            print(
                f"\n[1] Séries exactement à "
                f"{candidate_weight} kg"
            )
            print(
                f"min_count = "
                f"{min_counts[candidate_index]}"
            )
            print(f"count initial = {count}")

            compensation_available = False

            if compensate_failed_progression:
                compensation_available = (
                    compensation_counts[candidate_index] > 0
                )

                print(
                    "Compensation locale disponible ? "
                    f"{compensation_available}"
                )

            # --------------------------------------------------------------
            # 2. Charges supérieures
            # --------------------------------------------------------------

            print(
                f"\n[2] Recherche des charges SUPÉRIEURES "
                f"à {candidate_weight} kg"
            )

            if candidate_index + 1 < len(weights):

                # upper_progression_limit = (
                #     candidate_weight * jump_factor
                # )

                # print(
                #     f"Limite petit saut = "
                #     f"{candidate_weight} × "
                #     f"{jump_factor} = "
                #     f"{upper_progression_limit} kg"
                # )

                # close_end = bisect_right(
                #     weights,
                #     upper_progression_limit,
                #     candidate_index + 1,
                # )

                # print(
                #     f"bisect_right -> "
                #     f"close_end={close_end}"
                # )

                # print(
                #     "Charges dans la zone petit saut : "
                #     f"{weights[candidate_index + 1:close_end]}"
                # )

                # print(
                #     "Charges dans la zone gros saut : "
                #     f"{weights[close_end:]}"
                # )

                # # ----------------------------------------------------------
                # # Petit saut
                # # ----------------------------------------------------------

                # close_target = self._range_sum(
                #     min_prefix,
                #     candidate_index + 1,
                #     close_end,
                # )

                # count += close_target

                # print(
                #     f"TARGET des petits sauts = "
                #     f"{close_target}"
                # )

                # print(
                #     f"count après petits sauts = "
                #     f"{count}"
                # )

                # if (
                #     compensate_failed_progression
                #     and self._range_sum(
                #         compensation_prefix,
                #         candidate_index + 1,
                #         close_end,
                #     ) > 0
                # ):
                #     compensation_available = True

                #     print(
                #         "✓ Compensation trouvée dans "
                #         "les petits sauts"
                #     )

                # ----------------------------------------------------------
                # Gros saut
                # ----------------------------------------------------------

                # if close_end < len(weights):

                #     print("\n  Zone GROS SAUT")

                    far_min = self._range_sum(
                        min_prefix,
                        candidate_index+1,
                        len(weights),
                    )

                    count += far_min

                    print(
                        f"Min supérieure = {far_min}"
                    )

                    far_fallback = self._range_sum(
                        preservation_prefix,
                        candidate_index+1,
                        len(weights),
                    )

                    if compensate_failed_progression and not compensation_available:
                    
                        compensation_available = (
                            far_fallback > 0
                        )


                        print(
                            "✓ FALLBACK trouvé"
                        )

                    print(
                        f"count après gros saut = "
                        f"{count}"
                    )

            else:
                print("Aucune charge supérieure.")

            # --------------------------------------------------------------
            # 3. Compensation
            # --------------------------------------------------------------

            print("\n[3] COMPENSATION")

            print(
                f"compensation_available = "
                f"{compensation_available}"
            )

            if (
                compensate_failed_progression
                and compensation_available
            ):
                count += 1

                print("✓ +1 compensation")

                print(
                    f"count après compensation = "
                    f"{count}"
                )
            else:
                print("✗ Aucune compensation ajoutée")

            # --------------------------------------------------------------
            # 4. Résultat
            # --------------------------------------------------------------

            print("\n[4] RÉSULTAT DE LA CANDIDATE")

            print(f"Nombre de validations = {count}")
            print(f"Objectif              = {target_sets}")

            if count >= target_sets:

                print("\n" + "!" * 80)
                print(
                    f"✓ CANDIDATE VALIDÉE : "
                    f"{candidate_weight} kg"
                )
                print("!" * 80)

                return candidate_weight

            print(
                f"✗ Candidate rejetée : "
                f"{count} < {target_sets}"
            )

        print("\n" + "=" * 80)
        print("AUCUNE CHARGE VALIDÉE")
        print("Résultat : None")
        print("=" * 80)

        return None

    # ======================================================================
    # CALCUL SHOULD INCREASE
    # ======================================================================

    def _calculate_should_increase(
        self,
        *,
        sets,
        target_sets: int,
        min_reps: int,
        top_reps: int,
        compensate_failed_progression: bool = False,
    ) -> tuple[bool, float | None, float | None] :

        (
            weights,
            min_counts,
            preservation_counts,
            compensation_counts,
            top_counts,
            top_compensation_counts,
            min_prefix,
            preservation_prefix,
            compensation_prefix,
            top_prefix,
            top_compensation_prefix,
            fail_counts 
        ) = self._analyse(
            sets=sets,
            target_sets=target_sets,
            min_reps=min_reps,
            top_reps=top_reps,
            compensate_failed_progression=(
                compensate_failed_progression
            ),
        )

        if not weights:
            return (False, None, None)

        
        print("\n" + "=" * 80)
        print("5. ÉVALUATION DES CANDIDATES")
        print("=" * 80)

        max_jump = MAX_WEIGHT_JUMP_RATIO
        jump_factor = 1.0 + max_jump

        print(f"\nmax_jump    = {max_jump}")
        print(f"jump_factor = {jump_factor}")

        for candidate_index in range(
            len(weights) - 1,
            -1,
            -1,
        ):

            candidate_weight = weights[candidate_index]
            

            print("\n" + "#" * 80)
            print(
                f"CANDIDATE : {candidate_weight} kg "
                f"(index={candidate_index})"
            )
            print("#" * 80)

            count = top_counts[candidate_index]

            print(
                f"\n[1] Séries exactement à {candidate_weight} kg"
            )
            print(
                f"top_count = {top_counts[candidate_index]}"
            )
            print(f"count initial = {count}")

            compensation_available = False

            if compensate_failed_progression :
                compensation_available = (
                    top_compensation_counts[candidate_index] > 0
                )

                print(
                    "Compensation locale disponible ? "
                    f"{compensation_available}"
                )

            # --------------------------------------------------------------
            # 2. Charges supérieures
            # --------------------------------------------------------------

            print(
                f"\n[2] Recherche des charges SUPÉRIEURES à "
                f"{candidate_weight} kg"
            )
            recommended = None
            if candidate_index + 1 < len(weights):


                recommended: float | None = self.get_recommendation(
                    candidate_index=candidate_index,
                    weights=weights,
                    min_counts=min_counts,
                    top_counts=top_counts,
                    fail_counts=fail_counts,

                )


                upper_weight_min_count: int = self._range_sum(
                    min_prefix,
                    candidate_index + 1,
                    len(weights),
                )

                count += upper_weight_min_count

                # une série top de valeur sup compte 1x pour 2
                upper_weight_top_count: bool = self._range_sum(
                    top_prefix,
                    candidate_index + 1,
                    len(weights),
                ) > 0
                
                if upper_weight_top_count :
                    count += 1

                print(
                    f"Min des charges sup= {upper_weight_min_count}"
                )
                print ("bonus top ? ", upper_weight_top_count)
                print(
                    f"count = {count}"
                )

            else:
                print(
                    "Aucune charge supérieure."
                )

            # --------------------------------------------------------------
            # 4. Compensation
            # --------------------------------------------------------------

            print("\n[4] COMPENSATION")

            print(
                f"compensation_available = "
                f"{compensation_available}"
            )

            if (
                compensate_failed_progression
                and compensation_available
            ):
                count += 1

                print(
                    "✓ +1 compensation"
                )
                print(
                    f"count après compensation = {count}"
                )
            else:
                print(
                    "✗ Aucune compensation ajoutée"
                )

            # --------------------------------------------------------------
            # 5. Résultat
            # --------------------------------------------------------------

            print("\n[5] RÉSULTAT DE LA CANDIDATE")

            print(f"Nombre de validations = {count}")
            print(f"Objectif             = {target_sets}")

            if count >= target_sets:

                print(
                    "\n" + "!" * 80
                )
                print(
                    f"✓ CANDIDATE VALIDÉE : {candidate_weight} kg"
                )
                print(
                    "!" * 80
                )
                print (True, recommended, candidate_weight)
                return (True, recommended, candidate_weight)

            print(
                f"✗ Candidate rejetée : "
                f"{count} < {target_sets}"
            )

        print("\n" + "=" * 80)
        print("AUCUNE CHARGE VALIDÉE")
        print("Résultat : None")
        print("=" * 80)
        print (False, None, None)

        return (False, None, None)

    @staticmethod
    def get_recommendation (
        *,
        candidate_index:int,
        weights:list,
        min_counts:list,
        top_counts:list,
        fail_counts: list
    ) -> float | None:

        recommended = None
        for index in range (candidate_index+1, len(weights)) : 

            if (
                min_counts[index] and (                     # Il existe au moins 1 série valide et :
                    min_counts[index]>top_counts[index]         # Toutes les séries ne sont pas au max
                    or fail_counts[index]                       # Ou il existe des échecs
                ) 
            ):
                recommended = weights[index]
                break

        print ("premier tour :",recommended)


        # faire le second tour car si toutes sont à 12 moins de 3x sans échec rien n'est rendu

        if recommended == None :

            for index in range (len(weights)-1,candidate_index, -1) : 
                if min_counts[index] :
                    recommended = weights[index]
                    break
        print ("2e tour :", recommended)
        
        

        if recommended:
            return recommended
        else :
            return None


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
        top_reps: int,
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
            top_reps=top_reps,
            target_sets=target_sets,
            compensate_failed_progression=True
        ) [0]

        current_weight = self._calculate_working_weight(
            exercise_id=exercise_id,
            history=history,
            min_reps=min_reps,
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
        print ({
            "has_increased": has_increased,
            "previous_working_weight": previous_weight,
            "current_working_weight": current_weight,
            "increase_type": increase_type,
            "increase_was_planned": increase_was_planned,
        })
        return {
            "has_increased": has_increased,
            "previous_working_weight": previous_weight,
            "current_working_weight": current_weight,
            "increase_type": increase_type,
            "increase_was_planned": increase_was_planned,
        }


