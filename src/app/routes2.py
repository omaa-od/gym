

import flet as ft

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



from ui.components.system.system_navigation import SystemNavigationBar



"""Layout routes with Outlet — shared layout wrapping child routes."""



@ft.component
def Layout():
    
    outlet = ft.use_route_outlet()
    return ft.Column([
        
        ft.Container(content=outlet, expand=True),
        SystemNavigationBar(),
        
    ])


# @ft.component
# def AppLayout():
#     outlet = ft.use_route_outlet()
#     return ft.Column(
#         [
#             ft.Container(
#                 content=ft.Row(
#                     [
#                         ft.Text("My App", size=20, weight=ft.FontWeight.BOLD),
#                         ft.Button(
#                             "Home",
#                             on_click=lambda: ft.context.page.navigate("/"),
#                         ),
#                         ft.Button(
#                             "About",
#                             on_click=lambda: ft.context.page.navigate("/about"),
#                         ),
#                         ft.Button(
#                             "Contact",
#                             on_click=lambda: ft.context.page.navigate("/contact"),
#                         ),
#                     ]
#                 ),
#                 bgcolor=ft.Colors.SURFACE_BRIGHT,
#                 padding=10,
#             ),
#             ft.Container(content=outlet, padding=20),
#             ft.Text("Footer - (c) 2026", text_align=ft.TextAlign.CENTER),
#         ],
#     )





@ft.component
def Home():
    return ft.Text("Welcome home!", size=24)


@ft.component
def About():
    return ft.Text("About us", size=24)


@ft.component
def Contact():
    return ft.Text("Contact page", size=24)




# @ft.component
# def AppRouter2():
#     return ft.Router(
#             routes=[
#                 ft.Route(
#                     component=Layout,
#                     children=[
#                         ft.Route(
#                             index = True,
#                             component= testcomp
#                         ),
#                         ft.Route(path="about", component=About),
#                         ft.Route(path="contact", component=Contact),
#                     ],
#                 ),
#             ]
#         )






# """Définition unique de l'arbre de routes de l'application."""



# @ft.component
# def Layout():
    
#     outlet = ft.use_route_outlet()
#     return ft.Column([
#         SystemNavigationBar(),
#         ft.Text("ici est le texte"),
#         ft.Container(content=outlet, expand=True),
        
#     ])




@ft.component
def testcomp() :
    return ft.Text("Welcome home!", size=24)

@ft.component
def AppRouter2():
    return ft.Router(
        routes=[
            ft.Route(
                component=Layout,
                children=[
                    ft.Route(
                        index = True,
                        component= HomePage,
                    ),
                    ft.Route(
                        path="workout",
                        component=About,
                    ),
                    ft.Route(
                        path="select",
                        component=Contact,
                    ),
                    ft.Route(
                        path="active",
                        component=About,
                    ),
                    ft.Route(
                        path="exercise/:exercise_id",
                        component=Home,
                    ),
                ],
            ),
        ],
        manage_views=True
    )
    #                 ft.Route(
    #                     path="history",
    #                     component=Contact,
    #                     children=[
    #                         ft.Route(
    #                             path=":workout_id",
    #                             component=Home,
    #                         )
    #                     ],
    #                 ),
    #                 ft.Route(
    #                     path="statistics",
    #                     component=About,
    #                 ),
    #                 ft.Route(
    #                     path="library",
    #                     component=About,
    #                     children=[
    #                         ft.Route(
    #                             path="exercises/:exercise_id",
    #                             component=Contact,
    #                             children=[
    #                                 ft.Route(
    #                                     path="edit",
    #                                     component=Contact,
    #                                 )
    #                             ],
    #                         ),
    #                         ft.Route(
    #                             path="programs/:program_id/edit",
    #                             component=About,
    #                         ),
    #                     ],
    #                 ),
    #                 ft.Route(
    #                     path="settings",
    #                     component=Home,
    #                 ),
    #                 ft.Route(
    #                     path="developer",
    #                     component=Contact,
    #                 ),
    #             ],
    #         )
    #     ],
    #     not_found=NotFoundPage,
    #     manage_views=True,
    # )

