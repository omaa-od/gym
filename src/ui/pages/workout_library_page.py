import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme


SELECTED_SCALE = 0.96
DEFAULT_SCALE = 1.0
ANIMATION_DURATION = 120


@ft.component
def WorkoutLibraryPage():
    page = ft.context.page

    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None:
        raise RuntimeError(
            "Le contexte AppState n'est pas disponible."
        )

    if services is None:
        raise RuntimeError(
            "Le contexte AppServices n'est pas disponible."
        )

    workout = state.current_workout

    if workout is None:
        return page_content_shell(
            route=ft.use_view_path(),
            content=SystemWindow(
                title="Bibliothèque",
                content=ft.Column(
                    controls=[
                        ft.Text(
                            value="Aucune séance active.",
                            color=app_theme.colors.warning,
                        ),
                        SystemButton(
                            content="Retour",
                            on_click=lambda e: page.navigate(
                                "/home"
                            ),
                        ),
                    ],
                ),
            ),
            show_navigation=False,
            can_pop=True,
        )

    exercises = services.catalog.list_exercises()

    selected_ids, set_selected_ids = ft.use_state(
        set()
    )

    search_query, set_search_query = ft.use_state("")

    def toggle_exercise(exercise_id: int):
        def handler(e):
            current = set(selected_ids)

            if exercise_id in current:
                current.remove(exercise_id)
            else:
                current.add(exercise_id)

            set_selected_ids(current)

        return handler

    def on_search_change(e):
        set_search_query(
            (e.control.value or "").strip()
        )

    def add_selected(e):
        if not selected_ids:
            state.status_message = (
                "Sélectionnez au moins un exercice."
            )
            return

        services.workout.add_manual_exercises(
            state,
            tuple(
                exercise_id
                for exercise_id in (
                    exercise.id
                    for exercise in exercises
                    if exercise.id in selected_ids
                )
            ),
        )

        page.navigate("/home/workout/active")

    def clear_selection(e):
        set_selected_ids(set())

    query = search_query.casefold()

    filtered_exercises = tuple(
        exercise
        for exercise in exercises
        if not query
        or query in exercise.name.casefold()
    )

    cards = []

    for exercise in filtered_exercises:
        checked = exercise.id in selected_ids

        border = ft.Border.all(
            width=2 if checked else 1,
            color=(
                app_theme.colors.primary
                if checked
                else app_theme.colors.text_muted
            ),
        )

        cards.append(
            ft.Container(
                key=f"workout-library-{exercise.id}",
                padding=app_theme.dimensions.spacing_md,
                border=border,
                border_radius=12,
                bgcolor=app_theme.colors.surface,
                scale=(
                    SELECTED_SCALE
                    if checked
                    else DEFAULT_SCALE
                ),
                animate_scale=ft.Animation(
                    duration=ANIMATION_DURATION,
                    curve=ft.AnimationCurve.EASE_OUT,
                ),
                ink=True,
                ink_color=app_theme.colors.surface_elevated,
                on_click=toggle_exercise(exercise.id),
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(
                                    value=exercise.name,
                                    size=app_theme.typography.title_size,
                                    weight=ft.FontWeight.BOLD,
                                    color=app_theme.colors.text_primary,
                                ),
                                ft.Container(
                                    expand=True,
                                ),
                                ft.Text(
                                    value=(
                                        "✓"
                                        if checked
                                        else ""
                                    ),
                                    color=app_theme.colors.primary,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ],
                        ),
                        ft.Text(
                            value=exercise.muscle,
                            color=app_theme.colors.text_secondary,
                        ),
                        ft.Text(
                            value=(
                                f"{exercise.rep_range[0]}"
                                f"-"
                                f"{exercise.rep_range[1]} reps"
                            ),
                            size=app_theme.typography.small_size,
                            color=app_theme.colors.text_muted,
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            )
        )

    selected_count = len(selected_ids)

    summary = SystemWindow(
        title="Sélection",
        content=ft.Column(
            controls=[
                ft.Text(
                    value=(
                        "Aucun exercice sélectionné."
                        if selected_count == 0
                        else (
                            f"{selected_count} exercice(s) "
                            "sélectionné(s)."
                        )
                    ),
                    color=app_theme.colors.text_primary,
                ),
                SystemButton(
                    content="Ajouter à la séance",
                    on_click=add_selected,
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

    search = ft.SearchBar(
        value=search_query,
        autofocus=True,
        bar_hint_text="Rechercher un exercice...",
        view_hint_text="Rechercher un exercice...",
        on_change=on_search_change,
        full_screen=False,
    )

    main_content = ft.Column(
        controls=[
            ft.Text(
                value="Ajouter des exercices",
                size=app_theme.typography.title_size,
                weight=app_theme.typography.title_weight,
                color=app_theme.colors.text_primary,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                value=(
                    "Recherchez par nom puis sélectionnez "
                    "un ou plusieurs exercices."
                ),
                color=app_theme.colors.text_secondary,
                text_align=ft.TextAlign.CENTER,
            ),
            search,
            summary,
            ft.Text(
                value=(
                    f"{len(filtered_exercises)} résultat(s)"
                    if query
                    else f"{len(exercises)} exercice(s)"
                ),
                size=app_theme.typography.small_size,
                color=app_theme.colors.text_muted,
            ),
            ft.ListView(
                controls=cards,
                spacing=app_theme.dimensions.spacing_md,
                expand=True,
                auto_scroll=False,
            ),
        ],
        spacing=app_theme.dimensions.spacing_md,
        expand=True,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=SystemWindow(
            title="Bibliothèque",
            content=main_content,
        ),
        show_navigation=False,
        can_pop=True,
    )
