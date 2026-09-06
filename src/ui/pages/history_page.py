"""Page de consultation de l'historique des séances."""

from __future__ import annotations

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.components.history.history_session_card import (
    HistorySessionCard,
)
from ui.components.history.history_session_detail import (
    HistorySessionDetail,
)
from ui.components.system.swipe_navigator import SwipeNavigator
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme


@ft.component
def HistoryPage():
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

    selected_workout_id, set_selected_workout_id = ft.use_state(
        None
    )

    sessions = services.history.list_sessions()

    def select_session(workout_id: int):
        def handler(e):
            set_selected_workout_id(workout_id)

        return handler

    def go_back(e=None):
        set_selected_workout_id(None)

    def go_home(e=None):
        page.navigate("/home")

    if selected_workout_id is not None:
        selected_session = services.history.get_session(
            selected_workout_id
        )

        if selected_session is not None:
            detail = HistorySessionDetail(
                session=selected_session,
                on_back=go_back,
            )

            content = SwipeNavigator(
                SystemWindow(
                    title="Historique",
                    content=detail,
                ),
                on_swipe_right=go_back,
                on_swipe_left=None,
            )

            return page_content_shell(
                route=ft.use_view_path(),
                content=content,
                show_navigation=False,
                can_pop=True,
            )

        set_selected_workout_id(None)

    session_cards = [
        HistorySessionCard(
            session=session,
            on_click=select_session(session.workout_id),
        )
        for session in sessions
    ]

    if session_cards:
        history_content = ft.ListView(
            controls=session_cards,
            spacing=app_theme.dimensions.spacing_md,
            expand=True,
            auto_scroll=False,
        )
    else:
        history_content = ft.Container(
            expand=True,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                value="Aucune séance terminée.",
                size=app_theme.typography.body_size,
                color=app_theme.colors.text_secondary,
                text_align=ft.TextAlign.CENTER,
            ),
        )

    main_content = ft.Column(
        controls=[
            ft.Text(
                value="Historique",
                size=app_theme.typography.title_size,
                weight=app_theme.typography.title_weight,
                color=app_theme.colors.text_primary,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                value=(
                    f"{len(sessions)} séance"
                    f"{'s' if len(sessions) != 1 else ''}"
                ),
                size=app_theme.typography.body_size,
                color=app_theme.colors.text_secondary,
                text_align=ft.TextAlign.CENTER,
            ),
            history_content,
        ],
        spacing=app_theme.dimensions.spacing_md,
        expand=True,
    )

    content = SwipeNavigator(
        SystemWindow(
            title="Historique",
            content=main_content,
        ),
        on_swipe_right=go_home,
        on_swipe_left=None,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
        can_pop=True,
    )