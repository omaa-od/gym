"""Page des paramètres de l'application."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import flet as ft

from app.contexts import AppStateContext, ServicesContext
from app.services.database_transfer_service import (
    DatabaseTransferError,
    IncompatibleDatabaseError,
    InvalidDatabaseError,
)
from ui.components.system.system_button import SystemButton
from ui.pages.shared import page_content_shell
from ui.theme.app_theme import app_theme



@ft.component
def SettingsPage():
    """Affiche les paramètres de l'application."""

    print("\n========== SETTINGS PAGE RENDER ==========")

    page = ft.context.page
    state = ft.use_context(AppStateContext)
    services = ft.use_context(ServicesContext)

    print(f"[DEBUG] page = {page}")
    print(f"[DEBUG] page.overlay = {page.overlay}")
    print(f"[DEBUG] state = {state}")
    print(f"[DEBUG] services = {services}")

    if state is None:
        print("[DEBUG] ERREUR: AppStateContext absent")
        raise RuntimeError("AppStateContext n'est pas disponible.")

    if services is None:
        print("[DEBUG] ERREUR: ServicesContext absent")
        raise RuntimeError("ServicesContext n'est pas disponible.")

    async def export_database(
        _event: ft.ControlEvent,
    ) -> None:
        """Exporte la base SQLite vers un fichier choisi par l'utilisateur."""

        print("\n[DEBUG] >>> export_database()")

        if state.is_loading:
            print("[DEBUG] export ignoré : state.is_loading=True")
            return

        state.is_loading = True
        state.status_message = "Préparation de l'export..."

        try:
            database_service = services.database_transfer

            print(
                "[DEBUG] database_service = "
                f"{database_service}"
            )

            print("[DEBUG] appel export_bytes()")

            data = database_service.export_bytes()

            print(
                "[DEBUG] export_bytes() terminé : "
                f"{len(data)} octets"
            )

            file_picker = ft.FilePicker()

            print("[DEBUG] création FilePicker terminée")
            print("[DEBUG] appel save_file()")

            file_path = await file_picker.save_file(
                dialog_title="Exporter la base Gym",
                file_name=database_service.default_export_filename(),
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["db"],
                src_bytes=data,
            )

            print(f"[DEBUG] save_file() → {file_path}")

            if file_path:
                state.status_message = "Base exportée avec succès."
            else:
                state.status_message = "Export annulé."

        except DatabaseTransferError as exc:
            print(
                "[DEBUG] DatabaseTransferError export : "
                f"{exc}"
            )
            state.status_message = str(exc)

        except Exception as exc:
            print(
                "[DEBUG] Exception export : "
                f"{type(exc).__name__}: {exc}"
            )
            state.status_message = (
                "Une erreur inattendue est survenue pendant l'export."
            )

        finally:
            state.is_loading = False
            print("[DEBUG] <<< export_database()")

    async def import_database(
        _event: ft.ControlEvent,
    ) -> None:
        """Importe une base SQLite sélectionnée par l'utilisateur."""

        print("\n[DEBUG] >>> import_database()")

        if state.is_loading:
            print("[DEBUG] import ignoré : state.is_loading=True")
            return

        state.is_loading = True
        state.status_message = "Sélection de la base à importer..."

        try:
            file_picker = ft.FilePicker()

            print("[DEBUG] création FilePicker terminée")
            print("[DEBUG] appel pick_files()")

            files = await file_picker.pick_files(
                dialog_title="Importer une base Gym",
                allow_multiple=False,
                with_data=True,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["db"],
            )

            print(f"[DEBUG] pick_files() → {files}")

            if not files:
                print("[DEBUG] aucun fichier sélectionné")
                state.status_message = "Import annulé."
                return

            selected_file = files[0]

            print(
                "[DEBUG] fichier sélectionné : "
                f"name={selected_file.name}, "
                f"path={selected_file.path}, "
                f"bytes={selected_file.bytes is not None}"
            )

            if selected_file.bytes is None:
                print("[DEBUG] ERREUR : selected_file.bytes=None")

                state.status_message = (
                    "Impossible de lire le fichier sélectionné."
                )
                return

            state.status_message = "Validation de la base..."

            print("[DEBUG] appel import_bytes()")

            result = services.database_transfer.import_bytes(
                selected_file.bytes
            )

            print(
                "[DEBUG] import_bytes() terminé : "
                f"{result}"
            )

            state.reset_workout()
            state.last_workout = None

            state.status_message = "Base importée avec succès."

            print(
                "[DEBUG] safety_backup_path = "
                f"{result.safety_backup_path}"
            )

        except InvalidDatabaseError as exc:
            print(
                "[DEBUG] InvalidDatabaseError import : "
                f"{exc}"
            )
            state.status_message = str(exc)

        except IncompatibleDatabaseError as exc:
            print(
                "[DEBUG] IncompatibleDatabaseError import : "
                f"{exc}"
            )
            state.status_message = str(exc)

        except DatabaseTransferError as exc:
            print(
                "[DEBUG] DatabaseTransferError import : "
                f"{exc}"
            )
            state.status_message = str(exc)

        except Exception as exc:
            print(
                "[DEBUG] Exception import : "
                f"{type(exc).__name__}: {exc}"
            )
            state.status_message = (
                "Une erreur inattendue est survenue pendant l'import."
            )

        finally:
            state.is_loading = False
            print("[DEBUG] <<< import_database()")

    def toggle_animations(
        _event: ft.ControlEvent,
    ) -> None:
        """Active ou désactive les animations de l'application."""

        print("\n[DEBUG] >>> toggle_animations()")

        print(
            "[DEBUG] animations avant = "
            f"{state.animations_enabled}"
        )

        state.animations_enabled = not state.animations_enabled

        print(
            "[DEBUG] animations après = "
            f"{state.animations_enabled}"
        )

    def change_theme(event: ft.ControlEvent) -> None:
            """Change le thème graphique de l'application."""

            state.set_theme(event.control.value)

            page.theme = app_theme.page_theme()
            page.dark_theme = app_theme.dark_page_theme()

            page.update()

    def format_backup_date(
        path: Path,
    ) -> str:
        """Formate la date de modification d'une sauvegarde."""

        try:
            modified_at = datetime.fromtimestamp(
                path.stat().st_mtime
            )
        except OSError:
            return "Date inconnue"

        return modified_at.strftime(
            "%d/%m/%Y à %H:%M:%S"
        )

    async def restore_selected_backup(
        backup: Path,
        _event: ft.ControlEvent,
    ) -> None:
        """Restaure la sauvegarde sélectionnée."""

        if state.is_loading:
            return

        print()
        print("========== RESTORE BACKUP ==========")
        print("[DEBUG] backup =", backup)
        print("[DEBUG] backup.exists() =", backup.exists())

        state.is_loading = True
        state.status_message = (
            "Restauration de la base en cours..."
        )

        try:
            result = (
                services.database_transfer
                .restore_backup(backup)
            )

            print(
                "[DEBUG] restauration terminée :",
                result,
            )

            # La base vient d'être remplacée.
            # Les données éventuellement présentes en mémoire
            # ne doivent donc plus être considérées comme valides.
            state.reset_workout()
            state.last_workout = None

            state.status_message = (
                "Base restaurée. "
                "La nouvelle base sera utilisée immédiatement."
            )

            page.pop_dialog()
            page.update()

        except InvalidDatabaseError as exc:
            print(
                "[ERROR] InvalidDatabaseError:",
                repr(exc),
            )
            state.status_message = str(exc)

        except IncompatibleDatabaseError as exc:
            print(
                "[ERROR] IncompatibleDatabaseError:",
                repr(exc),
            )
            state.status_message = str(exc)

        except DatabaseTransferError as exc:
            print(
                "[ERROR] DatabaseTransferError:",
                repr(exc),
            )
            state.status_message = str(exc)

        except Exception as exc:
            print(
                "[ERROR] restore_selected_backup:",
                repr(exc),
            )
            state.status_message = (
                "Une erreur inattendue est survenue "
                "pendant la restauration."
            )

        finally:
            state.is_loading = False

            print(
                "========== END RESTORE BACKUP =========="
            )
            print()

    def open_restore_dialog(
        _event: ft.ControlEvent,
    ) -> None:
        """Ouvre la fenêtre de sélection des sauvegardes."""

        print()
        print("========== OPEN RESTORE DIALOG ==========")
        print("[DEBUG] page =", page)
        print(
            "[DEBUG] page.overlay AVANT =",
            page.overlay,
        )
        print(
            "[DEBUG] state.is_loading =",
            state.is_loading,
        )

        if state.is_loading:
            print(
                "[DEBUG] ouverture annulée : "
                "application occupée."
            )
            return

        try:
            print("[DEBUG] appel list_backups()")

            backups = (
                services.database_transfer
                .list_backups()
            )

            print(
                "[DEBUG] list_backups() terminé :",
                len(backups),
                "sauvegarde(s)",
            )

            for index, backup in enumerate(backups):
                print(
                    f"[DEBUG] backup[{index}] = {backup} "
                    f"(exists={backup.exists()})"
                )

        except DatabaseTransferError as exc:
            print(
                "[ERROR] list_backups:",
                repr(exc),
            )

            dialog = ft.AlertDialog(
                modal=True,
                title=ft.Text("Erreur"),
                content=ft.Text(str(exc)),
                actions=[
                    ft.TextButton(
                        "Fermer",
                        on_click=lambda _event: (
                            page.pop_dialog()
                        ),
                    ),
                ],
            )

            print(
                "[DEBUG] AlertDialog erreur construit"
            )

            page.show_dialog(dialog)

            print(
                "[DEBUG] page.overlay APRÈS "
                "show_dialog =",
                page.overlay,
            )

            page.update()

            print(
                "[DEBUG] page.update() terminé"
            )

            print(
                "========== END OPEN RESTORE DIALOG =========="
            )
            print()

            return

        if not backups:
            print(
                "[DEBUG] aucune sauvegarde disponible"
            )

            dialog = ft.AlertDialog(
                modal=True,
                title=ft.Text(
                    "Restaurer une sauvegarde"
                ),
                content=ft.Text(
                    "Aucune sauvegarde interne "
                    "n'est disponible."
                ),
                actions=[
                    ft.TextButton(
                        "Fermer",
                        on_click=lambda _event: (
                            page.pop_dialog()
                        ),
                    ),
                ],
            )

            page.show_dialog(dialog)

            print(
                "[DEBUG] page.overlay APRÈS "
                "show_dialog =",
                page.overlay,
            )

            page.update()

            print(
                "[DEBUG] page.update() terminé"
            )

            print(
                "========== END OPEN RESTORE DIALOG =========="
            )
            print()

            return

        selected_backup: Path | None = None

        restore_button = ft.Button(
            content="Restaurer",
            disabled=True,
        )

        backup_controls: list[ft.ListTile] = []

        def select_backup(
            backup: Path,
            _event: ft.ControlEvent,
        ) -> None:
            """Sélectionne une sauvegarde."""

            nonlocal selected_backup

            print()
            print("========== SELECT BACKUP ==========")
            print(
                "[DEBUG] backup sélectionné =",
                backup,
            )

            selected_backup = backup

            for control in backup_controls:
                control.selected = (
                    control.data == selected_backup
                )

            restore_button.disabled = (
                selected_backup is None
            )

            print(
                "[DEBUG] selected_backup =",
                selected_backup,
            )

            print(
                "[DEBUG] restore_button.disabled =",
                restore_button.disabled,
            )

            page.update()

            print(
                "[DEBUG] page.update() terminé"
            )

            print(
                "========== END SELECT BACKUP =========="
            )
            print()

        for backup in backups:
            control = ft.ListTile(
                leading=ft.Icon(ft.Icons.BACKUP_OUTLINED),
                data=backup,
                title=ft.Text(
                    backup.name,
                ),
                subtitle=ft.Text(
                    format_backup_date(backup),
                ),
                selected=False,
                on_click=lambda event, path=backup: (
                    select_backup(path, event)
                ),
            )

            backup_controls.append(control)

        async def handle_restore(
            event: ft.ControlEvent,
        ) -> None:
            """Lance la restauration de la sauvegarde sélectionnée."""

            if selected_backup is None:
                return

            await restore_selected_backup(
                selected_backup,
                event,
            )

        restore_button.on_click = handle_restore

        content = ft.Column(
            controls=backup_controls,
            tight=True,
            scroll=ft.ScrollMode.AUTO,
        )

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Restaurer une sauvegarde"
            ),
            content=ft.Container(
                content=content,
                width=420,
                height=350,
            ),
            actions=[
                ft.TextButton(
                    "Fermer",
                    on_click=lambda _event: (
                        page.pop_dialog()
                    ),
                ),
                restore_button,
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        print("[DEBUG] AlertDialog construit")
        print(f"[DEBUG] dialog = {dialog}")

        print(
            "[DEBUG] page.overlay AVANT "
            "show_dialog =",
            page.overlay,
        )

        page.show_dialog(dialog)

        print(
            "[DEBUG] page.overlay APRÈS "
            "show_dialog =",
            page.overlay,
        )

        # Test important :
        # force explicitement le rendu après
        # l'ouverture du dialogue.
        page.update()

        print(
            "[DEBUG] page.update() terminé"
        )

        print(
            "========== END OPEN RESTORE DIALOG =========="
        )
        print()






    content = ft.Column(
        controls=[
            ft.Text(
                "Paramètres",
                size=24,
                weight=ft.FontWeight.BOLD,
            ),

            ft.Text(
                "Gestion de l'application et des données.",
                size=14,
            ),

            ft.Divider(),

            ft.Text(
                "Données",
                size=18,
                weight=ft.FontWeight.BOLD,
            ),

            SystemButton(
                content="Exporter la base",
                on_click=export_database,
                disabled=state.is_loading,
            ),

            SystemButton(
                content="Importer une base",
                on_click=import_database,
                disabled=state.is_loading,
            ),

            SystemButton(
                content="Restaurer une sauvegarde",
                on_click=open_restore_dialog,
                disabled=state.is_loading,
            ),

            ft.Divider(),

            ft.Text(
                "Interface",
                size=18,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Row(
                controls=[
                    ft.Text(
                        "Thème",
                        expand=True,
                    ),
                    ft.Dropdown(
                        width=160,
                        value=state.theme_name,
                        options=[
                            ft.dropdown.Option("blue", "Bleu"),
                            ft.dropdown.Option("yellow", "Jaune"),
                        ],
                        on_select=change_theme,
                    ),
                ],
            ),
            ft.Row(
                controls=[
                    ft.Text(
                        "Animations",
                        expand=True,
                    ),
                    ft.Switch(
                        value=state.animations_enabled,
                        on_change=toggle_animations,
                    ),
                ],
            ),

            ft.Divider(),

            ft.Text(
                state.status_message or "",
                size=14,
            ),
        ],
    )





    return page_content_shell(
    route=ft.use_view_path(),
    content=content,
    show_navigation=True,
    can_pop=True,
)

