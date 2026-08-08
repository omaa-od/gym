"""Page de saisie d'un exercice de séance."""

from __future__ import annotations

import flet as ft

from app.contexts import AppStateContext
from app.workout_flow import add_set_to_current_workout
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.components.workout.progression_badge import ProgressionBadge
from ui.components.workout.rest_timer import RestCountdown
from ui.components.workout.set_card import SetCard
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme
from core.progression import should_increase_load

@ft.component
def WorkoutExercisePage():
    page = ft.context.page
    state = ft.use_context(AppStateContext)

    if state is None:
        raise RuntimeError("Le contexte AppState n'est pas disponible.")

    params = ft.use_route_params()
    session_run_id = params.get("exercise_id", "")
    

    workout = state.current_workout
    if workout is None:
        return page_content_shell(
            route=ft.use_view_path(),
            content=SystemWindow(
                title="Exercice",
                content=ft.Column(
                    controls=[
                        ft.Text(
                            value="Aucune séance active.",
                            color=app_theme.colors.warning,
                        ),
                        SystemButton(
                            content="Retour à la sélection",
                            on_click=lambda e: page.navigate("/home/workout/select"),
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            ),
            show_navigation=False,
            can_pop=True,
        )

    run = workout.run_by_id(session_run_id)

    if run is None:
        return page_content_shell(
            route=ft.use_view_path(),
            content=SystemWindow(
                title="Exercice inconnu",
                content=ft.Column(
                    controls=[
                        ft.Text(
                            value=f"Identifiant de séance introuvable : {session_run_id}",
                            color=app_theme.colors.danger,
                        ),
                        SystemButton(
                            content="Retour à la séance",
                            on_click=lambda e: page.navigate("/home/workout/active"),
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            ),
            show_navigation=False,
            can_pop=True,
        )

    reps_default = run.rep_max if run.rep_max else run.rep_min

    last_set = workout.last_set_for_run(run.session_run_id)
    initial_weight = last_set.weight if last_set else run.base_weight

    current_weight_text, set_current_weight_text = ft.use_state(
        str(initial_weight)
    )

    current_reps, set_current_reps = ft.use_state(reps_default)
    current_rir, set_current_rir = ft.use_state(0)
    partials, set_partials = ft.use_state(0)
    eccentrics, set_eccentrics = ft.use_state(0)
    unilateral, set_unilateral = ft.use_state(run.sides == 2)
    grip, set_grip = ft.use_state("Neutre" if run.select_grip else "Normal")
    side, set_side = ft.use_state("both")
    rest_token, set_rest_token = ft.use_state(0)
    rest_visible, set_rest_visible = ft.use_state(False)
    error_message, set_error_message = ft.use_state("")

    # La prise n'est préremplie en mode non sélectionné que lorsque l'exercice
    # propose réellement plusieurs prises.

    def reset_form_to_last_weight():
        last = workout.last_set_for_run(run.session_run_id)
        base = last.weight if last else run.base_weight

        set_current_weight_text(str(base))
        set_current_reps(run.rep_max if run.rep_max else run.rep_min)
        set_current_rir(0)
        set_partials(0)
        set_eccentrics(0)

    def _safe_int(value: str | None, fallback: int) -> int:
        try:
            if value is None or str(value).strip() == "":
                return fallback
            return int(float(value))
        except (TypeError, ValueError):
            return fallback

    def _safe_float(value: str | None, fallback: float) -> float:
        try:
            if value is None or str(value).strip() == "":
                return fallback
            return float(value)
        except (TypeError, ValueError):
            return fallback
        
    def _safe_weight(value: str | None, fallback: float) -> float:
        try:
            if value is None or value.strip() == "":
                return fallback

            return float(value.replace(",", "."))

        except (TypeError, ValueError):
            return fallback
        

    def progression_status(weight: float, reps: int) -> tuple[str, str]:
        if should_increase_load :
            return "Augmenter la prochaine séance", "success"
        if reps < run.rep_min:
            return "Charge trop élevée", "danger"
        return "Maintenir la charge", "warning"


        # if reps >= run.rep_max:
        #     return "Augmenter la prochaine séance", "success"
        # if reps >= run.rep_min:
        #     return "Maintenir la charge", "warning"
        # return "Charge trop élevée", "danger"

    def add_set(_: ft.ControlEvent | None = None):
        nonlocal workout
        weight = _safe_weight(current_weight_text, 0)

        if weight <= 0:
            set_error_message("La charge doit être positive.")
            return
        if current_reps <= 0:
            set_error_message("Les répétitions doivent être supérieures à 0.")
            return

        if unilateral and side == "both":
            set_error_message("Choisissez la droite ou la gauche pour l'unilatéral.")
            return

        add_set_to_current_workout(
            state,
            session_run_id=run.session_run_id,
            exercise_id=run.exercise_id,
            weight=weight,
            reps=int(current_reps),
            rir=float(current_rir),
            partials=partials,
            eccentrics=eccentrics,
            execution_side=execution_side if unilateral else "both",
            grip=grip,
        )
        workout = state.current_workout
        state.status_message = f"Série enregistrée pour {run.exercise_name}."
        set_error_message("")
        reset_form_to_last_weight()
        set_rest_visible(True)
        # Le key force le remontage du compteur de repos afin de redémarrer.
        set_rest_token(rest_token + 1)

    def finish_exercise(_: ft.ControlEvent | None = None):
        workout.complete_run(run.session_run_id)
        state.current_workout = workout
        page.navigate("/home/workout/active")
    print("A")
    run_sets = workout.sets_for_run(run.session_run_id)
    print ("B")
    badge_text, badge_kind = progression_status(
        _safe_weight(current_weight_text, run.base_weight),
        current_reps,
    )
    print ("C")
    set_cards = [
        SetCard(
            number=index + 1,
            weight=record.weight,
            reps=record.reps,
            rir=record.rir,
            partials=record.partials,
            eccentrics=record.eccentrics,
            side=record.side,
            grip=record.grip,
        )
        for index, record in enumerate(run_sets)
    ]
    print ("D")
    form_controls = [
        ft.Text(
            value=run.exercise_name,
            size=app_theme.typography.title_size,
            weight=app_theme.typography.title_weight,
            color=app_theme.colors.text_primary,
        ),
        ft.Text(
            value=run.muscle,
            color=app_theme.colors.text_secondary,
        ),
        ft.Row(
            controls=[
                ft.Text(value=f"{run.target_sets} séries"),
                ft.Text(value=f"{run.rep_min}-{run.rep_max} reps"),
                ft.Text(value=f"{run.rest_seconds} s repos"),
            ],
            wrap=True,
            spacing=app_theme.dimensions.spacing_sm,
        ),
    ]

    if run.comment:
        form_controls.append(
            ft.Text(
                value=f"Commentaire : {run.comment}",
                size=app_theme.typography.small_size,
                color=app_theme.colors.warning,
            )
        )
    print("E")


    
    form_controls.extend(
        [
            ft.TextField(
                label="Charge (kg)",
                value=current_weight_text,
                keyboard_type=ft.KeyboardType.TEXT,
                on_change=lambda e: set_current_weight_text(
                    e.control.value.replace(",", ".")
                ),
            ),
            ft.TextField(
                label="Répétitions",
                value=str(current_reps),
                keyboard_type=ft.KeyboardType.NUMBER,
                on_change=lambda e: set_current_reps(_safe_int(e.control.value, current_reps)),
            ),
            ft.TextField(
                label="RIR",
                value=str(current_rir),
                keyboard_type=ft.KeyboardType.NUMBER,
                on_change=lambda e: set_current_rir(_safe_float(e.control.value, current_rir)),
            ),
            ft.TextField(
                label="Partials",
                value=str(partials),
                keyboard_type=ft.KeyboardType.NUMBER,
                on_change=lambda e: set_partials(
                    _safe_int(e.control.value, partials)
                ),
            ),
            ft.TextField(
                label="Eccentrics",
                value=str(eccentrics),
                keyboard_type=ft.KeyboardType.NUMBER,
                on_change=lambda e: set_eccentrics(
                    _safe_int(e.control.value, eccentrics)
                ),
            ),
        ]
    )
    print("F")
    if run.select_grip:
        form_controls.append(
            ft.Dropdown(
                label="Prise",
                value=grip,
                options=[
                    ft.DropdownOption("Supination"),
                    ft.DropdownOption("Neutre"),
                    ft.DropdownOption("Pronation"),
                ],
                on_change=lambda e: set_grip(e.control.value or "Normal"),
            )
        )

    if run.sides == 2:
        form_controls.extend(
            [
                ft.Switch(
                    label="Saisie unilatérale",
                    value=unilateral,
                    on_change=lambda e: set_unilateral(bool(e.control.value)),
                ),
                ft.Dropdown(
                    label="Côté",
                    value=side,
                    options=[
                        ft.DropdownOption("both", text="Bilatéral"),
                        ft.DropdownOption("r", text="Droite"),
                        ft.DropdownOption("l", text="Gauche"),
                    ],
                    on_change=lambda e: set_side(e.control.value or "both"),
                ),
            ]
        )

    form_controls.append(
        ft.Row(
            controls=[
                SystemButton(
                    content="Ajouter la série",
                    on_click=add_set,
                ),
                SystemButton(
                    content="Terminer l'exercice",
                    variant="secondary",
                    on_click=finish_exercise,
                ),
            ],
            wrap=True,
            spacing=app_theme.dimensions.spacing_md,
        )
    )

    if error_message:
        form_controls.append(
            ft.Text(
                value=error_message,
                color=app_theme.colors.danger,
            )
        )

    if rest_visible:
        form_controls.append(
            SystemWindow(
                title="Repos",
                content=ft.Column(
                    controls=[
                        # RestCountdown(
                        #     seconds=run.rest_seconds,
                        #     key=f"{run.session_run_id}:{rest_token}",
                        # ),
                        ft.Text(
                            value="Vous pouvez préparer la série suivante.",
                            size=app_theme.typography.small_size,
                            color=app_theme.colors.text_secondary,
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            )
        )

    if set_cards:
        form_controls.append(
            SystemWindow(
                title="Séries enregistrées",
                content=ft.Column(
                    controls=set_cards,
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            )
        )

    form_controls.append(
        ProgressionBadge(label=badge_text, kind=badge_kind)
    )

    left = SystemWindow(
        title="Détails de l'exercice",
        content=ft.Column(
            controls=[
                ft.Text(
                    value=f"Programme : {run.program_name}",
                    color=app_theme.colors.text_secondary,
                ),
                ft.Text(
                    value=f"Exercice #{run.exercise_id}",
                    color=app_theme.colors.text_muted,
                ),
                ft.Text(
                    value=(
                        "Mode bilatéral"
                        if not unilateral or run.sides == 1
                        else f"Mode unilatéral ({side})"
                    ),
                    color=app_theme.colors.text_primary,
                ),
                ft.Text(
                    value=f"Séries faites : {len(run_sets)}/{run.target_sets}",
                    color=app_theme.colors.primary,
                ),
                ft.Text(
                    value=f"Charge repère : {current_weight_text} kg",
                    color=app_theme.colors.text_secondary,
                ),
            ],
            spacing=app_theme.dimensions.spacing_sm,
        ),
    )

    right = SystemWindow(
        title="Saisie",
        content=ft.Column(
            controls=form_controls,
            spacing=app_theme.dimensions.spacing_md,
        ),
    )

    layout = ft.Column(
        controls=[
            ft.ResponsiveRow(
                columns=12,
                controls=[
                    ft.Container(
                        content=left,
                        col={
                            ft.ResponsiveRowBreakpoint.XS: 12,
                            ft.ResponsiveRowBreakpoint.LG: 4,
                        },
                    ),
                    ft.Container(
                        content=right,
                        col={
                            ft.ResponsiveRowBreakpoint.XS: 12,
                            ft.ResponsiveRowBreakpoint.LG: 8,
                        },
                    ),
                ],
                run_spacing=app_theme.dimensions.spacing_md,
            ),
            SystemButton(
                content="Retour à la séance",
                variant="secondary",
                on_click=lambda e: page.navigate("/home/workout/active"),
            ),
        ],
        spacing=app_theme.dimensions.spacing_md,
    )
    print("AVANT RETOUR PAGE")
    print(page.views)
    return page_content_shell(
        route=ft.use_view_path(),
        content=SystemWindow(
            title=run.exercise_name,
            content=layout,
        ),
        show_navigation=False,
        can_pop=True,
    )