"""Batterie de tests de progression.

Teste :
1. _best_valid_weight() directement avec les anciens cas ;
2. ProgressionService.get_progression() avec de vraies données SQL ;
3. should_increase_load() ;
4. has_increased() ;
5. les notions de séances successives.

L'objectif est de vérifier que la logique de progression fonctionne
réellement avec le nouveau ProgressionService.
"""

from __future__ import annotations

from dataclasses import dataclass
from data.records import SetLogRecord

from app.services.catalog_service import CatalogService
from app.services.progression_service import ProgressionService
from data.repositories import set_repository, workout_repository


# ================================================================
# CONFIGURATION
# ================================================================

# Mets ici un exercice existant dans ton catalogue.
EXERCISE_ID = 28

# Paramètres correspondant à ton exercice de test.
# Ils ne sont utilisés que pour les tests de calcul pur.
TARGET_REPS = 6
TOP_REPS = 12
TARGET_SETS = 3

# Contexte progression.
GRIP = "Normal"
SIDE = "both"


# ================================================================
# OUTILS D'AFFICHAGE
# ================================================================

passed = 0
failed = 0


def make_set_records(sets):
    return tuple(
        SetLogRecord(
            id=index + 1,
            workout_id=1,
            exercise_id=EXERCISE_ID,
            program_id=None,
            session_run_id=None,
            set_number=index + 1,
            weight=float(s["weight"]),
            reps=int(s["reps"]),
            rir=None,
            partials=None,
            eccentrics=None,
            side="bilateral",
            grip="Normal",
            is_warmup=False,
            created_at=index + 1,
        )
        for index, s in enumerate(sets)
    )




def check(name: str, result, expected) -> None:
    """Affiche PASS/FAIL et comptabilise le résultat."""

    global passed, failed

    if result == expected:
        passed += 1
        print(f"PASS | {name}")
        print(f"      Résultat : {result}")
    else:
        failed += 1
        print(f"FAIL | {name}")
        print(f"      Résultat : {result}")
        print(f"      Attendu  : {expected}")

    print()


def section(title: str) -> None:
    print()
    print("=" * 70)
    print(title)
    print("=" * 70)
    print()


def print_progression(name: str, result) -> None:
    print(f"\n{name}")
    print("-" * 70)
    print(f"working_weight    = {result.working_weight}")
    print(f"increase_required = {result.increase_required}")
    print(f"has_increased     = {result.has_increased}")
    print(f"has_history       = {result.has_history}")


# ================================================================
# TESTS DU CALCUL PUR
# ================================================================

def test_case(
    name,
    sets,
    target_reps,
    target_sets,
    expected,
    compensate=False,
    top_reps=None,
):
    """Teste directement _best_valid_weight()."""

    records = make_set_records(sets)

    result = ProgressionService._best_valid_weight(
    sets=records,
    target_reps=target_reps,
    top_reps=top_reps,
    target_sets=target_sets,
    compensate_failed_progression=compensate,
)


    check(name, result, expected)


def run_pure_calculation_tests():
    """Reprend les anciens tests de get_best_valid_weight."""

    section("1. TESTS DU CALCUL PUR")

    test_case(
        "Validation simple d'une charge",
        [
            {"weight": 20, "reps": 6},
            {"weight": 20, "reps": 7},
            {"weight": 20, "reps": 8},
        ],
        6,
        3,
        20,
        True,
        12,
    )

    test_case(
        "Charge maîtrisée au maximum de la fourchette",
        [
            {"weight": 20, "reps": 12},
            {"weight": 20, "reps": 12},
            {"weight": 20, "reps": 12},
        ],
        6,
        3,
        20,
        False,
        12,
    )

    test_case(
        "Nouvelle charge validée grâce au haut de fourchette",
        [
            {"weight": 15, "reps": 12},
            {"weight": 20, "reps": 12},
            {"weight": 22, "reps": 6},
        ],
        6,
        3,
        22,
        False,
        12,
    )

    test_case(
        "Charge supérieure réussie directement",
        [
            {"weight": 15, "reps": 12},
            {"weight": 20, "reps": 12},
            {"weight": 22, "reps": 6},
        ],
        6,
        3,
        22,
        False,
        12,
    )

    test_case(
        "Echec léger à la charge supérieure compensé",
        [
            {"weight": 20, "reps": 10},
            {"weight": 20, "reps": 9},
            {"weight": 22, "reps": 5},
        ],
        6,
        3,
        20,
        True,
        12,
    )

    test_case(
        "Echec trop important à la charge supérieure",
        [
            {"weight": 20, "reps": 10},
            {"weight": 20, "reps": 9},
            {"weight": 22, "reps": 3},
        ],
        6,
        3,
        None,
        True,
        12,
    )

    test_case(
        "Une seule série max ne doit pas suffire",
        [
            {"weight": 20, "reps": 12},
            {"weight": 20, "reps": 5},
            {"weight": 22, "reps": 6},
        ],
        6,
        3,
        None,
        False,
        12,
    )

    test_case(
        "La charge supérieure existe mais aucune série basse ne transfère",
        [
            {"weight": 15, "reps": 12},
            {"weight": 20, "reps": 11},
            {"weight": 22, "reps": 6},
        ],
        6,
        3,
        22,
        False,
        12,
    )

    test_case(
        "Plusieurs charges supérieures : prendre la plus haute",
        [
            {"weight": 15, "reps": 12},
            {"weight": 20, "reps": 12},
            {"weight": 22, "reps": 6},
            {"weight": 25, "reps": 6},
        ],
        6,
        3,
        25,
        False,
        12,
    )

    test_case(
        "Gros saut de charge refusé",
        [
            {"weight": 15, "reps": 12},
            {"weight": 20, "reps": 12},
            {"weight": 30, "reps": 5},
        ],
        6,
        3,
        20,
        True,
        12,
    )

    test_case(
        "Volume supérieur requis",
        [
            {"weight": 20, "reps": 12},
            {"weight": 22, "reps": 6},
            {"weight": 25, "reps": 6},
        ],
        6,
        4,
        None,
        False,
        12,
    )

    test_case(
        "Mélange optimal",
        [
            {"weight": 15, "reps": 12},
            {"weight": 20, "reps": 12},
            {"weight": 22, "reps": 7},
        ],
        6,
        3,
        22,
        False,
        12,
    )

    test_case(
        "Chute",
        [
            {"weight": 20, "reps": 6},
            {"weight": 20, "reps": 6},
            {"weight": 20, "reps": 5},
        ],
        6,
        3,
        20,
        True,
        12,
    )


# ================================================================
# OUTILS POUR LES TESTS SQL
# ================================================================

@dataclass
class TestWorkout:
    workout_id: int
    name: str


def create_workout(name: str) -> TestWorkout:
    """Crée une séance de test."""

    workout_id = workout_repository.create(
        notes=f"TEST PROGRESSION - {name}",
    )

    return TestWorkout(
        workout_id=workout_id,
        name=name,
    )


def add_test_set(
    workout_id: int,
    *,
    weight: float,
    reps: int,
    exercise_id: int = EXERCISE_ID,
    grip: str = GRIP,
    side: str = SIDE,
    created_at: int | None = None,
):
    """Ajoute une série directement dans set_log."""

    return set_repository.insert(
        workout_id=workout_id,
        exercise_id=exercise_id,
        weight=weight,
        reps=reps,
        rir=0,
        partials=0,
        eccentrics=0,
        side=side,
        grip=grip,
        created_at=created_at,
    )


def add_sets(
    workout_id: int,
    sets: list[tuple[float, int]],
    *,
    exercise_id: int = EXERCISE_ID,
    grip: str = GRIP,
    side: str = SIDE,
):
    """Ajoute plusieurs séries."""

    for weight, reps in sets:
        add_test_set(
            workout_id,
            weight=weight,
            reps=reps,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
        )


# ================================================================
# TESTS DU SERVICE AVEC LA BDD
# ================================================================

def create_service() -> ProgressionService:
    """Construit le vrai service comme dans le container."""

    catalog = CatalogService()

    return ProgressionService(
        catalog=catalog,
    )


def run_service_tests():
    """Teste ProgressionService avec de vraies lignes SQL."""

    section("2. TESTS DU PROGRESSION SERVICE AVEC LA BDD")

    progression = create_service()

    # ------------------------------------------------------------
    # TEST 1
    # ------------------------------------------------------------

    workout = create_workout(
        "Historique vide pour l'exercice",
    )

    # Aucune série pour l'exercice.
    result = progression.get_progression(
        EXERCISE_ID,
        grip=GRIP,
        side=SIDE,
        target_sets=TARGET_SETS,
    )

    print_progression(
        "Test : aucun historique",
        result,
    )

    check(
        "Aucun historique -> working_weight = 0",
        result.working_weight,
        0.0,
    )

    check(
        "Aucun historique -> increase_required = False",
        result.increase_required,
        False,
    )

    check(
        "Aucun historique -> has_increased = False",
        result.has_increased,
        False,
    )

    check(
        "Aucun historique -> has_history = False",
        result.has_history,
        False,
    )

    # ------------------------------------------------------------
    # TEST 2
    # ------------------------------------------------------------

    workout = create_workout(
        "Première séance validée",
    )

    add_sets(
        workout.workout_id,
        [
            (20, 12),
            (20, 12),
            (20, 12),
        ],
    )

    result = progression.get_progression(
        EXERCISE_ID,
        grip=GRIP,
        side=SIDE,
        target_sets=TARGET_SETS,
    )

    print_progression(
        "Test : première séance 3x12 à 20 kg",
        result,
    )

    check(
        "3x12 à 20 -> working_weight",
        result.working_weight,
        20.0,
    )

    check(
        "3x12 à 20 -> increase_required",
        result.increase_required,
        True,
    )

    check(
        "Première séance -> has_increased",
        result.has_increased,
        False,
    )

    check(
        "Première séance -> has_history",
        result.has_history,
        True,
    )

    # ------------------------------------------------------------
    # TEST 3
    # ------------------------------------------------------------

    previous_workout = workout

    workout = create_workout(
        "Deuxième séance - même charge",
    )

    add_sets(
        workout.workout_id,
        [
            (20, 12),
            (20, 12),
            (20, 12),
        ],
    )

    result = progression.get_progression(
        EXERCISE_ID,
        grip=GRIP,
        side=SIDE,
        target_sets=TARGET_SETS,
    )

    print_progression(
        "Test : deuxième séance encore à 20 kg",
        result,
    )

    check(
        "Deuxième séance -> working_weight",
        result.working_weight,
        20.0,
    )

    check(
        "Deuxième séance -> increase_required",
        result.increase_required,
        True,
    )

    # Comme la séance précédente demandait déjà une augmentation,
    # l'augmentation n'est pas considérée comme "naturelle".
    check(
        "Deuxième séance -> has_increased",
        result.has_increased,
        False,
    )

    # ------------------------------------------------------------
    # TEST 4
    # ------------------------------------------------------------

    workout = create_workout(
        "Troisième séance - augmentation",
    )

    add_sets(
        workout.workout_id,
        [
            (22, 12),
            (22, 12),
            (22, 12),
        ],
    )

    result = progression.get_progression(
        EXERCISE_ID,
        grip=GRIP,
        side=SIDE,
        target_sets=TARGET_SETS,
    )

    print_progression(
        "Test : troisième séance à 22 kg",
        result,
    )

    check(
        "Troisième séance -> working_weight",
        result.working_weight,
        22.0,
    )

    check(
        "Troisième séance -> increase_required",
        result.increase_required,
        True,
    )

    # La séance précédente à 20 kg demandait une augmentation.
    # Donc 22 kg est une augmentation volontaire.
    check(
        "Augmentation volontaire -> has_increased = False",
        result.has_increased,
        False,
    )

    # ------------------------------------------------------------
    # TEST 5
    # ------------------------------------------------------------

    workout = create_workout(
        "Quatrième séance - échec de progression",
    )

    add_sets(
        workout.workout_id,
        [
            (25, 5),
            (25, 5),
            (25, 4),
        ],
    )

    result = progression.get_progression(
        EXERCISE_ID,
        grip=GRIP,
        side=SIDE,
        target_sets=TARGET_SETS,
    )

    print_progression(
        "Test : tentative à 25 kg échouée",
        result,
    )

    # Selon les règles actuelles, le service doit retrouver
    # le meilleur working weight historique validé.
    print(
        "NOTE : vérifie ici que cette valeur correspond exactement "
        "à la règle métier souhaitée."
    )

    # ------------------------------------------------------------
    # TEST 6
    # ------------------------------------------------------------

    should_increase = progression.should_increase_load(
        EXERCISE_ID,
        grip=GRIP,
        side=SIDE,
        target_sets=TARGET_SETS,
    )

    print(
        "\nshould_increase_load() :",
        should_increase,
    )

    # ------------------------------------------------------------
    # TEST 7
    # ------------------------------------------------------------

    has_increased = progression.has_increased(
        EXERCISE_ID,
        grip=GRIP,
        side=SIDE,
        target_sets=TARGET_SETS,
    )

    print(
        "has_increased() :",
        has_increased,
    )


# ================================================================
# TESTS DU CONTEXTE GRIP / SIDE
# ================================================================

def run_context_tests():
    """Vérifie que grip et side isolent correctement l'historique."""

    section("3. TESTS GRIP / SIDE")

    progression = create_service()

    # ------------------------------------------------------------
    # Bilatéral / Normal
    # ------------------------------------------------------------

    workout = create_workout(
        "Contexte Normal / both",
    )

    add_sets(
        workout.workout_id,
        [
            (20, 12),
            (20, 12),
            (20, 12),
        ],
        grip="Normal",
        side="both",
    )

    # ------------------------------------------------------------
    # Autre prise
    # ------------------------------------------------------------

    workout = create_workout(
        "Contexte Supination / both",
    )

    add_sets(
        workout.workout_id,
        [
            (30, 12),
            (30, 12),
            (30, 12),
        ],
        grip="Supination",
        side="both",
    )

    # ------------------------------------------------------------
    # Test Normal
    # ------------------------------------------------------------

    normal = progression.get_working_weight(
        EXERCISE_ID,
        grip="Normal",
        side="both",
        target_sets=TARGET_SETS,
    )

    print(
        "Working weight Normal / both :",
        normal,
    )

    check(
        "Normal / both doit ignorer Supination",
        normal,
        20.0,
    )

    # ------------------------------------------------------------
    # Test Supination
    # ------------------------------------------------------------

    supination = progression.get_working_weight(
        EXERCISE_ID,
        grip="Supination",
        side="both",
        target_sets=TARGET_SETS,
    )

    print(
        "Working weight Supination / both :",
        supination,
    )

    check(
        "Supination / both doit être indépendant",
        supination,
        30.0,
    )


# ================================================================
# RÉSUMÉ
# ================================================================

def print_summary():
    print()
    print("=" * 70)
    print("RÉSUMÉ")
    print("=" * 70)
    print()
    print(f"PASS : {passed}")
    print(f"FAIL : {failed}")
    print()

    if failed == 0:
        print("TOUS LES TESTS PASSENT.")
    else:
        print("DES TESTS ÉCHOUENT.")


# ================================================================
# MAIN
# ================================================================

if __name__ == "__main__":
    print()
    print("=" * 70)
    print("BATTERIE DE TESTS PROGRESSION")
    print("=" * 70)
    print()
    print(f"EXERCISE_ID = {EXERCISE_ID}")
    print()
    print(
        "ATTENTION : les tests SQL créent de vraies séances "
        "et de vraies séries dans la base."
    )
    print(
        "Utilise idéalement une base de développement/test."
    )

    run_pure_calculation_tests()

    run_service_tests()

    run_context_tests()

    print_summary()
