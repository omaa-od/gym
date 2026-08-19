"""Page de sélection multiple des programmes."""

from __future__ import annotations

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme
from ui.components.system.swipe_navigator import SwipeNavigator

@ft.component
def WorkoutSelectPage():
    page = ft.context.page

    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    if state is None:
        raise RuntimeError("Le contexte AppState n'est pas disponible.")

    if services is None:
        raise RuntimeError("Le contexte AppServices n'est pas disponible.")

    programs = services.catalog.list_programs()
    selected_ids = tuple(state.selected_program_ids)

    def toggle_program(program_id: int):
        def handler(e):
            checked = bool(e.control.value)
            current = set(state.selected_program_ids)

            if checked:
                current.add(program_id)
            else:
                current.discard(program_id)

            ordered = tuple(
                program.id
                for program in programs
                if program.id in current
            )

            state.selected_program_ids = ordered

        return handler

    def clear_selection(e):
        state.selected_program_ids = ()
        state.status_message = "Sélection réinitialisée."

    def launch_workout(e):
        if not state.selected_program_ids:
            state.status_message = "Sélectionnez au moins un programme."
            return

        services.workout.start(state)
        page.navigate("/home/workout/active")

    selected_labels = [
        program.name
        for program in programs
        if program.id in selected_ids
    ]

    program_cards = []

    for program in programs:
        checked = program.id in selected_ids
        exercise_count = len(program.exercises)

        first_exercise = (
            program.exercises[0].exercise_id
            if program.exercises
            else None
        )

        program_cards.append(
            SystemWindow(
                title=program.name,
                content=ft.Column(
                    controls=[
                        ft.Checkbox(
                            label="Inclure ce programme",
                            value=checked,
                            on_change=toggle_program(program.id),
                        ),
                        ft.Text(
                            value=program.description,
                            size=app_theme.typography.body_size,
                            color=app_theme.colors.text_secondary,
                        ),
                        ft.Row(
                            controls=[
                                ft.Text(
                                    value=f"{exercise_count} exercices",
                                    color=app_theme.colors.text_primary,
                                ),
                                ft.Text(
                                    value=(
                                        f"Premier exo #{first_exercise}"
                                        if first_exercise is not None
                                        else "Aucun exercice"
                                    ),
                                    color=app_theme.colors.text_muted,
                                ),
                            ],
                            wrap=True,
                            spacing=app_theme.dimensions.spacing_sm,
                        ),
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            )
        )

    summary = SystemWindow(
        title="Sélection actuelle",
        content=ft.Column(
            controls=[
                ft.Text(
                    value=(
                        "Aucun programme sélectionné."
                        if not selected_labels
                        else " + ".join(selected_labels)
                    ),
                    color=app_theme.colors.text_primary,
                ),
                ft.Text(
                    value=(
                        "L'ordre affiché suivra l'ordre du catalogue, "
                        "pas la séquence des clics."
                    ),
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_muted,
                ),
                SystemButton(
                    content="Créer la séance",
                    on_click=launch_workout,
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

    warning = None

    if state.current_workout is not None:
        warning = SystemWindow(
            title="Séance en cours",
            content=ft.Column(
                controls=[
                    ft.Text(
                        value=(
                            "Une séance est déjà ouverte. "
                            "Vous pouvez la reprendre."
                        ),
                        color=app_theme.colors.warning,
                    ),
                    SystemButton(
                        content="Reprendre la séance active",
                        on_click=lambda e: page.navigate(
                            "/home/workout/active"
                        ),
                    ),
                ],
                spacing=app_theme.dimensions.spacing_sm,
            ),
        )

    main_content = ft.Column(
        controls=[
            ft.Text(
                value="Choix de la séance",
                size=app_theme.typography.title_size,
                weight=app_theme.typography.title_weight,
                color=app_theme.colors.text_primary,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                value=(
                    "Sélectionnez un ou plusieurs programmes "
                    "avant de lancer la séance."
                ),
                size=app_theme.typography.body_size,
                color=app_theme.colors.text_secondary,
                text_align=ft.TextAlign.CENTER,
            ),
            *([warning] if warning is not None else []),
            ft.ResponsiveRow(
                columns=12,
                controls=[
                    ft.Container(
                        content=summary,
                        col={
                            ft.ResponsiveRowBreakpoint.XS: 12,
                            ft.ResponsiveRowBreakpoint.LG: 4,
                        },
                    ),
                    ft.Container(
                        content=ft.ListView(
                            controls=program_cards,
                            spacing=app_theme.dimensions.spacing_md,
                            expand=True,
                            auto_scroll=False,
                        ),
                        col={
                            ft.ResponsiveRowBreakpoint.XS: 12,
                            ft.ResponsiveRowBreakpoint.LG: 8,
                        },
                    ),
                ],
                run_spacing=app_theme.dimensions.spacing_md,
            ),
        ],
        spacing=app_theme.dimensions.spacing_md,
    )


    def go_right():
        page.navigate("/home")


    # def go_left():
    #     page.navigate("/home/workout/select")


    # def go_down():
    #     page.navigate("/home/history")


    # def go_up():
    #     page.navigate("/home/library")


    content = SwipeNavigator(
        SystemWindow(
            title="Séances disponibles",
            content=main_content,
        ),
        on_swipe_left=go_right
    )



    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
        can_pop=True,
    )




# """Vue spatiale de sélection des programmes."""

# from __future__ import annotations

# import flet as ft

# from app.contexts import (
#     AppStateContext,
#     ServicesContext,
# )
# from ui.components.system.system_button import SystemButton
# from ui.components.system.system_window import SystemWindow
# from ui.spatial.navigation import SpatialNavigation
# from ui.spatial.window import SpatialWindow
# from ui.theme.app_theme import app_theme


# # =====================================================================
# # WORKOUT SELECT
# # =====================================================================


# @ft.component
# def WorkoutSelectPage(
#     navigation: SpatialNavigation,
# ):
#     """
#     Vue racine du workspace de sélection des séances.

#     Cette vue ne connaît pas le routeur de l'application.

#     Elle possède uniquement la logique nécessaire pour :
#         - récupérer les programmes ;
#         - gérer la sélection ;
#         - effacer la sélection ;
#         - créer une séance ;
#         - ouvrir le détail d'un programme.
#     """

#     # -----------------------------------------------------------------
#     # CONTEXTES
#     # -----------------------------------------------------------------

#     state = ft.use_context(
#         AppStateContext
#     )

#     services = ft.use_context(
#         ServicesContext
#     )

#     if state is None:
#         raise RuntimeError(
#             "Le contexte AppState n'est pas disponible."
#         )

#     if services is None:
#         raise RuntimeError(
#             "Le contexte AppServices n'est pas disponible."
#         )

#     # -----------------------------------------------------------------
#     # DONNÉES
#     # -----------------------------------------------------------------

#     programs = services.catalog.list_programs()

#     selected_ids = set(
#         state.selected_program_ids
#     )

#     selected_count = len(
#         selected_ids
#     )

#     # -----------------------------------------------------------------
#     # ACTIONS
#     # -----------------------------------------------------------------

#     def toggle_program(
#         program_id: int,
#     ):
#         """
#         Retourne le handler de sélection d'un programme.
#         """

#         def handler(e):

#             checked = bool(
#                 e.control.value
#             )

#             current = set(
#                 state.selected_program_ids
#             )

#             if checked:
#                 current.add(program_id)
#             else:
#                 current.discard(program_id)

#             # On conserve l'ordre du catalogue.
#             state.selected_program_ids = tuple(
#                 program.id
#                 for program in programs
#                 if program.id in current
#             )

#         return handler

#     def clear_selection(
#         e,
#     ):
#         """
#         Réinitialise complètement la sélection.
#         """

#         state.selected_program_ids = ()

#         state.status_message = (
#             "Sélection réinitialisée."
#         )

#     def launch_workout(
#         e,
#     ):
#         """
#         Crée la séance à partir de la sélection actuelle.
#         """

#         if not state.selected_program_ids:

#             state.status_message = (
#                 "Sélectionnez au moins un programme."
#             )

#             return

#         services.workout.start(
#             state
#         )

#         state.status_message = (
#             "Séance créée."
#         )

#     def open_program(
#         program,
#     ):
#         """
#         Ouvre le programme dans une nouvelle vue
#         de la stack locale.
#         """

#         navigation.push(
#             ProgramDetailView(
#                 program=program,
#                 navigation=navigation,
#             )
#         )

#     # -----------------------------------------------------------------
#     # PROGRAMMES
#     # -----------------------------------------------------------------

#     program_views = []

#     for program in programs:

#         is_selected = (
#             program.id in selected_ids
#         )

#         program_views.append(
#             _ProgramCard(
#                 program=program,
#                 selected=is_selected,
#                 on_toggle=toggle_program(
#                     program.id
#                 ),
#                 on_open=lambda e, p=program: (
#                     open_program(p)
#                 ),
#             )
#         )

#     # -----------------------------------------------------------------
#     # ETAT DE SELECTION
#     # -----------------------------------------------------------------

#     if selected_count == 0:

#         selection_text = (
#             "Aucun programme sélectionné"
#         )

#         selection_color = (
#             app_theme.colors.text_muted
#         )

#     elif selected_count == 1:

#         selection_text = (
#             "1 programme sélectionné"
#         )

#         selection_color = (
#             app_theme.colors.primary
#         )

#     else:

#         selection_text = (
#             f"{selected_count} programmes sélectionnés"
#         )

#         selection_color = (
#             app_theme.colors.primary
#         )

#     # -----------------------------------------------------------------
#     # AVERTISSEMENT SEANCE ACTIVE
#     # -----------------------------------------------------------------

#     active_workout = None

#     if state.current_workout is not None:

#         active_workout = ft.Container(
#             padding=12,
#             border_radius=8,
#             bgcolor="#211A0A",
#             content=ft.Column(
#                 spacing=6,
#                 controls=[
#                     ft.Text(
#                         value="Séance en cours",
#                         size=15,
#                         weight=ft.FontWeight.BOLD,
#                         color=(
#                             app_theme.colors.warning
#                         ),
#                     ),

#                     ft.Text(
#                         value=(
#                             "Une séance est déjà ouverte."
#                         ),
#                         size=13,
#                         color=(
#                             app_theme.colors.text_secondary
#                         ),
#                     ),

#                     SystemButton(
#                         content="Reprendre",
#                         variant="secondary",
#                         on_click=lambda e: (
#                             setattr(
#                                 state,
#                                 "status_message",
#                                 "Séance active."
#                             )
#                         ),
#                     ),
#                 ],
#             ),
#         )

#     # -----------------------------------------------------------------
#     # EN-TETE
#     # -----------------------------------------------------------------

#     header = ft.Container(
#         padding=ft.Padding.only(
#             left=4,
#             right=4,
#             top=2,
#             bottom=4,
#         ),
#         content=ft.Column(
#             spacing=4,
#             controls=[
#                 ft.Text(
#                     value="CHOIX DE LA SÉANCE",
#                     size=22,
#                     weight=ft.FontWeight.BOLD,
#                     color=(
#                         app_theme.colors.text_primary
#                     ),
#                     text_align=ft.TextAlign.CENTER,
#                 ),

#                 ft.Text(
#                     value=(
#                         "Sélectionnez les programmes "
#                         "à inclure."
#                     ),
#                     size=13,
#                     color=(
#                         app_theme.colors.text_secondary
#                     ),
#                     text_align=ft.TextAlign.CENTER,
#                 ),

#                 ft.Container(
#                     padding=8,
#                     bgcolor="#111111",
#                     border_radius=8,
#                     content=ft.Text(
#                         value=selection_text,
#                         size=13,
#                         weight=ft.FontWeight.BOLD,
#                         color=selection_color,
#                         text_align=ft.TextAlign.CENTER,
#                     ),
#                 ),
#             ],
#         ),
#     )

#     # -----------------------------------------------------------------
#     # LISTE DES PROGRAMMES
#     # -----------------------------------------------------------------

#     if program_views:

#         programs_list = ft.ListView(
#             expand=True,
#             spacing=8,
#             controls=program_views,
#             auto_scroll=False,
#         )

#     else:

#         programs_list = ft.Container(
#             expand=True,
#             alignment=ft.Alignment.CENTER,
#             content=ft.Column(
#                 horizontal_alignment=(
#                     ft.CrossAxisAlignment.CENTER
#                 ),
#                 spacing=8,
#                 controls=[
#                     ft.Icon(
#                         ft.Icons.INBOX_OUTLINED,
#                         size=36,
#                         color=(
#                             app_theme.colors.text_muted
#                         ),
#                     ),

#                     ft.Text(
#                         value="Aucun programme disponible.",
#                         size=14,
#                         color=(
#                             app_theme.colors.text_muted
#                         ),
#                         text_align=ft.TextAlign.CENTER,
#                     ),
#                 ],
#             ),
#         )

#     # -----------------------------------------------------------------
#     # ACTIONS
#     # -----------------------------------------------------------------

#     actions = ft.Container(
#         padding=ft.Padding.only(
#             top=8,
#             bottom=2,
#         ),
#         content=ft.Column(
#             spacing=6,
#             controls=[
#                 SystemButton(
#                     content="Créer la séance",
#                     on_click=launch_workout,
#                 ),

#                 SystemButton(
#                     content="Effacer la sélection",
#                     variant="secondary",
#                     on_click=clear_selection,
#                 ),
#             ],
#         ),
#     )

#     # -----------------------------------------------------------------
#     # CONTENU
#     # -----------------------------------------------------------------

#     content_controls = [
#         header,
#     ]

#     if active_workout is not None:
#         content_controls.append(
#             active_workout
#         )

#     content_controls.extend(
#         [
#             ft.Divider(
#                 height=1,
#                 color="#222222",
#             ),

#             ft.Container(
#                 expand=True,
#                 content=programs_list,
#             ),

#             ft.Divider(
#                 height=1,
#                 color="#222222",
#             ),

#             actions,
#         ]
#     )

#     # -----------------------------------------------------------------
#     # FENETRE SPATIALE
#     # -----------------------------------------------------------------

#     return SpatialWindow(
#         title="SÉLECTION DE LA SÉANCE",
#         left=14,
#         top=24,
#         width=330,
#         height=650,
#         content=ft.Container(
#             expand=True,
#             padding=14,
#             bgcolor="#080808",
#             content=ft.Column(
#                 expand=True,
#                 spacing=8,
#                 controls=content_controls,
#             ),
#         ),
#     )


# # =====================================================================
# # PROGRAM CARD
# # =====================================================================


# @ft.component
# def _ProgramCard(
#     program,
#     selected: bool,
#     on_toggle,
#     on_open,
# ):
#     """
#     Carte compacte représentant un programme.

#     Cette carte est volontairement simple :
#         - sélection ;
#         - nom ;
#         - nombre d'exercices ;
#         - description ;
#         - accès au détail.
#     """

#     exercise_count = len(
#         program.exercises
#     )

#     # ---------------------------------------------------------------
#     # COULEUR
#     # ---------------------------------------------------------------

#     if selected:

#         background = "#101A14"
#         border_color = (
#             app_theme.colors.primary
#         )

#     else:

#         background = "#111111"
#         border_color = "#222222"

#     # ---------------------------------------------------------------
#     # INFORMATIONS
#     # ---------------------------------------------------------------

#     information = ft.Column(
#         expand=True,
#         spacing=3,
#         controls=[
#             ft.Text(
#                 value=program.name,
#                 size=15,
#                 weight=ft.FontWeight.BOLD,
#                 color=(
#                     app_theme.colors.text_primary
#                 ),
#             ),

#             ft.Text(
#                 value=(
#                     f"{exercise_count} "
#                     f"{'exercice' if exercise_count == 1 else 'exercices'}"
#                 ),
#                 size=12,
#                 color=(
#                     app_theme.colors.text_muted
#                 ),
#             ),

#             ft.Text(
#                 value=program.description,
#                 size=12,
#                 max_lines=2,
#                 overflow=ft.TextOverflow.ELLIPSIS,
#                 color=(
#                     app_theme.colors.text_secondary
#                 ),
#             ),
#         ],
#     )

#     # ---------------------------------------------------------------
#     # CHECKBOX
#     # ---------------------------------------------------------------

#     checkbox = ft.Checkbox(
#         value=selected,
#         on_change=on_toggle,
#     )

#     # ---------------------------------------------------------------
#     # DETAIL
#     # ---------------------------------------------------------------

#     details_button = ft.IconButton(
#         icon=ft.Icons.CHEVRON_RIGHT,
#         icon_size=20,
#         tooltip="Voir le programme",
#         on_click=on_open,
#     )

#     # ---------------------------------------------------------------
#     # CARTE
#     # ---------------------------------------------------------------

#     return ft.Container(
#         padding=10,
#         bgcolor=background,
#         border=ft.Border.all(
#             1,
#             border_color,
#         ),
#         border_radius=8,
#         animate=ft.Animation(
#             duration=180,
#             curve=ft.AnimationCurve.EASE_OUT,
#         ),
#         content=ft.Row(
#             vertical_alignment=(
#                 ft.CrossAxisAlignment.CENTER
#             ),
#             controls=[
#                 checkbox,

#                 information,

#                 details_button,
#             ],
#         ),
#     )


# # =====================================================================
# # PROGRAM DETAIL
# # =====================================================================


# @ft.component
# def ProgramDetailView(
#     program,
#     navigation: SpatialNavigation,
# ):
#     """
#     Vue détaillée d'un programme.

#     Cette vue est empilée au-dessus de WorkoutSelectPage.
#     """

#     exercise_controls = []

#     for index, exercise in enumerate(
#         program.exercises,
#         start=1,
#     ):

#         exercise_controls.append(
#             ft.Container(
#                 padding=10,
#                 bgcolor="#111111",
#                 border_radius=8,
#                 content=ft.Row(
#                     spacing=10,
#                     controls=[
#                         ft.Text(
#                             value=f"{index}.",
#                             size=13,
#                             color=(
#                                 app_theme.colors.text_muted
#                             ),
#                         ),

#                         ft.Text(
#                             value=(
#                                 f"Exercice "
#                                 f"#{exercise.exercise_id}"
#                             ),
#                             size=14,
#                             color=(
#                                 app_theme.colors.text_primary
#                             ),
#                         ),
#                     ],
#                 ),
#             )
#         )

#     if not exercise_controls:

#         exercise_controls.append(
#             ft.Container(
#                 padding=16,
#                 content=ft.Text(
#                     value=(
#                         "Aucun exercice dans "
#                         "ce programme."
#                     ),
#                     color=(
#                         app_theme.colors.text_muted
#                     ),
#                     text_align=ft.TextAlign.CENTER,
#                 ),
#             )
#         )

#     # -----------------------------------------------------------------
#     # CONTENU
#     # -----------------------------------------------------------------

#     content = ft.Container(
#         expand=True,
#         padding=14,
#         bgcolor="#080808",
#         content=ft.Column(
#             expand=True,
#             spacing=10,
#             controls=[
#                 # -----------------------------------------------------
#                 # RETOUR
#                 # -----------------------------------------------------

#                 SystemButton(
#                     content="← Retour",
#                     variant="secondary",
#                     on_click=lambda e: (
#                         navigation.back()
#                     ),
#                 ),

#                 # -----------------------------------------------------
#                 # INFORMATIONS
#                 # -----------------------------------------------------

#                 ft.Container(
#                     padding=4,
#                     content=ft.Column(
#                         spacing=5,
#                         controls=[
#                             ft.Text(
#                                 value=program.name,
#                                 size=22,
#                                 weight=ft.FontWeight.BOLD,
#                                 color=(
#                                     app_theme.colors.text_primary
#                                 ),
#                             ),

#                             ft.Text(
#                                 value=program.description,
#                                 size=13,
#                                 color=(
#                                     app_theme.colors.text_secondary
#                                 ),
#                             ),

#                             ft.Text(
#                                 value=(
#                                     f"{len(program.exercises)} "
#                                     f"{'exercice' if len(program.exercises) == 1 else 'exercices'}"
#                                 ),
#                                 size=12,
#                                 color=(
#                                     app_theme.colors.text_muted
#                                 ),
#                             ),
#                         ],
#                     ),
#                 ),

#                 ft.Divider(
#                     height=1,
#                     color="#222222",
#                 ),

#                 # -----------------------------------------------------
#                 # EXERCICES
#                 # -----------------------------------------------------

#                 ft.Text(
#                     value="EXERCICES",
#                     size=13,
#                     weight=ft.FontWeight.BOLD,
#                     color=(
#                         app_theme.colors.text_secondary
#                     ),
#                 ),

#                 ft.ListView(
#                     expand=True,
#                     spacing=7,
#                     controls=exercise_controls,
#                 ),
#             ],
#         ),
#     )

#     return SpatialWindow(
#         title=program.name,
#         left=14,
#         top=24,
#         width=330,
#         height=650,
#         content=content,
#     )