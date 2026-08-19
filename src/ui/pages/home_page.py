"""Dashboard principal de l'application."""

import flet as ft

from ui.components.system.swipe_navigator import SwipeNavigator
from app.contexts import AppStateContext, ServicesContext
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme


@ft.component
def HomePage():
    """Dashboard fonctionnel de la phase 4.

    Les données affichées viennent actuellement d'AppState.
    Elles seront remplacées par les résultats du core/service dans
    la phase d'intégration métier.
    """

    page = ft.context.page
    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None or services is None:
        raise RuntimeError(
            "Les contextes de App() ne sont pas disponibles."
        )

    last = state.last_workout

    status_panel = []
    if state.status_message:
        status_panel.append(
            SystemWindow(
                title="Message",
                content=ft.Text(
                    value=state.status_message,
                    color=app_theme.colors.warning,
                ),
            )
        )

    if state.current_workout is not None:
        status_panel.append(
            SystemWindow(
                title="Séance active",
                content=ft.Column(
                    controls=[
                        ft.Text(
                            value="Une séance est en cours.",
                            color=app_theme.colors.text_primary,
                        ),
                        SystemButton(
                            content="Reprendre la séance",
                            on_click=lambda e: page.navigate("/home/workout/active"),
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            )
        )

    last_workout_content = ft.Column(
        controls=[
            ft.Text(
                last.program,
                size=app_theme.typography.section_size,
                weight=app_theme.typography.section_weight,
                color=app_theme.colors.text_primary,
            ),
            ft.Text(
                last.date,
                size=app_theme.typography.small_size,
                color=app_theme.colors.text_secondary,
            ),
            ft.Row(
                controls=[
                    ft.Text(
                        f"{last.duration}",
                        color=app_theme.colors.primary,
                    ),
                    ft.Text(
                        f"{last.sets} séries",
                        color=app_theme.colors.text_secondary,
                    ),
                    ft.Text(
                        last.volume,
                        color=app_theme.colors.text_secondary,
                    ),
                ],
                wrap=True,
                spacing=app_theme.dimensions.spacing_md,
            ),
            SystemButton(
                content="Voir l'historique",
                variant="secondary",
                on_click=lambda e: page.navigate("/home/history"),
            ),
        ],
        spacing=app_theme.dimensions.spacing_sm,
    )

    # progression_rows = []

    # for item in state.progression_items:
    #     color = (
    #         app_theme.colors.success
    #         if item.status_kind == "success"
    #         else app_theme.colors.warning
    #     )

    #     progression_rows.append(
    #         ft.Row(
    #             controls=[
    #                 ft.Column(
    #                     controls=[
    #                         ft.Text(
    #                             item.exercise,
    #                             weight=ft.FontWeight.BOLD,
    #                             color=app_theme.colors.text_primary,
    #                         ),
    #                         ft.Text(
    #                             item.current_weight,
    #                             size=app_theme.typography.small_size,
    #                             color=app_theme.colors.text_secondary,
    #                         ),
    #                     ],
    #                     spacing=2,
    #                     expand=True,
    #                 ),
    #                 ft.Text(
    #                     item.status,
    #                     size=app_theme.typography.small_size,
    #                     color=color,
    #                     text_align=ft.TextAlign.RIGHT,
    #                 ),
    #             ],
    #             vertical_alignment=ft.CrossAxisAlignment.CENTER,
    #         )
    #     )

    # progression_content = ft.Column(
    #     controls=[
    #         *progression_rows,
    #         SystemButton(
    #             content="Voir les statistiques",
    #             variant="secondary",
    #             on_click=lambda e: page.navigate("/home/statistics"),
    #         ),
    #     ],
    #     spacing=app_theme.dimensions.spacing_md,
    # )

    def go_right():
        page.navigate("/home/statistics")


    def go_left():
        if state.current_workout is not None:
            page.navigate("/home/workout/active")

        else :
            page.navigate("/home/workout/select")


    def go_down():
        page.navigate("/home/history")


    def go_up():
        page.navigate("/home/library")

    dashboard = SwipeNavigator(
        ft.Column(
            controls=[
                ft.Text(
                    "SYSTEM STATUS",
                    size=app_theme.typography.title_size,
                    weight=app_theme.typography.title_weight,
                    color=app_theme.colors.text_primary,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Votre tableau de bord d'entraînement",
                    size=app_theme.typography.body_size,
                    color=app_theme.colors.text_secondary,
                    text_align=ft.TextAlign.CENTER,
                ),
                SystemButton(
                    content="Commencer une nouvelle séance",
                    on_click=lambda e: page.navigate("/workout/select"),
                ),
                # *status_panel,
                # ft.ResponsiveRow(
                #     columns=12,
                #     controls=[
                #         ft.Container(
                #             content=SystemWindow(
                #                 title="ALARM",
                #                 content=last_workout_content,
                #             ),
                #             col={
                #                 ft.ResponsiveRowBreakpoint.XS: 12,
                #                 ft.ResponsiveRowBreakpoint.MD: 6,
                #             },
                #         ),
                #         ft.Container(
                #             content=SystemWindow(
                #                 title="Progression",
                #                 content=progression_content,
                #             ),
                #             col={
                #                 ft.ResponsiveRowBreakpoint.XS: 12,
                #                 ft.ResponsiveRowBreakpoint.MD: 6,
                #             },
                #         ),
                #     ],
                #     run_spacing=app_theme.dimensions.spacing_md,
                # ),
                ft.Text(
                    f"Etat réactif de démonstration : {state.debug_counter}",
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_muted,
                    text_align=ft.TextAlign.CENTER,
                ),
                SystemButton(
                    content="Tester AppState",
                    variant="secondary",
                    on_click=state.increment_debug_counter,
                ),
            ],
            spacing=app_theme.dimensions.spacing_md,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        on_swipe_left=go_right,
        on_swipe_right=go_left,
        on_swipe_down=go_up,
        on_swipe_up=go_down

    )



    return page_content_shell(
        route="/home",
        content=dashboard,
        can_pop=False,
        show_navigation=True,
    )
