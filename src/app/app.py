import flet as ft

from app.contexts import AppStateContext, ServicesContext
from app.routes import AppRouter
from app.services.container import create_app_services
from app.state import AppState
from app.bootstrap import bootstrap

@ft.component
def App():

    app_state, _ = ft.use_state(AppState)
    services, _ = ft.use_state(create_app_services)



    def startup():
        result = bootstrap()

        app_state.database_path = result.database_path
        app_state.preferences = result.preferences
        app_state.interrupted_workout = result.interrupted_workout


    ft.use_effect(startup, [])

    
    return AppStateContext(
        app_state,
        lambda: ServicesContext(
            services,
            lambda: AppRouter(),
        ),
    )