"""Page de sélection multiple des programmes."""

from __future__ import annotations

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from ui.components.system.system_button import SystemButton
from ui.components.system.system_window import SystemWindow
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme
from ui.components.system.swipe_navigator import SwipeNavigator


# ---------------------------------------------------------------------------
# PRESETS
# ---------------------------------------------------------------------------

PRESETS = {
    "Dos": {
        "A": (1, 3, 5),
        "B": (2, 4, 6),
    },
    "Pectoraux": {
        "A": (7, 10, 13),
        "B": (8, 11, 14),
        "C": (9, 12, 15),
    },
    "Jambes": {
        "A": (16, 18, 20),
        "B": (17, 19, 21),
    },
}


# ---------------------------------------------------------------------------
# PARAMÈTRES VISUELS
# ---------------------------------------------------------------------------

# Taille d'une carte lorsqu'elle est sélectionnée.
SELECTED_SCALE = 0.96

# Taille normale d'une carte.
DEFAULT_SCALE = 1.0

# Durée de l'animation de changement de taille.
ANIMATION_DURATION = 120

# Apparence de la bordure de sélection.
SELECTED_BORDER_WIDTH = 2
DEFAULT_BORDER_WIDTH = 1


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

    # -----------------------------------------------------------------------
    # État local des presets
    # -----------------------------------------------------------------------

    # Preset actuellement actif.
    #
    # Exemple :
    # ("Dos", "A")
    #
    # None signifie qu'aucun preset n'est actif.
    active_preset, set_active_preset = ft.use_state(None)

    # Variante actuellement choisie pour chaque preset.
    preset_letters, set_preset_letters = ft.use_state(
        {
            "Dos": "A",
            "Pectoraux": "A",
            "Jambes": "A",
        }
    )

    # -----------------------------------------------------------------------
    # Utilitaires
    # -----------------------------------------------------------------------

    def get_program_name(program_id: int) -> str:
        for program in programs:
            if program.id == program_id:
                return program.name

        return f"Programme #{program_id}"

    def get_preset_ids(
        preset_name: str,
        letter: str,
    ) -> tuple[int, ...]:
        return PRESETS[preset_name][letter]

    def get_ordered_ids(
        ids: set[int] | tuple[int, ...],
    ) -> tuple[int, ...]:
        """Retourne les IDs dans l'ordre du catalogue."""

        ids_set = set(ids)

        return tuple(
            program.id
            for program in programs
            if program.id in ids_set
        )

    # -----------------------------------------------------------------------
    # Sélection manuelle via Checkbox
    # -----------------------------------------------------------------------

    def toggle_program(program_id: int):
        """
        Sélectionne ou désélectionne un programme.

        Cette fonction est utilisée par la Checkbox.
        """

        def handler(e):
            current = set(state.selected_program_ids)

            if program_id in current:
                current.remove(program_id)
            else:
                current.add(program_id)

            state.selected_program_ids = get_ordered_ids(current)

            # Toute modification manuelle désactive le preset actif.
            set_active_preset(None)

        return handler

    # -----------------------------------------------------------------------
    # Clic sur une carte programme
    # -----------------------------------------------------------------------

    def click_program_card(program_id: int):
        """
        Sélectionne ou désélectionne un programme.

        Un clic :
            non sélectionné -> sélectionné
            sélectionné     -> désélectionné
        """

        def handler(e):
            current = set(state.selected_program_ids)

            if program_id in current:
                current.remove(program_id)
            else:
                current.add(program_id)

            state.selected_program_ids = get_ordered_ids(current)

            # Une sélection manuelle désactive le preset actif.
            set_active_preset(None)

        return handler

    # -----------------------------------------------------------------------
    # Sélection / désélection d'un preset
    # -----------------------------------------------------------------------

    def select_preset(preset_name: str):
        """
        Sélectionne ou désélectionne un preset.

        Comportement :

        - preset différent de l'actif :
            -> sélectionne le preset
            -> remplace la sélection actuelle

        - preset déjà actif :
            -> désactive le preset
            -> vide la sélection
        """

        def handler(e):
            letter = preset_letters[preset_name]

            current_preset = (
                active_preset
                if active_preset is not None
                else None
            )

            # ---------------------------------------------------------------
            # Le preset est déjà actif :
            # on le désactive.
            # ---------------------------------------------------------------

            if current_preset == (preset_name, letter):
                state.selected_program_ids = ()

                set_active_preset(None)

                return

            # ---------------------------------------------------------------
            # Nouveau preset :
            # il remplace la sélection actuelle.
            # ---------------------------------------------------------------

            preset_ids = get_preset_ids(
                preset_name,
                letter,
            )

            state.selected_program_ids = get_ordered_ids(
                preset_ids
            )

            set_active_preset(
                (preset_name, letter)
            )

        return handler

    # -----------------------------------------------------------------------
    # Changement de variante
    # -----------------------------------------------------------------------

    def change_preset_letter(preset_name: str):
        def handler(e):
            new_letter = e.control.value

            new_letters = {
                **preset_letters,
                preset_name: new_letter,
            }

            set_preset_letters(new_letters)

            # Si ce preset est actuellement actif,
            # la nouvelle variante remplace immédiatement
            # la sélection actuelle.
            if active_preset is not None:
                active_name, _ = active_preset

                if active_name == preset_name:
                    preset_ids = get_preset_ids(
                        preset_name,
                        new_letter,
                    )

                    state.selected_program_ids = get_ordered_ids(
                        preset_ids
                    )

                    set_active_preset(
                        (preset_name, new_letter)
                    )

        return handler

    # -----------------------------------------------------------------------
    # Réinitialisation
    # -----------------------------------------------------------------------

    def clear_selection(e):
        state.selected_program_ids = ()

        set_active_preset(None)

        set_preset_letters(
            {
                "Dos": "A",
                "Pectoraux": "A",
                "Jambes": "A",
            }
        )

        state.status_message = "Sélection réinitialisée."

    # -----------------------------------------------------------------------
    # Lancement de la séance
    # -----------------------------------------------------------------------

    def launch_workout(e):
        if not state.selected_program_ids:
            state.status_message = "Sélectionnez au moins un programme."
            return

        services.workout.start(state)
        page.navigate("/home/workout/active")

    # -----------------------------------------------------------------------
    # Sélection actuelle
    # -----------------------------------------------------------------------

    selected_labels = [
        program.name
        for program in programs
        if program.id in selected_ids
    ]

    # -----------------------------------------------------------------------
    # Cartes des presets
    # -----------------------------------------------------------------------

    preset_cards = []

    for preset_name, variants in PRESETS.items():
        current_letter = preset_letters[preset_name]

        is_active = (
            active_preset is not None
            and active_preset == (preset_name, current_letter)
        )

        # -------------------------------------------------------------------
        # Scale
        # -------------------------------------------------------------------

        preset_scale = (
            SELECTED_SCALE
            if is_active
            else DEFAULT_SCALE
        )

        preset_ids = get_preset_ids(
            preset_name,
            current_letter,
        )

        preset_program_names = [
            get_program_name(program_id)
            for program_id in preset_ids
        ]

        # -------------------------------------------------------------------
        # Apparence
        # -------------------------------------------------------------------

        if is_active:
            preset_border = ft.Border.all(
                width=SELECTED_BORDER_WIDTH,
                color=app_theme.colors.primary,
            )
        else:
            preset_border = ft.Border.all(
                width=DEFAULT_BORDER_WIDTH,
                color=app_theme.colors.text_muted,
            )

        preset_container = ft.Container(
            key=f"preset-{preset_name}",
            padding=app_theme.dimensions.spacing_md,
            border=preset_border,
            border_radius=12,
            bgcolor=app_theme.colors.surface,

            # ---------------------------------------------------------------
            # Scale basée directement sur la sélection.
            # ---------------------------------------------------------------

            scale=preset_scale,

            animate_scale=ft.Animation(
                duration=ANIMATION_DURATION,
                curve=ft.AnimationCurve.EASE_OUT,
            ),

            ink=True,
            ink_color=app_theme.colors.surface_elevated,
        )

        # -------------------------------------------------------------------
        # Clic
        # -------------------------------------------------------------------

        preset_container.on_click = select_preset(
            preset_name
        )

        # -------------------------------------------------------------------
        # Contenu
        # -------------------------------------------------------------------

        preset_container.content = ft.Column(
            controls=[
                # -----------------------------------------------------------
                # En-tête
                # -----------------------------------------------------------

                ft.Row(
                    controls=[
                        ft.Text(
                            value=preset_name,
                            size=app_theme.typography.title_size,
                            weight=ft.FontWeight.BOLD,
                            color=app_theme.colors.text_primary,
                        ),
                        ft.Container(
                            expand=True,
                        ),
                        ft.Text(
                            value=(
                                "✓ Sélectionné"
                                if is_active
                                else "PRESET"
                            ),
                            size=app_theme.typography.small_size,
                            weight=ft.FontWeight.BOLD,
                            color=(
                                app_theme.colors.primary
                                if is_active
                                else app_theme.colors.text_muted
                            ),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),

                # -----------------------------------------------------------
                # Variante
                # -----------------------------------------------------------

                ft.Dropdown(
                    label="Variante",
                    value=current_letter,
                    options=[
                        ft.DropdownOption(
                            key=letter,
                            text=f"Variante {letter}",
                        )
                        for letter in variants
                    ],
                    on_select=change_preset_letter(
                        preset_name
                    ),
                    width=160,
                ),

                # -----------------------------------------------------------
                # Programmes inclus
                # -----------------------------------------------------------

                ft.Text(
                    value=(
                        "Programmes : "
                        + ", ".join(
                            str(program_id)
                            for program_id in preset_ids
                        )
                    ),
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_secondary,
                ),

                ft.Text(
                    value=" · ".join(
                        preset_program_names
                    ),
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_muted,
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),

                # -----------------------------------------------------------
                # Indication
                # -----------------------------------------------------------

                ft.Text(
                    value=(
                        "Cette sélection remplacera "
                        "la sélection actuelle."
                    ),
                    size=app_theme.typography.small_size,
                    color=app_theme.colors.text_muted,
                    italic=True,
                ),
            ],
            spacing=app_theme.dimensions.spacing_sm,
        )

        preset_cards.append(
            preset_container
        )

    # -----------------------------------------------------------------------
    # Résumé
    # -----------------------------------------------------------------------

    summary = SystemWindow(
        title="Sélection actuelle",
        content=ft.Column(
            controls=[
                ft.Text(
                    value=(
                        "Aucun programme sélectionné."
                        if not selected_labels
                        else " - ".join(selected_labels)
                    ),
                    color=app_theme.colors.text_primary,
                ),
                ft.Text(
                    value=(
                        f"{len(selected_ids)} programme(s) sélectionné(s)."
                        if selected_ids
                        else (
                            "Sélectionnez un preset ou "
                            "choisissez vos programmes manuellement."
                        )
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

    # -----------------------------------------------------------------------
    # Séance en cours
    # -----------------------------------------------------------------------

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

    # -----------------------------------------------------------------------
    # Liste des programmes
    # -----------------------------------------------------------------------

    program_cards = []

    for program in programs:
        checked = program.id in selected_ids
        exercise_count = len(program.exercises)

        first_exercise = (
            program.exercises[0].exercise_id
            if program.exercises
            else None
        )

        # ---------------------------------------------------------------
        # Scale basée directement sur la sélection.
        # ---------------------------------------------------------------

        program_scale = (
            SELECTED_SCALE
            if checked
            else DEFAULT_SCALE
        )

        # ---------------------------------------------------------------
        # Bordure de sélection
        # ---------------------------------------------------------------

        if checked:
            program_border = ft.Border.all(
                width=SELECTED_BORDER_WIDTH,
                color=app_theme.colors.primary,
            )
        else:
            program_border = ft.Border.all(
                width=DEFAULT_BORDER_WIDTH,
                color=app_theme.colors.text_muted,
            )

        # ---------------------------------------------------------------
        # Carte programme
        # ---------------------------------------------------------------

        program_container = ft.Container(
            key=f"program-{program.id}",
            border=program_border,
            border_radius=12,
            bgcolor=app_theme.colors.surface,
            padding=app_theme.dimensions.spacing_md,

            # ---------------------------------------------------------------
            # Scale basée sur la sélection.
            # ---------------------------------------------------------------

            scale=program_scale,

            animate_scale=ft.Animation(
                duration=ANIMATION_DURATION,
                curve=ft.AnimationCurve.EASE_OUT,
            ),

            ink=True,
            ink_color=app_theme.colors.surface_elevated,
        )

        # ---------------------------------------------------------------
        # Clic
        # ---------------------------------------------------------------

        program_container.on_click = click_program_card(
            program.id
        )

        # ---------------------------------------------------------------
        # Contenu
        # ---------------------------------------------------------------

        program_container.content = ft.Column(
            controls=[
                # -----------------------------------------------------------
                # En-tête
                # -----------------------------------------------------------

                ft.Row(
                    controls=[
                        ft.Text(
                            value=program.name,
                            size=app_theme.typography.title_size,
                            weight=ft.FontWeight.BOLD,
                            color=app_theme.colors.text_primary,
                        ),
                        ft.Container(
                            expand=True,
                        ),
                        ft.Text(
                            value=(
                                "✓ Sélectionné"
                                if checked
                                else ""
                            ),
                            size=app_theme.typography.small_size,
                            weight=ft.FontWeight.BOLD,
                            color=app_theme.colors.primary,
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),

                # -----------------------------------------------------------
                # Checkbox
                # -----------------------------------------------------------

                ft.Checkbox(
                    label="Inclure ce programme",
                    value=checked,
                    on_change=toggle_program(program.id),
                ),

                # -----------------------------------------------------------
                # Description
                # -----------------------------------------------------------

                ft.Text(
                    value=program.description,
                    size=app_theme.typography.body_size,
                    color=app_theme.colors.text_secondary,
                ),

                # -----------------------------------------------------------
                # Informations
                # -----------------------------------------------------------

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
        )

        program_cards.append(
            program_container
        )

    # -----------------------------------------------------------------------
    # Contenu principal
    # -----------------------------------------------------------------------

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
                    "Sélectionnez un preset ou choisissez "
                    "vos programmes individuellement."
                ),
                size=app_theme.typography.body_size,
                color=app_theme.colors.text_secondary,
                text_align=ft.TextAlign.CENTER,
            ),

            *(
                [warning]
                if warning is not None
                else []
            ),

            # ---------------------------------------------------------------
            # PRESETS
            # ---------------------------------------------------------------

            SystemWindow(
                title="Presets",
                content=ft.Column(
                    controls=[
                        ft.Text(
                            value=(
                                "Un preset remplace la sélection actuelle "
                                "par les programmes correspondants."
                            ),
                            size=app_theme.typography.small_size,
                            color=app_theme.colors.text_muted,
                        ),
                        *preset_cards,
                    ],
                    spacing=app_theme.dimensions.spacing_sm,
                ),
            ),

            # ---------------------------------------------------------------
            # SÉLECTION MANUELLE
            # ---------------------------------------------------------------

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

    # -----------------------------------------------------------------------
    # Navigation
    # -----------------------------------------------------------------------

    def go_right():
        page.navigate("/home")

    content = SwipeNavigator(
        SystemWindow(
            title="Séances disponibles",
            content=main_content,
        ),
        on_swipe_left=go_right,
    )

    return page_content_shell(
        route=ft.use_view_path(),
        content=content,
        show_navigation=False,
        can_pop=True,
    )
