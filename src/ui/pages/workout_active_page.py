"""Vue de séance active."""

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from app.state import LastWorkoutSummary
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.components.workout.exercise_card import ExerciseCard
from ui.pages.shared import page_content_shell


@ft.component
def WorkoutActivePage():
    page = ft.context.page
    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None or services is None or services.workout is None:
        raise RuntimeError("Le contexte de séance n'est pas disponible.")

    workout_id = state.active_workout_id
    if workout_id is None:
        return page_content_shell(
            route=ft.use_view_path(),
            content=SystemWindow(
                title="SÉANCE ACTIVE",
                content=ft.Column(
                    controls=[
                        ft.Text("Aucune séance active."),
                        SystemButton(
                            content="Choisir une séance",
                            on_click=lambda e: page.navigate("/workout/select"),
                        ),
                    ]
                ),
            ),
            show_navigation=False,
        )

    plan = services.workout.get_workout_plan(workout_id)

    def open_exercise(exercise_id: int):
        state.selected_exercise_id = exercise_id
        page.navigate(
            f"/workout/active/exercise/{exercise_id}"
        )

    def finish_session(e):
        summary = services.workout.finish_workout(workout_id)

        if summary is None:
            state.last_finished_summary = "Séance annulée : aucune série n'a été enregistrée."
            state.reset_workout()
            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text(state.last_finished_summary),
                )
            )
            page.navigate("/")
            return

        duration_minutes = summary["duration_seconds"] // 60
        state.last_workout = LastWorkoutSummary(
            program=summary["program"],
            date="À l'instant",
            duration=f"{duration_minutes} min",
            volume=f"{summary['volume']:.0f} kg",
            sets=summary["sets"],
        )
        state.last_finished_summary = (
            f"Séance terminée : {summary['sets']} séries, "
            f"{summary['volume']:.0f} kg de volume."
        )
        state.reset_workout()
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(state.last_finished_summary),
            )
        )
        page.navigate("/")

    grouped_controls: list[ft.Control] = []
    current_program_id = None

    for program, exercise_data, exercise in plan:
        if program.id != current_program_id:
            current_program_id = program.id
            grouped_controls.append(
                ft.Text(
                    value=program.name,
                    size=20,
                    weight=ft.FontWeight.BOLD,
                )
            )

        rest = exercise_data.rest
        rest_label = (
            f"{rest[0]}–{rest[1]} s"
            if isinstance(rest, tuple)
            else f"{rest} s"
        )

        grouped_controls.append(
            ft.GestureDetector(
                content=ExerciseCard(
                    title="EXERCICE",
                    exercise_name=exercise.name,
                    muscle=exercise.muscle,
                    prescription=(
                        f"{exercise_data.sets} séries · "
                        f"{exercise.rep_range[0]}–{exercise.rep_range[1]} reps · "
                        f"{rest_label} repos"
                    ),
                    comment=exercise_data.comment or "",
                    done=exercise.id in state.completed_exercise_ids,
                ),
                on_tap=lambda e, ex_id=exercise.id: open_exercise(ex_id),
            )
        )

    content = ft.Column(
        controls=[
            ft.Text(
                value=" + ".join(
                    services.workout.get_program(pid).name
                    for pid in state.selected_program_ids
                ),
                color=ft.Colors.CYAN_200,
            ),
            *grouped_controls,
            SystemWindow(
                title="FIN DE SÉANCE",
                content=SystemButton(
                    content="Terminer la séance",
                    variant="secondary",
                    on_click=finish_session,
                ),
            ),
        ],
        spacing=12,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
    )
