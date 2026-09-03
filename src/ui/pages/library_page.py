import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.components.system.swipe_navigator import SwipeNavigator
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme


@ft.component
def LibraryPage():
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

    exercises = services.catalog.list_exercises()

    def open_exercise(exercise_id: int):
        def handler(e):
            page.navigate(
                f"/home/library/exercises/{exercise_id}"
            )

        return handler

    exercise_cards = []

    for exercise in exercises:
        exercise_cards.append(
            ft.Container(
                key=f"library-exercise-{exercise.id}",
                padding=app_theme.dimensions.spacing_md,
                border=ft.Border.all(
                    width=1,
                    color=app_theme.colors.text_muted,
                ),
                border_radius=12,
                bgcolor=app_theme.colors.surface,
                ink=True,
                ink_color=app_theme.colors.surface_elevated,
                on_click=open_exercise(exercise.id),
                content=ft.Column(
                    controls=[
                        ft.Text(
                            value=exercise.name,
                            size=app_theme.typography.title_size,
                            weight=ft.FontWeight.BOLD,
                            color=app_theme.colors.text_primary,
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

    def go_home():
        page.navigate("/home")

    def go_programs():
        page.navigate("/home/library/programs")

    main_content = ft.Column(
        controls=[
            ft.Text(
                value="Bibliothèque des exercices",
                size=app_theme.typography.title_size,
                weight=app_theme.typography.title_weight,
                color=app_theme.colors.text_primary,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                value=(
                    f"{len(exercises)} exercice(s) disponible(s)."
                ),
                size=app_theme.typography.body_size,
                color=app_theme.colors.text_secondary,
                text_align=ft.TextAlign.CENTER,
            ),
            SystemButton(
                content="Ajouter un exercice",
                on_click=lambda e: page.navigate(
                    "/home/library/exercises/new"
                ),
            ),
            ft.ListView(
                controls=exercise_cards,
                spacing=app_theme.dimensions.spacing_md,
                expand=True,
                auto_scroll=False,
            ),
        ],
        spacing=app_theme.dimensions.spacing_md,
        expand=True,
    )

    content = SwipeNavigator(
        SystemWindow(
            title="Bibliothèque",
            content=main_content,
        ),
        on_swipe_left=go_programs,
        on_swipe_right=go_home,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
        can_pop=True,
    )
