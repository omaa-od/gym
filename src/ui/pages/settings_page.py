"""Test minimal de dialogue Flet."""

from __future__ import annotations

import flet as ft


@ft.component
def SettingsPage():
    """Page minimale pour tester un AlertDialog."""

    page = ft.context.page

    print("\n========== SETTINGS TEST ==========")
    print(f"[DEBUG] page = {page}")

    def open_dialog(e: ft.Event[ft.Button]) -> None:
        print("\n[DEBUG] >>> open_dialog()")
        print("[DEBUG] création du AlertDialog")

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Test de dialogue"),
            content=ft.Text(
                "Si tu vois cette fenêtre, "
                "les dialogues Flet fonctionnent."
            ),
            actions=[
                ft.TextButton(
                    content="Fermer",
                    on_click=lambda e: page.pop_dialog(),
                ),
            ],
        )

        print(f"[DEBUG] dialog = {dialog}")
        print(f"[DEBUG] overlay AVANT = {page.overlay}")

        page.show_dialog(dialog)

        print(f"[DEBUG] overlay APRÈS = {page.overlay}")
        print("[DEBUG] <<< open_dialog()")

    return ft.Column(
        controls=[
            ft.Text(
                "TEST DIALOGUE FLET",
                size=30,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(
                "Cette page ne fait absolument rien "
                "d'autre que tester AlertDialog."
            ),
            ft.Divider(),
            ft.Button(
                content="OUVRIR LE DIALOGUE",
                on_click=open_dialog,
            ),
        ],
    )
