"""Définition unique de l'arbre de routes de l'application."""

import flet as ft

from app.contexts import AppStateContext
from ui.pages.program_library_page import ProgramLibraryPage
from ui.pages.workout_library_page import WorkoutLibraryPage
from ui.pages.developer_page import DeveloperPage
from ui.pages.exercise_detail_page import ExerciseDetailPage
from ui.pages.exercise_editor_page import ExerciseEditorPage
from ui.pages.history_detail_page import HistoryDetailPage
from ui.pages.history_page import HistoryPage
from ui.pages.home_page import HomePage
from ui.pages.library_page import LibraryPage
from ui.pages.not_found_page import NotFoundPage
from ui.pages.program_editor_page import ProgramEditorPage
from ui.pages.settings_page import SettingsPage
from ui.pages.statistics_page import StatisticsPage
from ui.pages.workout_active_page import WorkoutActivePage
from ui.pages.workout_exercise_page import WorkoutExercisePage
from ui.pages.workout_select_page import WorkoutSelectPage
from ui.pages.welcome_page import WelcomePage


@ft.component
def AppRouter():
    """Retourne le Router officiel avec gestion native de la pile de Views."""

    state = ft.use_context(AppStateContext)
    # Lecture réactive pour reconstruire les vues quand le thème change
    _ = state.theme_name if state is not None else "blue"

    return ft.Router(
        routes=[
            # HomePage est le niveau racine de toute la pile. Les autres routes
            # sont ses descendantes : le retour système remonte donc vers elle.
            ft.Route(
                index=True,
                component=WelcomePage,
            ),
            ft.Route(
                path="home",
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
                                path="workout",
                                component=WorkoutLibraryPage,
                            ),
                            ft.Route(
                                path="programs",
                                component=ProgramLibraryPage,
                                children=[
                                    ft.Route(
                                        path="new",
                                        component=ProgramEditorPage,
                                    ),
                                    ft.Route(
                                        path=":program_id/edit",
                                        component=ProgramEditorPage,
                                    ),
                                ],
                            ),
                            ft.Route(
                                path="exercises/:exercise_id",
                                component=ExerciseDetailPage,
                                children=[
                                    ft.Route(
                                        path="edit",
                                        component=ExerciseEditorPage,
                                    ),
                                ],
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
            ),
        ],
        not_found=NotFoundPage,
        manage_views=True,
    )