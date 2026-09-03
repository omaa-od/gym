"""Page de séance active.

Elle présente les programmes sélectionnés et les exercices à ouvrir.
"""

from random import normalvariate
from flet import GestureDetector
import flet as ft

from ui.components.system.swipe_navigator import SwipeNavigator
from app.contexts import ServicesContext, AppStateContext
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme
from app.services.progression_service import ProgressionResult


@ft.component
def WorkoutActivePage():
    page = ft.context.page
    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None:
        raise RuntimeError("Le contexte AppState n'est pas disponible.")

    workout = state.current_workout

    def go_home_and_finish(e):
        services.workout.finish(state)
        page.navigate("/home")

    def go_home_and_cancel(e):
        services.workout.cancel(state)
        page.navigate("/home")

    if workout is None:
        empty = SystemWindow(
            title="Séance active",
            content=ft.Column(
                controls=[
                    ft.Text(
                        value="Aucune séance n'est ouverte.",
                        color=app_theme.colors.warning,
                    ),
                    SystemButton(
                        content="Aller à la sélection des programmes",
                        on_click=lambda e: page.navigate("/home/workout/select"),
                    ),
                ],
                spacing=app_theme.dimensions.spacing_sm,
            ),
        )

        return page_content_shell(
            route=ft.use_view_path(),
            content=empty,
            show_navigation=False,
            can_pop=True,
        )

    total_runs = len(workout.exercise_runs)
    done_runs = len(workout.completed_run_ids)

    summary_window = SystemWindow(
        title="Résumé de séance",
        content=ft.Column(
            controls=[
                ft.Text(
                    value=" + ".join(workout.selected_program_names),
                    color=app_theme.colors.text_primary,
                ),
                ft.Row(
                    controls=[
                        ft.Text(value=f"{done_runs}/{total_runs} exercices terminés"),
                        ft.Text(value=f"{workout.total_sets()} séries"),
                        ft.Text(value=f"{workout.total_volume():.0f} kg"),
                    ],
                    wrap=True,
                    spacing=app_theme.dimensions.spacing_md,
                ),
                # ft.Text(
                #     value=(
                #         "La navigation principale est masquée pendant la séance."
                #     ),
                #     size=app_theme.typography.small_size,
                #     color=app_theme.colors.text_muted,
                # ),
            ],
            spacing=app_theme.dimensions.spacing_sm,
        ),
    )







    sections = []
    for program_id, program_name in zip(
        workout.selected_program_ids,
        workout.selected_program_names,
    ):
        program_runs = workout.runs_for_program(program_id)
        run_cards = []

        for run in program_runs:
            progression = services.progression.get_progression(
                run.exercise_id,
                grip="normal",
                side="both",
                target_sets=run.target_sets,
            )
            last = workout.last_set_for_run(run.session_run_id)
            current_weight = f"{last.weight:g} kg" if last else f"{progression.working_weight:g} kg"
            status = "Terminé" if workout.is_completed(run.session_run_id) else "En cours"
            status_kind = "success" if workout.is_completed(run.session_run_id) else "warning"

            run_cards.append(
                SystemWindow(
                    title=run.exercise_name,
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                value=run.muscle,
                                color=app_theme.colors.text_secondary,
                            ),
                            ft.Row(
                                controls=[
                                    ft.Text(value=f"{run.target_sets} séries"),
                                    ft.Text(value=f"{run.rest_seconds} s repos"),
                                    ft.Text(value=f"{run.rep_min}-{run.rep_max} reps"),
                                ],
                                wrap=True,
                                spacing=app_theme.dimensions.spacing_sm,
                            ),
                            ft.Text(
                                value=f"Charge : {current_weight}",
                                color=app_theme.colors.primary,
                            ),
                            ft.Text(
                                value=f"Etat : {status}",
                                color=(
                                    app_theme.colors.success
                                    if status_kind == "success"
                                    else app_theme.colors.warning
                                ),
                            ),
                            SystemButton(
                                content="Ouvrir l'exercice",
                                on_click=lambda e, run_id=run.session_run_id: (
                                print(f"/home/workout/active/exercise/{run_id}"),
                                page.navigate(f"/home/workout/active/exercise/{run_id}")
                            )
                                
                            ),
                        ],
                        spacing=app_theme.dimensions.spacing_sm,
                    ),
                )
            )

        sections.append(
            
            ft.Column(
                controls=(
                    ft.Text(
                        value=program_name,
                        size=app_theme.typography.title_size,
                        weight=app_theme.typography.title_weight,
                        color=app_theme.colors.text_primary,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    *run_cards
                )

            )
            
            
            # SystemWindow(
            #     title=program_name,
            #     content=ft.Column(
            #         controls=run_cards,
            #         spacing=app_theme.dimensions.spacing_md,
            #     ),
            # )
        )



    # -----------------------------------------------------------------------
    # EXERCICES AJOUTÉS MANUELLEMENT
    # -----------------------------------------------------------------------

    manual_runs = tuple(
        run
        for run in workout.exercise_runs
        if run.program_id is None
    )

    if manual_runs:
        manual_cards = []

        for run in manual_runs:
            progression = services.progression.get_progression(
                run.exercise_id,
                grip="normal",
                side="both",
                target_sets=run.target_sets,
            )

            last = workout.last_set_for_run(run.session_run_id)

            current_weight = (
                f"{last.weight:g} kg"
                if last
                else f"{progression.working_weight:g} kg"
            )

            completed = workout.is_completed(run.session_run_id)

            manual_cards.append(
                SystemWindow(
                    title=run.exercise_name,
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                value=run.muscle,
                                color=app_theme.colors.text_secondary,
                            ),
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        value=f"{run.target_sets} séries"
                                    ),
                                    ft.Text(
                                        value=f"{run.rest_seconds} s repos"
                                    ),
                                    ft.Text(
                                        value=f"{run.rep_min}-{run.rep_max} reps"
                                    ),
                                ],
                                wrap=True,
                                spacing=app_theme.dimensions.spacing_sm,
                            ),
                            ft.Text(
                                value=f"Charge : {current_weight}",
                                color=app_theme.colors.primary,
                            ),
                            ft.Text(
                                value=(
                                    "Etat : Terminé"
                                    if completed
                                    else "Etat : En cours"
                                ),
                                color=(
                                    app_theme.colors.success
                                    if completed
                                    else app_theme.colors.warning
                                ),
                            ),
                            SystemButton(
                                content="Ouvrir l'exercice",
                                on_click=lambda e, run_id=run.session_run_id:
                                    page.navigate(
                                        f"/home/workout/active/exercise/{run_id}"
                                    ),
                            ),
                        ],
                        spacing=app_theme.dimensions.spacing_sm,
                    ),
                )
            )

        sections.append(
            ft.Column(
                controls=[
                    ft.Text(
                        value="Exercices ajoutés manuellement",
                        size=app_theme.typography.title_size,
                        weight=app_theme.typography.title_weight,
                        color=app_theme.colors.text_primary,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    *manual_cards,
                ],
                spacing=app_theme.dimensions.spacing_md,
            )
        )


    main_content = ft.Column(
        controls=[
            # ft.Text(
            #     value="Séance active",
            #     size=app_theme.typography.title_size,
            #     weight=app_theme.typography.title_weight,
            #     color=app_theme.colors.text_primary,
            #     text_align=ft.TextAlign.CENTER,
            # ),
            summary_window,
            *sections,
            ft.Row(
                controls=[
                    SystemButton(
                        content="Terminer la séance",
                        on_click=go_home_and_finish,
                    ),
                    SystemButton(
                        content="Annuler sans garder",
                        variant="secondary",
                        on_click=go_home_and_cancel,
                    ),
                ],
                wrap=True,
                spacing=app_theme.dimensions.spacing_md,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
        ],
        spacing=app_theme.dimensions.spacing_md,
    )






    def go_right():
        page.navigate("/home")


    def go_left():
        page.navigate("/home/library/workout")


    # def go_down():
    #     page.navigate("/home/history")


    # def go_up():
    #     page.navigate("/home/library")



    content = SwipeNavigator(
            main_content,
            on_swipe_left=go_right,
            on_swipe_right=go_left,
        )



    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
        can_pop=True,
    )
