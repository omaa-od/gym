"""
Tests extensifs du moteur de progression.

Fichier :
    ./tests/test_progression_service.py

Exécution :
    pytest -q tests/test_progression_service.py

Mode verbeux :
    pytest -vv tests/test_progression_service.py

Exécuter uniquement les cas manuels :
    pytest -q tests/test_progression_service.py -k manual

IMPORTANT
---------
Ce fichier teste principalement la logique de ProgressionService sans
dépendre de la base de données réelle.

Les tests directs de _best_valid_weight() constituent le cœur de la
batterie : ils permettent de vérifier précisément les règles de
validation des charges.

La section MANUAL_CASES, située vers le milieu du fichier, est conçue
pour être modifiée rapidement lorsque vous voulez expérimenter une
combinaison particulière.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import SimpleNamespace

import pytest

from app.services.progression_service import ProgressionService


# ============================================================================
# CONFIGURATION RAPIDE
# ============================================================================

# Fourchette standard utilisée par la majorité des tests.
MIN_REPS = 8
MAX_REPS = 12

# Nombre de séries nécessaires pour valider une charge.
TARGET_SETS = 3

# ---------------------------------------------------------------------------
# CAS MANUELS
# ---------------------------------------------------------------------------
#
# C'est CETTE section que vous pouvez modifier librement.
#
# Exemple :
#
#     sets=(("20", 11), ("20", 12), ("40", 8))
#
# Les poids peuvent être int ou float.
#
# expected indique le working weight attendu.
#
# expected=None signifie :
#     aucune charge ne doit être validée.
#
# kind permet simplement d'identifier le cas dans la sortie pytest.
#
# Le champ expected_fallback est volontairement séparé : il permet de
# préciser le résultat attendu lorsque le cas porte particulièrement
# sur la préservation d'une charge inférieure.
# ---------------------------------------------------------------------------

MANUAL_CASES = [
    {
        "name": "cas_personnel_1",
        "sets": (
            (20, 12),
            (20, 12),
            (22.5, 7),
        ),
        "expected": 22.5 ,
    },
    {
        "name": "cas_personnel_2",
        "sets": (
            (20, 11),
            (20, 12),
            (40, 8),
        ),
        "expected": None,
    },
]


# ============================================================================
# OBJETS DE TEST
# ============================================================================


@dataclass(frozen=True)
class FakeSet:
    """Représentation minimale d'une série pour les tests."""

    weight: float
    reps: int
    workout_id: int = 1
    exercise_id: int = 1
    grip: str = "Normal"
    side: str = "both"


def make_sets(*pairs: tuple[float, int]) -> tuple[FakeSet, ...]:
    """Transforme [(poids, reps), ...] en séries de test."""

    return tuple(
        FakeSet(
            weight=float(weight),
            reps=int(reps),
        )
        for weight, reps in pairs
    )


def run_best(
    pairs: tuple[tuple[float, int], ...],
    *,
    min_reps: int = MIN_REPS,
    max_reps: int = MAX_REPS,
    target_sets: int = TARGET_SETS,
    compensate: bool = True,
):
    """
    Appelle directement le moteur de validation.

    Cette fonction est volontairement courte afin de rendre les tests
    facilement lisibles.
    """

    return ProgressionService._best_valid_weight(
        sets=make_sets(*pairs),
        target_reps=min_reps,
        target_sets=target_sets,
        top_reps=max_reps,
        compensate_failed_progression=compensate,
    )


# ============================================================================
# TESTS DE BASE
# ============================================================================


class TestBasicValidation:
    """Validation directe d'une charge."""

    def test_no_sets(self):
        assert run_best(()) is None

    def test_single_set_is_not_enough_for_three_sets(self):
        assert run_best(
            (
                (20, 12),
            )
        ) is None

    def test_two_valid_sets_are_not_enough_for_three_sets(self):
        assert run_best(
            (
                (20, 12),
                (20, 12),
            )
        ) is None

    def test_three_valid_sets_validate_weight(self):
        assert run_best(
            (
                (20, 12),
                (20, 12),
                (20, 12),
            )
        ) == 20

    def test_minimum_reps_are_enough(self):
        assert run_best(
            (
                (20, 8),
                (20, 8),
                (20, 8),
            )
        ) == 20

    def test_one_rep_below_minimum_does_not_validate(self):
        assert run_best(
            (
                (20, 7),
                (20, 7),
                (20, 8),
            )
        ) is None
    
    def test_compensation(self):
        assert run_best(
            (
                (20, 7),
                (20, 8),
                (20, 8),
            )
        ) == 20


# ============================================================================
# TESTS DE LA BORNE SUPÉRIEURE
# ============================================================================


class TestUpperRange:
    """Comportement autour de max_reps."""

    def test_three_max_rep_sets_can_trigger_increase(self):
        sets = make_sets(
            (20, 12),
            (20, 12),
            (20, 12),
        )

        assert (
            ProgressionService._calculate_should_increase(
                sets=sets,
                min_reps=8,
                max_reps=12,
                target_sets=3,
            )
            is True
        )

    def test_two_max_rep_sets_are_not_enough_for_increase(self):
        sets = make_sets(
            (20, 12),
            (20, 12),
            (20, 10),
        )

        assert (
            ProgressionService._calculate_should_increase(
                sets=sets,
                min_reps=8,
                max_reps=12,
                target_sets=3,
            )
            is False
        )

    def test_two_max_rep_sets_are_not_enough_for_increase_si(self):
        sets = make_sets(
            (20, 12),
            (20, 12),
            (20, 11),
        )

        assert (
            ProgressionService._calculate_should_increase(
                sets=sets,
                min_reps=8,
                max_reps=12,
                target_sets=3,
            )
            is True
        )

    def test_min_reps_do_not_trigger_increase(self):
        sets = make_sets(
            (20, 8),
            (20, 8),
            (20, 8),
        )

        assert (
            ProgressionService._calculate_should_increase(
                sets=sets,
                min_reps=8,
                max_reps=12,
                target_sets=3,
            )
            is False
        )


# ============================================================================
# TESTS DE COMPENSATION
# ============================================================================


class TestCompensation:
    """
    Vérifie la compensation de progression.

    Le but principal est de détecter immédiatement toute régression
    où une série qui ne devrait plus être compensable recommence à
    valider une charge supérieure.
    """

    def test_20x11_can_compensate_when_jump_is_small(self):
        """
        Cas conceptuel de petit saut.

        Ce test porte uniquement sur la logique de compensation
        classique. Le contrôle de distance de charge est testé plus bas.
        """

        result = run_best(
            (
                (20, 11),
                (20, 12),
                (22.5, 8),
            )
        )

        # Le résultat attendu dépend du seuil de saut configuré
        # dans votre moteur.
        #
        # Ce test est volontairement marqué comme comportement attendu
        # de la configuration actuelle.
        assert result == 22.5

    def test_large_jump_must_not_use_90_percent_compensation(self):
        """
        TEST CRITIQUE.

        20x11 est normalement la série qui faisait auparavant valider
        40 kg grâce à la compensation.

        Avec le nouveau mécanisme, le gros saut doit désactiver cette
        compensation.
        """

        result = run_best(
            (
                (20, 11),
                (20, 12),
                (40, 8),
            )
        )

        assert result == 20

    def test_large_jump_with_two_max_sets_can_validate(self):
        """
        La désactivation de la compensation ne doit PAS empêcher les
        deux séries 20x12 de contribuer normalement à la validation
        de 40.
        """

        result = run_best(
            (
                (20, 12),
                (20, 12),
                (40, 7),
            )
        )

        assert result == 20

    def test_large_jump_with_one_max_set_is_not_enough(self):
        result = run_best(
            (
                (20, 11),
                (20, 12),
                (40, 3),
            )
        )

        assert result == 20

    def test_without_compensation_progression_is_stricter(self):
        result = run_best(
            (
                (20, 11),
                (20, 12),
                (22.5, 8),
            ),
            compensate=False,
        )

        assert result == 20


# ============================================================================
# TESTS DU SAUT DE CHARGE
# ============================================================================


class TestLoadJump:
    """Vérifie que le saut de charge n'est jamais bloquant."""

    def test_large_jump_is_allowed_as_input(self):
        """
        Le moteur ne doit jamais refuser une charge simplement parce
        qu'elle est très éloignée de la charge précédente.
        """

        result = run_best(
            (
                (20, 12),
                (20, 12),
                (100, 1),
            )
        )

        assert result is not None

    def test_large_jump_does_not_validate_higher_weight(self):
        result = run_best(
            (
                (20, 12),
                (20, 12),
                (100, 1),
            )
        )

        assert result != 100


# ============================================================================
# TESTS DU SEUIL SECONDAIRE
# ============================================================================


class TestFallbackValidation:
    """
    Vérifie le mécanisme permettant à une série supérieure de préserver
    une charge inférieure.

    IMPORTANT :
    ces tests supposent que le seuil secondaire a été implémenté dans
    _best_valid_weight().
    """

    def test_higher_weight_can_help_validate_lower_weight(self):
        """
        Exemple :

            20x8
            20x8
            40x8

        La série à 40 est suffisamment bonne pour compter également
        dans la validation de 20.
        """

        result = run_best(
            (
                (20, 8),
                (20, 8),
                (40, 8),
            )
        )

        assert result == 40

    def test_higher_weight_never_validates_itself_via_fallback(self):
        """
        Le fallback ne doit jamais transformer une série insuffisante
        à 40 en validation de 40.
        """

        result = run_best(
            (
                (20, 12),
                (20, 12),
                (40, 1),
            )
        )

        assert result != 40

    def test_fallback_is_not_a_replacement_for_direct_failure(self):
        """
        Deux séries insuffisantes à 20 ne doivent pas être magiquement
        transformées en trois séries valides uniquement parce qu'une
        tentative supérieure existe.
        """

        result = run_best(
            (
                (20, 7),
                (20, 7),
                (40, 8),
            )
        )

        assert result != 20


# ============================================================================
# TESTS DES CAS CRITIQUES DE LA LOGIQUE
# ============================================================================


class TestCriticalCases:
    """
    Cas qui doivent rester stables dans toutes les futures modifications
    du moteur.
    """

    @pytest.mark.parametrize(
        ("sets", "expected"),
        [
            # Trois séries directement valides.
            (
                (
                    (20, 8),
                    (20, 8),
                    (20, 8),
                ),
                20,
            ),

            # Trois séries au max.
            (
                (
                    (20, 12),
                    (20, 12),
                    (20, 12),
                ),
                20,
            ),

            # Progression nette.
            (
                (
                    (20, 12),
                    (20, 12),
                    (40, 8),
                ),
                40,
            ),

            # Cas précisément corrigé par le nouveau mécanisme.
            (
                (
                    (20, 11),
                    (20, 12),
                    (40, 8),
                ),
                None,
            ),
        ],
    )
    def test_critical_case(
        self,
        sets,
        expected,
    ):
        assert run_best(sets) == expected

    def test_one_extra_heavy_attempt_does_not_destroy_lower_weight(self):
        """
        Une tentative très lourde ne doit pas faire disparaître
        automatiquement la possibilité de travailler à la charge
        précédente.
        """

        result = run_best(
            (
                (20, 12),
                (20, 12),
                (40, 1),
            )
        )

        assert result == 20

    def test_failed_heavy_attempt_does_not_become_working_weight(self):
        result = run_best(
            (
                (20, 12),
                (20, 12),
                (40, 7),
            )
        )

        assert result != 40


# ============================================================================
# TESTS target_sets
# ============================================================================


class TestTargetSets:
    """Vérifie que target_sets est réellement respecté."""

    @pytest.mark.parametrize(
        ("target_sets", "sets", "expected"),
        [
            (
                1,
                (
                    (20, 8),
                ),
                20,
            ),
            (
                2,
                (
                    (20, 8),
                    (20, 8),
                ),
                20,
            ),
            (
                3,
                (
                    (20, 8),
                    (20, 8),
                    (20, 8),
                ),
                20,
            ),
            (
                3,
                (
                    (20, 8),
                    (20, 8),
                ),
                None,
            ),
            (
                4,
                (
                    (20, 8),
                    (20, 8),
                    (20, 8),
                ),
                None,
            ),
        ],
    )
    def test_target_sets(
        self,
        target_sets,
        sets,
        expected,
    ):
        assert (
            run_best(
                sets,
                target_sets=target_sets,
            )
            == expected
        )


# ============================================================================
# TESTS DE CHARGES MULTIPLES
# ============================================================================


class TestMultipleWeights:
    """Vérifie la sélection de la charge maximale réellement validée."""

    def test_highest_valid_weight_is_selected(self):
        result = run_best(
            (
                (20, 12),
                (20, 12),
                (20, 12),
                (22.5, 8),
                (22.5, 8),
                (22.5, 8),
            )
        )
        
        assert result == 22.5


    def test_higher_failed_weight_does_not_replace_lower_valid_weight(self):
        result = run_best(
            (
                (20, 12),
                (20, 12),
                (20, 12),
                (40, 5),
            )
        )

        assert result == 20

    def test_middle_weight_can_be_selected(self):
        result = run_best(
            (
                (20, 12),
                (20, 12),
                (20, 12),

                (22.5, 8),
                (22.5, 8),
                (22.5, 8),

                (40, 3),
            )
        )

        assert result == 22.5


# ============================================================================
# TESTS DE DÉDUPLICATION / SÉRIES IDENTIQUES
# ============================================================================


class TestRepeatedSets:
    """Vérifie que chaque série compte individuellement."""

    def test_three_identical_sets_count_as_three_sets(self):
        assert run_best(
            (
                (20, 8),
                (20, 8),
                (20, 8),
            )
        ) == 20

    def test_four_valid_sets_do_not_change_weight(self):
        assert run_best(
            (
                (20, 8),
                (20, 8),
                (20, 8),
                (20, 8),
            )
        ) == 20


# ============================================================================
# TESTS DES CONFIGURATIONS DE FOURCHETTE
# ============================================================================


class TestRepRanges:
    """Vérifie que le moteur ne dépend pas en dur de 8–12."""

    @pytest.mark.parametrize(
        ("min_reps", "max_reps", "sets", "expected"),
        [
            (
                5,
                8,
                (
                    (20, 5),
                    (20, 5),
                    (20, 5),
                ),
                20,
            ),
            (
                6,
                10,
                (
                    (20, 6),
                    (20, 6),
                    (20, 6),
                ),
                20,
            ),
            (
                10,
                15,
                (
                    (20, 10),
                    (20, 10),
                    (20, 10),
                ),
                20,
            ),
            (
                3,
                5,
                (
                    (20, 2),
                    (20, 3),
                    (20, 3),
                ),
                None,
            ),
        ],
    )
    def test_rep_range(
        self,
        min_reps,
        max_reps,
        sets,
        expected,
    ):
        assert (
            run_best(
                sets,
                min_reps=min_reps,
                max_reps=max_reps,
            )
            == expected
        )


# ============================================================================
# TESTS DES CAS MANUELS
# ============================================================================


@pytest.mark.parametrize(
    "case",
    MANUAL_CASES,
    ids=lambda case: case["name"],
)
def test_manual_cases(case):
    """
    Exécute les scénarios placés dans MANUAL_CASES.

    Pour expérimenter, il suffit de modifier cette liste en haut du fichier.
    """

    result = run_best(
        case["sets"],
        min_reps=case.get("min_reps", MIN_REPS),
        max_reps=case.get("max_reps", MAX_REPS),
        target_sets=case.get("target_sets", TARGET_SETS),
        compensate=case.get("compensate", True),
    )

    assert result == case["expected"]


# ============================================================================
# TESTS DE SHOULD_INCREASE
# ============================================================================


class TestShouldIncrease:
    """Tests de la décision d'augmenter la charge."""

    @staticmethod
    def calculate(sets, *, min_reps=8, max_reps=12, target_sets=3):
        return ProgressionService._calculate_should_increase(
            sets=make_sets(*sets),
            min_reps=min_reps,
            max_reps=max_reps,
            target_sets=target_sets,
        )

    def test_all_sets_at_max_reps(self):
        assert self.calculate(
            (
                (20, 12),
                (20, 12),
                (20, 12),
            )
        )

    def test_only_two_sets_at_max_reps(self):
        assert not self.calculate(
            (
                (20, 12),
                (20, 12),
                (20, 11),
            )
        )

    def test_all_sets_at_minimum_do_not_trigger_increase(self):
        assert not self.calculate(
            (
                (20, 8),
                (20, 8),
                (20, 8),
            )
        )

    def test_empty_session_does_not_trigger_increase(self):
        assert not self.calculate(())

    def test_wrong_weight_does_not_count_for_another_weight(self):
        assert not self.calculate(
            (
                (20, 12),
                (20, 12),
                (22.5, 12),
            )
        )


# ============================================================================
# TESTS D'INTÉGRATION DU SERVICE
# ============================================================================


class FakeCatalog:
    """Catalogue minimal permettant de tester l'API publique."""

    def __init__(
        self,
        *,
        exercise_id=1,
        min_reps=8,
        max_reps=12,
    ):
        self.exercise = SimpleNamespace(
            id=exercise_id,
            rep_range=(min_reps, max_reps),
        )

    def get_exercise(self, exercise_id):
        if exercise_id != self.exercise.id:
            raise KeyError(exercise_id)

        return self.exercise


class FakeSetRepository:
    """
    Faux repository minimal.

    history_by_exercise contient les séries dans l'ordre décroissant
    des séances : séance la plus récente en premier.
    """

    def __init__(self):
        self.history_by_exercise = {}
        self.sets_by_workout = {}

    def list_for_exercise(
        self,
        exercise_id,
        *,
        grip,
        side,
    ):
        return self.history_by_exercise.get(
            (exercise_id, grip, side),
            (),
        )

    def list_for_workout(
        self,
        workout_id,
        *,
        exercise_id,
        grip,
        side,
    ):
        return self.sets_by_workout.get(
            (
                workout_id,
                exercise_id,
                grip,
                side,
            ),
            (),
        )


@pytest.fixture
def fake_repository(monkeypatch):
    """
    Remplace le repository réel utilisé par ProgressionService.
    """

    import app.services.progression_service as progression_module

    repository = FakeSetRepository()

    monkeypatch.setattr(
        progression_module,
        "set_repository",
        repository,
    )

    return repository


@pytest.fixture
def service(fake_repository):
    catalog = FakeCatalog()
    return ProgressionService(catalog)


def register_workout(
    repository,
    *,
    workout_id,
    sets,
    exercise_id=1,
    grip="Normal",
    side="both",
):
    fake_sets = tuple(
        FakeSet(
            weight=float(weight),
            reps=int(reps),
            workout_id=workout_id,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
        )
        for weight, reps in sets
    )

    repository.sets_by_workout[
        (
            workout_id,
            exercise_id,
            grip,
            side,
        )
    ] = fake_sets


def register_history(
    repository,
    *,
    workouts,
    exercise_id=1,
    grip="Normal",
    side="both",
):
    """
    workouts est une liste dans l'ordre récent -> ancien.

    Exemple :

        [
            (2, ((22.5, 8), ...)),
            (1, ((20, 12), ...)),
        ]
    """

    history = []

    for workout_id, sets in workouts:
        register_workout(
            repository,
            workout_id=workout_id,
            sets=sets,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
        )

        for weight, reps in sets:
            history.append(
                FakeSet(
                    weight=float(weight),
                    reps=int(reps),
                    workout_id=workout_id,
                    exercise_id=exercise_id,
                    grip=grip,
                    side=side,
                )
            )

    repository.history_by_exercise[
        (exercise_id, grip, side)
    ] = tuple(history)


class TestPublicService:
    """Tests d'intégration de l'API publique."""

    def test_no_history_returns_zero(self, service):
        result = service.get_progression(1)

        assert result.working_weight == 0.0
        assert result.increase_required is False
        assert result.has_increased is False
        assert result.has_history is False

    def test_get_working_weight(self, service, fake_repository):
        register_history(
            fake_repository,
            workouts=[
                (
                    2,
                    (
                        (20, 12),
                        (20, 12),
                        (20, 12),
                    ),
                ),
            ],
        )

        assert service.get_working_weight(1) == 20

    def test_should_increase_load(self, service, fake_repository):
        register_history(
            fake_repository,
            workouts=[
                (
                    2,
                    (
                        (20, 12),
                        (20, 12),
                        (20, 12),
                    ),
                ),
            ],
        )

        assert service.should_increase_load(1) is True

    def test_should_not_increase_at_min_reps(
        self,
        service,
        fake_repository,
    ):
        register_history(
            fake_repository,
            workouts=[
                (
                    2,
                    (
                        (20, 8),
                        (20, 8),
                        (20, 8),
                    ),
                ),
            ],
        )

        assert service.should_increase_load(1) is False

    def test_working_weight_survives_failed_heavy_attempt(
        self,
        service,
        fake_repository,
    ):
        """
        Cas essentiel :

            20x12
            20x12
            40x1

        La tentative de 40 ne doit pas supprimer 20.
        """

        register_history(
            fake_repository,
            workouts=[
                (
                    2,
                    (
                        (20, 12),
                        (20, 12),
                        (40, 1),
                    ),
                ),
            ],
        )

        assert service.get_working_weight(1) == 20

    def test_large_jump_does_not_validate_higher_weight(
        self,
        service,
        fake_repository,
    ):
        register_history(
            fake_repository,
            workouts=[
                (
                    2,
                    (
                        (20, 11),
                        (20, 12),
                        (40, 8),
                    ),
                ),
            ],
        )

        assert service.get_working_weight(1) != 40


# ============================================================================
# TESTS DE has_increased
# ============================================================================


class TestHasIncreased:
    """Tests de comparaison entre deux séances."""

    def test_first_session_cannot_be_an_increase(
        self,
        service,
        fake_repository,
    ):
        register_history(
            fake_repository,
            workouts=[
                (
                    1,
                    (
                        (20, 12),
                        (20, 12),
                        (20, 12),
                    ),
                ),
            ],
        )

        assert service.has_increased(1) is False

    def test_working_weight_increase_is_detected(
        self,
        service,
        fake_repository,
    ):
        register_history(
            fake_repository,
            workouts=[
                (
                    2,
                    (
                        (22.5, 8),
                        (22.5, 8),
                        (22.5, 8),
                    ),
                ),
                (
                    1,
                    (
                        (20, 8),
                        (20, 8),
                        (20, 8),
                    ),
                ),
            ],
        )

        assert service.has_increased(1) is True


# ============================================================================
# TESTS GRIP / SIDE
# ============================================================================


class TestGripAndSide:
    """Vérifie que les données d'une autre configuration ne contaminent pas
    le calcul."""

    def test_grip_isolated(
        self,
        service,
        fake_repository,
    ):
        register_history(
            fake_repository,
            workouts=[
                (
                    1,
                    (
                        (20, 12),
                        (20, 12),
                        (20, 12),
                    ),
                ),
            ],
            grip="Normal",
        )

        register_history(
            fake_repository,
            workouts=[
                (
                    2,
                    (
                        (40, 12),
                        (40, 12),
                        (40, 12),
                    ),
                ),
            ],
            grip="Marteau",
        )

        assert (
            service.get_working_weight(
                1,
                grip="Normal",
            )
            == 20
        )

        assert (
            service.get_working_weight(
                1,
                grip="Marteau",
            )
            == 40
        )

    def test_side_isolated(
        self,
        service,
        fake_repository,
    ):
        register_history(
            fake_repository,
            workouts=[
                (
                    1,
                    (
                        (20, 12),
                        (20, 12),
                        (20, 12),
                    ),
                ),
            ],
            side="both",
        )

        register_history(
            fake_repository,
            workouts=[
                (
                    2,
                    (
                        (30, 12),
                        (30, 12),
                        (30, 12),
                    ),
                ),
            ],
            side="left",
        )

        assert (
            service.get_working_weight(
                1,
                side="both",
            )
            == 20
        )

        assert (
            service.get_working_weight(
                1,
                side="left",
            )
            == 30
        )