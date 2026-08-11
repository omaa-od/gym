"""Page de sélection multiple des programmes."""

from __future__ import annotations

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme

@ft.component
def WorkoutSelectPage():
    page = ft.context.page

    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None:
        raise RuntimeError("Le contexte AppState n'est pas disponible.")

    if services is None:
        raise RuntimeError("Le contexte AppServices n'est pas disponible.")

    programs = services.catalog.list_programs()
    selected_ids = tuple(state.selected_program_ids)

    def toggle_program(program_id: int):
        def handler(e):
            checked = bool(e.control.value)
            current = set(state.selected_program_ids)

            if checked:
                current.add(program_id)
            else:
                current.discard(program_id)

            ordered = tuple(
                program.id
                for program in programs
                if program.id in current
            )

            state.selected_program_ids = ordered

        return handler

    def clear_selection(e):
        state.selected_program_ids = ()
        state.status_message = "Sélection réinitialisée."

    def launch_workout(e):
        if not state.selected_program_ids:
            state.status_message = "Sélectionnez au moins un programme."
            return

        services.workout.start(state)
        page.navigate("/home/workout/active")

    selected_labels = [
        program.name
        for program in programs
        if program.id in selected_ids
    ]

    program_cards = []

    for program in programs:
        checked = program.id in selected_ids
        exercise_count = len(program.exercises)

        first_exercise = (
            program.exercises[0].exercise_id
            if program.exercises
            else None
        )

        program_cards.append(
            SystemWindow(
                title=program.name,
                content=ft.Column(
                    controls=[
                        ft.Checkbox(
                            label="Inclure ce programme",
                            value=checked,
                            on_change=toggle_program(program.id),
                        ),
                        ft.Text(
                            value=program.description,
                            size=app_theme.typography.body_size,
                            color=app_theme.colors.text_secondary,
                        ),
                        ft.Row(
                            controls=[
                                ft.Text(
                                    value=f"{exercise_count} exercices",
                                    color=app_theme.colors.text_primary,
                                ),
                                ft.Text(
                                    value=(
                                        f"Premier exo #{first_exercise}"
                                        if first_exercise is not None
                                        else "Aucun exercice"
                                    ),
                                    color=app_theme.colors.text_muted,
                                ),
                            ],
                            wrap=True,
                            spacing=app_theme.dimensions.spacing_sm,
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            )
        )

    summary = SystemWindow(
        title="Sélection actuelle",
        content=ft.Column(
            controls=[
                ft.Text(
                    value=(
                        "Aucun programme sélectionné."
                        if not selected_labels
                        else " + ".join(selected_labels)
                    ),
                    color=app_theme.colors.text_primary,
                ),
                ft.Text(
                    value=(
                        "L'ordre affiché suivra l'ordre du catalogue, "
                        "pas la séquence des clics."
                    ),
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_muted,
                ),
                SystemButton(
                    content="Créer la séance",
                    on_click=launch_workout,
                ),
                SystemButton(
                    content="Effacer la sélection",
                    variant="secondary",
                    on_click=clear_selection,
                ),
            ],
            spacing=app_theme.dimensions.spacing_sm,
        ),
    )

    warning = None

    if state.current_workout is not None:
        warning = SystemWindow(
            title="Séance en cours",
            content=ft.Column(
                controls=[
                    ft.Text(
                        value=(
                            "Une séance est déjà ouverte. "
                            "Vous pouvez la reprendre."
                        ),
                        color=app_theme.colors.warning,
                    ),
                    SystemButton(
                        content="Reprendre la séance active",
                        on_click=lambda e: page.navigate(
                            "/home/workout/active"
                        ),
                    ),
                ],
                spacing=app_theme.dimensions.spacing_sm,
            ),
        )

    main_content = ft.Column(
        controls=[
            ft.Text(
                value="Choix de la séance",
                size=app_theme.typography.title_size,
                weight=app_theme.typography.title_weight,
                color=app_theme.colors.text_primary,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                value=(
                    "Sélectionnez un ou plusieurs programmes "
                    "avant de lancer la séance."
                ),
                size=app_theme.typography.body_size,
                color=app_theme.colors.text_secondary,
                text_align=ft.TextAlign.CENTER,
            ),
            *([warning] if warning is not None else []),
            ft.ResponsiveRow(
                columns=12,
                controls=[
                    ft.Container(
                        content=summary,
                        col={
                            ft.ResponsiveRowBreakpoint.XS: 12,
                            ft.ResponsiveRowBreakpoint.LG: 4,
                        },
                    ),
                    ft.Container(
                        content=ft.ListView(
                            controls=program_cards,
                            spacing=app_theme.dimensions.spacing_md,
                            expand=True,
                            auto_scroll=False,
                        ),
                        col={
                            ft.ResponsiveRowBreakpoint.XS: 12,
                            ft.ResponsiveRowBreakpoint.LG: 8,
                        },
                    ),
                ],
                run_spacing=app_theme.dimensions.spacing_md,
            ),
        ],
        spacing=app_theme.dimensions.spacing_md,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=SystemWindow(
            title="Séances disponibles",
            content=main_content,
        ),
        show_navigation=False,
        can_pop=True,
    )