"""Page des statistiques d'entraînement."""

from __future__ import annotations

from datetime import datetime

import flet as ft

from app.contexts import ServicesContext
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme


def _format_number(value: float) -> str:
    if float(value).is_integer():
        return str(int(value))

    return f"{value:.1f}"


def _format_volume(value: float) -> str:
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f} M"

    if value >= 1_000:
        return f"{value / 1_000:.1f} k"

    return _format_number(value)


def _format_date(timestamp: int) -> str:
    return datetime.fromtimestamp(timestamp).strftime("%d/%m")


def _card(
    title: str,
    value: str,
    subtitle: str = "",
) -> ft.Container:
    text_controls = [
        ft.Text(
            value=title,
            size=app_theme.typography.small_size,
            color=app_theme.colors.text_secondary,
        ),
        ft.Text(
            value=value,
            size=24,
            weight=ft.FontWeight.BOLD,
            color=app_theme.colors.text_primary,
        ),
    ]

    if subtitle:
        text_controls.append(
            ft.Text(
                value=subtitle,
                size=app_theme.typography.small_size,
                color=app_theme.colors.text_muted,
            )
        )

    return ft.Container(
        expand=True,
        padding=app_theme.dimensions.panel_padding,
        bgcolor=app_theme.colors.surface,
        border=ft.Border.all(
            app_theme.dimensions.panel_border_width,
            app_theme.colors.border,
        ),
        content=ft.Column(
            controls=text_controls,
            spacing=app_theme.dimensions.spacing_xs,
        ),
    )


def _panel(
    title: str,
    content: ft.Control,
) -> ft.Container:
    return ft.Container(
        width=float("inf"),
        padding=app_theme.dimensions.panel_padding,
        bgcolor=app_theme.colors.surface,
        border=ft.Border.all(
            app_theme.dimensions.panel_border_width,
            app_theme.colors.border,
        ),
        content=ft.Column(
            controls=[
                ft.Text(
                    value=title,
                    size=app_theme.typography.section_size,
                    weight=app_theme.typography.section_weight,
                    color=app_theme.colors.text_primary,
                ),
                content,
            ],
            spacing=app_theme.dimensions.spacing_md,
        ),
    )


def _bar_chart(
    values: list[float],
    labels: list[str],
    *,
    height: int = 190,
) -> ft.Control:
    if not values:
        return ft.Container(
            height=height,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                value="Pas encore de données.",
                color=app_theme.colors.text_muted,
                size=app_theme.typography.small_size,
            ),
        )

    maximum = max(values)
    maximum = maximum if maximum > 0 else 1

    bars: list[ft.Control] = []

    for value, label in zip(values, labels):
        ratio = max(0.03, value / maximum)

        bars.append(
            ft.Column(
                controls=[
                    ft.Container(
                        width=20,
                        height=max(8, int((height - 35) * ratio)),
                        bgcolor=app_theme.colors.primary_soft,
                    ),
                    ft.Text(
                        value=label,
                        size=10,
                        color=app_theme.colors.text_muted,
                    ),
                ],
                alignment=ft.MainAxisAlignment.END,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
            )
        )

    return ft.Row(
        controls=bars,
        height=height,
        alignment=ft.MainAxisAlignment.SPACE_EVENLY,
        vertical_alignment=ft.CrossAxisAlignment.END,
    )


def _stacked_reps_chart(
    complete: list[float],
    partial: list[float],
    labels: list[str],
    *,
    height: int = 210,
) -> ft.Control:
    if not complete:
        return ft.Container(
            height=height,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                value="Pas encore de données.",
                color=app_theme.colors.text_muted,
                size=app_theme.typography.small_size,
            ),
        )

    maximum = max(
        (
            complete[index] + partial[index]
            for index in range(len(complete))
        ),
        default=1,
    )

    maximum = maximum if maximum > 0 else 1

    bars: list[ft.Control] = []

    for index, label in enumerate(labels):
        complete_value = complete[index]
        partial_value = partial[index]
        total = complete_value + partial_value

        complete_height = (
            max(2, int((height - 40) * complete_value / maximum))
            if complete_value
            else 0
        )

        partial_height = (
            max(2, int((height - 40) * partial_value / maximum))
            if partial_value
            else 0
        )

        bars.append(
            ft.Column(
                controls=[
                    ft.Container(
                        width=24,
                        height=partial_height,
                        bgcolor=app_theme.colors.warning,
                    ),
                    ft.Container(
                        width=24,
                        height=complete_height,
                        bgcolor=app_theme.colors.success,
                    ),
                    ft.Text(
                        value=label,
                        size=10,
                        color=app_theme.colors.text_muted,
                    ),
                ],
                alignment=ft.MainAxisAlignment.END,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=0,
            )
        )

    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Container(
                        width=10,
                        height=10,
                        bgcolor=app_theme.colors.success,
                    ),
                    ft.Text(
                        value="Complètes",
                        size=app_theme.typography.small_size,
                        color=app_theme.colors.text_secondary,
                    ),
                    ft.Container(width=12),
                    ft.Container(
                        width=10,
                        height=10,
                        bgcolor=app_theme.colors.warning,
                    ),
                    ft.Text(
                        value="Partielles",
                        size=app_theme.typography.small_size,
                        color=app_theme.colors.text_secondary,
                    ),
                ],
                spacing=4,
            ),
            ft.Row(
                controls=bars,
                height=height,
                alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                vertical_alignment=ft.CrossAxisAlignment.END,
            ),
        ],
        spacing=app_theme.dimensions.spacing_sm,
    )


def _muscle_rows(records) -> ft.Control:
    if not records:
        return ft.Text(
            value="Pas encore de données.",
            color=app_theme.colors.text_muted,
        )

    maximum = max(record.volume for record in records)
    maximum = maximum if maximum > 0 else 1

    rows: list[ft.Control] = []

    for record in records:
        ratio = record.volume / maximum

        rows.append(
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                value=record.muscle,
                                size=app_theme.typography.body_size,
                                color=app_theme.colors.text_primary,
                            ),
                            ft.Text(
                                value=_format_volume(record.volume),
                                size=app_theme.typography.small_size,
                                color=app_theme.colors.text_secondary,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Container(
                        height=6,
                        bgcolor=app_theme.colors.surface_elevated,
                        content=ft.Container(
                            width=max(4, 100 * ratio),
                            bgcolor=app_theme.colors.secondary,
                        ),
                    ),
                ],
                spacing=4,
            )
        )

    return ft.Column(
        controls=rows,
        spacing=app_theme.dimensions.spacing_md,
    )


@ft.component
def StatisticsPage():
    services = ft.use_context(ServicesContext)

    if services is None:
        raise RuntimeError(
            "Le contexte AppServices n'est pas disponible."
        )

    selected_exercise_id, set_selected_exercise_id = ft.use_state(
        None
    )
    selected_side, set_selected_side = ft.use_state("both")
    selected_grip, set_selected_grip = ft.use_state("normal")

    summary = services.statistics.summary()
    period_summary = services.statistics.period_summary(days=84)
    sessions = services.statistics.session_history(
        limit=12,
        days=84,
    )
    muscles = services.statistics.muscle_distribution(
        days=84,
    )
    exercises = services.statistics.exercises()

    if selected_exercise_id is None and exercises:
        selected_exercise_id = exercises[0].id

    exercise_history = (
        services.statistics.exercise_history(
            selected_exercise_id,
            side=selected_side,
            grip=selected_grip,
            limit=10,
        )
        if selected_exercise_id is not None
        else ()
    )

    complete_ratio = (
        (
            period_summary.complete_reps
            / (
                period_summary.complete_reps
                + period_summary.partial_reps
            )
            * 100
        )
        if (
            period_summary.complete_reps
            + period_summary.partial_reps
        ) > 0
        else 100
    )

    partial_ratio = 100 - complete_ratio

    def exercise_changed(e):
        value = e.control.value
        set_selected_exercise_id(
            int(value) if value else None
        )

    def side_changed(e):
        selected = e.control.selected
        if selected:
            set_selected_side(selected[0])

    def grip_changed(e):
        selected = e.control.selected
        if selected:
            set_selected_grip(selected[0])

    session_values = [
        record.volume
        for record in sessions
    ]

    session_labels = [
        _format_date(record.started_at)
        for record in sessions
    ]

    exercise_complete = [
        record.complete_reps
        for record in exercise_history
    ]

    exercise_partial = [
        record.partial_reps
        for record in exercise_history
    ]

    exercise_labels = [
        _format_date(record.started_at)
        for record in exercise_history
    ]

    exercise_selector = ft.Dropdown(
        label="Exercice",
        value=(
            str(selected_exercise_id)
            if selected_exercise_id is not None
            else None
        ),
        options=[
            ft.DropdownOption(
                key=str(exercise.id),
                text=exercise.name,
            )
            for exercise in exercises
        ],
        on_select=exercise_changed,
        expand=True,
    )

    side_selector = ft.SegmentedButton(
        selected=[selected_side],
        segments=[
            ft.Segment(
                value="both",
                label=ft.Text("Deux"),
            ),
            ft.Segment(
                value="l",
                label=ft.Text("Gauche"),
            ),
            ft.Segment(
                value="r",
                label=ft.Text("Droite"),
            ),
        ],
        on_change=side_changed,
    )

    grip_selector = ft.Dropdown(
        label="Prise",
        value=selected_grip,
        options=[
            ft.DropdownOption(
                key="normal",
                text="Normale",
            ),
            ft.DropdownOption(
                key="wide",
                text="Large",
            ),
            ft.DropdownOption(
                key="close",
                text="Serrée",
            ),
            ft.DropdownOption(
                key="neutral",
                text="Neutre",
            ),
        ],
        on_select=grip_changed,
        expand=True,
    )

    main_content = ft.Column(
        controls=[
            ft.Text(
                value="Statistiques",
                size=app_theme.typography.title_size,
                weight=app_theme.typography.title_weight,
                color=app_theme.colors.text_primary,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                value="Vue globale de votre entraînement",
                size=app_theme.typography.body_size,
                color=app_theme.colors.text_secondary,
                text_align=ft.TextAlign.CENTER,
            ),

            ft.Row(
                controls=[
                    _card(
                        "Séances",
                        str(summary.sessions),
                    ),
                    _card(
                        "Volume",
                        _format_volume(summary.volume),
                    ),
                ],
                spacing=app_theme.dimensions.spacing_sm,
            ),

            ft.Row(
                controls=[
                    _card(
                        "Séries",
                        str(summary.sets),
                    ),
                    _card(
                        "Reps",
                        str(summary.complete_reps),
                    ),
                ],
                spacing=app_theme.dimensions.spacing_sm,
            ),

            ft.Row(
                controls=[
                    _card(
                        "Jours actifs",
                        str(summary.active_days),
                    ),
                    _card(
                        "Charge max",
                        _format_number(summary.max_weight),
                    ),
                ],
                spacing=app_theme.dimensions.spacing_sm,
            ),

            _panel(
                "Volume par séance — 12 dernières semaines",
                _bar_chart(
                    session_values,
                    session_labels,
                ),
            ),

            _panel(
                "Qualité des répétitions — 12 dernières semaines",
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                _card(
                                    "Complètes",
                                    f"{complete_ratio:.0f} %",
                                ),
                                _card(
                                    "Partielles",
                                    f"{partial_ratio:.0f} %",
                                ),
                            ],
                            spacing=app_theme.dimensions.spacing_sm,
                        ),
                        ft.Text(
                            value=(
                                f"{_format_number(period_summary.complete_reps)} "
                                "complètes + "
                                f"{_format_number(period_summary.partial_reps)} "
                                "partielles"
                            ),
                            size=app_theme.typography.small_size,
                            color=app_theme.colors.text_secondary,
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_md,
                ),
            ),

            _panel(
                "Répartition du volume",
                _muscle_rows(muscles),
            ),

            _panel(
                "Analyse par exercice",
                ft.Column(
                    controls=[
                        exercise_selector,
                        ft.Row(
                            controls=[
                                side_selector,
                                grip_selector,
                            ],
                            spacing=app_theme.dimensions.spacing_md,
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_md,
                ),
            ),

            _panel(
                "Complètes vs partielles",
                _stacked_reps_chart(
                    exercise_complete,
                    exercise_partial,
                    exercise_labels,
                ),
            ),

            _panel(
                "Charge maximale par séance",
                _bar_chart(
                    [
                        record.max_weight
                        for record in exercise_history
                    ],
                    exercise_labels,
                ),
            ),

            ft.Container(height=app_theme.dimensions.spacing_xl),
        ],
        spacing=app_theme.dimensions.spacing_md,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )

    content = SystemWindow(
        title="Statistiques",
        content=main_content,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
        can_pop=True,
    )