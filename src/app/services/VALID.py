from __future__ import annotations
from bisect import bisect_left, bisect_right
import math
from dataclasses import dataclass
from enum import Enum
from data.records import SetLogRecord

FALLBACK_REPS_RATIO = 0.35
COMPENSATION_REPS_RATIO = 0.80
MAX_WEIGHT_JUMP_RATIO = 0.25


min_reps = 8
top_reps=12
target_sets=3
sets= (
    SetLogRecord(
        id=1,
        workout_id=100,
        exercise_id=10,
        program_id=1,
        session_run_id="session_001",
        set_number=1,
                                                                    weight=60.0,
                                                                    reps=11,
        rir=3.0,
        partials=None,
        eccentrics=None,
        side="bilateral",
        grip="Normal",
        is_warmup=True,
        created_at=1755102000,
    ),
    SetLogRecord(
        id=2,
        workout_id=100,
        exercise_id=10,
        program_id=1,
        session_run_id="session_001",
        set_number=2,
                                                                    weight=80.0,
                                                                    reps=11,
        rir=2.0,
        partials=None,
        eccentrics=None,
        side="bilateral",
        grip="Normal",
        is_warmup=False,
        created_at=1755102060,
    ),
        SetLogRecord(
        id=2,
        workout_id=100,
        exercise_id=10,
        program_id=1,
        session_run_id="session_001",
        set_number=2,
                                                                    weight=80.0,
                                                                    reps=12,
        rir=2.0,
        partials=None,
        eccentrics=None,
        side="bilateral",
        grip="Normal",
        is_warmup=False,
        created_at=1755102060,
    ),
    SetLogRecord(
        id=3,
        workout_id=100,
        exercise_id=10,
        program_id=1,
        session_run_id="session_001",
        set_number=3,
                                                                    weight=85.0,
                                                                    reps=11,
        rir=1.0,
        partials=2.0,
        eccentrics=None,
        side="bilateral",
        grip="Normal",
        is_warmup=False,
        created_at=1755102120,
    ),
    SetLogRecord(
        id=4,
        workout_id=100,
        exercise_id=20,
        program_id=1,
        session_run_id="session_001",
        set_number=4,
                                                                    weight=30.0,
                                                                    reps=12,
        rir=2.0,
        partials=None,
        eccentrics=3.0,
        side="left",
        grip="Pronated",
        is_warmup=False,
        created_at=1755102180,
    ),
    SetLogRecord(
        id=5,
        workout_id=100,
        exercise_id=20,
        program_id=1,
        session_run_id="session_001",
        set_number=5,
                                                                    weight=30.0,
                                                                    reps=11,
        rir=1.0,
        partials=None,
        eccentrics=3.0,
        side="right",
        grip="Pronated",
        is_warmup=False,
        created_at=1755102240,
    ),
    SetLogRecord(
        id=6,
        workout_id=100,
        exercise_id=20,
        program_id=1,
        session_run_id="session_001",
        set_number=6,
                                                                    weight=54.0,
                                                                    reps=3,
        rir=1.0,
        partials=None,
        eccentrics=3.0,
        side="right",
        grip="Pronated",
        is_warmup=False,
        created_at=1755102240,
    ),
    SetLogRecord(
        id=7,
        workout_id=100,
        exercise_id=20,
        program_id=1,
        session_run_id="session_001",
        set_number=7,
                                                                    weight=150.0,
                                                                    reps=8,
        rir=1.0,
        partials=None,
        eccentrics=3.0,
        side="right",
        grip="Pronated",
        is_warmup=False,
        created_at=1755102240,
    ),
        SetLogRecord(
        id=7,
        workout_id=100,
        exercise_id=20,
        program_id=1,
        session_run_id="session_001",
        set_number=7,
                                                                    weight=150.0,
                                                                    reps=4,
        rir=1.0,
        partials=None,
        eccentrics=3.0,
        side="right",
        grip="Pronated",
        is_warmup=False,
        created_at=1755102240,
    ),
)



class Test:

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

        if not sets_by_weight:
            print("\nAucune série.")
            return None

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

        for weight in weights:
            reps_list = sets_by_weight[weight]

            print(f"\n>>> CHARGE {weight} kg")
            print(f"reps présentes : {reps_list}")

            min_count = 0
            preservation_count = 0
            compensation_count = 0
            top_count = 0
            top_compensation_count = 0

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
                    print(
                        f"    ✗ TARGET : "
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

                upper_progression_limit = (
                    candidate_weight * jump_factor
                )

                print(
                    f"Limite petit saut = "
                    f"{candidate_weight} × "
                    f"{jump_factor} = "
                    f"{upper_progression_limit} kg"
                )

                close_end = bisect_right(
                    weights,
                    upper_progression_limit,
                    candidate_index + 1,
                )

                print(
                    f"bisect_right -> "
                    f"close_end={close_end}"
                )

                print(
                    "Charges dans la zone petit saut : "
                    f"{weights[candidate_index + 1:close_end]}"
                )

                print(
                    "Charges dans la zone gros saut : "
                    f"{weights[close_end:]}"
                )

                # ----------------------------------------------------------
                # Petit saut
                # ----------------------------------------------------------

                close_target = self._range_sum(
                    min_prefix,
                    candidate_index + 1,
                    close_end,
                )

                count += close_target

                print(
                    f"TARGET des petits sauts = "
                    f"{close_target}"
                )

                print(
                    f"count après petits sauts = "
                    f"{count}"
                )

                if (
                    compensate_failed_progression
                    and self._range_sum(
                        compensation_prefix,
                        candidate_index + 1,
                        close_end,
                    ) > 0
                ):
                    compensation_available = True

                    print(
                        "✓ Compensation trouvée dans "
                        "les petits sauts"
                    )

                # ----------------------------------------------------------
                # Gros saut
                # ----------------------------------------------------------

                if close_end < len(weights):

                    print("\n  Zone GROS SAUT")

                    far_min = self._range_sum(
                        min_prefix,
                        close_end,
                        len(weights),
                    )

                    count += far_min

                    print(
                        f"TARGET gros saut = {far_min}"
                    )

                    far_fallback = self._range_sum(
                        preservation_prefix,
                        close_end,
                        len(weights),
                    )

                    if far_fallback > 0:
                        count += 1

                        print(
                            "✓ FALLBACK trouvé dans "
                            "la zone gros saut"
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
    ) -> float | None:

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
            return None

        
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

            if candidate_index + 1 < len(weights):


                recommended = None
                for index in range (candidate_index+1, len(weights)) : 
                    if not top_counts[index] :
                        recommended = weights[index]
                        break
                print (recommended)



                upper_weight_min_count = self._range_sum(
                    min_prefix,
                    candidate_index + 1,
                    len(weights),
                )

                count += upper_weight_min_count

                print(
                    f"Min des charges sup= {upper_weight_min_count}"
                )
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

                return (True, recommended)

            print(
                f"✗ Candidate rejetée : "
                f"{count} < {target_sets}"
            )

        print("\n" + "=" * 80)
        print("AUCUNE CHARGE VALIDÉE")
        print("Résultat : None")
        print("=" * 80)

        return (False, None)










tester = Test()

tester._calculate_should_increase(
    sets=sets,
    min_reps=min_reps,
    top_reps=top_reps,
    target_sets=target_sets,
    compensate_failed_progression=True,
)