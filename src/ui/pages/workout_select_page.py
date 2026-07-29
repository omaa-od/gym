"""Choix multiple des programmes avant une séance."""

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell


@ft.component
def WorkoutSelectPage():
    page = ft.context.page
    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None or services is None or services.workout is None:
        raise RuntimeError("Le contexte de séance n'est pas disponible.")

    programs = services.workout.list_programs()
    selected_ids, set_selected_ids = ft.use_state(tuple(state.selected_program_ids))

    def toggle_program(program_id: int, checked: bool):
        current = set(selected_ids)
        if checked:
            current.add(program_id)
        else:
            current.discard(program_id)

        ordered = tuple(
            program.id
            for program in programs
            if program.id in current
        )
        set_selected_ids(ordered)

    def start_session(e):
        if not selected_ids:
            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text("Sélectionnez au moins un programme."),
                )
            )
            return

        workout_id = services.workout.start_workout(tuple(selected_ids))
        state.active_workout_id = workout_id
        state.selected_program_ids = tuple(selected_ids)
        state.completed_exercise_ids = ()
        state.last_finished_summary = None
        page.navigate("/workout/active")

    program_controls = []
    for program in programs:
        program_controls.append(
            ft.Container(
                content=ft.Checkbox(
                    label=program.name,
                    value=program.id in selected_ids,
                    on_change=lambda e, pid=program.id: toggle_program(
                        pid,
                        bool(e.control.value),
                    ),
                ),
                padding=ft.Padding.all(4),
            )
        )

    content = ft.Column(
        controls=[
            ft.Text("Choisissez un ou plusieurs programmes."),
            ft.Column(
                controls=program_controls,
                spacing=4,
            ),
            ft.Text(
                value=(
                    "Ordre de la séance : "
                    + " + ".join(
                        services.workout.get_program(pid).name
                        for pid in selected_ids
                    )
                    if selected_ids
                    else "Aucun programme sélectionné"
                ),
            ),
            ft.Row(
                controls=[
                    SystemButton(
                        content="Retour",
                        variant="secondary",
                        on_click=lambda e: page.navigate("/"),
                    ),
                    SystemButton(
                        content="Commencer la séance",
                        disabled=not selected_ids,
                        on_click=start_session,
                    ),
                ],
                wrap=True,
            ),
        ],
        spacing=12,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=SystemWindow(
            title="CHOIX DE LA SÉANCE",
            content=content,
        ),
        show_navigation=False,
    )
