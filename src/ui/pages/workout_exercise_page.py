"""Page de saisie d'un exercice de séance."""

from __future__ import annotations

import flet as ft


from ui.components.system.swipe_navigator import SwipeNavigator
from app.contexts import ServicesContext, AppStateContext
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.components.workout.progression_badge import ProgressionBadge
from ui.components.workout.set_card import SetCard
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme


@ft.component
def WorkoutExercisePage():

    page = ft.context.page

    state = ft.use_context(AppStateContext)

    services = ft.use_context(ServicesContext)

    if state is None:

        raise RuntimeError("Le contexte AppState n'est pas disponible.")

    if services is None:

        raise RuntimeError(
            "Le contexte des services n'est pas disponible."
        )

    params = ft.use_route_params()

    session_run_id = params.get("exercise_id", "")

    workout = state.current_workout

    # ------------------------------------------------------------------
    # Aucun workout actif
    # ------------------------------------------------------------------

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
                            on_click=lambda e: page.navigate(
                                "/home/workout/select"
                            ),
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            ),
            show_navigation=False,
            can_pop=True,
        )

    # ------------------------------------------------------------------
    # Recherche de l'exercice dans la séance
    # ------------------------------------------------------------------

    run = workout.run_by_id(session_run_id)

    if run is None:

        return page_content_shell(
            route=ft.use_view_path(),
            content=SystemWindow(
                title="Exercice inconnu",
                content=ft.Column(
                    controls=[
                        ft.Text(
                            value=(
                                "Identifiant de séance introuvable : "
                                f"{session_run_id}"
                            ),
                            color=app_theme.colors.danger,
                        ),
                        SystemButton(
                            content="Retour à la séance",
                            on_click=lambda e: page.navigate(
                                "/home/workout/active"
                            ),
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            ),
            show_navigation=False,
            can_pop=True,
        )

    # ------------------------------------------------------------------
    # Etat local du formulaire
    # ------------------------------------------------------------------

    side, set_side = ft.use_state("both")

    last_set = workout.last_set_for_run(
        run.session_run_id
    )

    current_reps, set_current_reps = ft.use_state("")

    current_rir, set_current_rir = ft.use_state("")

    partials, set_partials = ft.use_state("")

    eccentrics, set_eccentrics = ft.use_state("")

    # Valeur utilisée par l'application.
    #
    # "normal" = prise imposée pour un exercice unilatéral
    # "supination", "neutral", "pronation" = prises bilatérales
    initial_grip = (
        "normal"
        if not run.select_grip
        else "neutral"
    )

    grip, set_grip = ft.use_state(initial_grip)

    # Mémorise la dernière prise choisie en bilatéral.
    #
    # Exemple :
    #   bilatéral + pronation
    #   -> last_bilateral_grip = "pronation"
    #
    # Puis :
    #   gauche -> grip = "normal"
    #
    # Puis :
    #   bilatéral -> grip = "pronation"
    last_bilateral_grip, set_last_bilateral_grip = ft.use_state(
        "neutral"
    )

    rest_visible, set_rest_visible = ft.use_state(False)

    error_message, set_error_message = ft.use_state("")


    progression = services.progression.get_progression(
        run.exercise_id,
        grip=grip,
        side=side,
        target_sets=run.target_sets,
    )

    initial_weight = (
        last_set.weight
        if last_set is not None
        else progression.working_weight
    )

    current_weight_text, set_current_weight_text = ft.use_state(
        str(initial_weight)
    )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _safe_int(
        value: str | None,
        fallback: int,
    ) -> int:

        try:

            if value is None or str(value).strip() == "":

                return fallback

            return int(float(value))

        except (TypeError, ValueError):

            return fallback

    def _safe_float(
        value: str | None,
        fallback: float,
    ) -> float:

        try:

            if value is None or str(value).strip() == "":

                return fallback

            return float(str(value).replace(",", "."))

        except (TypeError, ValueError):

            return fallback

    def _safe_weight(
        value: str | None,
        fallback: float,
    ) -> float:

        try:

            if value is None or str(value).strip() == "":

                return fallback

            return float(
                str(value).replace(",", ".")
            )

        except (TypeError, ValueError):

            return fallback

    def reset_form_to_last_weight():

        last = workout.last_set_for_run(
            run.session_run_id
        )

        base = (
            last.weight
            if last is not None
            else progression.working_weight
        )

        weight_text = str(base)

        set_current_weight_text(weight_text)

        set_weight_selection(
            ft.TextSelection(
                base_offset=0,
                extent_offset=len(weight_text),
            )
        )

        set_current_reps("")

        set_current_rir("")

        set_partials("")

        set_eccentrics("")

        set_weight_field_key(weight_field_key + 1)

    # ------------------------------------------------------------------
    # Enregistrement d'une série
    # ------------------------------------------------------------------

    def add_set(
        _: ft.ControlEvent | None = None,
    ):

        weight = _safe_weight(
            current_weight_text,
            0,
        )

        if weight < 0:

            set_error_message(
                "La charge doit être positive."
            )

            return

        reps = _safe_int(
            current_reps,
            0,
        )

        if reps <= 0:

            set_error_message(
                "Les répétitions doivent être supérieures à 0."
            )

            return

        rir = _safe_float(
            current_rir,
            0.0,
        )

        partials_value = _safe_int(
            partials,
            0,
        )

        eccentrics_value = _safe_int(
            eccentrics,
            0,
        )

        services.workout.add_set(
            state,
            session_run_id=run.session_run_id,
            exercise_id=run.exercise_id,
            weight=weight,
            reps=reps,
            rir=rir,
            partials=float(partials_value),
            eccentrics=float(eccentrics_value),
            grip=grip,
            side=side
        )

        set_error_message("")

        reset_form_to_last_weight()

        set_rest_visible(True)

    # ------------------------------------------------------------------
    # Navigation clavier entre les champs
    # ------------------------------------------------------------------

    async def focus_weight(
        _: ft.ControlEvent | None = None,
    ):

        await weight_field.focus()

    async def focus_reps(
        _: ft.ControlEvent | None = None,
    ):

        await reps_field.focus()

    async def focus_rir(
        _: ft.ControlEvent | None = None,
    ):

        await rir_field.focus()

    async def focus_partials(
        _: ft.ControlEvent | None = None,
    ):

        await partials_field.focus()

    async def focus_eccentrics(
        _: ft.ControlEvent | None = None,
    ):

        await eccentrics_field.focus()

    def submit_eccentrics(
        _: ft.ControlEvent | None = None,
    ):

        add_set()

    # ------------------------------------------------------------------
    # Fin de l'exercice
    # ------------------------------------------------------------------

    def finish_exercise(
        _: ft.ControlEvent | None = None,
    ):

        services.workout.complete_exercise(
            state,
            session_run_id=run.session_run_id,
        )

        page.navigate("/home/workout/active")

    # ------------------------------------------------------------------
    # Séries déjà enregistrées
    # ------------------------------------------------------------------

    run_sets = workout.sets_for_run(
        run.session_run_id
    )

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
    # ------------------------------------------------------------------
    # Badge de progression
    # ------------------------------------------------------------------

    if not progression.has_history:

        badge_text = "Pas encore d'historique"

        badge_kind = "warning"

    elif progression.increase_required:

        badge_text = "Augmenter à la prochaine séance"

        badge_kind = "success"

    else:

        badge_text = "Maintenir la charge"

        badge_kind = "warning"

    # ------------------------------------------------------------------
    # Champs du formulaire
    #
    # Les références permettent de déplacer le focus avec ENTER.
    # ------------------------------------------------------------------

    weight_selection, set_weight_selection = ft.use_state(
        ft.TextSelection(
            base_offset=0,
            extent_offset=len(str(initial_weight)),
        )
    )

    weight_field_key, set_weight_field_key = ft.use_state(0)

    def select_weight(e: ft.ControlEvent):

        value = e.control.value or ""

        set_weight_selection(
            ft.TextSelection(
                base_offset=0,
                extent_offset=len(value),
            )
        )

    weight_field = ft.TextField(
        key=str(weight_field_key),
        label="Charge (kg)",
        value=current_weight_text,
        selection=weight_selection,
        keyboard_type=ft.KeyboardType.NUMBER,
        autofocus=True,
        on_focus=select_weight,
        selection_color=app_theme.colors.selection,
        show_cursor=False,
        on_change=lambda e: (
            set_current_weight_text(
                e.control.value.replace(",", ".")
            ),
            set_weight_selection(None),
        ),
        on_submit=focus_reps,
    )

    reps_field = ft.TextField(
        label="Répétitions",
        value=current_reps,
        keyboard_type=ft.KeyboardType.NUMBER,
        on_change=lambda e: set_current_reps(
            e.control.value
        ),
        selection_color=app_theme.colors.selection,
        show_cursor=False,
        on_submit=focus_rir,
    )

    rir_field = ft.TextField(
        label="RIR",
        value=current_rir,
        keyboard_type=ft.KeyboardType.NUMBER,
        on_change=lambda e: set_current_rir(
            e.control.value
        ),
        selection_color=app_theme.colors.selection,
        show_cursor=False,
        on_submit=focus_partials,
    )

    partials_field = ft.TextField(
        label="Partials",
        value=partials,
        keyboard_type=ft.KeyboardType.NUMBER,
        on_change=lambda e: set_partials(
            e.control.value
        ),
        selection_color=app_theme.colors.selection,
        show_cursor=False,
        on_submit=focus_eccentrics,
    )

    eccentrics_field = ft.TextField(
        label="Eccentrics",
        value=eccentrics,
        keyboard_type=ft.KeyboardType.NUMBER,
        on_change=lambda e: set_eccentrics(
            e.control.value
        ),
        selection_color=app_theme.colors.selection,
        show_cursor=False,
        on_submit=submit_eccentrics,
    )

    # ------------------------------------------------------------------
    # Formulaire
    # ------------------------------------------------------------------

    # # ------------------------------------------------------------------
    # # Sélection du côté
    # # ------------------------------------------------------------------

    # side_controls = [
    #     ft.Text(
    #         value="Latéralité",
    #         color=app_theme.colors.text_secondary,
    #     ),
    #     ft.Row(
    #         controls=[
    #             SystemButton(
    #                 content="Bilatéral",
    #                 variant=(
    #                     "primary"
    #                     if side_mode == "both"
    #                     else "secondary"
    #                 ),
    #                 on_click=lambda e: set_side_mode("both"),
    #             ),
    #             SystemButton(
    #                 content="Unilatéral",
    #                 variant=(
    #                     "primary"
    #                     if side_mode == "unilateral"
    #                     else "secondary"
    #                 ),
    #                 on_click=lambda e: set_side_mode("unilateral"),
    #             ),
    #         ],
    #         wrap=True,
    #         spacing=app_theme.dimensions.spacing_sm,
    #     ),
    # ]

    # if side_mode == "unilateral":

    #     side_controls.append(
    #         ft.Row(
    #             controls=[
    #                 SystemButton(
    #                     content="Gauche",
    #                     variant=(
    #                         "primary"
    #                         if unilateral_side == "left"
    #                         else "secondary"
    #                     ),
    #                     on_click=lambda e: set_unilateral_side("left"),
    #                 ),
    #                 SystemButton(
    #                     content="Droite",
    #                     variant=(
    #                         "primary"
    #                         if unilateral_side == "right"
    #                         else "secondary"
    #                     ),
    #                     on_click=lambda e: set_unilateral_side("right"),
    #                 ),
    #             ],
    #             wrap=True,
    #             spacing=app_theme.dimensions.spacing_sm,
    #         )
    #     )

    # form_controls.extend(side_controls)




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
                ft.Text(
                    value=f"{run.target_sets} séries"
                ),
                ft.Text(
                    value=(
                        f"{run.rep_min}-"
                        f"{run.rep_max} reps"
                    )
                ),
                ft.Text(
                    value=(
                        f"{run.rest_seconds} s repos"
                    )
                ),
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

    # ------------------------------------------------------------------
    # Charge proposée par la progression
    # ------------------------------------------------------------------

    form_controls.append(
        ft.Text(
            value=(
                "Working weight : "
                f"{progression.working_weight:g} kg"
            ),
            color=app_theme.colors.primary,
        )
    )

    form_controls.extend(
        [
            weight_field,
            reps_field,
            rir_field,
            partials_field,
            eccentrics_field,
        ]
    )

    # ------------------------------------------------------------------
    # Sélection de la prise
    # ------------------------------------------------------------------

    side_labels = [
        "Bilatéral",
        "Gauche",
        "Droite",
    ]

    side_values = [
        "both",
        "l",
        "r",
    ]

    grip_labels = [
        "Supination",
        "Neutre",
        "Pronation",
    ]

    grip_values = [
        "supination",
        "neutral",
        "pronation",
    ]


    def on_side_change(e):
        new_side = side_values[e.control.selected_index]

        print("SIDE :", new_side)

        set_side(new_side)

        # --------------------------------------------------------------
        # Unilatéral
        # --------------------------------------------------------------
        #
        # La prise devient "normal".
        # MAIS on ne touche PAS à last_bilateral_grip.
        #
        # Donc si l'utilisateur était en pronation avant :
        #
        # last_bilateral_grip = "pronation"
        # grip = "normal"
        #
        if new_side != "both":

            set_grip("normal")

        # --------------------------------------------------------------
        # Retour au bilatéral
        # --------------------------------------------------------------
        #
        # On restaure la dernière prise bilatérale.
        #
        # Exemple :
        #   pronation -> gauche -> bilatéral
        #
        # donnera :
        #   pronation -> normal -> pronation
        #
        else:

            set_grip(last_bilateral_grip)


    form_controls.append(
        ft.CupertinoSlidingSegmentedButton(
            selected_index=side_values.index(side),
            controls=[
                ft.Text(label)
                for label in side_labels
            ],
            on_change=on_side_change,
        )
    )


    # ------------------------------------------------------------------
    # Sélection de la prise
    # ------------------------------------------------------------------

    if side == "both" and run.select_grip:

        def on_grip_change(e):

            new_grip = grip_values[
                e.control.selected_index
            ]

            print("GRIP :", new_grip)

            # Valeur actuellement utilisée
            set_grip(new_grip)

            # Mémorisation de la dernière prise bilatérale
            set_last_bilateral_grip(new_grip)


        form_controls.append(
            ft.CupertinoSlidingSegmentedButton(
                selected_index=grip_values.index(
                    last_bilateral_grip
                ),
                controls=[
                    ft.Text(label)
                    for label in grip_labels
                ],
                on_change=on_grip_change,
            )
        )


    # ------------------------------------------------------------------
    # Boutons
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # Message d'erreur
    # ------------------------------------------------------------------

    if error_message:

        form_controls.append(
            ft.Text(
                value=error_message,
                color=app_theme.colors.danger,
            )
        )

    # ------------------------------------------------------------------
    # Repos
    # ------------------------------------------------------------------

    if rest_visible:

        form_controls.append(
            SystemWindow(
                title="Repos",
                content=ft.Text(
                    value=(
                        "Vous pouvez préparer la série suivante."
                    ),
                    color=app_theme.colors.text_secondary,
                ),
            )
        )

    # ------------------------------------------------------------------
    # Séries enregistrées
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # Badge de progression
    # ------------------------------------------------------------------

    form_controls.append(
        ProgressionBadge(
            label=badge_text,
            kind=badge_kind,
        )
    )

    # ------------------------------------------------------------------
    # Colonne gauche : informations
    # ------------------------------------------------------------------

    left = SystemWindow(
        title=run.exercise_name,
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
                        "Séries faites : "
                        f"{len(run_sets)}/{run.target_sets}"
                    ),
                    color=app_theme.colors.primary,
                ),
                ft.Text(
                    value=(
                        "Working weight : "
                        f"{progression.working_weight:g} kg"
                    ),
                    color=app_theme.colors.text_secondary,
                ),
                ft.Text(
                    value=(
                        "Augmentation requise : "
                        f"{'oui' if progression.increase_required else 'non'}"
                    ),
                    color=app_theme.colors.text_secondary,
                ),
                ft.Text(
                    value=(
                        "Augmentation naturelle : "
                        f"{'oui' if progression.has_increased else 'non'}"
                    ),
                    color=app_theme.colors.text_secondary,
                ),
            ],
            spacing=app_theme.dimensions.spacing_sm,
        ),
    )

    # ------------------------------------------------------------------
    # Colonne droite : saisie
    # ------------------------------------------------------------------

    right = SystemWindow(
        title="Saisie",
        content=ft.Column(
            controls=form_controls,
            spacing=app_theme.dimensions.spacing_md,
        ),
    )

    # ------------------------------------------------------------------
    # Layout responsive
    # ------------------------------------------------------------------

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
                on_click=lambda e: page.navigate(
                    "/home/workout/active"
                ),
            ),
        ],
        spacing=app_theme.dimensions.spacing_md,
    )

    # ------------------------------------------------------------------
    # Page
    # ------------------------------------------------------------------
    
    def go_left():
        page.navigate("/home/history")


    def go_right():
        page.navigate("/home/statistics")




    content = SwipeNavigator (
        layout,
        on_swipe_left=go_right,
        on_swipe_right=go_left,
        )


    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
        can_pop=True,
    )