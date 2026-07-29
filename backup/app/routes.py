"""Définition unique de l'arbre de routes de l'application."""

import flet as ft

from backup.pages.developer_page import DeveloperPage
from backup.pages.exercise_detail_page import ExerciseDetailPage
from backup.pages.exercise_editor_page import ExerciseEditorPage
from backup.pages.history_detail_page import HistoryDetailPage
from backup.pages.history_page import HistoryPage
from backup.pages.home_page import HomePage
from backup.pages.library_page import LibraryPage
from backup.pages.not_found_page import NotFoundPage
from backup.pages.program_editor_page import ProgramEditorPage
from backup.pages.settings_page import SettingsPage
from backup.pages.statistics_page import StatisticsPage
from backup.pages.workout_active_page import WorkoutActivePage
from backup.pages.workout_exercise_page import WorkoutExercisePage
from backup.pages.workout_select_page import WorkoutSelectPage


@ft.component
def AppRouter():
    """Routeur officiel avec gestion native de la pile de Views."""

    return ft.Router(
        routes=[
            ft.Route(
                component=HomePage,
                children=[
                    ft.Route(
                        path="workout",
                        children=[
                            ft.Route(
                                path="select",
                                component=WorkoutSelectPage,
                            ),
                            ft.Route(
                                path="active",
                                component=WorkoutActivePage,
                                children=[
                                    ft.Route(
                                        path="exercise/:exercise_id",
                                        component=WorkoutExercisePage,
                                    )
                                ],
                            ),
                        ],
                    ),
                    ft.Route(
                        path="history",
                        component=HistoryPage,
                        children=[
                            ft.Route(
                                path=":workout_id",
                                component=HistoryDetailPage,
                            )
                        ],
                    ),
                    ft.Route(
                        path="statistics",
                        component=StatisticsPage,
                    ),
                    ft.Route(
                        path="library",
                        component=LibraryPage,
                        children=[
                            ft.Route(
                                path="exercises/:exercise_id",
                                component=ExerciseDetailPage,
                                children=[
                                    ft.Route(
                                        path="edit",
                                        component=ExerciseEditorPage,
                                    )
                                ],
                            ),
                            ft.Route(
                                path="programs/:program_id/edit",
                                component=ProgramEditorPage,
                            ),
                        ],
                    ),
                    ft.Route(
                        path="settings",
                        component=SettingsPage,
                    ),
                    ft.Route(
                        path="developer",
                        component=DeveloperPage,
                    ),
                ],
            )
        ],
        not_found=NotFoundPage,
        manage_views=True,
    )