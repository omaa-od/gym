"""Page bibliothèque permettant d'ajouter des exercices à la séance."""

from __future__ import annotations

import flet as ft

from app.contexts import AppStateContext, ServicesContext

from ui.components.system.swipe_navigator import SwipeNavigator
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme


@ft.component
def WorkoutLibraryPage():
    """Bibliothèque des exercices disponibles pour la séance courante."""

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
                            on_click=lambda e: page.navigate("/home"),
                        ),
                    ],
                ),
            ),
            show_navigation=False,
            can_pop=True,
        )

    exercises = services.catalog.list_exercises()

    selected_ids, set_selected_ids = ft.use_state(set())
    search_query, set_search_query = ft.use_state("")

    def toggle_exercise(exercise_id: int):
        """Bascule la sélection d'un exercice."""

        def handler(e):
            current = set(selected_ids)

            if exercise_id in current:
                current.remove(exercise_id)
            else:
                current.add(exercise_id)

            set_selected_ids(current)

        return handler

    def on_search_change(e):
        """Met à jour le filtre de recherche."""

        set_search_query(
            (e.control.value or "").strip()
        )

    def add_selected(e):
        """Ajoute les exercices sélectionnés à la séance."""

        if not selected_ids:
            state.status_message = (
                "Sélectionnez au moins un exercice."
            )
            return

        exercise_ids = tuple(
            exercise.id
            for exercise in exercises
            if exercise.id in selected_ids
        )

        services.workout.add_manual_exercises(
            state,
            exercise_ids,
        )

        page.navigate("/home/workout/active")

    def clear_selection(e):
        """Supprime toute la sélection."""

        set_selected_ids(set())

    query = search_query.casefold()

    filtered_exercises = tuple(
        exercise
        for exercise in exercises
        if (
            not query
            or query in exercise.name.casefold()
            or query in exercise.muscle.casefold()
        )
    )

    selected_count = len(selected_ids)

    # ------------------------------------------------------------------
    # Liste des exercices
    # ------------------------------------------------------------------

    exercise_tiles: list[ft.Control] = []

    for exercise in filtered_exercises:
        checked = exercise.id in selected_ids

        exercise_tiles.append(
            ft.Card(
                key=f"workout-library-{exercise.id}",
                margin=0,
                elevation=0,
                bgcolor=(
                    app_theme.colors.surface_elevated
                    if checked
                    else app_theme.colors.surface
                ),
                shape=ft.RoundedRectangleBorder(
                    radius=12,
                    side=ft.BorderSide(
                        width=1,
                        color=(
                            app_theme.colors.primary
                            if checked
                            else app_theme.colors.text_muted
                        ),
                    ),
                ),
                content=ft.ListTile(
                    dense=False,
                    selected=checked,
                    selected_tile_color=(
                        app_theme.colors.surface_elevated
                    ),
                    toggle_inputs=True,
                    on_click=toggle_exercise(exercise.id),

                    leading=ft.Checkbox(
                        value=checked,
                        active_color=app_theme.colors.primary,
                    ),

                    title=ft.Text(
                        value=exercise.name,
                        size=app_theme.typography.title_size,
                        weight=app_theme.typography.title_weight,
                        color=app_theme.colors.text_primary,
                        max_lines=1,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),

                    subtitle=ft.Text(
                        value=(
                            f"{exercise.muscle} · "
                            f"{exercise.rep_range[0]}–"
                            f"{exercise.rep_range[1]} reps"
                        ),
                        size=app_theme.typography.small_size,
                        color=app_theme.colors.text_secondary,
                    ),

                    content_padding=ft.Padding.symmetric(
                        horizontal=app_theme.dimensions.spacing_md,
                        vertical=app_theme.dimensions.spacing_sm,
                    ),
                ),
            )
        )

    # ------------------------------------------------------------------
    # État vide
    # ------------------------------------------------------------------

    if not exercise_tiles:
        exercise_tiles.append(
            ft.Container(
                padding=app_theme.dimensions.spacing_lg,
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=app_theme.dimensions.spacing_sm,
                    controls=[
                        ft.Icon(
                            icon=ft.Icons.SEARCH_OFF,
                            size=32,
                            color=app_theme.colors.text_muted,
                        ),
                        ft.Text(
                            value="Aucun exercice trouvé.",
                            color=app_theme.colors.text_secondary,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                ),
            )
        )

    exercise_list = ft.ListView(
        controls=exercise_tiles,
        spacing=app_theme.dimensions.spacing_sm,
        padding=ft.Padding.only(
            top=app_theme.dimensions.spacing_xs,
            bottom=app_theme.dimensions.spacing_md,
        ),
        expand=True,
        auto_scroll=False,
    )

    # ------------------------------------------------------------------
    # Barre de sélection
    # ------------------------------------------------------------------

    if selected_count == 0:
        selection_label = "Aucun exercice sélectionné"
    elif selected_count == 1:
        selection_label = "1 exercice sélectionné"
    else:
        selection_label = (
            f"{selected_count} exercices sélectionnés"
        )

    selection_bar = ft.Card(
        margin=0,
        elevation=2,
        bgcolor=app_theme.colors.surface_elevated,
        shape=ft.RoundedRectangleBorder(
            radius=12,
        ),
        content=ft.Container(
            padding=app_theme.dimensions.spacing_md,
            content=ft.Row(
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=app_theme.dimensions.spacing_md,
                controls=[
                    ft.Text(
                        value=selection_label,
                        color=app_theme.colors.text_primary,
                        weight=ft.FontWeight.BOLD,
                        expand=True,
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CLEAR,
                        tooltip="Effacer la sélection",
                        disabled=selected_count == 0,
                        on_click=clear_selection,
                        icon_color=app_theme.colors.text_secondary,
                    ),
                    ft.FilledButton(
                        content=(
                            "Ajouter"
                            if selected_count == 0
                            else f"Ajouter ({selected_count})"
                        ),
                        disabled=selected_count == 0,
                        on_click=add_selected,
                    ),
                ],
            ),
        ),
    )

    # ------------------------------------------------------------------
    # Recherche
    # ------------------------------------------------------------------

    search = ft.SearchBar(
        value=search_query,
        autofocus=False,
        bar_hint_text="Rechercher un exercice...",
        view_hint_text="Rechercher un exercice...",
        full_screen=False,
        on_change=on_search_change,
        bar_leading=ft.Icon(
            icon=ft.Icons.SEARCH,
            color=app_theme.colors.text_secondary,
        ),
    )

    # ------------------------------------------------------------------
    # Compteur de résultats
    # ------------------------------------------------------------------

    result_count = ft.Text(
        value=(
            f"{len(filtered_exercises)} résultat(s)"
            if query
            else f"{len(exercises)} exercice(s)"
        ),
        size=app_theme.typography.small_size,
        color=app_theme.colors.text_muted,
    )

    # ------------------------------------------------------------------
    # Contenu principal
    # ------------------------------------------------------------------

    main_content = ft.Column(
        controls=[
            ft.Column(
                spacing=app_theme.dimensions.spacing_xs,
                controls=[
                    ft.Text(
                        value="Ajouter des exercices",
                        size=app_theme.typography.title_size,
                        weight=app_theme.typography.title_weight,
                        color=app_theme.colors.text_primary,
                    ),
                    ft.Text(
                        value=(
                            "Sélectionnez un ou plusieurs exercices "
                            "à ajouter à votre séance."
                        ),
                        color=app_theme.colors.text_secondary,
                    ),
                ],
            ),
            search,
            result_count,
            exercise_list,
            selection_bar,
        ],
        spacing=app_theme.dimensions.spacing_md,
        expand=True,
    )

    def go_active():
        page.navigate("/home/workout/active")





    content = SwipeNavigator(
        SystemWindow(
            title="Bibliothèque",
            content=main_content,
        ),
        on_swipe_left=go_active,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
        can_pop=True,
    )
