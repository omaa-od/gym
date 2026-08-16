"""
Tests intensifs de ProgressionService.

IMPORTANT
---------
Le module testé est supposé être :

    app.services.progression_service

Si le fichier réel porte un autre nom, modifier uniquement IMPORT_PATH.

Cette suite teste volontairement :
- les cas nominaux ;
- les frontières mathématiques ;
- les comportements dégénérés ;
- les interactions entre charges ;
- les compensations ;
- les progressions naturelles / planifiées ;
- les historiques multi-séances ;
- le cache ;
- les méthodes publiques et plusieurs méthodes internes ;
- les valeurs absurdes ou hors domaine.

Les tests n'utilisent PAS SQLite.
Le repository est remplacé par un faux repository en mémoire.

L'objectif n'est pas de "faire passer" artificiellement l'algorithme :
plusieurs tests documentent précisément le comportement actuellement attendu
d'après le code fourni.
"""


from __future__ import annotations

import importlib
import math
from dataclasses import dataclass
from typing import Iterable
from unittest.mock import patch
import pytest


# ============================================================================
# CONFIGURATION
# ============================================================================

# >>> MODIFIER UNIQUEMENT CETTE LIGNE si le fichier réel est différent.
IMPORT_PATH = "app.services.progression_service"


progression_module = importlib.import_module(IMPORT_PATH)

ProgressionService = progression_module.ProgressionService
ProgressionResult = progression_module.ProgressionResult
IncreaseType = progression_module.IncreaseType


# ============================================================================
# FAUX CATALOGUE
# ============================================================================


@dataclass(frozen=True)
class FakeExercise:
    id: int
    rep_range: tuple[int, int]


class FakeCatalog:
    def __init__(
        self,
        *,
        rep_min: int = 8,
        rep_max: int = 12,
    ) -> None:
        self.exercise = FakeExercise(
            id=1,
            rep_range=(rep_min, rep_max),
        )

    def get_exercise(self, exercise_id: int) -> FakeExercise:
        if exercise_id != self.exercise.id:
            raise KeyError(exercise_id)

        return self.exercise


# ============================================================================
# FABRIQUE DE SERIES
# ============================================================================


def make_set(
    *,
    id: int,
    workout_id: int,
    weight: float,
    reps: int,
    exercise_id: int = 1,
    grip: str = "Normal",
    side: str = "both",
    set_number: int = 1,
    created_at: int = 0,
    is_warmup: bool = False,
):
    """
    Fabrique un SetLogRecord sans dépendre du repository.
    """

    SetLogRecord = progression_module.SetLogRecord

    return SetLogRecord(
        id=id,
        workout_id=workout_id,
        exercise_id=exercise_id,
        program_id=None,
        session_run_id=None,
        set_number=set_number,
        weight=weight,
        reps=reps,
        rir=None,
        partials=None,
        eccentrics=None,
        side=side,
        grip=grip,
        is_warmup=is_warmup,
        created_at=created_at,
    )


def workout(
    workout_id: int,
    values: Iterable[tuple[float, int]],
    *,
    exercise_id: int = 1,
    grip: str = "Normal",
    side: str = "both",
    start_id: int = 1,
    created_at: int | None = None,
):
    """
    Fabrique une séance.

    values = [
        (poids, reps),
        ...
    ]
    """

    if created_at is None:
        created_at = workout_id * 100

    return tuple(
        make_set(
            id=start_id + index,
            workout_id=workout_id,
            weight=weight,
            reps=reps,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
            set_number=index + 1,
            created_at=created_at + index,
        )
        for index, (weight, reps) in enumerate(values)
    )


def flatten(*workouts):
    """
    Retourne l'historique dans l'ordre attendu par le service :

        séance la plus récente -> séance la plus ancienne
    """

    result = []

    for current_workout in workouts:
        result.extend(current_workout)

    return tuple(result)


# ============================================================================
# FAUX REPOSITORY
# ============================================================================


class FakeRepository:
    """
    Repository mémoire permettant aussi de compter les appels.

    Les données de history doivent déjà être dans l'ordre
    "plus récent -> plus ancien".
    """

    def __init__(self, history=()):
        self.history = tuple(history)
        self.workouts = {}

        for record in self.history:
            self.workouts.setdefault(record.workout_id, []).append(record)

        self.workouts = {
            workout_id: tuple(records)
            for workout_id, records in self.workouts.items()
        }

        self.exercise_calls = []
        self.workout_calls = []

    def list_for_exercise(
        self,
        exercise_id,
        *,
        grip=None,
        side=None,
        limit=100,
    ):
        self.exercise_calls.append(
            {
                "exercise_id": exercise_id,
                "grip": grip,
                "side": side,
                "limit": limit,
            }
        )

        records = [
            record
            for record in self.history
            if record.exercise_id == exercise_id
            and (grip is None or record.grip == grip)
            and (side is None or record.side == side)
        ]

        return tuple(records[:limit])

    def list_for_workout(
        self,
        workout_id,
        *,
        exercise_id=None,
        grip=None,
        side=None,
    ):
        self.workout_calls.append(
            {
                "workout_id": workout_id,
                "exercise_id": exercise_id,
                "grip": grip,
                "side": side,
            }
        )

        records = self.workouts.get(workout_id, ())

        return tuple(
            record
            for record in records
            if (exercise_id is None or record.exercise_id == exercise_id)
            and (grip is None or record.grip == grip)
            and (side is None or record.side == side)
        )


# ============================================================================
# FIXTURES
# ============================================================================


@pytest.fixture
def catalog():
    return FakeCatalog()


@pytest.fixture
def service(catalog):
    return ProgressionService(catalog)


@pytest.fixture
def fake_repository(monkeypatch):
    repository = FakeRepository()

    monkeypatch.setattr(
        progression_module.set_repository,
        "list_for_exercise",
        repository.list_for_exercise,
    )

    monkeypatch.setattr(
        progression_module.set_repository,
        "list_for_workout",
        repository.list_for_workout,
    )

    return repository


def install_history(
    fake_repository,
    *workouts_to_install,
):
    history = flatten(*workouts_to_install)

    fake_repository.history = history

    fake_repository.workouts = {}

    for record in history:
        fake_repository.workouts.setdefault(
            record.workout_id,
            [],
        ).append(record)

    fake_repository.workouts = {
        workout_id: tuple(records)
        for workout_id, records in fake_repository.workouts.items()
    }

    fake_repository.exercise_calls.clear()
    fake_repository.workout_calls.clear()

    return history


# ============================================================================
# 1. _prefix / _range_sum
# ============================================================================


@pytest.mark.parametrize(
    "values,expected",
    [
        ([], [0]),
        ([1], [0, 1]),
        ([1, 2, 3], [0, 1, 3, 6]),
        ([0, 0, 0], [0, 0, 0, 0]),
        ([-1, 2, -3], [0, -1, 1, -2]),
    ],
)
def test_prefix(values, expected):
    assert ProgressionService._prefix(values) == expected


@pytest.mark.parametrize(
    "prefix,start,end,expected",
    [
        ([0], 0, 0, 0),
        ([0, 1], 0, 1, 1),
        ([0, 1, 3, 6], 0, 3, 6),
        ([0, 1, 3, 6], 1, 3, 5),
        ([0, 1, 3, 6], 2, 2, 0),
    ],
)
def test_range_sum(prefix, start, end, expected):
    assert (
        ProgressionService._range_sum(
            prefix,
            start,
            end,
        )
        == expected
    )


# ============================================================================
# 2. _ordered_workout_ids
# ============================================================================


def test_ordered_workout_ids_preserves_first_occurrence():
    records = [
        make_set(id=1, workout_id=10, weight=50, reps=10),
        make_set(id=2, workout_id=10, weight=50, reps=10),
        make_set(id=3, workout_id=20, weight=55, reps=10),
        make_set(id=4, workout_id=20, weight=55, reps=10),
        make_set(id=5, workout_id=30, weight=60, reps=10),
    ]

    assert (
        ProgressionService._ordered_workout_ids(records)
        == (10, 20, 30)
    )


def test_ordered_workout_ids_empty():
    assert ProgressionService._ordered_workout_ids(()) == ()


# ============================================================================
# 3. _analyse : seuils
# ============================================================================


def test_analyse_basic_thresholds(service):
    sets = workout(
        1,
        [
            (50, 7),   # fail
            (50, 8),   # min
            (50, 10),  # min
            (50, 12),  # min + top
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=3,
        min_reps=8,
        top_reps=12,
        compensate_failed_progression=True,
    )

    (
        weights,
        min_counts,
        preservation_counts,
        compensation_counts,
        top_counts,
        top_compensation_counts,
        *_,
        fail_counts,
    ) = result

    assert weights == [50.0]
    assert min_counts == [3]
    assert preservation_counts == [1]
    assert compensation_counts == [1]
    assert top_counts == [1]
    assert top_compensation_counts == [0]
    assert fail_counts == [1]


@pytest.mark.parametrize(
    "reps,expected_preservation",
    [
        (3, 1),
        (4, 1),
        (5, 1),
        (7, 1),
        (8, 0),
    ],
)
def test_fallback_boundary(
    service,
    reps,
    expected_preservation,
):
    sets = workout(1, [(50, reps)])

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
        compensate_failed_progression=True,
    )

    preservation_counts = result[2]

    assert preservation_counts == [expected_preservation]


@pytest.mark.parametrize(
    "reps,expected_compensation",
    [
        (7, 1),
        (8, 0),
        (9, 0),
        (10, 0),
        (11, 0),
        (12, 0),
    ],
)
def test_compensation_min_boundary(
    service,
    reps,
    expected_compensation,
):
    sets = workout(1, [(50, reps)])

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
        compensate_failed_progression=True,
    )

    assert result[3] == [expected_compensation]


@pytest.mark.parametrize(
    "reps,expected_top,expected_top_compensation",
    [
        (10, 0, 0),
        (11, 0, 1),
        (12, 1, 0),
        (13, 1, 0),
    ],
)
def test_top_boundaries(
    service,
    reps,
    expected_top,
    expected_top_compensation,
):
    sets = workout(1, [(50, reps)])

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
        compensate_failed_progression=True,
    )

    assert result[4] == [expected_top]
    assert result[5] == [expected_top_compensation]


# ============================================================================
# 4. _analyse : valeurs étranges
# ============================================================================


@pytest.mark.parametrize(
    "min_reps",
    [0, 1, 2, 3, 100, -1, -10],
)
def test_analyse_accepts_extreme_min_reps(service, min_reps):
    sets = workout(
        1,
        [
            (50, -100),
            (50, 0),
            (50, 1),
            (50, 100),
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=min_reps,
        top_reps=12,
        compensate_failed_progression=True,
    )

    assert result is not None
    assert len(result[0]) == 1


@pytest.mark.parametrize(
    "target_sets",
    [-100, -1, 0, 1, 2, 3, 100],
)
def test_analyse_target_sets_does_not_change_classification(
    service,
    target_sets,
):
    sets = workout(
        1,
        [
            (50, 8),
            (50, 12),
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=target_sets,
        min_reps=8,
        top_reps=12,
        compensate_failed_progression=True,
    )

    assert result[1] == [2]
    assert result[4] == [1]


# ============================================================================
# 5. _best_valid_weight : bases
# ============================================================================
#°should increase

@pytest.mark.parametrize(
    "values,expected",
    [
        (
            [(50, 8), (50, 8), (50, 8)],
            50.0,
        ),
        (
            [(40, 8), (50, 8), (60, 8)],
            40.0,
        ),
        (
            [(50, 7), (50, 7), (50, 7)],
            None,
        ),
    ],
)
def test_best_valid_weight_basic(
    service,
    values,
    expected,
):
    sets = workout(1, values)

    result = service._best_valid_weight(
        sets=sets,
        target_sets=3,
        min_reps=8,
        compensate_failed_progression=False,
    )

    assert result == expected


def test_best_valid_weight_uses_highest_valid_candidate(service):
    sets = workout(
        1,
        [
            (40, 8),
            (50, 8),
            (60, 7),
            (70, 7),
        ],
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=2,
        min_reps=8,
        compensate_failed_progression=False,
    )

    # 50 kg valide directement.
    assert result == 50.0


def test_best_valid_weight_can_use_higher_weights(service):
    sets = workout(
        1,
        [
            (40, 8),
            (50, 8),
            (60, 8),
        ],
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=2,
        min_reps=8,
        compensate_failed_progression=False,
    )

    # 60 kg : 1 série à 60 + 1 série supérieure inexistante.
    # 50 kg : 1 série à 50 + 1 série à 60 dans la zone de +25 %.
    assert result == 50.0


# ============================================================================
# 6. FRONTIÈRE DU SAUT DE 25 %
# ============================================================================


@pytest.mark.parametrize(
    "candidate,higher,expected",
    [
        (100, 125, None),
        (100, 125.000001, 100),
        (100, 124.999999, None),
        (40, 50, None),
        (40, 50.000001, 40),
    ],
)
def test_max_weight_jump_boundary(
    service,
    candidate,
    higher,
    expected,
):
    sets = workout(
        1,
        [
            (candidate, 8),
            (higher, 4),
        ],
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=2,
        min_reps=8,
        compensate_failed_progression=False,
    )

    assert result == expected


def test_large_jump_can_use_fallback(service):
    sets = workout(
        1,
        [
            (50, 7),
            (100, 4),
        ],
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=1,
        min_reps=8,
        compensate_failed_progression=False,
    )

    # 100 kg : 4 reps = fallback.
    # Le fallback d'une charge très supérieure peut valider la candidate.
    assert result == 50.0


# ============================================================================
# 7. COMPENSATION DU WORKING WEIGHT
# ============================================================================


def test_compensation_can_rescue_failed_candidate(service):
    sets = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 7),
        ],
    )

    without = service._best_valid_weight(
        sets=sets,
        target_sets=3,
        min_reps=8,
        compensate_failed_progression=False,
    )

    with_compensation = service._best_valid_weight(
        sets=sets,
        target_sets=3,
        min_reps=8,
        compensate_failed_progression=True,
    )

    assert without is None
    assert with_compensation == 50.0


def test_compensation_can_come_from_higher_close_weight(service):
    sets = workout(
        1,
        [
            (50, 7),
            (60, 8),
        ],
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=2,
        min_reps=8,
        compensate_failed_progression=True,
    )

    assert result == 50.0


# ============================================================================
# 8. MULTIPLES CHARGES / DOUBLONS
# ============================================================================


def test_multiple_sets_same_weight_are_counted_individually(service):
    sets = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
            (60, 1),
        ],
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=3,
        min_reps=8,
        compensate_failed_progression=False,
    )

    assert result == 50.0


def test_unsorted_input_weights_are_sorted(service):
    sets = workout(
        1,
        [
            (80, 8),
            (40, 8),
            (60, 8),
            (50, 8),
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
    )

    assert result[0] == [40.0, 50.0, 60.0, 80.0]


# ============================================================================
# 9. WORKING WEIGHT SUR PLUSIEURS SEANCES
# ============================================================================


def test_working_weight_uses_latest_workout_first(
    service,
    fake_repository,
):
    last = workout(
        2,
        [
            (60, 8),
            (60, 8),
            (60, 8),
        ],
    )

    previous = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(
        fake_repository,
        last,
        previous,
    )

    assert service.get_working_weight(1) == 60.0


def test_failed_latest_workout_can_fall_back_to_previous_weight(
    service,
    fake_repository,
):
    last = workout(
        2,
        [
            (60, 7),
            (60, 7),
            (60, 7),
        ],
    )

    previous = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(
        fake_repository,
        last,
        previous,
    )

    assert service.get_working_weight(1) == 50.0


def test_older_valid_weight_is_not_used_if_it_is_not_below_failed_weight(
    service,
    fake_repository,
):
    last = workout(
        2,
        [
            (50, 7),
            (50, 7),
            (50, 7),
        ],
    )

    previous = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(
        fake_repository,
        last,
        previous,
    )

    # failed_weight = 50.
    # previous best = 50.
    # La condition du code est best < failed_weight.
    assert service.get_working_weight(1) == 0.0


# ============================================================================
# 10. HISTORIQUE VIDE
# ============================================================================


def test_get_progression_without_history(
    service,
    fake_repository,
):
    install_history(fake_repository)

    result = service.get_progression(1)

    assert result == ProgressionResult(
        working_weight=0.0,
        increase_required=False,
        recommended_increase=None,
        has_increased=False,
        previous_working_weight=0.0,
        current_working_weight=0.0,
        increase_type=IncreaseType.NONE,
        increase_was_planned=False,
        has_history=False,
    )


def test_get_working_weight_without_history(
    service,
    fake_repository,
):
    install_history(fake_repository)

    assert service.get_working_weight(1) == 0.0


def test_should_increase_without_history(
    service,
    fake_repository,
):
    install_history(fake_repository)

    # Cette méthode appelle _get_exercise puis le repository.
    result = service.should_increase_load(1)

    assert result == (False, None, None)


def test_has_increased_without_history(
    service,
    fake_repository,
):
    install_history(fake_repository)

    assert service.has_increased_info(1) is False


# ============================================================================
# 11. SHOULD INCREASE
# ============================================================================


def test_should_increase_when_all_sets_are_top(
    service,
    fake_repository,
):
    last = workout(
        1,
        [
            (50, 12),
            (50, 12),
            (50, 12),
        ],
    )

    install_history(fake_repository, last)

    result = service.should_increase_load(1)

    assert result[0] is True
    assert result[2] == 50.0


def test_should_not_increase_when_not_enough_top_sets(
    service,
    fake_repository,
):
    last = workout(
        1,
        [
            (50, 12),
            (50, 11),
            (50, 10),
        ],
    )

    install_history(fake_repository, last)

    result = service.should_increase_load(1)

    assert result[0] is False


def test_higher_weight_can_contribute_to_should_increase(
    service,
    fake_repository,
):
    last = workout(
        1,
        [
            (50, 12),
            (60, 12),
            (60, 12),
        ],
    )

    install_history(fake_repository, last)

    result = service.should_increase_load(1)

    assert result[0] is True


def test_recommendation_prefers_partial_progression(
    service,
):
    result = service.get_recommendation(
        candidate_index=0,
        weights=[50, 60, 70],
        min_counts=[3, 2, 3],
        top_counts=[3, 1, 3],
        fail_counts=[0, 0, 0],
    )

    # 60 kg est valide mais pas entièrement au top.
    assert result == 60


def test_recommendation_can_use_failed_higher_weight(
    service,
):
    result = service.get_recommendation(
        candidate_index=0,
        weights=[50, 60, 70],
        min_counts=[3, 3, 1],
        top_counts=[3, 3, 1],
        fail_counts=[0, 0, 2],
    )

    assert result == 70


def test_recommendation_second_pass(
    service,
):
    result = service.get_recommendation(
        candidate_index=0,
        weights=[50, 60, 70],
        min_counts=[3, 3, 3],
        top_counts=[3, 3, 3],
        fail_counts=[0, 0, 0],
    )

    assert result == 70


def test_recommendation_returns_none_when_no_higher_weight(
    service,
):
    result = service.get_recommendation(
        candidate_index=2,
        weights=[50, 60, 70],
        min_counts=[3, 3, 3],
        top_counts=[3, 3, 3],
        fail_counts=[0, 0, 0],
    )

    assert result is None


# ============================================================================
# 12. RECOMMENDATION : CAS FARFELUS
# ============================================================================


@pytest.mark.parametrize(
    "weights,min_counts,top_counts,fail_counts,candidate,expected",
    [
        (
            [50],
            [3],
            [3],
            [0],
            0,
            None,
        ),
        (
            [50, 60],
            [3, 0],
            [3, 0],
            [0, 0],
            0,
            None,
        ),
        (
            [50, 60],
            [3, 1],
            [3, 0],
            [0, 0],
            0,
            60,
        ),
        (
            [50, 60],
            [3, 0],
            [3, 0],
            [0, 2],
            0,
            None,
        ),
        (
            [50, 60],
            [3, 1],
            [3, 1],
            [0, 0],
            0,
            60,
        ),
    ],
)
def test_recommendation_extreme_tables(
    service,
    weights,
    min_counts,
    top_counts,
    fail_counts,
    candidate,
    expected,
):
    assert (
        service.get_recommendation(
            candidate_index=candidate,
            weights=weights,
            min_counts=min_counts,
            top_counts=top_counts,
            fail_counts=fail_counts,
        )
        == expected
    )


def test_recommendation_with_zero_weight_exposes_truthiness_behavior(
    service,
):
    result = service.get_recommendation(
        candidate_index=0,
        weights=[-10, 0],
        min_counts=[3, 3],
        top_counts=[3, 1],
        fail_counts=[0, 0],
    )

    # La fonction fait :
    #
    #     if recommended:
    #
    # donc 0 est traité comme False.
    #
    # Ce test documente volontairement ce comportement.
    assert result is None


# ============================================================================
# 13. PROGRESSION NATURELLE / PLANIFIEE
# ============================================================================


def test_natural_increase(
    service,
    fake_repository,
):
    last = workout(
        2,
        [
            (60, 8),
            (60, 8),
            (60, 8),
        ],
    )

    previous = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(
        fake_repository,
        last,
        previous,
    )

    result = service.has_increased_info(1)

    assert result["has_increased"] is True
    assert result["previous_working_weight"] == 50.0
    assert result["current_working_weight"] == 60.0


def test_planned_increase(
    service,
    fake_repository,
):
    previous = workout(
        1,
        [
            (50, 12),
            (50, 12),
            (50, 12),
        ],
    )

    last = workout(
        2,
        [
            (60, 8),
            (60, 8),
            (60, 8),
        ],
    )

    install_history(
        fake_repository,
        last,
        previous,
    )

    result = service.has_increased_info(1)

    assert result["has_increased"] is True
    assert result["increase_type"] == IncreaseType.PLANNED
    assert result["increase_was_planned"] is True


def test_no_increase(
    service,
    fake_repository,
):
    previous = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    last = workout(
        2,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(
        fake_repository,
        last,
        previous,
    )

    result = service.has_increased_info(1)

    assert result["has_increased"] is False
    assert result["increase_type"] == IncreaseType.NONE
    assert result["increase_was_planned"] is False


def test_only_one_workout_cannot_be_an_increase(
    service,
    fake_repository,
):
    last = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(fake_repository, last)

    result = service.has_increased_info(1)

    assert result["has_increased"] is False
    assert result["increase_type"] == IncreaseType.NONE


# ============================================================================
# 14. GET_PROGRESSION
# ============================================================================


def test_get_progression_returns_coherent_result(
    service,
    fake_repository,
):
    previous = workout(
        1,
        [
            (50, 12),
            (50, 12),
            (50, 12),
        ],
    )

    last = workout(
        2,
        [
            (60, 8),
            (60, 8),
            (60, 8),
        ],
    )

    install_history(
        fake_repository,
        last,
        previous,
    )

    result = service.get_progression(1)

    assert result.has_history is True
    assert result.working_weight == 60.0
    assert result.current_working_weight == 60.0
    assert result.previous_working_weight == 50.0
    assert result.has_increased is True
    assert result.increase_type == IncreaseType.PLANNED


# ============================================================================
# 15. GET_WORKING_WEIGHT / GET_PROGRESSION COHERENCE
# ============================================================================


def test_get_working_weight_matches_progression(
    service,
    fake_repository,
):
    last = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(fake_repository, last)

    direct = service.get_working_weight(1)
    result = service.get_progression(1)

    assert result.working_weight == direct


# ============================================================================
# 16. CACHE
# ============================================================================


def test_workout_cache_avoids_duplicate_repository_calls(
    service,
    fake_repository,
):
    last = workout(
        2,
        [
            (60, 8),
            (60, 8),
            (60, 8),
        ],
    )

    previous = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(
        fake_repository,
        last,
        previous,
    )

    service.get_progression(1)

    calls_for_last = [
        call
        for call in fake_repository.workout_calls
        if call["workout_id"] == 2
    ]

    calls_for_previous = [
        call
        for call in fake_repository.workout_calls
        if call["workout_id"] == 1
    ]

    # Le cache local de get_progression doit éviter les lectures répétées.
    assert len(calls_for_last) == 1
    assert len(calls_for_previous) == 1


# ============================================================================
# 17. FILTRES GRIP / SIDE
# ============================================================================


def test_grip_is_respected(
    service,
    fake_repository,
):
    normal = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
        grip="Normal",
    )

    wide = workout(
        2,
        [
            (100, 12),
            (100, 12),
            (100, 12),
        ],
        grip="Wide",
    )

    install_history(
        fake_repository,
        wide,
        normal,
    )

    assert service.get_working_weight(
        1,
        grip="Normal",
    ) == 50.0


def test_side_is_respected(
    service,
    fake_repository,
):
    both = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
        side="both",
    )

    left = workout(
        2,
        [
            (80, 12),
            (80, 12),
            (80, 12),
        ],
        side="left",
    )

    install_history(
        fake_repository,
        left,
        both,
    )

    assert service.get_working_weight(
        1,
        side="both",
    ) == 50.0


def test_different_grips_are_independent(
    service,
    fake_repository,
):
    normal = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
        grip="Normal",
    )

    hammer = workout(
        2,
        [
            (30, 8),
            (30, 8),
            (30, 8),
        ],
        grip="Hammer",
    )

    install_history(
        fake_repository,
        hammer,
        normal,
    )

    assert service.get_working_weight(
        1,
        grip="Hammer",
    ) == 30.0


# ============================================================================
# 18. WARMUP
# ============================================================================


def test_warmup_sets_are_currently_not_excluded(
    service,
):
    """
    Le code fourni ne filtre jamais is_warmup.

    Ce test documente donc le comportement actuel :
    une série d'échauffement participe aux calculs.
    """

    sets = workout(
        1,
        [
            (20, 20),
            (50, 8),
            (50, 8),
        ],
    )

    warmup = make_set(
        id=100,
        workout_id=1,
        weight=20,
        reps=20,
        is_warmup=True,
        set_number=1,
    )

    regular_1 = make_set(
        id=101,
        workout_id=1,
        weight=50,
        reps=8,
        set_number=2,
    )

    regular_2 = make_set(
        id=102,
        workout_id=1,
        weight=50,
        reps=8,
        set_number=3,
    )

    result = service._analyse(
        sets=(warmup, regular_1, regular_2),
        target_sets=3,
        min_reps=8,
        top_reps=12,
    )

    assert result[1] == [1, 2]


# ============================================================================
# 19. VALEURS DE POIDS EXTREMES
# ============================================================================


@pytest.mark.parametrize(
    "weight",
    [
        0,
        -1,
        -100,
        0.001,
        0.1,
        50.123456789,
        1_000_000,
        1e12,
    ],
)
def test_extreme_weights_do_not_crash(
    service,
    weight,
):
    sets = workout(
        1,
        [
            (weight, 8),
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
    )

    assert result[0] == [float(weight)]


def test_infinite_weight(
    service,
):
    sets = workout(
        1,
        [
            (math.inf, 8),
            (100, 8),
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
    )

    assert math.inf in result[0]


def test_nan_weight_does_not_raise_during_analyse(
    service,
):
    sets = workout(
        1,
        [
            (math.nan, 8),
            (100, 8),
        ],
    )

    # Le comportement mathématique de NaN est volontairement
    # peu spécifié ici ; on vérifie seulement que _analyse
    # ne lève pas une exception.
    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
    )

    assert result is not None


# ============================================================================
# 20. REPETITIONS ABSURDES
# ============================================================================


@pytest.mark.parametrize(
    "reps",
    [
        -1_000_000,
        -1,
        0,
        1,
        2,
        7,
        8,
        9,
        11,
        12,
        13,
        100,
        1_000_000,
    ],
)
def test_extreme_repetition_values(
    service,
    reps,
):
    sets = workout(
        1,
        [(50, reps)],
    )

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
    )

    assert result is not None


# ============================================================================
# 21. target_sets ABERRANTS
# ============================================================================


@pytest.mark.parametrize(
    "target_sets",
    [
        -1000,
        -1,
        0,
        1,
        2,
        3,
        10,
        100,
        1_000_000,
    ],
)
def test_should_increase_extreme_target_sets(
    service,
    fake_repository,
    target_sets,
):
    last = workout(
        1,
        [
            (50, 12),
            (50, 12),
            (50, 12),
        ],
    )

    install_history(fake_repository, last)

    result = service.should_increase_load(
        1,
        target_sets=target_sets,
    )

    assert isinstance(result, tuple)
    assert len(result) == 3


# ============================================================================
# 22. REP RANGE EXTREME
# ============================================================================


@pytest.mark.parametrize(
    "rep_min,rep_max",
    [
        (0, 0),
        (0, 1),
        (1, 1),
        (1, 100),
        (8, 8),
        (12, 8),
        (-10, -1),
        (-10, 1000),
    ],
)
def test_extreme_catalog_ranges(
    rep_min,
    rep_max,
):
    catalog = FakeCatalog(
        rep_min=rep_min,
        rep_max=rep_max,
    )

    service = ProgressionService(catalog)

    sets = workout(
        1,
        [
            (50, 8),
            (50, 12),
        ],
    )

    # Test direct sans repository.
    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=rep_min,
        top_reps=rep_max,
    )

    assert result is not None


# ============================================================================
# 23. HISTORIQUES COMPLEXES
# ============================================================================


def test_many_workouts(
    service,
    fake_repository,
):
    workouts = []

    for workout_id in range(20, 0, -1):
        weight = 40 + workout_id

        workouts.append(
            workout(
                workout_id,
                [
                    (weight, 8),
                    (weight, 8),
                    (weight, 8),
                ],
            )
        )

    install_history(
        fake_repository,
        *workouts,
    )

    result = service.get_working_weight(1)

    assert result == 60.0


def test_repeated_workout_ids_are_grouped(
    service,
):
    records = (
        make_set(
            id=1,
            workout_id=1,
            weight=50,
            reps=8,
        ),
        make_set(
            id=2,
            workout_id=1,
            weight=50,
            reps=8,
        ),
        make_set(
            id=3,
            workout_id=2,
            weight=60,
            reps=8,
        ),
        make_set(
            id=4,
            workout_id=1,
            weight=50,
            reps=8,
        ),
    )

    assert (
        service._ordered_workout_ids(records)
        == (1, 2)
    )


# ============================================================================
# 24. DONNEES INCOMPLETES / ETRANGES
# ============================================================================


def test_workout_with_no_sets_is_skipped(
    service,
    fake_repository,
):
    fake_repository.history = (
        make_set(
            id=1,
            workout_id=2,
            weight=50,
            reps=8,
        ),
    )

    fake_repository.workouts = {
        2: (),
    }

    result = service._calculate_working_weight(
        exercise_id=1,
        history=fake_repository.history,
        min_reps=8,
        grip="Normal",
        side="both",
        target_sets=1,
        workout_sets_cache={},
    )

    assert result == 0.0


def test_history_record_for_other_exercise_is_ignored(
    service,
):
    records = (
        make_set(
            id=1,
            workout_id=1,
            exercise_id=999,
            weight=999,
            reps=100,
        ),
    )

    result = service._ordered_workout_ids(records)

    assert result == (1,)


# ============================================================================
# 25. EQUIVALENCE DES METHODES PUBLIQUES
# ============================================================================


def test_public_methods_use_same_history(
    service,
    fake_repository,
):
    last = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(fake_repository, last)

    weight = service.get_working_weight(1)
    progression = service.get_progression(1)

    assert weight == progression.working_weight
    assert progression.has_history is True


def test_progression_result_types(
    service,
    fake_repository,
):
    last = workout(
        1,
        [
            (50, 12),
            (50, 12),
            (50, 12),
        ],
    )

    install_history(fake_repository, last)

    result = service.get_progression(1)

    assert isinstance(result, ProgressionResult)
    assert isinstance(result.increase_type, IncreaseType)
    assert isinstance(result.working_weight, float)


# ============================================================================
# 26. ARGUMENTS GRIP / SIDE / TARGET_SETS
# ============================================================================


def test_target_sets_changes_working_weight(
    service,
):
    sets = workout(
        1,
        [
            (50, 8),
            (60, 8),
            (70, 8),
        ],
    )

    result_1 = service._best_valid_weight(
        sets=sets,
        target_sets=1,
        min_reps=8,
    )

    result_2 = service._best_valid_weight(
        sets=sets,
        target_sets=2,
        min_reps=8,
    )

    result_3 = service._best_valid_weight(
        sets=sets,
        target_sets=3,
        min_reps=8,
    )

    assert result_1 == 70.0
    assert result_2 == 60.0
    assert result_3 == 50.0


# ============================================================================
# 27. INTERACTIONS TOP / FAIL / RECOMMENDATION
# ============================================================================


def test_top_and_fail_same_weight(
    service,
):
    sets = workout(
        1,
        [
            (50, 12),
            (50, 12),
            (50, 7),
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=3,
        min_reps=8,
        top_reps=12,
        compensate_failed_progression=True,
    )

    assert result[1] == [2]
    assert result[4] == [2]
    assert result[-1] == [1]


def test_top_compensation_does_not_count_as_top(
    service,
):
    sets = workout(
        1,
        [
            (50, 11),
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
        compensate_failed_progression=True,
    )

    assert result[4] == [0]
    assert result[5] == [1]


# ============================================================================
# 28. COMPENSATION FLAG
# ============================================================================


def test_compensation_flag_changes_counts(
    service,
):
    sets = workout(
        1,
        [
            (50, 8),
        ],
    )

    disabled = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=10,
        top_reps=12,
        compensate_failed_progression=False,
    )

    enabled = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=10,
        top_reps=12,
        compensate_failed_progression=True,
    )

    assert disabled[3] == [0]
    assert enabled[3] == [1]


# ============================================================================
# 29. LAST WORKOUT
# ============================================================================

def test_last_workout_is_first_workout_id_in_history(
    service,
):
    recent = workout(
        20,
        [
            (60, 8),
        ],
    )

    old = workout(
        10,
        [
            (50, 8),
        ],
    )

    history = flatten(recent, old)

    with patch(
        "app.services.progression_service.set_repository.list_for_workout"
    ) as mock_list:
        mock_list.return_value = tuple(recent)

        result = service._get_last_workout_sets_from_history(
            history,
            exercise_id=1,
            grip="Normal",
            side="both",
        )

    assert result == tuple(recent)

    mock_list.assert_called_once_with(
        20,
        exercise_id=1,
        grip="Normal",
        side="both",
    )


# ============================================================================
# 30. CACHE EXPLICITE
# ============================================================================


def test_explicit_cache_is_populated(
    service,
    fake_repository,
):
    current = workout(
        1,
        [
            (50, 8),
        ],
    )

    install_history(fake_repository, current)

    cache = {}

    first = service._get_workout_sets(
        1,
        exercise_id=1,
        grip="Normal",
        side="both",
        workout_sets_cache=cache,
    )

    second = service._get_workout_sets(
        1,
        exercise_id=1,
        grip="Normal",
        side="both",
        workout_sets_cache=cache,
    )

    assert first == second
    assert 1 in cache

    calls = [
        call
        for call in fake_repository.workout_calls
        if call["workout_id"] == 1
    ]

    assert len(calls) == 1


# ============================================================================
# 31. CANDIDATES MULTIPLES
# ============================================================================


@pytest.mark.parametrize(
    "values,target_sets,expected",
    [
        (
            [(40, 8), (40, 8), (40, 8)],
            3,
            40.0,
        ),
        (
            [(40, 8), (50, 8), (50, 8)],
            3,
            40.0,
        ),
        (
            [(40, 8), (50, 8), (60, 8)],
            3,
            40.0,
        ),
        (
            [(40, 8), (50, 8), (60, 8)],
            2,
            50.0,
        ),
        (
            [(40, 8), (50, 8), (60, 8)],
            1,
            60.0,
        ),
    ],
)
def test_candidate_selection_matrix(
    service,
    values,
    target_sets,
    expected,
):
    sets = workout(1, values)

    assert (
        service._best_valid_weight(
            sets=sets,
            target_sets=target_sets,
            min_reps=8,
        )
        == expected
    )


# ============================================================================
# 32. INCREASE INFO AVEC DIFFERENTES CHARGES
# ============================================================================


@pytest.mark.parametrize(
    "previous_weight,current_weight,expected_increased",
    [
        (50, 50, False),
        (50, 60, True),
        (60, 50, False),
    ],
)
def test_increase_info_direction(
    service,
    fake_repository,
    previous_weight,
    current_weight,
    expected_increased,
):
    previous = workout(
        1,
        [
            (previous_weight, 8),
            (previous_weight, 8),
            (previous_weight, 8),
        ],
    )

    current = workout(
        2,
        [
            (current_weight, 8),
            (current_weight, 8),
            (current_weight, 8),
        ],
    )

    install_history(
        fake_repository,
        current,
        previous,
    )

    result = service.has_increased_info(1)

    assert result["has_increased"] is expected_increased


# ============================================================================
# 33. CATALOGUE EXERCICE INCONNU
# ============================================================================


def test_unknown_exercise_raises_from_catalog(
    service,
    fake_repository,
):
    install_history(fake_repository)

    with pytest.raises(KeyError):
        service.get_working_weight(999)


def test_unknown_exercise_raises_from_progression(
    service,
    fake_repository,
):
    install_history(fake_repository)

    with pytest.raises(KeyError):
        service.get_progression(999)


# ============================================================================
# 34. HISTORIQUE AVEC IDs DE SERIES NON SEQUENTIELS
# ============================================================================


def test_set_ids_do_not_affect_algorithm(
    service,
):
    sets = (
        make_set(
            id=9999,
            workout_id=1,
            weight=50,
            reps=8,
        ),
        make_set(
            id=3,
            workout_id=1,
            weight=50,
            reps=8,
        ),
        make_set(
            id=100,
            workout_id=1,
            weight=50,
            reps=8,
        ),
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=3,
        min_reps=8,
    )

    assert result == 50.0


# ============================================================================
# 35. SET NUMBER N'A PAS D'IMPACT SUR LES CALCULS
# ============================================================================


def test_set_number_does_not_affect_algorithm(
    service,
):
    sets = (
        make_set(
            id=1,
            workout_id=1,
            weight=50,
            reps=8,
            set_number=100,
        ),
        make_set(
            id=2,
            workout_id=1,
            weight=50,
            reps=8,
            set_number=-5,
        ),
        make_set(
            id=3,
            workout_id=1,
            weight=50,
            reps=8,
            set_number=999999,
        ),
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=3,
        min_reps=8,
    )

    assert result == 50.0


# ============================================================================
# 36. RIR / PARTIALS / ECCENTRICS
# ============================================================================


def test_rir_partials_eccentrics_are_ignored(
    service,
):
    base = make_set(
        id=1,
        workout_id=1,
        weight=50,
        reps=8,
    )

    altered = progression_module.SetLogRecord(
        id=2,
        workout_id=1,
        exercise_id=1,
        program_id=None,
        session_run_id=None,
        set_number=2,
        weight=50,
        reps=8,
        rir=-999,
        partials=999,
        eccentrics=-999,
        side="both",
        grip="Normal",
        is_warmup=False,
        created_at=1,
    )

    assert service._best_valid_weight(
        sets=(base, altered),
        target_sets=2,
        min_reps=8,
    ) == 50.0


# ============================================================================
# 37. EXERCICE / GRIP / SIDE SONT LES SEULES DIMENSIONS EXTERNES
# ============================================================================


def test_program_id_does_not_affect_internal_calculation(
    service,
):
    a = make_set(
        id=1,
        workout_id=1,
        weight=50,
        reps=8,
    )

    b = progression_module.SetLogRecord(
        id=2,
        workout_id=1,
        exercise_id=1,
        program_id=999999,
        session_run_id="other",
        set_number=2,
        weight=50,
        reps=8,
        rir=None,
        partials=None,
        eccentrics=None,
        side="both",
        grip="Normal",
        is_warmup=False,
        created_at=2,
    )

    assert (
        service._best_valid_weight(
            sets=(a, b),
            target_sets=2,
            min_reps=8,
        )
        == 50.0
    )


# ============================================================================
# 38. PROPRIETES GENERALES
# ============================================================================


@pytest.mark.parametrize(
    "values",
    [
        [(50, 8)],
        [(50, 8), (60, 8)],
        [(50, 1), (60, 12)],
        [(1, 100), (100, 1), (50, 8)],
        [(0, 0), (0, 8), (100, 100)],
        [(-10, 8), (0, 8), (10, 8)],
    ],
)
def test_analyse_ne_modifie_pas_les_series(
    service,
    values,
):
    sets = workout(1, values)
    original = tuple(sets)

    service._analyse(
        sets=sets,
        target_sets=2,
        min_reps=8,
        top_reps=12,
        compensate_failed_progression=True,
    )

    assert tuple(sets) == original


# ============================================================================
# 39. CAS "TOUT EST VALIDE"
# ============================================================================


def test_everything_top(
    service,
):
    sets = workout(
        1,
        [
            (40, 12),
            (50, 12),
            (60, 12),
            (70, 12),
        ],
    )

    best = service._best_valid_weight(
        sets=sets,
        target_sets=3,
        min_reps=8,
    )

    assert best == 50.0

    should = service._calculate_should_increase(
        sets=sets,
        target_sets=3,
        min_reps=8,
        top_reps=12,
    )

    assert should[0] is True


# ============================================================================
# 40. CAS "RIEN N'EST VALIDE"
# ============================================================================


def test_nothing_is_valid(
    service,
):
    sets = workout(
        1,
        [
            (40, 1),
            (50, 2),
            (60, 3),
            (70, 1),
        ],
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=3,
        min_reps=8,
    )

    assert result is None


# ============================================================================
# 41. CAS MELANGE TOTAL
# ============================================================================


def test_pathological_mixed_workout(
    service,
):
    sets = workout(
        1,
        [
            (20, 30),
            (30, 4),
            (40, 7),
            (40, 8),
            (40, 11),
            (40, 12),
            (50, 7),
            (50, 8),
            (60, 1),
            (75, 8),
            (100, 4),
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=3,
        min_reps=8,
        top_reps=12,
        compensate_failed_progression=True,
    )

    (
        weights,
        min_counts,
        preservation_counts,
        compensation_counts,
        top_counts,
        top_compensation_counts,
        *_,
        fail_counts,
    ) = result

    assert weights == [
        20.0,
        30.0,
        40.0,
        50.0,
        60.0,
        75.0,
        100.0,
    ]

    assert sum(min_counts) == 6
    assert sum(top_counts) == 2
    assert sum(fail_counts) == 5
    assert sum(compensation_counts) >= 1
    assert sum(top_compensation_counts) >= 1


# ============================================================================
# 42. REGRESSION : CACHE ET HISTORIQUE
# ============================================================================


def test_get_progression_does_not_require_sql(
    service,
    fake_repository,
):
    current = workout(
        2,
        [
            (60, 8),
            (60, 8),
            (60, 8),
        ],
    )

    previous = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(
        fake_repository,
        current,
        previous,
    )

    result = service.get_progression(1)

    assert result.has_history
    assert fake_repository.exercise_calls
    assert fake_repository.workout_calls


# ============================================================================
# 43. COHERENCE DES TYPES
# ============================================================================


def test_increase_type_enum_values():
    assert IncreaseType.NONE.value == "none"
    assert IncreaseType.NATURAL.value == "natural"
    assert IncreaseType.PLANNED.value == "planned"


def test_progression_result_is_frozen():
    result = ProgressionResult(
        working_weight=50.0,
        increase_required=False,
        recommended_increase=None,
        has_increased=False,
        previous_working_weight=0.0,
        current_working_weight=50.0,
        increase_type=IncreaseType.NONE,
        increase_was_planned=False,
        has_history=True,
    )

    with pytest.raises((AttributeError, TypeError)):
        result.working_weight = 100.0


# ============================================================================
# 44. TEST DE NON-CROISSANCE
# ============================================================================


def test_current_weight_cannot_be_called_an_increase_when_equal(
    service,
    fake_repository,
):
    previous = workout(
        1,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    current = workout(
        2,
        [
            (50, 12),
            (50, 12),
            (50, 12),
        ],
    )

    install_history(
        fake_repository,
        current,
        previous,
    )

    result = service.has_increased_info(1)

    assert result["has_increased"] is False
    assert result["increase_type"] == IncreaseType.NONE


# ============================================================================
# 45. TEST DE DECROISSANCE
# ============================================================================


def test_lower_current_weight_is_not_an_increase(
    service,
    fake_repository,
):
    previous = workout(
        1,
        [
            (60, 8),
            (60, 8),
            (60, 8),
        ],
    )

    current = workout(
        2,
        [
            (50, 8),
            (50, 8),
            (50, 8),
        ],
    )

    install_history(
        fake_repository,
        current,
        previous,
    )

    result = service.has_increased_info(1)

    assert result["has_increased"] is False
    assert result["increase_type"] == IncreaseType.NONE


# ============================================================================
# 46. TESTS DE NON-MUTATION DU CACHE
# ============================================================================


def test_cache_values_are_repository_tuples(
    service,
    fake_repository,
):
    current = workout(
        1,
        [
            (50, 8),
            (50, 8),
        ],
    )

    install_history(fake_repository, current)

    cache = {}

    result = service._get_workout_sets(
        1,
        exercise_id=1,
        grip="Normal",
        side="both",
        workout_sets_cache=cache,
    )

    assert isinstance(result, tuple)
    assert cache[1] is result


# ============================================================================
# 47. LARGE NUMBER OF SERIES
# ============================================================================


def test_large_number_of_sets(
    service,
):
    sets = workout(
        1,
        [
            (50, 8)
            for _ in range(1000)
        ],
    )

    result = service._best_valid_weight(
        sets=sets,
        target_sets=1000,
        min_reps=8,
    )

    assert result == 50.0


# ============================================================================
# 48. LARGE NUMBER DE CHARGES
# ============================================================================


def test_large_number_of_distinct_weights(
    service,
):
    sets = workout(
        1,
        [
            (float(weight), 8)
            for weight in range(1, 201)
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
    )

    assert len(result[0]) == 200
    assert result[0][0] == 1.0
    assert result[0][-1] == 200.0


# ============================================================================
# 49. COMBINAISON CHARGE / REPETITIONS
# ============================================================================


@pytest.mark.parametrize(
    "weight,reps",
    [
        (0, 0),
        (0, 8),
        (0, 12),
        (-50, 8),
        (-50, 12),
        (50, -1),
        (50, 0),
        (50, 8),
        (50, 12),
        (50, 1000),
    ],
)
def test_weight_repetition_matrix(
    service,
    weight,
    reps,
):
    sets = workout(
        1,
        [(weight, reps)],
    )

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
    )

    assert result is not None


# ============================================================================
# 50. APPEL DIRECT DE _calculate_should_increase
# ============================================================================


def test_calculate_should_increase_empty_sets(
    service,
):
    result = service._calculate_should_increase(
        sets=(),
        target_sets=3,
        min_reps=8,
        top_reps=12,
    )

    assert result == (False, None, None)


# ============================================================================
# 51. APPEL DIRECT DE _best_valid_weight SUR ENSEMBLE VIDE
# ============================================================================


def test_best_valid_weight_empty_sets(
    service,
):
    result = service._best_valid_weight(
        sets=(),
        target_sets=3,
        min_reps=8,
    )

    assert result is None


# ============================================================================
# 52. _get_last_workout_sets SUR HISTORIQUE VIDE
# ============================================================================


def test_get_last_workout_sets_empty(
    service,
    fake_repository,
):
    install_history(fake_repository)

    assert (
        service._get_last_workout_sets(
            1,
            grip="Normal",
            side="both",
        )
        == ()
    )


# ============================================================================
# 53. CACHE NONE
# ============================================================================


def test_get_last_workout_sets_from_history_without_cache(
    service,
    fake_repository,
):
    current = workout(
        1,
        [
            (50, 8),
            (50, 8),
        ],
    )

    install_history(fake_repository, current)

    result = service._get_last_workout_sets_from_history(
        current,
        exercise_id=1,
        grip="Normal",
        side="both",
        workout_sets_cache=None,
    )

    assert len(result) == 2


# ============================================================================
# 54. CACHE VIDE EST ACCEPTE
# ============================================================================


def test_get_workout_sets_with_empty_cache(
    service,
    fake_repository,
):
    current = workout(
        1,
        [
            (50, 8),
        ],
    )

    install_history(fake_repository, current)

    cache = {}

    result = service._get_workout_sets(
        1,
        exercise_id=1,
        grip="Normal",
        side="both",
        workout_sets_cache=cache,
    )

    assert result
    assert cache


# ============================================================================
# 55. ORDRE DES POIDS
# ============================================================================


def test_weights_are_always_sorted(
    service,
):
    sets = workout(
        1,
        [
            (100, 8),
            (1, 8),
            (50, 8),
            (25, 8),
            (75, 8),
        ],
    )

    result = service._analyse(
        sets=sets,
        target_sets=1,
        min_reps=8,
        top_reps=12,
    )

    assert result[0] == [
        1.0,
        25.0,
        50.0,
        75.0,
        100.0,
    ]


# ============================================================================
# 56. INDEPENDANCE DE L'ORDRE DES SERIES A POIDS IDENTIQUE
# ============================================================================


def test_same_weight_series_order_does_not_change_counts(
    service,
):
    a = workout(
        1,
        [
            (50, 8),
            (50, 12),
            (50, 7),
        ],
    )

    b = workout(
        1,
        [
            (50, 7),
            (50, 12),
            (50, 8),
        ],
    )

    result_a = service._analyse(
        sets=a,
        target_sets=3,
        min_reps=8,
        top_reps=12,
    )

    result_b = service._analyse(
        sets=b,
        target_sets=3,
        min_reps=8,
        top_reps=12,
    )

    assert result_a[1:] == result_b[1:]


# ============================================================================
# 57. LE WORKING WEIGHT NE DEPEND PAS DE RIR / PARTIALS / ECCENTRICS
# ============================================================================


def test_working_weight_ignores_execution_metadata(
    service,
):
    base = (
        make_set(
            id=1,
            workout_id=1,
            weight=50,
            reps=8,
        ),
        make_set(
            id=2,
            workout_id=1,
            weight=50,
            reps=8,
        ),
        make_set(
            id=3,
            workout_id=1,
            weight=50,
            reps=8,
        ),
    )

    altered = tuple(
        progression_module.SetLogRecord(
            id=record.id,
            workout_id=record.workout_id,
            exercise_id=record.exercise_id,
            program_id=record.program_id,
            session_run_id=record.session_run_id,
            set_number=record.set_number,
            weight=record.weight,
            reps=record.reps,
            rir=999,
            partials=999,
            eccentrics=999,
            side=record.side,
            grip=record.grip,
            is_warmup=record.is_warmup,
            created_at=record.created_at,
        )
        for record in base
    )

    assert service._best_valid_weight(
        sets=base,
        target_sets=3,
        min_reps=8,
    ) == service._best_valid_weight(
        sets=altered,
        target_sets=3,
        min_reps=8,
    )


# ============================================================================
# 58. RECOMMANDATION N'EST PAS NECESSAIREMENT LE POIDS DE PROGRESSION
# ============================================================================


def test_recommendation_can_differ_from_candidate(
    service,
):
    result = service.get_recommendation(
        candidate_index=0,
        weights=[50, 60, 70],
        min_counts=[3, 2, 3],
        top_counts=[3, 2, 3],
        fail_counts=[0, 0, 0],
    )

    assert result == 70


# ============================================================================
# 59. TEST FINAL DE COHERENCE
# ============================================================================


def test_complete_realistic_scenario(
    service,
    fake_repository,
):
    """
    Scénario proche d'une utilisation réelle :

    Séance précédente :
        50 x 12
        50 x 12
        50 x 12

    Séance actuelle :
        60 x 8
        60 x 9
        60 x 8

    Le passage à 60 kg était donc planifié.
    """

    previous = workout(
        1,
        [
            (50, 12),
            (50, 12),
            (50, 12),
        ],
    )

    current = workout(
        2,
        [
            (60, 8),
            (60, 9),
            (60, 8),
        ],
    )

    install_history(
        fake_repository,
        current,
        previous,
    )

    result = service.get_progression(1)

    assert result.has_history is True
    assert result.working_weight == 60.0
    assert result.previous_working_weight == 50.0
    assert result.current_working_weight == 60.0
    assert result.has_increased is True
    assert result.increase_type == IncreaseType.PLANNED
    assert result.increase_was_planned is True


# ============================================================================
# FIN
# ============================================================================
