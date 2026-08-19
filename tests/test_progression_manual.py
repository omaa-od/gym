# tests/test_progression_manual.py

from unittest.mock import Mock

from app.services.progression_service import ProgressionService
from data.records import SetLogRecord

# pytest -s tests/test_progression_manual.py

EXERCISE_ID = 1


def make_set(workout_id, set_number, weight, reps):
    return SetLogRecord(
        id=workout_id * 100 + set_number,
        workout_id=workout_id,
        exercise_id=EXERCISE_ID,
        program_id=None,
        session_run_id=None,
        set_number=set_number,
        weight=weight,
        reps=reps,
        rir=None,
        partials=None,
        eccentrics=None,
        side="both",
        grip="Normal",
        is_warmup=False,
        created_at=workout_id,
    )


def test_manual_progression():

    # ============================================================
    # MODIFIE UNIQUEMENT CES DONNÉES
    #
    # La séance 4 est la plus récente.
    # ============================================================

    workouts = {
        # 4: [
        #     make_set(4, 1, 80, 12),
        #     make_set(4, 2, 82, 12),
        #     make_set(4, 3, 82, 6),
        #     make_set(4, 4, 85, 12),
        #     make_set(4, 5, 87, 6),
        #     make_set(4, 6, 87, 6),
        #     make_set(4, 7, 89, 12),
        #     make_set(4, 8, 89, 6),
        #     # make_set(4, 8, 89, 8),
        #     make_set(4, 9, 91, 6),
        # ],

        3: [
            make_set(3, 1, 59, 8),
            make_set(3, 2, 59, 8),
            make_set(3, 3, 66, 6),
        ],

        2: [
            make_set(2, 1, 75, 12),
            make_set(2, 2, 75, 11),
            make_set(2, 3, 75, 10),
        ],

        1: [
            make_set(1, 1, 72.5, 12),
            make_set(1, 2, 72.5, 12),
            make_set(1, 3, 72.5, 12),
        ],
    }

    # ============================================================
    # EXERCICE
    #
    # Ici : 8-12 reps, donc :
    # min_reps = 8
    # top_reps = 12
    # ============================================================

    exercise = Mock()
    exercise.rep_range = (8, 12)

    catalog = Mock()
    catalog.get_exercise.return_value = exercise

    service = ProgressionService(catalog)

    # ============================================================
    # MOCK DE L'HISTORIQUE
    #
    # On reproduit l'ordre du repository :
    # séance la plus récente -> plus ancienne.
    # ============================================================

    history = tuple(
        record
        for workout_id in workouts
        for record in workouts[workout_id]
    )

    service._get_history = Mock(return_value=history)

    # ============================================================
    # MOCK DES SÉRIES D'UNE SÉANCE
    # ============================================================

    service._get_workout_sets = Mock(
        side_effect=lambda workout_id, **kwargs:
            tuple(workouts[workout_id])
    )

    # Nécessaire pour get_progression()
    service._get_last_workout_sets_from_history = Mock(
        side_effect=lambda history, **kwargs:
            tuple(workouts[history[0].workout_id])
    )

    # ============================================================
    # CALCUL
    # ============================================================

    result = service.get_progression(
        EXERCISE_ID,
        grip="Normal",
        side="both",
        target_sets=3,
    )

    # ============================================================
    # AFFICHAGE
    # ============================================================

    print()
    print("=" * 70)
    print("SIMULATION DE PROGRESSION")
    print("=" * 70)

    print("\nPARAMÈTRES")
    print("-" * 70)
    print("Exercice       :", EXERCISE_ID)
    print("Fourchette     :", exercise.rep_range)
    print("Target sets    :", 3)
    print("Grip           :", "Normal")
    print("Side           :", "both")

    print("\nENTRAÎNEMENTS")
    print("-" * 70)

    for workout_id, sets in workouts.items():
        print(f"\nSéance {workout_id} :")

        for s in sets:
            print(
                f"  Série {s.set_number}: "
                f"{s.weight:g} kg × {s.reps} reps"
            )

    print("\nRÉSULTAT")
    print("-" * 70)

    print(f"working_weight       = {result.working_weight}")
    print(f"increase_required    = {result.increase_required}")
    print(f"recommended_increase = {result.recommended_increase}")
    print(f"validated            = {result.validated_weight}")
    print(f"has_increased        = {result.has_increased}")
    print(
        f"previous_working_weight = "
        f"{result.previous_working_weight}"
    )
    print(
        f"current_working_weight  = "
        f"{result.current_working_weight}"
    )
    print(f"increase_type        = {result.increase_type}")
    print(
        f"increase_was_planned = "
        f"{result.increase_was_planned}"
    )
    print(f"has_history          = {result.has_history}")

    print("=" * 70)
    print()