from __future__ import annotations
from bisect import bisect_left, bisect_right
import math
from dataclasses import dataclass
from enum import Enum
from data.records import SetLogRecord

# 20 -> 40   = +100 %   : compensation interdite
# MAX_JUMP_FOR_PROGRESSION_COMPENSATION = 0.25

# Seuil secondaire servant uniquement à préserver une charge
# inférieure lorsqu'une série a été effectuée beaucoup plus lourd.
#
# Il ne peut JAMAIS contribuer à valider la charge supérieure.
#
# Pour une fourchette 8-12 :
# ceil(8 * 0.25) = 2 reps
# FALLBACK_REPS_RATIO = 0.35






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
                                                                    reps=10,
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
        id=3,
        workout_id=100,
        exercise_id=10,
        program_id=1,
        session_run_id="session_001",
        set_number=3,
                                                                    weight=85.0,
                                                                    reps=7,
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
                                                                    reps=5,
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
    target_sets: int,
    min_reps: int,
    top_reps: int | None = None,
    compensate_failed_progression: bool = False,
) -> float | None:

    print("\n" + "=" * 80)
    print("DÉBUT _best_valid_weight")
    print("=" * 80)

    print("\n[PARAMÈTRES]")
    print(f"min_reps                     = {min_reps}")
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

    print ("\nraw : ", sets_by_weight)

    # print("\nsets_by_weight :")
    # for weight, reps_list in sets_by_weight.items():
    #     print(f"  {weight} kg -> {reps_list}")

    if not sets_by_weight:
        # print("\nAucune série -> return None")
        return None

    weights = sorted(sets_by_weight)

    print("\nweights triés :")
    print(f"  {weights}")

    # ==================================================================
    # 2. Seuils
    # ==================================================================

    print("\n" + "-" * 80)
    print("2. CALCUL DES SEUILS")
    print("-" * 80)

    preservation_threshold = max(
            1,
            math.ceil(min_reps * 0.35),
        )

    print(
        f"preservation_threshold = {preservation_threshold}"
    )

    if compensate_failed_progression:
        min_compensation_threshold = math.ceil(
            min_reps * 0.8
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

            # Validation normale
            if reps >= min_reps:
                min_count += 1
                print(
                    f"    ✓ TARGET : {reps} >= {min_reps}"
                )
            else:
                print(
                    f"    ✗ TARGET : {reps} < {min_reps}"
                )

            # Fallback
            if (
                reps < min_reps
                and reps >= preservation_threshold
            ):
                preservation_count += 1
                print(
                    f"    ✓ FALLBACK : "
                    f"{preservation_threshold} <= {reps} < {min_reps}"
                )

            # Compensation exacte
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

            # top_reps
            if top_reps is not None:

                if reps >= top_reps:
                    top_count += 1
                    print(
                        f"    ✓ TOP : {reps} >= {top_reps}"
                    )

                elif (
                    top_compensation_threshold is not None
                    and top_compensation_threshold > min_reps
                    and reps >= top_compensation_threshold
                ):
                    top_compensation_count += 1
                    print(
                        f"    ✓ TOP Compensation : "
                        f"{reps} >= {top_compensation_threshold}"
                    )

        min_counts.append(min_count)
        preservation_counts.append(preservation_count)
        compensation_counts.append(compensation_count)
        top_counts.append(top_count)
        top_compensation_counts.append(top_compensation_count)

        print("\n  RÉSULTAT POUR CETTE CHARGE :")
        print(f"    min_count              = {min_count}")
        print(f"    preservation_count     = {preservation_count}")
        print(f"    compensation_count     = {compensation_count}")
        print(f"    top_count              = {top_count}")
        print(f"    top_compensation_count = {top_compensation_count}")

    print("\nSTATISTIQUES FINALES :")

    for i, weight in enumerate(weights):
        print(
            f"  {weight} kg -> "
            f"target={min_counts[i]}, "
            f"fallback={preservation_counts[i]}, "
            f"progression={compensation_counts[i]}, "
            f"top={top_counts[i]}, "
            f"top_progression={top_compensation_counts[i]}"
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

    min_prefix = _prefix(min_counts)
    preservation_prefix = _prefix(preservation_counts)
    compensation_prefix = _prefix(compensation_counts)
    top_prefix = _prefix(top_counts)
    top_compensation_prefix = _prefix(top_compensation_counts)

    print(f"min_prefix                = {min_prefix}")
    print(f"preservation_prefix       = {preservation_prefix}")
    print(f"compensation_prefix       = {compensation_prefix}")
    print(f"top_prefix                = {top_prefix}")
    print(f"top_compensation_prefix   = {top_compensation_prefix}")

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

    max_jump = 0.25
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

        count = min_counts[candidate_index]

        print(
            f"\n[1] Séries exactement à {candidate_weight} kg"
        )
        print(
            f"min_count = {min_counts[candidate_index]}"
        )
        print(f"count initial = {count}")

        compensation_available = False

        if compensate_failed_progression :
            compensation_available = (
                compensation_counts[candidate_index] > 0
            )

            print(
                "Compensation locale disponible ? "
                f"{compensation_available}"
            )
        
        
        # if (
        #     compensation_available
        #     and count < target_sets // 2
        # ):
        #     print (count)
        #     print (target_sets // 2)
        #     continue
            
        # if count <  math.ceil (target_sets/2) :
        #     print (count)
        #     print ((target_sets // 2) + 1)
        #     continue
        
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
                min_prefix,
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

            # Gros saut
            if close_end < len(weights):

                print("\n  Zone GROS SAUT")

                far_target = _range_sum(
                    min_prefix,
                    close_end,
                    len(weights),
                )

                count += far_target

                print(
                    f"TARGET gros saut = {far_target}"
                )

                far_fallback = _range_sum(
                    preservation_prefix,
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

        # print(
        #     f"\n[3] Recherche des charges INFÉRIEURES à "
        #     f"{candidate_weight} kg"
        # )

        # if candidate_index > 0 and top_reps is not None:

        #     print(
        #         f"Charges inférieures : "
        #         f"{weights[:candidate_index]}"
        #     )

        #     lower_top = _range_sum(
        #         top_prefix,
        #         0,
        #         candidate_index,
        #     )

        #     count += lower_top

        #     print(
        #         f"TOP des charges inférieures = {lower_top}"
        #     )

        #     print(
        #         f"count après TOP = {count}"
        #     )

        #     if compensate_failed_progression:

        #         lower_progression_limit = (
        #             candidate_weight / jump_factor
        #         )

        #         print(
        #             f"\nLimite basse petit saut = "
        #             f"{candidate_weight} / {jump_factor} "
        #             f"= {lower_progression_limit} kg"
        #         )

        #         lower_start = bisect_left(
        #             weights,
        #             lower_progression_limit,
        #             0,
        #             candidate_index,
        #         )

        #         print(
        #             f"bisect_left -> lower_start={lower_start}"
        #         )

        #         print(
        #             "Charges concernées par la "
        #             "compensation : "
        #             f"{weights[lower_start:candidate_index]}"
        #         )

        #         lower_progression = _range_sum(
        #             top_compensation_prefix,
        #             lower_start,
        #             candidate_index,
        #         )

        #         print(
        #             f"TOP PROGRESSION = "
        #             f"{lower_progression}"
        #         )

        #         if lower_progression > 0:
        #             compensation_available = True

        #             print(
        #                 "✓ Compensation trouvée "
        #                 "sur charge inférieure"
        #             )

        # else:
        #     print(
        #         "Pas de charges inférieures exploitables."
        #     )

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
    min_reps=min_reps,
    target_sets=target_sets,
    top_reps=top_reps,
    compensate_failed_progression=True
    )