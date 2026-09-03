import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.components.system.swipe_navigator import SwipeNavigator
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme


@ft.component
def ProgramLibraryPage():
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

    programs = services.catalog.list_programs()

    program_cards = []

    for program in programs:
        program_cards.append(
            ft.Container(
                key=f"library-program-{program.id}",
                padding=app_theme.dimensions.spacing_md,
                border=ft.Border.all(
                    width=1,
                    color=app_theme.colors.text_muted,
                ),
                border_radius=12,
                bgcolor=app_theme.colors.surface,
                ink=True,
                ink_color=app_theme.colors.surface_elevated,
                on_click=lambda e, program_id=program.id:
                    page.navigate(
                        f"/home/library/programs/{program_id}/edit"
                    ),
                content=ft.Column(
                    controls=[
                        ft.Text(
                            value=program.name,
                            size=app_theme.typography.title_size,
                            weight=ft.FontWeight.BOLD,
                            color=app_theme.colors.text_primary,
                        ),
                        ft.Text(
                            value=program.description,
                            color=app_theme.colors.text_secondary,
                        ),
                        ft.Text(
                            value=f"{len(program.exercises)} exercices",
                            size=app_theme.typography.small_size,
                            color=app_theme.colors.text_muted,
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            )
        )

    def go_exercises():
        page.navigate("/home/library")

    def go_home():
        page.navigate("/home")

    main_content = ft.Column(
        controls=[
            ft.Text(
                value="Bibliothèque des programmes",
                size=app_theme.typography.title_size,
                weight=app_theme.typography.title_weight,
                color=app_theme.colors.text_primary,
                text_align=ft.TextAlign.CENTER,
            ),
            SystemButton(
                content="Ajouter un programme",
                on_click=lambda e: page.navigate(
                    "/home/library/programs/new"
                ),
            ),
            ft.ListView(
                controls=program_cards,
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
        on_swipe_left=go_home,
        on_swipe_right=go_exercises,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
        can_pop=True,
    )
