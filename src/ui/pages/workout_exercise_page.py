"""Vue de saisie d'un exercice pendant une séance."""

import asyncio

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.components.workout.progression_badge import ProgressionBadge
from ui.components.workout.rest_timer import RestTimer
from ui.components.workout.set_card import SetCard
from ui.components.workout.weight_selector import WeightSelector
from ui.pages.shared import page_content_shell


@ft.component
def WorkoutExercisePage():
    page = ft.context.page
    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)
    params = ft.use_route_params()

    if state is None or services is None or services.workout is None:
        raise RuntimeError("Le contexte de séance n'est pas disponible.")

    workout_id = state.active_workout_id
    try:
        exercise_id = int(params.get("exercise_id", "0"))
    except ValueError:
        exercise_id = 0

    if workout_id is None or exercise_id not in services.workout.exercises:
        return page_content_shell(
            route=ft.use_view_path(),
            content=SystemWindow(
                title="EXERCICE",
                content=ft.Text("Exercice introuvable."),
            ),
            show_navigation=False,
        )

    exercise = services.workout.get_exercise(exercise_id)
    program_data = services.workout.get_program_exercise_data(
        workout_id,
        exercise_id,
    )

    if program_data is None:
        return page_content_shell(
            route=ft.use_view_path(),
            content=SystemWindow(
                title="EXERCICE",
                content=ft.Text("Aucune prescription trouvée."),
            ),
            show_navigation=False,
        )

    program, prescription = program_data
    target_sets = prescription.sets
    min_rep, top_rep = exercise.rep_range

    unilateral, set_unilateral = ft.use_state(state.active_unilateral)
    grip, set_grip = ft.use_state(state.active_grip)
    rest_active, set_rest_active = ft.use_state(False)
    rest_remaining, set_rest_remaining = ft.use_state(0)
    rest_total, set_rest_total = ft.use_state(0)

    recommended = services.workout.get_recommended_weight(
        exercise_id=exercise_id,
        grip=grip,
        side="both",
    )
    recommended_left = services.workout.get_recommended_weight(
        exercise_id=exercise_id,
        grip=grip,
        side="l",
    )
    recommended_right = services.workout.get_recommended_weight(
        exercise_id=exercise_id,
        grip=grip,
        side="r",
    )

    weight_selector = WeightSelector(value=recommended, step=2.5)
    weight_selector_left = WeightSelector(value=recommended_left, step=2.5)
    weight_selector_right = WeightSelector(value=recommended_right, step=2.5)

    reps_field = ft.TextField(label="Répétitions", value=str(min_rep), width=160)
    rir_field = ft.TextField(label="RIR", value="2", width=160)
    reps_left_field = ft.TextField(label="Reps gauche", value=str(min_rep), width=160)
    rir_left_field = ft.TextField(label="RIR gauche", value="2", width=160)
    reps_right_field = ft.TextField(label="Reps droite", value=str(min_rep), width=160)
    rir_right_field = ft.TextField(label="RIR droite", value="2", width=160)

    def on_unilateral_change(e):
        value = bool(e.control.value)
        state.active_unilateral = value
        set_unilateral(value)

    def on_grip_change(e):
        value = e.control.selected[0] if e.control.selected else "Normal"
        state.active_grip = value
        set_grip(value)

    def start_rest(seconds: int):
        if seconds <= 0:
            return

        set_rest_total(seconds)
        set_rest_remaining(seconds)
        set_rest_active(True)

        async def countdown():
            remaining = seconds
            while remaining > 0:
                set_rest_remaining(remaining)
                await asyncio.sleep(1)
                remaining -= 1

            set_rest_remaining(0)
            set_rest_active(False)

        page.run_task(countdown)

    def parse_float(value: str, label: str) -> float:
        try:
            return float(value.replace(",", "."))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Valeur invalide pour {label}.") from exc

    def parse_int(value: str, label: str) -> int:
        try:
            return int(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Valeur invalide pour {label}.") from exc

    def add_series(e):
        try:
            if unilateral:
                left_reps = parse_int(reps_left_field.value, "les répétitions gauche")
                right_reps = parse_int(reps_right_field.value, "les répétitions droite")
                left_rir = parse_float(rir_left_field.value, "le RIR gauche")
                right_rir = parse_float(rir_right_field.value, "le RIR droite")

                if left_reps <= 0 or right_reps <= 0:
                    raise ValueError("Les répétitions doivent être supérieures à 0.")

                services.workout.add_set(
                    workout_id=workout_id,
                    exercise_id=exercise_id,
                    weight=weight_selector_left.value,
                    reps=left_reps,
                    rir=left_rir,
                    side="l",
                    grip=grip,
                )
                services.workout.add_set(
                    workout_id=workout_id,
                    exercise_id=exercise_id,
                    weight=weight_selector_right.value,
                    reps=right_reps,
                    rir=right_rir,
                    side="r",
                    grip=grip,
                )
            else:
                reps = parse_int(reps_field.value, "les répétitions")
                rir = parse_float(rir_field.value, "le RIR")

                if reps <= 0:
                    raise ValueError("Les répétitions doivent être supérieures à 0.")

                services.workout.add_set(
                    workout_id=workout_id,
                    exercise_id=exercise_id,
                    weight=weight_selector.value,
                    reps=reps,
                    rir=rir,
                    side="both",
                    grip=grip,
                )

            state.completed_exercise_ids = tuple(
                sorted(set(state.completed_exercise_ids) | {exercise_id})
            )
            state.status_message = "Série enregistrée."

            start_rest(
                services.workout.get_rest_seconds(
                    exercise_id,
                    workout_id,
                )
            )

        except ValueError as exc:
            page.show_dialog(ft.SnackBar(content=ft.Text(str(exc))))

    if exercise.select_grip:
        grip_selector = ft.SegmentedButton(
            selected=[grip],
            allow_multiple_selection=False,
            segments=[
                ft.Segment(value="Supination", label=ft.Text("Supination")),
                ft.Segment(value="Neutre", label=ft.Text("Neutre")),
                ft.Segment(value="Pronation", label=ft.Text("Pronation")),
            ],
            on_change=on_grip_change,
        )
    else:
        grip_selector = ft.Container()

    if unilateral:
        input_area = ft.Column(
            controls=[
                ft.Text("Droite", weight=ft.FontWeight.BOLD),
                weight_selector_right,
                ft.Row(controls=[reps_right_field, rir_right_field], wrap=True),
                ft.Text("Gauche", weight=ft.FontWeight.BOLD),
                weight_selector_left,
                ft.Row(controls=[reps_left_field, rir_left_field], wrap=True),
            ],
            spacing=10,
        )
    else:
        input_area = ft.Column(
            controls=[
                weight_selector,
                ft.Row(controls=[reps_field, rir_field], wrap=True),
            ],
            spacing=10,
        )

    if unilateral:
        left_sets = services.workout.get_logged_sets(
            workout_id,
            exercise_id,
            grip=grip,
            side="l",
        )
        right_sets = services.workout.get_logged_sets(
            workout_id,
            exercise_id,
            grip=grip,
            side="r",
        )

        set_cards = [
            ft.Text("Droite", weight=ft.FontWeight.BOLD),
            *[
                SetCard(
                    number=index,
                    weight=item.weight,
                    reps=item.reps,
                    rir=item.rir,
                    side="r",
                )
                for index, item in enumerate(right_sets, start=1)
            ],
            ft.Text("Gauche", weight=ft.FontWeight.BOLD),
            *[
                SetCard(
                    number=index,
                    weight=item.weight,
                    reps=item.reps,
                    rir=item.rir,
                    side="l",
                )
                for index, item in enumerate(left_sets, start=1)
            ],
        ]

        right_progression = services.workout.get_progression_status(
            workout_id=workout_id,
            exercise_id=exercise_id,
            grip=grip,
            side="r",
            target_sets=target_sets,
        )
        left_progression = services.workout.get_progression_status(
            workout_id=workout_id,
            exercise_id=exercise_id,
            grip=grip,
            side="l",
            target_sets=target_sets,
        )

        progression_content = ft.Column(
            controls=[
                ft.Text("Droite", weight=ft.FontWeight.BOLD),
                ProgressionBadge(
                    title=right_progression["title"],
                    message=right_progression["message"],
                    kind=right_progression["kind"],
                ),
                ft.Text("Gauche", weight=ft.FontWeight.BOLD),
                ProgressionBadge(
                    title=left_progression["title"],
                    message=left_progression["message"],
                    kind=left_progression["kind"],
                ),
            ],
            spacing=8,
        )
    else:
        logged_sets = services.workout.get_logged_sets(
            workout_id,
            exercise_id,
            grip=grip,
            side="both",
        )

        set_cards = [
            SetCard(
                number=index,
                weight=item.weight,
                reps=item.reps,
                rir=item.rir,
                side="both",
            )
            for index, item in enumerate(logged_sets, start=1)
        ]

        progression = services.workout.get_progression_status(
            workout_id=workout_id,
            exercise_id=exercise_id,
            grip=grip,
            side="both",
            target_sets=target_sets,
        )

        progression_content = ProgressionBadge(
            title=progression["title"],
            message=progression["message"],
            kind=progression["kind"],
        )

    content = ft.Column(
        controls=[
            SystemWindow(
                title=exercise.name.upper(),
                content=ft.Column(
                    controls=[
                        ft.Text(
                            value=f"{exercise.muscle} · {min_rep}–{top_rep} reps",
                            color=ft.Colors.BLUE_200,
                        ),
                        ft.Text(
                            value=f"Programme : {program.name} · {target_sets} séries",
                        ),
                        ft.Text(
                            value=(
                                f"Repos : {prescription.rest[0]}–{prescription.rest[1]} s"
                                if isinstance(prescription.rest, tuple)
                                else f"Repos : {prescription.rest} s"
                            ),
                        ),
                        ft.Text(
                            value=prescription.comment or "",
                            visible=bool(prescription.comment),
                            italic=True,
                            color=ft.Colors.AMBER_200,
                        ),
                        grip_selector,
                        ft.Switch(
                            label="Unilatéral",
                            value=unilateral,
                            on_change=on_unilateral_change,
                        ),
                    ],
                    spacing=10,
                ),
            ),
            SystemWindow(
                title="CHARGE RECOMMANDÉE",
                content=input_area,
            ),
            SystemWindow(
                title="PROGRESSION",
                content=progression_content,
            ),
            RestTimer(
                active=rest_active,
                remaining=rest_remaining,
                total=rest_total,
            ),
            SystemWindow(
                title="SÉRIES ENREGISTRÉES",
                content=ft.Column(
                    controls=set_cards or [
                        ft.Text(
                            "Aucune série enregistrée pour cet exercice.",
                            color=ft.Colors.GREY_500,
                        )
                    ],
                    spacing=8,
                ),
            ),
            ft.Row(
                controls=[
                    SystemButton(
                        content="Retour à la séance",
                        variant="secondary",
                        on_click=lambda e: page.navigate("/workout/active"),
                    ),
                    SystemButton(
                        content="Enregistrer la série",
                        disabled=rest_active,
                        on_click=add_series,
                    ),
                ],
                wrap=True,
            ),
        ],
        spacing=12,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
    )
