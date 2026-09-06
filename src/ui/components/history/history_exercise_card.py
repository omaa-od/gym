"""Carte détaillée d'un exercice historique."""

from __future__ import annotations

import flet as ft

from app.models import HistoryExercise, HistorySet
from ui.theme.app_theme import app_theme


def _format_weight(weight: float) -> str:
    if weight.is_integer():
        return f"{int(weight)} kg"

    return f"{weight:g} kg"


def _format_volume(volume: float) -> str:
    return f"{volume:,.0f} kg".replace(",", " ")


def _format_delta(value: float) -> str:
    if value.is_integer():
        return f"{int(abs(value))}"

    return f"{abs(value):g}"


def _comparison_control(
    record: HistorySet,
) -> ft.Control | None:
    comparison = record.comparison

    if comparison is None:
        return None

    if comparison.weight_delta != 0:
        if comparison.weight_delta > 0:
            symbol = "↑"
            delta = f"+{_format_delta(comparison.weight_delta)} kg"
        else:
            symbol = "↓"
            delta = f"-{_format_delta(comparison.weight_delta)} kg"

        return ft.Text(
            value=f"{symbol} {delta}",
            size=app_theme.typography.small_size,
            color=app_theme.colors.text_secondary,
        )

    if comparison.reps_delta > 0:
        return ft.Text(
            value=f"↑ +{comparison.reps_delta} rep",
            size=app_theme.typography.small_size,
            color=app_theme.colors.text_secondary,
        )

    if comparison.reps_delta < 0:
        return ft.Text(
            value=f"↓ {comparison.reps_delta} rep",
            size=app_theme.typography.small_size,
            color=app_theme.colors.text_secondary,
        )

    return ft.Text(
        value="=",
        size=app_theme.typography.small_size,
        color=app_theme.colors.text_muted,
    )


def _set_control(record: HistorySet) -> ft.Control:
    comparison = _comparison_control(record)

    if comparison is None:
        return ft.Text(
            value=(
                f"{_format_weight(record.weight)} "
                f"× {record.reps}"
            ),
            size=app_theme.typography.small_size,
            color=app_theme.colors.text_secondary,
        )

    return ft.Row(
        controls=[
            ft.Text(
                value=(
                    f"{_format_weight(record.weight)} "
                    f"× {record.reps}"
                ),
                size=app_theme.typography.small_size,
                color=app_theme.colors.text_secondary,
            ),
            comparison,
        ],
        spacing=app_theme.dimensions.spacing_sm,
    )


class HistoryExerciseCard(ft.Container):
    """Carte affichant un exercice et sa progression."""

    def __init__(self, exercise: HistoryExercise):
        working_sets = tuple(
            record
            for record in exercise.sets
            if not record.is_warmup
        )

        warmup_sets = tuple(
            record
            for record in exercise.sets
            if record.is_warmup
        )

        set_controls = [
            _set_control(record)
            for record in working_sets
        ]

        controls: list[ft.Control] = [
            ft.Row(
                controls=[
                    ft.Text(
                        value=exercise.exercise_name,
                        size=app_theme.typography.body_size,
                        weight=ft.FontWeight.BOLD,
                        color=app_theme.colors.text_primary,
                        expand=True,
                    ),
                    ft.Text(
                        value=_format_volume(
                            exercise.total_volume
                        ),
                        size=app_theme.typography.small_size,
                        color=app_theme.colors.text_secondary,
                    ),
                ],
            ),
            ft.Text(
                value=exercise.muscle,
                size=app_theme.typography.small_size,
                color=app_theme.colors.text_muted,
            ),
        ]

        if set_controls:
            controls.append(
                ft.Column(
                    controls=set_controls,
                    spacing=app_theme.dimensions.spacing_sm,
                )
            )

        if warmup_sets:
            warmup_summary = " · ".join(
                (
                    f"{_format_weight(record.weight)} "
                    f"× {record.reps}"
                )
                for record in warmup_sets
            )

            controls.append(
                ft.Text(
                    value=f"Échauffement : {warmup_summary}",
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_muted,
                )
            )

        super().__init__(
            key=f"history-exercise-{exercise.exercise_id}",
            padding=app_theme.dimensions.spacing_md,
            border=ft.Border.all(
                width=1,
                color=app_theme.colors.text_muted,
            ),
            border_radius=12,
            bgcolor=app_theme.colors.surface,
            content=ft.Column(
                controls=controls,
                spacing=app_theme.dimensions.spacing_sm,
            ),
        )