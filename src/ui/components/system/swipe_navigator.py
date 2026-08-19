"""Navigation gestuelle dans les quatre directions."""

import asyncio

import flet as ft


@ft.component
def SwipeNavigator(
    content: ft.Control,
    on_swipe_left=None,
    on_swipe_right=None,
    on_swipe_up=None,
    on_swipe_down=None,
    threshold: float = 0.25,
    velocity_threshold: float = 500,
):
    page = ft.context.page

    # ---------------------------------------------------------------
    # Activation des axes
    #
    # Un axe n'est écouté que si au moins une navigation est définie
    # sur cet axe.
    #
    # Cela permet notamment à un ListView de conserver ses gestes
    # verticaux lorsque la page utilise uniquement la navigation
    # horizontale.
    # ---------------------------------------------------------------

    horizontal_enabled = (
        on_swipe_left is not None
        or on_swipe_right is not None
    )

    vertical_enabled = (
        on_swipe_up is not None
        or on_swipe_down is not None
    )

    # ---------------------------------------------------------------
    # État du déplacement
    # ---------------------------------------------------------------

    offset_x, set_offset_x = ft.use_state(0.0)
    offset_y, set_offset_y = ft.use_state(0.0)

    drag_x, set_drag_x = ft.use_state(0.0)
    drag_y, set_drag_y = ft.use_state(0.0)

    animation = ft.Animation(
        duration=240,
        curve=ft.AnimationCurve.EASE_OUT_CUBIC,
    )

    # ---------------------------------------------------------------
    # Navigation après animation
    # ---------------------------------------------------------------

    async def finish_navigation(callback, direction):
        # Lance l'animation de sortie.
        if direction == "left":
            set_offset_x(-1.0)

        elif direction == "right":
            set_offset_x(1.0)

        elif direction == "up":
            set_offset_y(-1.0)

        elif direction == "down":
            set_offset_y(1.0)

        # Laisse l'animation se terminer.
        await asyncio.sleep(0.24)

        # Très important :
        # on remet le navigateur dans son état neutre
        # AVANT de naviguer vers la nouvelle page.
        set_offset_x(0.0)
        set_offset_y(0.0)

        # Navigation réelle.
        callback()

    # ---------------------------------------------------------------
    # Début du geste
    # ---------------------------------------------------------------

    def handle_drag_start(e: ft.DragStartEvent):
        set_drag_x(0.0)
        set_drag_y(0.0)

    # ---------------------------------------------------------------
    # Geste horizontal
    # ---------------------------------------------------------------

    def handle_horizontal_update(e: ft.DragUpdateEvent):
        new_x = drag_x + e.local_delta.x
        set_drag_x(new_x)

        width = page.width or 1
        progress = new_x / width

        progress = max(-1.0, min(1.0, progress))

        set_offset_x(progress)

    # ---------------------------------------------------------------
    # Geste vertical
    # ---------------------------------------------------------------

    def handle_vertical_update(e: ft.DragUpdateEvent):
        new_y = drag_y + e.local_delta.y
        set_drag_y(new_y)

        height = page.height or 1
        progress = new_y / height

        progress = max(-1.0, min(1.0, progress))

        set_offset_y(progress)

    # ---------------------------------------------------------------
    # Fin du geste horizontal
    # ---------------------------------------------------------------

    def handle_horizontal_end(e: ft.DragEndEvent):
        velocity = e.primary_velocity or 0

        width = page.width or 1
        progress = drag_x / width

        swipe_left = (
            progress < -threshold
            or velocity < -velocity_threshold
        )

        swipe_right = (
            progress > threshold
            or velocity > velocity_threshold
        )

        if swipe_left and on_swipe_left is not None:
            page.run_task(
                finish_navigation,
                on_swipe_left,
                "left",
            )

        elif swipe_right and on_swipe_right is not None:
            page.run_task(
                finish_navigation,
                on_swipe_right,
                "right",
            )

        else:
            # Geste trop court ou direction désactivée.
            set_offset_x(0.0)

        set_drag_x(0.0)

    # ---------------------------------------------------------------
    # Fin du geste vertical
    # ---------------------------------------------------------------

    def handle_vertical_end(e: ft.DragEndEvent):
        velocity = e.primary_velocity or 0

        height = page.height or 1
        progress = drag_y / height

        swipe_up = (
            progress < -threshold
            or velocity < -velocity_threshold
        )

        swipe_down = (
            progress > threshold
            or velocity > velocity_threshold
        )

        if swipe_up and on_swipe_up is not None:
            page.run_task(
                finish_navigation,
                on_swipe_up,
                "up",
            )

        elif swipe_down and on_swipe_down is not None:
            page.run_task(
                finish_navigation,
                on_swipe_down,
                "down",
            )

        else:
            # Geste trop court ou direction désactivée.
            set_offset_y(0.0)

        set_drag_y(0.0)

    # ---------------------------------------------------------------
    # Interface
    # ---------------------------------------------------------------

    return ft.GestureDetector(
        content=ft.Container(
            content=content,
            expand=True,
            offset=ft.Offset(
                offset_x,
                offset_y,
            ),
            animate_offset=animation,
        ),
        drag_interval=0,

        # -----------------------------------------------------------
        # Horizontal
        # -----------------------------------------------------------

        on_horizontal_drag_start=(
            handle_drag_start
            if horizontal_enabled
            else None
        ),
        on_horizontal_drag_update=(
            handle_horizontal_update
            if horizontal_enabled
            else None
        ),
        on_horizontal_drag_end=(
            handle_horizontal_end
            if horizontal_enabled
            else None
        ),

        # -----------------------------------------------------------
        # Vertical
        # -----------------------------------------------------------

        on_vertical_drag_start=(
            handle_drag_start
            if vertical_enabled
            else None
        ),
        on_vertical_drag_update=(
            handle_vertical_update
            if vertical_enabled
            else None
        ),
        on_vertical_drag_end=(
            handle_vertical_end
            if vertical_enabled
            else None
        ),
    )