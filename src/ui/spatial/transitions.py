"""Transitions communes de l'espace spatial."""

from __future__ import annotations

import flet as ft


class SpatialTransitions:
    """Configuration centrale des transitions spatiales."""

    duration = ft.Duration(milliseconds=420)

    curve = ft.AnimationCurve.EASE_OUT_CUBIC

    @classmethod
    def next_page_kwargs(cls) -> dict:
        return {
            "animation_duration": cls.duration,
            "animation_curve": cls.curve,
        }

    @classmethod
    def previous_page_kwargs(cls) -> dict:
        return {
            "animation_duration": cls.duration,
            "animation_curve": cls.curve,
        }

    @classmethod
    def go_to_page_kwargs(cls) -> dict:
        return {
            "animation_duration": cls.duration,
            "animation_curve": cls.curve,
        }