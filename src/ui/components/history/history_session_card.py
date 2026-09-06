"""Carte résumée d'une séance historique."""

from __future__ import annotations

from datetime import datetime

import flet as ft

from app.models import HistorySessionSummary
from ui.theme.app_theme import app_theme


def _format_duration(seconds: int) -> str:
    minutes, secs = divmod(max(0, seconds), 60)
    hours, minutes = divmod(minutes, 60)

    if hours:
        return f"{hours} h {minutes:02d} min"

    if minutes:
        return f"{minutes} min {secs:02d} s"

    return f"{secs} s"


class HistorySessionCard(ft.Container):
    """Carte interactive représentant une séance historique."""

    def __init__(
        self,
        session: HistorySessionSummary,
        on_click,
    ):
        super().__init__(
            key=f"history-session-{session.workout_id}",
            padding=app_theme.dimensions.spacing_md,
            border=ft.Border.all(
                width=1,
                color=app_theme.colors.text_muted,
            ),
            border_radius=12,
            bgcolor=app_theme.colors.surface,
            ink=True,
            ink_color=app_theme.colors.surface_elevated,
            on_click=on_click,
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                value=session.started_at.strftime(
                                    "%d/%m/%Y"
                                ),
                                size=app_theme.typography.title_size,
                                weight=ft.FontWeight.BOLD,
                                color=app_theme.colors.text_primary,
                                expand=True,
                            ),
                            ft.Text(
                                value=session.started_at.strftime(
                                    "%H:%M"
                                ),
                                size=app_theme.typography.small_size,
                                color=app_theme.colors.text_muted,
                            ),
                        ],
                    ),
                    ft.Text(
                        value=session.program_name,
                        size=app_theme.typography.body_size,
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
                                    f"{session.exercise_count} "
                                    f"exercice"
                                    f"{'s' if session.exercise_count != 1 else ''}"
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
                                    f"{session.set_count} "
                                    f"série"
                                    f"{'s' if session.set_count != 1 else ''}"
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
        )