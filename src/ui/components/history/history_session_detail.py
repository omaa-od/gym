"""Vue détaillée d'une séance historique."""

from __future__ import annotations

import flet as ft

from app.models import HistorySession
from ui.components.history.history_exercise_card import (
    HistoryExerciseCard,
)
from ui.theme.app_theme import app_theme


def _format_duration(seconds: int) -> str:
    minutes, secs = divmod(max(0, seconds), 60)
    hours, minutes = divmod(minutes, 60)

    if hours:
        return f"{hours} h {minutes:02d} min"

    if minutes:
        return f"{minutes} min {secs:02d} s"

    return f"{secs} s"


def _format_volume(volume: float) -> str:
    return f"{volume:,.0f} kg".replace(",", " ")


class HistorySessionDetail(ft.Column):
    """Détail d'une séance historique."""

    def __init__(
        self,
        session: HistorySession,
        on_back,
    ):
        working_sets = tuple(
            record
            for exercise in session.exercises
            for record in exercise.sets
            if not record.is_warmup
        )

        total_volume = sum(
            record.weight * record.reps
            for record in working_sets
        )

        exercise_cards = [
            HistoryExerciseCard(exercise)
            for exercise in session.exercises
        ]

        super().__init__(
            controls=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.ARROW_BACK,
                            tooltip="Retour",
                            on_click=on_back,
                        ),
                        ft.Text(
                            value="Détail de la séance",
                            size=app_theme.typography.title_size,
                            weight=app_theme.typography.title_weight,
                            color=app_theme.colors.text_primary,
                            expand=True,
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(
                    padding=app_theme.dimensions.spacing_md,
                    bgcolor=app_theme.colors.surface,
                    border_radius=12,
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                value=session.program_name,
                                size=app_theme.typography.body_size,
                                weight=ft.FontWeight.BOLD,
                                color=app_theme.colors.text_primary,
                            ),
                            ft.Text(
                                value=session.started_at.strftime(
                                    "%d/%m/%Y à %H:%M"
                                ),
                                size=app_theme.typography.small_size,
                                color=app_theme.colors.text_secondary,
                            ),
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        value=_format_duration(
                                            session.duration_seconds
                                        ),
                                        size=app_theme.typography.small_size,
                                        color=app_theme.colors.text_muted,
                                    ),
                                    ft.Text(
                                        value="•",
                                        color=app_theme.colors.text_muted,
                                    ),
                                    ft.Text(
                                        value=(
                                            f"{len(session.exercises)} "
                                            f"exercice"
                                            f"{'s' if len(session.exercises) != 1 else ''}"
                                        ),
                                        size=app_theme.typography.small_size,
                                        color=app_theme.colors.text_muted,
                                    ),
                                    ft.Text(
                                        value="•",
                                        color=app_theme.colors.text_muted,
                                    ),
                                    ft.Text(
                                        value=(
                                            f"{len(working_sets)} "
                                            f"série"
                                            f"{'s' if len(working_sets) != 1 else ''}"
                                        ),
                                        size=app_theme.typography.small_size,
                                        color=app_theme.colors.text_muted,
                                    ),
                                    ft.Text(
                                        value="•",
                                        color=app_theme.colors.text_muted,
                                    ),
                                    ft.Text(
                                        value=_format_volume(
                                            total_volume
                                        ),
                                        size=app_theme.typography.small_size,
                                        color=app_theme.colors.text_muted,
                                    ),
                                ],
                                spacing=app_theme.dimensions.spacing_sm,
                                wrap=True,
                            ),
                        ],
                        spacing=app_theme.dimensions.spacing_sm,
                    ),
                ),
                ft.Text(
                    value="Exercices",
                    size=app_theme.typography.body_size,
                    weight=ft.FontWeight.BOLD,
                    color=app_theme.colors.text_primary,
                ),
                ft.ListView(
                    controls=exercise_cards,
                    spacing=app_theme.dimensions.spacing_md,
                    expand=True,
                    auto_scroll=False,
                ),
            ],
            spacing=app_theme.dimensions.spacing_md,
            expand=True,
        )