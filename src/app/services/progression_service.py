"""Calcul des charges de travail et de la progression."""

from __future__ import annotations

import math
from dataclasses import dataclass

from app.services.catalog_service import CatalogService
from data.repositories import set_repository


@dataclass(frozen=True)
class ProgressionResult:
    """Résultat du calcul de progression pour une configuration donnée."""

    working_weight: float
    increase_required: bool
    has_increased: bool
    has_history: bool


class ProgressionService:
    """Détermine la charge de travail à utiliser pour un exercice.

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


    def get_progression(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        side: str = "both",
        target_sets: int = 3,
    ) -> ProgressionResult:
        """Retourne toutes les informations nécessaires à l'interface."""

        history = set_repository.list_for_exercise(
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

        return ProgressionResult(
            working_weight=self.get_working_weight(
                exercise_id,
                grip=grip,
                side=side,
                target_sets=target_sets,
            ),
            increase_required=self.should_increase_load(
                exercise_id,
                grip=grip,
                side=side,
                target_sets=target_sets,
            ),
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
        """Retourne la dernière charge de travail validée.

        Si aucune charge n'a encore été validée, retourne 0.
        """
        self.catalog = CatalogService()
        
        exercise = self.catalog.get_exercise(exercise_id)
        min_reps, max_reps = exercise.rep_range

        history = set_repository.list_for_exercise(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return 0.0

        workout_ids = self._ordered_workout_ids(history)

        failed_weight: float | None = None

        for workout_id in workout_ids:
            sets = set_repository.list_for_workout(
                workout_id,
                exercise_id=exercise_id,
                grip=grip,
                side=side,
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



    def should_increase_load(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        side: str = "both",
        target_sets: int = 3,
    ) -> bool:
        """Indique si la dernière séance justifie une augmentation de charge.

        Une charge est considérée comme validée si elle atteint le sommet
        de la fourchette `target_sets` fois.

        Une seule série peut toutefois être compensée : elle doit atteindre
        au moins 80 % de la répétition minimale.
        """

        exercise = self.catalog.get_exercise(exercise_id)
        min_reps, max_reps = exercise.rep_range

        sets = self._last_workout_sets(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not sets:
            return False

        threshold = math.ceil(min_reps * 0.8)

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
                ):
                    valid_sets += 1
                    compensation_used = True

            if valid_sets >= target_sets:
                return True

        return False





    def has_increased(
        self,
        exercise_id: int,
        *,
        grip: str = "Normal",
        side: str = "both",
        target_sets: int = 3,
    ) -> bool:
        """Indique si le working weight a augmenté depuis la séance précédente."""

        history = set_repository.list_for_exercise(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return False

        workout_ids = self._ordered_workout_ids(history)

        # Il faut au moins deux séances pour comparer.
        if len(workout_ids) < 2:
            return False

        current_weight = self._working_weight_for_workout(
            exercise_id=exercise_id,
            workout_id=workout_ids[0],
            grip=grip,
            side=side,
            target_sets=target_sets,
        )

        previous_weight = self._working_weight_for_workout(
            exercise_id=exercise_id,
            workout_id=workout_ids[1],
            grip=grip,
            side=side,
            target_sets=target_sets,
        )

        if current_weight is None or previous_weight is None:
            return False

        return current_weight > previous_weight






    @staticmethod
    def _ordered_workout_ids(records) -> tuple[int, ...]:
        """Retourne les séances présentes dans l'ordre chronologique inverse."""

        result: list[int] = []

        for record in records:
            if record.workout_id not in result:
                result.append(record.workout_id)

        return tuple(result)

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

        weights = sorted(
            {float(record.weight) for record in sets}
        )

        valid_weights: list[float] = []

        threshold = None

        if compensate_failed_progression:
            threshold = math.ceil(target_reps * 0.8)

        for weight in weights:
            count = 0
            compensation_used = False

            for record in sets:
                record_weight = float(record.weight)

                # Série effectuée exactement à la charge testée.
                if record_weight == weight:
                    if record.reps >= target_reps:
                        count += 1

                    elif (
                        compensate_failed_progression
                        and threshold is not None
                        and not compensation_used
                        and record.reps >= threshold
                    ):
                        count += 1
                        compensation_used = True

                # Série effectuée à une charge supérieure.
                elif record_weight > weight:
                    # Une charge supérieure validée valide également
                    # la charge inférieure.
                    if record.reps >= target_reps:
                        count += 1

                    # Compensation d'une progression échouée.
                    elif (
                        compensate_failed_progression
                        and threshold is not None
                        and not compensation_used
                        and record.reps >= threshold
                    ):
                        count += 1
                        compensation_used = True

                # Série effectuée à une charge inférieure.
                elif record_weight < weight:
                    # Une série au sommet de la fourchette valide
                    # la charge supérieure.
                    if (
                        top_reps is not None
                        and record.reps >= top_reps
                    ):
                        count += 1

            if count >= target_sets:
                valid_weights.append(weight)

        if valid_weights:
            return max(valid_weights)

        return None




    @staticmethod
    def _last_workout_sets(
        exercise_id: int,
        *,
        grip: str,
        side: str,
    ):
        """Retourne uniquement les séries de la dernière séance pertinente."""

        history = set_repository.list_for_exercise(
            exercise_id,
            grip=grip,
            side=side,
        )

        if not history:
            return ()

        last_workout_id = history[0].workout_id

        return set_repository.list_for_workout(
            last_workout_id,
            exercise_id=exercise_id,
            grip=grip,
            side=side,
        )


    @staticmethod
    def _working_weight_for_workout(
        *,
        exercise_id: int,
        workout_id: int,
        grip: str,
        side: str,
        target_sets: int,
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

        # On récupère la fourchette de répétitions de l'exercice.
        # Cette méthode devra être adaptée si on veut éviter de recréer
        # le CatalogService ici.
        catalog = CatalogService()
        exercise = catalog.get_exercise(exercise_id)

        min_reps, max_reps = exercise.rep_range

        return ProgressionService._best_valid_weight(
            sets=sets,
            target_reps=min_reps,
            target_sets=target_sets,
            top_reps=max_reps,
            compensate_failed_progression=True,
        )