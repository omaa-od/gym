from __future__ import annotations
from bisect import bisect_left, bisect_right
import math
from dataclasses import dataclass
from enum import Enum
from data.records import SetLogRecord
from app.services import ProgressionService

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






target_reps = 6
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
        reps=12,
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
        reps=10,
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
        reps=8,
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

    print("\n" + "=" * 80)
    print("DÉBUT _best_valid_weight")
    print("=" * 80)

    print("\n[PARAMÈTRES]")
    print(f"target_reps                  = {target_reps}")
    print(f"target_sets                  = {target_sets}")
    print(f"top_reps                     = {top_reps}")
    print(f"compensate_failed_progression = {compensate_failed_progression}")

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

    print("\nsets_by_weight :")
    for weight, reps_list in sets_by_weight.items():
        print(f"  {weight} kg -> {reps_list}")

    if not sets_by_weight:
        print("\nAucune série -> return None")
        return None

    weights = sorted(sets_by_weight, reverse=True)

    print("\nweights triés :")
    print(f"  {weights}")

    # ==================================================================
    # 2. Seuils
    # ==================================================================

    print("\n" + "-" * 80)
    print("2. CALCUL DES SEUILS")
    print("-" * 80)

    fallback_threshold = (
        ProgressionService._fallback_reps_threshold(
            min_reps=target_reps,
        )
    )

    print(
        f"fallback_threshold = {fallback_threshold}"
    )

    if compensate_failed_progression:
        exact_compensation_threshold = math.ceil(
            target_reps * 0.8
        )
    else:
        exact_compensation_threshold = None

    print(
        "exact_compensation_threshold = "
        f"{exact_compensation_threshold}"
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

    target_counts: list[int] = []
    fallback_counts: list[int] = []
    progression_counts: list[int] = []
    top_counts: list[int] = []
    top_progression_counts: list[int] = []

    for weight in weights:
        reps_list = sets_by_weight[weight]

        print(f"\n>>> CHARGE {weight} kg")
        print(f"reps présentes : {reps_list}")

        target_count = 0
        fallback_count = 0
        progression_count = 0
        top_count = 0
        top_progression_count = 0

        for reps in reps_list:

            print(f"\n  Analyse de {weight} kg / {reps} reps")

            # Validation normale
            if reps >= target_reps:
                target_count += 1
                print(
                    f"    ✓ TARGET : {reps} >= {target_reps}"
                )
            else:
                print(
                    f"    ✗ TARGET : {reps} < {target_reps}"
                )

            # Fallback
            if (
                reps < target_reps
                and reps >= fallback_threshold
            ):
                fallback_count += 1
                print(
                    f"    ✓ FALLBACK : "
                    f"{fallback_threshold} <= {reps} < {target_reps}"
                )

            # Compensation exacte
            if (
                exact_compensation_threshold is not None
                and exact_compensation_threshold <= reps < target_reps
            ):
                progression_count += 1
                print(
                    f"    ✓ PROGRESSION : "
                    f"{exact_compensation_threshold} <= "
                    f"{reps} < {target_reps}"
                )

            # top_reps
            if top_reps is not None:

                if reps >= top_reps:
                    top_count += 1
                    print(
                        f"    ✓ TOP : {reps} >= {top_reps}"
                    )

                elif (
                    top_compensation_threshold is not None
                    and reps >= top_compensation_threshold
                ):
                    top_progression_count += 1
                    print(
                        f"    ✓ TOP PROGRESSION : "
                        f"{reps} >= {top_compensation_threshold}"
                    )

        target_counts.append(target_count)
        fallback_counts.append(fallback_count)
        progression_counts.append(progression_count)
        top_counts.append(top_count)
        top_progression_counts.append(top_progression_count)

        print("\n  RÉSULTAT POUR CETTE CHARGE :")
        print(f"    target_count           = {target_count}")
        print(f"    fallback_count         = {fallback_count}")
        print(f"    progression_count      = {progression_count}")
        print(f"    top_count              = {top_count}")
        print(f"    top_progression_count = {top_progression_count}")

    print("\nSTATISTIQUES FINALES :")

    for i, weight in enumerate(weights):
        print(
            f"  {weight} kg -> "
            f"target={target_counts[i]}, "
            f"fallback={fallback_counts[i]}, "
            f"progression={progression_counts[i]}, "
            f"top={top_counts[i]}, "
            f"top_progression={top_progression_counts[i]}"
        )

    # ==================================================================
    # 4. Préfixes
    # ==================================================================

    print("\n" + "-" * 80)
    print("4. CONSTRUCTION DES PRÉFIXES")
    print("-" * 80)

    def _prefix(values: list[int]) -> list[int]:
        result = [0]
        total = 0

        for value in values:
            total += value
            result.append(total)

        return result

    target_prefix = _prefix(target_counts)
    fallback_prefix = _prefix(fallback_counts)
    progression_prefix = _prefix(progression_counts)
    top_prefix = _prefix(top_counts)
    top_progression_prefix = _prefix(top_progression_counts)

    print(f"target_prefix            = {target_prefix}")
    print(f"fallback_prefix          = {fallback_prefix}")
    print(f"progression_prefix       = {progression_prefix}")
    print(f"top_prefix               = {top_prefix}")
    print(f"top_progression_prefix   = {top_progression_prefix}")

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

    # ==================================================================
    # 5. Évaluation des candidates
    # ==================================================================

    print("\n" + "=" * 80)
    print("5. ÉVALUATION DES CANDIDATES")
    print("=" * 80)

    max_jump = MAX_JUMP_FOR_PROGRESSION_COMPENSATION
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

        count = target_counts[candidate_index]

        print(
            f"\n[1] Séries exactement à {candidate_weight} kg"
        )
        print(
            f"target_count = {target_counts[candidate_index]}"
        )
        print(f"count initial = {count}")

        compensation_available = False

        if compensate_failed_progression:
            compensation_available = (
                progression_counts[candidate_index] > 0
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

            upper_progression_limit = (
                candidate_weight * jump_factor
            )

            print(
                f"Limite petit saut = "
                f"{candidate_weight} × {jump_factor} "
                f"= {upper_progression_limit} kg"
            )

            close_end = bisect_right(
                weights,
                upper_progression_limit,
                candidate_index + 1,
            )

            print(
                f"bisect_right -> close_end={close_end}"
            )

            print(
                "Charges dans la zone petit saut : "
                f"{weights[candidate_index + 1:close_end]}"
            )

            print(
                "Charges dans la zone gros saut : "
                f"{weights[close_end:]}"
            )

            # Petit saut
            close_target = _range_sum(
                target_prefix,
                candidate_index + 1,
                close_end,
            )

            count += close_target

            print(
                f"TARGET des petits sauts = {close_target}"
            )
            print(
                f"count après petits sauts = {count}"
            )

            if (
                compensate_failed_progression
                and _range_sum(
                    progression_prefix,
                    candidate_index + 1,
                    close_end,
                ) > 0
            ):
                compensation_available = True

                print(
                    "✓ Compensation trouvée dans "
                    "les petits sauts"
                )

            # Gros saut
            if close_end < len(weights):

                print("\n  Zone GROS SAUT")

                far_target = _range_sum(
                    target_prefix,
                    close_end,
                    len(weights),
                )

                count += far_target

                print(
                    f"TARGET gros saut = {far_target}"
                )

                far_fallback = _range_sum(
                    fallback_prefix,
                    close_end,
                    len(weights),
                )

                count += far_fallback

                print(
                    f"FALLBACK gros saut = {far_fallback}"
                )

                print(
                    f"count après gros saut = {count}"
                )

        else:
            print(
                "Aucune charge supérieure."
            )

        # --------------------------------------------------------------
        # 3. Charges inférieures
        # --------------------------------------------------------------

        print(
            f"\n[3] Recherche des charges INFÉRIEURES à "
            f"{candidate_weight} kg"
        )

        if candidate_index > 0 and top_reps is not None:

            print(
                f"Charges inférieures : "
                f"{weights[:candidate_index]}"
            )

            lower_top = _range_sum(
                top_prefix,
                0,
                candidate_index,
            )

            count += lower_top

            print(
                f"TOP des charges inférieures = {lower_top}"
            )

            print(
                f"count après TOP = {count}"
            )

            if compensate_failed_progression:

                lower_progression_limit = (
                    candidate_weight / jump_factor
                )

                print(
                    f"\nLimite basse petit saut = "
                    f"{candidate_weight} / {jump_factor} "
                    f"= {lower_progression_limit} kg"
                )

                lower_start = bisect_left(
                    weights,
                    lower_progression_limit,
                    0,
                    candidate_index,
                )

                print(
                    f"bisect_left -> lower_start={lower_start}"
                )

                print(
                    "Charges concernées par la "
                    "compensation : "
                    f"{weights[lower_start:candidate_index]}"
                )

                lower_progression = _range_sum(
                    top_progression_prefix,
                    lower_start,
                    candidate_index,
                )

                print(
                    f"TOP PROGRESSION = "
                    f"{lower_progression}"
                )

                if lower_progression > 0:
                    compensation_available = True

                    print(
                        "✓ Compensation trouvée "
                        "sur charge inférieure"
                    )

        else:
            print(
                "Pas de charges inférieures exploitables."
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




_best_valid_weight(
    sets=sets,
    target_reps=target_reps,
    target_sets=target_sets,
    top_reps=top_reps,
    compensate_failed_progression=True
    )