"""Dashboard principal de l'application."""

from __future__ import annotations

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from app.services.history_service import PROGRAM_CYCLE

from ui.components.system.swipe_navigator import SwipeNavigator
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.pages.workout_select_page import PRESETS
from ui.theme.app_theme import app_theme


def _program_cycle_widget(
    completed_programs: frozenset[str],
    next_program: str,
    next_index: int,
    cycle_count: int,
    on_recommended_click,
) -> ft.Control:
    """Construit le widget représentant la progression dans le cycle."""

    rows: list[ft.Control] = []

    for index, program in enumerate(PROGRAM_CYCLE):
        is_completed = program in completed_programs

        # Le programme recommandé doit rester visuellement prioritaire.
        # Après un reset de cycle, le prochain programme peut avoir déjà
        # été complété dans le cycle précédent, mais il ne l'est plus
        # dans le cycle courant.
        is_next = index == next_index and not is_completed

        # --------------------------------------------------------------
        # Indicateur gauche
        # --------------------------------------------------------------

        if is_next:
            leading = ft.Container(
                width=32,
                height=32,
                border_radius=16,
                bgcolor=app_theme.colors.primary,
                alignment=ft.Alignment.CENTER,
                content=ft.Icon(
                    icon=ft.Icons.ARROW_FORWARD,
                    size=18,
                    color=app_theme.colors.surface,
                ),
            )

        elif is_completed:
            leading = ft.Container(
                width=32,
                height=32,
                border_radius=16,
                bgcolor=app_theme.colors.surface_elevated,
                alignment=ft.Alignment.CENTER,
                content=ft.Icon(
                    icon=ft.Icons.CHECK,
                    size=18,
                    color=app_theme.colors.success,
                ),
            )

        else:
            leading = ft.Container(
                width=32,
                height=32,
                border=ft.Border.all(
                    width=1,
                    color=app_theme.colors.text_muted,
                ),
                border_radius=16,
                alignment=ft.Alignment.CENTER,
                content=app_theme.typography.text(
                    value=str(index + 1),
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_muted,
                    text_align=ft.TextAlign.CENTER,
                ),
            )

        # --------------------------------------------------------------
        # Texte
        # --------------------------------------------------------------

        if is_next:
            title_color = app_theme.colors.primary
            weight = ft.FontWeight.BOLD
            subtitle = "SÉANCE RECOMMANDÉE"
            subtitle_color = app_theme.colors.text_primary

        elif is_completed:
            title_color = app_theme.colors.text_secondary
            weight = ft.FontWeight.NORMAL
            subtitle = "SÉANCE EFFECTUÉE"
            subtitle_color = app_theme.colors.text_muted

        else:
            title_color = app_theme.colors.text_primary
            weight = ft.FontWeight.NORMAL
            subtitle = ""
            subtitle_color = app_theme.colors.text_muted

        text_controls: list[ft.Control] = [
            app_theme.typography.text(
                value=program,
                size=app_theme.typography.body_size,
                weight=weight,
                color=title_color,
            ),
        ]

        if subtitle:
            text_controls.append(
                app_theme.typography.text(
                    value=subtitle,
                    size=app_theme.typography.small_size,
                    color=subtitle_color,
                )
            )

        # --------------------------------------------------------------
        # Ligne
        # --------------------------------------------------------------

        row_content = ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=app_theme.dimensions.spacing_md,
            controls=[
                leading,
                ft.Column(
                    spacing=2,
                    expand=True,
                    controls=text_controls,
                ),
                (
                    ft.Icon(
                        icon=ft.Icons.ARROW_FORWARD,
                        size=18,
                        color=app_theme.colors.primary,
                    )
                    if is_next
                    else ft.Container(width=18)
                ),
            ],
        )

        row = ft.Container(
            padding=ft.Padding.symmetric(
                vertical=app_theme.dimensions.spacing_xs,
                horizontal=app_theme.dimensions.spacing_sm,
            ),
            border_radius=10,
            bgcolor=(
                app_theme.colors.surface_elevated
                if is_next
                else None
            ),
            content=row_content,
        )

        if is_next:
            row.on_click = on_recommended_click
            row.ink = True

        rows.append(row)

    # --------------------------------------------------------------
    # En-tête
    # --------------------------------------------------------------

    completed_count = len(completed_programs)
    cycle_size = len(PROGRAM_CYCLE)

    if completed_count == 0:
        recommendation_text = (
            f"PREMIER PROGRAMME RECOMMANDÉ : {next_program}"
        )
    else:
        recommendation_text = (
            f"PROGRAMME RECOMMANDÉ AUJOURD'HUI : {next_program}"
        )

    return SystemWindow(
        title=f"CYCLE {cycle_count}",
        content=ft.Column(
            spacing=app_theme.dimensions.spacing_md,
            controls=[
                ft.Column(
                    spacing=2,
                    controls=[
                        app_theme.typography.text(
                            value=recommendation_text,
                            size=app_theme.typography.section_size,
                            weight=app_theme.typography.section_weight,
                            color=app_theme.colors.primary,
                        ),
                        app_theme.typography.text(
                            value=(
                                f"{completed_count}/{cycle_size} "
                                "PROGRAMMES EFFECTUÉS"
                            ),
                            size=app_theme.typography.small_size,
                            color=app_theme.colors.text_secondary,
                        ),
                    ],
                ),
                ft.Column(
                    spacing=app_theme.dimensions.spacing_xs,
                    controls=rows,
                ),
            ],
        ),
    )


def _preset_ids_from_program(program: str) -> tuple[int, ...]:
    """
    Retourne les IDs du preset correspondant à un programme du cycle.

    Les programmes du cycle sont de la forme :
        "Dos A"
        "Dos B"
        "Pecs A"
        "Pecs B"
        "Pecs C"
        "Jambes A"
        "Jambes B"
    """

    parts = program.strip().split()

    if len(parts) != 2:
        raise ValueError(
            f"Programme de cycle invalide pour un preset : {program!r}"
        )

    category, letter = parts

    try:
        return PRESETS[category][letter]
    except KeyError as exc:
        raise ValueError(
            f"Aucun preset correspondant au programme {program!r}."
        ) from exc


@ft.component
def HomePage():
    """Dashboard principal de l'application."""

    page = ft.context.page
    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None or services is None:
        raise RuntimeError(
            "Les contextes de App() ne sont pas disponibles."
        )

    # ------------------------------------------------------------------
    # Progression du cycle
    # ------------------------------------------------------------------

    (
        completed_programs,
        next_program,
        next_index,
    ) = services.history.cycle_progress()

    cycle_count = services.history.completed_cycle_count()

    # ------------------------------------------------------------------
    # Navigation gestuelle
    # ------------------------------------------------------------------

    def go_right():
        page.navigate("/home/statistics")

    def go_left():
        if state.current_workout is not None:
            page.navigate("/home/workout/active")
        else:
            page.navigate("/home/workout/select")

    def go_down():
        page.navigate("/home/history")

    def go_up():
        page.navigate("/home/library")

    # ------------------------------------------------------------------
    # Lancement direct de la séance recommandée
    # ------------------------------------------------------------------

    def launch_recommended_workout(e=None):
        if state.current_workout is not None:
            state.status_message = "Une séance est déjà en cours."
            page.navigate("/home/workout/active")
            return

        try:
            preset_ids = _preset_ids_from_program(next_program)
        except ValueError as exc:
            state.status_message = str(exc)
            return

        state.selected_program_ids = tuple(preset_ids)
        state.status_message = None

        services.workout.start(state)

        page.navigate("/home/workout/active")

    # ------------------------------------------------------------------
    # Widget du cycle
    # ------------------------------------------------------------------

    cycle_widget = _program_cycle_widget(
        completed_programs=completed_programs,
        next_program=next_program,
        next_index=next_index,
        cycle_count=cycle_count,
        on_recommended_click=launch_recommended_workout,
    )

    # ------------------------------------------------------------------
    # Séance active / message
    # ------------------------------------------------------------------

    status_panel: list[ft.Control] = []

    if state.status_message:
        status_panel.append(
            SystemWindow(
                title="Message",
                content=app_theme.typography.text(
                    value=state.status_message,
                    color=app_theme.colors.warning,
                ),
            )
        )

    if state.current_workout is not None:
        status_panel.append(
            SystemWindow(
                title="Séance active",
                content=ft.Column(
                    spacing=app_theme.dimensions.spacing_sm,
                    controls=[
                        app_theme.typography.text(
                            value="Une séance est en cours.",
                            color=app_theme.colors.text_primary,
                        ),
                        SystemButton(
                            content="Reprendre la séance",
                            on_click=lambda e: page.navigate(
                                "/home/workout/active"
                            ),
                        ),
                    ],
                ),
            )
        )

    # ------------------------------------------------------------------
    # Dashboard
    # ------------------------------------------------------------------

    dashboard = SwipeNavigator(
        ft.Column(
            expand=True,
            spacing=app_theme.dimensions.spacing_md,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                app_theme.typography.text(
                    value="ENTRAÎNEMENT",
                    size=app_theme.typography.title_size,
                    weight=app_theme.typography.title_weight,
                    color=app_theme.colors.text_primary,
                    text_align=ft.TextAlign.CENTER,
                ),
                cycle_widget,
                *status_panel,
                SystemButton(
                    content="Commencer une nouvelle séance",
                    on_click=lambda e: page.navigate(
                        "/home/workout/select"
                    ),
                ),
            ],
        ),
        on_swipe_left=go_right,
        on_swipe_right=go_left,
        on_swipe_down=go_up,
        on_swipe_up=go_down,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=dashboard,
        can_pop=False,
        show_navigation=True,
    )