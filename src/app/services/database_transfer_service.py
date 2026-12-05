"""Import et export de la base SQLite de l'application."""

from __future__ import annotations

import os
import sqlite3
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from data.paths import BACKUP_DIRECTORY, DATABASE_PATH, EXPORT_DIRECTORY


SQLITE_HEADER = b"SQLite format 3\x00"

REQUIRED_TABLES = frozenset(
    {
        "schema_version",
        "exercise",
        "program",
        "program_exercise",
        "workout",
        "workout_program",
        "set_log",
        "app_setting",
    }
)


class DatabaseTransferError(Exception):
    """Erreur générique lors d'un import ou d'un export."""


class InvalidDatabaseError(DatabaseTransferError):
    """La base fournie n'est pas une base SQLite Gym valide."""


class IncompatibleDatabaseError(DatabaseTransferError):
    """La base SQLite est valide mais incompatible avec le schéma courant."""


@dataclass(frozen=True)
class DatabaseValidation:
    """Résultat de la validation d'une base SQLite."""

    schema_version: int
    tables: frozenset[str]


@dataclass(frozen=True)
class DatabaseImportResult:
    """Résultat d'un import de base."""

    database_path: Path
    safety_backup_path: Path


class DatabaseTransferService:
    """Service métier de transfert de la base SQLite.

    Le service ne dépend pas de Flet. Il travaille uniquement avec des
    fichiers SQLite et des octets. L'interface graphique peut donc choisir
    librement le mécanisme de sélection/enregistrement des fichiers.

    Les opérations d'export utilisent ``sqlite3.Connection.backup()`` afin
    d'obtenir une copie cohérente de la base, notamment lorsque SQLite
    fonctionne avec son journal WAL.

    Les imports sont d'abord écrits dans un fichier temporaire situé dans
    le même répertoire que la base principale. La base candidate est ensuite
    validée avant qu'une sauvegarde de sécurité de la base courante soit
    créée et que le remplacement atomique soit effectué.
    """

    def __init__(
        self,
        *,
        database_path: Path = DATABASE_PATH,
        export_directory: Path = EXPORT_DIRECTORY,
        backup_directory: Path = BACKUP_DIRECTORY,
    ) -> None:
        self.database_path = Path(database_path)
        self.export_directory = Path(export_directory)
        self.backup_directory = Path(backup_directory)

    # ------------------------------------------------------------------
    # API publique : export
    # ------------------------------------------------------------------

    def export_bytes(self) -> bytes:
        """Retourne une copie SQLite cohérente de la base sous forme d'octets.

        Cette méthode est destinée notamment aux plateformes où Flet ne
        fournit pas directement un chemin local exploitable, comme certains
        scénarios Android.
        """

        self._ensure_database_exists()

        with tempfile.TemporaryDirectory(
            prefix=".gym-export-",
            dir=self.database_path.parent,
        ) as temporary_directory:
            temporary_path = Path(temporary_directory) / "workouts.db"

            self._backup_database(
                source=self.database_path,
                destination=temporary_path,
            )

            self.validate_path(temporary_path)

            try:
                return temporary_path.read_bytes()
            except OSError as exc:
                raise DatabaseTransferError(
                    "Impossible de lire la copie SQLite exportée."
                ) from exc

    def export_to_path(self, destination: Path) -> Path:
        """Exporte la base SQLite vers ``destination``.

        Le fichier produit est un véritable fichier SQLite ``.db`` et ne
        contient aucun conteneur propriétaire de l'application.
        """

        self._ensure_database_exists()

        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)

        temporary_path = self._temporary_sibling_path(
            destination,
            prefix=".",
            suffix=".exporting",
        )

        try:
            self._backup_database(
                source=self.database_path,
                destination=temporary_path,
            )

            self.validate_path(temporary_path)

            os.replace(temporary_path, destination)
            return destination

        except DatabaseTransferError:
            self._remove_if_exists(temporary_path)
            raise
        except OSError as exc:
            self._remove_if_exists(temporary_path)
            raise DatabaseTransferError(
                f"Impossible d'exporter la base vers « {destination} »."
            ) from exc

    def export_to_default_directory(
        self,
        *,
        filename: str | None = None,
    ) -> Path:
        """Exporte la base dans le répertoire d'export de l'application."""

        self.export_directory.mkdir(parents=True, exist_ok=True)

        if filename is None:
            filename = self.default_export_filename()

        destination = self.export_directory / self._normalise_database_filename(
            filename
        )

        return self.export_to_path(destination)

    def default_export_filename(self) -> str:
        """Retourne un nom de fichier d'export daté."""

        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return f"gym-backup-{timestamp}.db"

    # ------------------------------------------------------------------
    # API publique : validation
    # ------------------------------------------------------------------

    def validate_bytes(self, data: bytes) -> DatabaseValidation:
        """Valide une base SQLite fournie sous forme d'octets."""

        if not data:
            raise InvalidDatabaseError(
                "Le fichier sélectionné est vide."
            )

        with tempfile.TemporaryDirectory(
            prefix=".gym-validation-",
            dir=self.database_path.parent,
        ) as temporary_directory:
            temporary_path = Path(temporary_directory) / "candidate.db"

            try:
                temporary_path.write_bytes(data)
            except OSError as exc:
                raise DatabaseTransferError(
                    "Impossible de préparer la base à valider."
                ) from exc

            return self.validate_path(temporary_path)

    def validate_path(self, path: Path) -> DatabaseValidation:
        """Valide complètement une base SQLite Gym existante.

        La validation vérifie :

        1. la présence de l'en-tête SQLite ;
        2. l'intégrité interne SQLite ;
        3. les contraintes de clés étrangères ;
        4. la présence de toutes les tables attendues ;
        5. la présence de ``schema_version`` ;
        6. la compatibilité avec le schéma courant.
        """

        path = Path(path)

        if not path.exists():
            raise InvalidDatabaseError(
                f"Base SQLite introuvable : {path}"
            )

        if not path.is_file():
            raise InvalidDatabaseError(
                f"Le chemin fourni n'est pas un fichier : {path}"
            )

        try:
            with path.open("rb") as file:
                header = file.read(len(SQLITE_HEADER))
        except OSError as exc:
            raise DatabaseTransferError(
                f"Impossible de lire la base SQLite : {path}"
            ) from exc

        if header != SQLITE_HEADER:
            raise InvalidDatabaseError(
                "Le fichier sélectionné n'est pas une base SQLite valide."
            )

        expected_schema_version = self._current_schema_version()

        connection: sqlite3.Connection | None = None

        try:
            connection = sqlite3.connect(
                path,
                timeout=5.0,
                isolation_level=None,
            )
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("PRAGMA busy_timeout = 5000")

            self._validate_sqlite_integrity(connection)

            tables = frozenset(
                row[0]
                for row in connection.execute(
                    """
                    SELECT name
                    FROM sqlite_master
                    WHERE type = 'table'
                    """
                ).fetchall()
            )

            missing_tables = REQUIRED_TABLES - tables

            if missing_tables:
                missing = ", ".join(sorted(missing_tables))
                raise InvalidDatabaseError(
                    "La base SQLite ne possède pas toutes les tables "
                    f"requises par Gym : {missing}."
                )

            row = connection.execute(
                """
                SELECT version
                FROM schema_version
                WHERE id = 1
                """
            ).fetchone()

            if row is None:
                raise InvalidDatabaseError(
                    "La table schema_version ne contient pas la version "
                    "du schéma principal."
                )

            schema_version = int(row[0])

            if schema_version < 1:
                raise IncompatibleDatabaseError(
                    f"Version de schéma invalide : {schema_version}."
                )

            if schema_version > expected_schema_version:
                raise IncompatibleDatabaseError(
                    "La base provient d'une version plus récente de Gym : "
                    f"{schema_version}. "
                    f"Cette application connaît uniquement la version "
                    f"{expected_schema_version}."
                )

            return DatabaseValidation(
                schema_version=schema_version,
                tables=tables,
            )

        except sqlite3.DatabaseError as exc:
            raise InvalidDatabaseError(
                "Impossible de lire correctement la base SQLite."
            ) from exc
        finally:
            if connection is not None:
                connection.close()

    # ------------------------------------------------------------------
    # API publique : import
    # ------------------------------------------------------------------
    def list_backups(self) -> list[Path]:
        """Retourne les sauvegardes disponibles, de la plus récente à la plus ancienne."""
        if not self.backup_directory.exists():
            return []

        try:
            backups = [
                path
                for path in self.backup_directory.glob(
                    "workouts-before-import-*.db"
                )
                if path.is_file()
            ]

            return sorted(
                backups,
                key=lambda path: path.stat().st_mtime,
                reverse=True,
            )

        except OSError as exc:
            raise DatabaseTransferError(
                "Impossible de lire le répertoire des sauvegardes."
            ) from exc

    def restore_backup(
        self,
        backup_path: Path,
    ) -> DatabaseImportResult:
        """Restaure une sauvegarde interne de l'application."""

        backup_path = Path(backup_path)

        try:
            backup_resolved = backup_path.resolve()
            backup_directory_resolved = (
                self.backup_directory.resolve()
            )
        except OSError as exc:
            raise DatabaseTransferError(
                "Impossible de déterminer le chemin de la sauvegarde."
            ) from exc

        if backup_resolved.parent != backup_directory_resolved:
            raise DatabaseTransferError(
                "La sauvegarde sélectionnée ne se trouve pas dans le "
                "répertoire officiel des sauvegardes."
            )

        if not backup_resolved.name.startswith(
            "workouts-before-import-"
        ) or backup_resolved.suffix.lower() != ".db":
            raise DatabaseTransferError(
                "Le fichier sélectionné n'est pas une sauvegarde Gym valide."
            )

        return self.import_from_path(backup_resolved)

    def import_bytes(self, data: bytes) -> DatabaseImportResult:
        """Importe une base SQLite fournie sous forme d'octets.

        Une sauvegarde de sécurité de la base actuelle est créée avant le
        remplacement. La base importée n'est jamais installée avant d'avoir
        passé toutes les validations.
        """

        if not data:
            raise InvalidDatabaseError(
                "Le fichier sélectionné est vide."
            )

        temporary_path = self._temporary_sibling_path(
            self.database_path,
            prefix=".gym-import-",
            suffix=".db",
        )

        try:
            temporary_path.write_bytes(data)

            # Vérification initiale de la base importée.
            self.validate_path(temporary_path)

            # Mise à niveau vers la dernière version connue.
            self._upgrade_candidate_database(temporary_path)

            # Vérification finale après migration.
            self.validate_path(temporary_path)

            return self._install_validated_database(temporary_path)

        except (DatabaseTransferError, OSError):
            self._remove_if_exists(temporary_path)
            raise

    def import_from_path(self, source: Path) -> DatabaseImportResult:
        """Importe une base SQLite depuis un fichier existant."""

        source = Path(source)

        if not source.exists():
            raise InvalidDatabaseError(
                f"Fichier SQLite introuvable : {source}"
            )

        if not source.is_file():
            raise InvalidDatabaseError(
                f"Le chemin fourni n'est pas un fichier : {source}"
            )

        try:
            source_resolved = source.resolve()
            database_resolved = self.database_path.resolve()

            if source_resolved == database_resolved:
                raise DatabaseTransferError(
                    "Le fichier source est déjà la base active de l'application."
                )
        except OSError as exc:
            raise DatabaseTransferError(
                "Impossible de déterminer le chemin réel du fichier source."
            ) from exc

        self.validate_path(source)

        temporary_path = self._temporary_sibling_path(
            self.database_path,
            prefix=".gym-import-",
            suffix=".db",
        )

        try:
            self._copy_database_file(
                source=source,
                destination=temporary_path,
            )
            # Vérification initiale de la copie temporaire.
            self.validate_path(temporary_path)

            # Mise à niveau vers la dernière version connue.
            self._upgrade_candidate_database(temporary_path)

            # Vérification finale après migration.
            self.validate_path(temporary_path)

            return self._install_validated_database(temporary_path)

        except (DatabaseTransferError, OSError):
            self._remove_if_exists(temporary_path)
            raise

    # ------------------------------------------------------------------
    # Installation
    # ------------------------------------------------------------------

    def _install_validated_database(
        self,
        candidate: Path,
    ) -> DatabaseImportResult:
        """Installe une base candidate déjà validée."""

        if not candidate.exists():
            raise DatabaseTransferError(
                "La base candidate n'existe plus au moment de l'installation."
            )

        safety_backup = self._create_safety_backup()

        try:
            self._prepare_database_for_replacement()

            os.replace(candidate, self.database_path)

            self._remove_wal_files()

            return DatabaseImportResult(
                database_path=self.database_path,
                safety_backup_path=safety_backup,
            )

        except OSError as exc:
            self._remove_if_exists(candidate)

            raise DatabaseTransferError(
                "Impossible de remplacer la base active. "
                f"La sauvegarde de sécurité est disponible ici : "
                f"{safety_backup}"
            ) from exc

    def _create_safety_backup(self) -> Path:
        """Crée une sauvegarde SQLite cohérente avant un import."""

        self._ensure_database_exists()

        self.backup_directory.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        destination = (
            self.backup_directory
            / f"workouts-before-import-{timestamp}.db"
        )

        temporary_path = self._temporary_sibling_path(
            destination,
            prefix=".",
            suffix=".backup",
        )

        try:
            self._backup_database(
                source=self.database_path,
                destination=temporary_path,
            )

            self.validate_path(temporary_path)

            os.replace(temporary_path, destination)

            return destination

        except (DatabaseTransferError, OSError):
            self._remove_if_exists(temporary_path)
            raise

    # ------------------------------------------------------------------
    # SQLite
    # ------------------------------------------------------------------

    @staticmethod
    def _backup_database(
        *,
        source: Path,
        destination: Path,
    ) -> None:
        """Crée une sauvegarde SQLite cohérente avec l'API backup()."""

        source_connection: sqlite3.Connection | None = None
        destination_connection: sqlite3.Connection | None = None

        try:
            destination.parent.mkdir(parents=True, exist_ok=True)

            if destination.exists():
                destination.unlink()

            source_connection = sqlite3.connect(
                source,
                timeout=5.0,
                isolation_level=None,
            )
            source_connection.execute(
                "PRAGMA busy_timeout = 5000"
            )

            destination_connection = sqlite3.connect(
                destination,
                timeout=5.0,
                isolation_level=None,
            )
            destination_connection.execute(
                "PRAGMA busy_timeout = 5000"
            )

            source_connection.backup(
                destination_connection,
                pages=-1,
                sleep=0.1,
            )

        except sqlite3.DatabaseError as exc:
            raise DatabaseTransferError(
                "SQLite n'a pas pu créer une copie cohérente de la base."
            ) from exc
        except OSError as exc:
            raise DatabaseTransferError(
                f"Impossible de créer la sauvegarde : {destination}"
            ) from exc
        finally:
            if destination_connection is not None:
                destination_connection.close()

            if source_connection is not None:
                source_connection.close()

    @staticmethod
    def _copy_database_file(
        *,
        source: Path,
        destination: Path,
    ) -> None:
        """Copie physiquement une base source déjà validée.

        Cette méthode est utilisée uniquement pour préparer un candidat
        d'import. L'export de la base active utilise toujours SQLite
        ``backup()``.
        """

        try:
            destination.parent.mkdir(parents=True, exist_ok=True)

            if destination.exists():
                destination.unlink()

            with source.open("rb") as source_file:
                with destination.open("wb") as destination_file:
                    while True:
                        chunk = source_file.read(1024 * 1024)

                        if not chunk:
                            break

                        destination_file.write(chunk)

                    destination_file.flush()
                    os.fsync(destination_file.fileno())

        except OSError as exc:
            raise DatabaseTransferError(
                "Impossible de préparer le fichier SQLite à importer."
            ) from exc

    @staticmethod
    def _validate_sqlite_integrity(
        connection: sqlite3.Connection,
    ) -> None:
        """Vérifie l'intégrité interne et les clés étrangères."""

        quick_check_rows = connection.execute(
            "PRAGMA quick_check"
        ).fetchall()

        if not quick_check_rows:
            raise InvalidDatabaseError(
                "SQLite n'a retourné aucun résultat d'intégrité."
            )

        for row in quick_check_rows:
            result = str(row[0])

            if result.lower() != "ok":
                raise InvalidDatabaseError(
                    f"L'intégrité SQLite est invalide : {result}"
                )

        foreign_key_errors = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if foreign_key_errors:
            raise InvalidDatabaseError(
                "La base contient des violations de clés étrangères."
            )

    @staticmethod
    def _current_schema_version() -> int:
        """Retourne la dernière version connue du schéma."""

        from data.migrations import MIGRATIONS

        if not MIGRATIONS:
            raise DatabaseTransferError(
                "Aucune migration SQLite n'est définie."
            )

        return max(version for version, _name, _migration in MIGRATIONS)

    def _prepare_database_for_replacement(self) -> None:
        """Termine proprement le journal WAL avant remplacement."""

        if not self.database_path.exists():
            return

        connection: sqlite3.Connection | None = None

        try:
            connection = sqlite3.connect(
                self.database_path,
                timeout=5.0,
                isolation_level=None,
            )
            connection.execute(
                "PRAGMA busy_timeout = 5000"
            )

            connection.execute("PRAGMA wal_checkpoint(PASSIVE)")
            result = connection.execute(
                "PRAGMA wal_checkpoint(TRUNCATE)"
            ).fetchone()

            if result is not None and int(result[0]) != 0:
                raise DatabaseTransferError(
                    "SQLite ne peut pas verrouiller correctement la base "
                    "pour son remplacement. Une opération utilise "
                    "probablement encore la base. Fermez les écrans/séances "
                    "actifs puis réessayez."
                )

        except sqlite3.DatabaseError as exc:
            raise DatabaseTransferError(
                "Impossible de préparer la base actuelle avant son "
                "remplacement."
            ) from exc
        finally:
            if connection is not None:
                connection.close()

    def _remove_wal_files(self) -> None:
        """Supprime les fichiers WAL/SHM résiduels de la base active."""

        for suffix in ("-wal", "-shm"):
            self._remove_if_exists(
                Path(f"{self.database_path}{suffix}")
            )

    # ------------------------------------------------------------------
    # Utilitaires
    # ------------------------------------------------------------------

    def _ensure_database_exists(self) -> None:
        """Vérifie que la base principale existe."""

        if not self.database_path.exists():
            raise DatabaseTransferError(
                f"La base principale est introuvable : "
                f"{self.database_path}"
            )

        if not self.database_path.is_file():
            raise DatabaseTransferError(
                f"Le chemin de la base principale n'est pas un fichier : "
                f"{self.database_path}"
            )

    @staticmethod
    def _temporary_sibling_path(
        path: Path,
        *,
        prefix: str,
        suffix: str,
    ) -> Path:
        """Crée un nom temporaire dans le même répertoire que ``path``."""

        path.parent.mkdir(parents=True, exist_ok=True)

        file_descriptor, temporary_name = tempfile.mkstemp(
            prefix=f"{prefix}{path.stem}-",
            suffix=suffix,
            dir=path.parent,
        )

        os.close(file_descriptor)

        temporary_path = Path(temporary_name)

        DatabaseTransferService._remove_if_exists(
            temporary_path
        )

        return temporary_path

    @staticmethod
    def _normalise_database_filename(filename: str) -> str:
        """Normalise un nom d'export vers l'extension SQLite ``.db``."""

        cleaned = filename.strip()

        if not cleaned:
            raise DatabaseTransferError(
                "Le nom du fichier d'export ne peut pas être vide."
            )

        if not cleaned.lower().endswith(".db"):
            cleaned += ".db"

        return cleaned

    @staticmethod
    def _remove_if_exists(path: Path) -> None:
        """Supprime silencieusement un fichier s'il existe."""

        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass

    
    @staticmethod
    def _upgrade_candidate_database(path: Path) -> int:
        """Met à niveau une base temporaire avant son installation.

        La migration est effectuée dans une transaction SQLite.
        En cas d'échec, toutes les modifications sont annulées.
        """

        from data.migrations import apply_migrations_to_connection

        connection: sqlite3.Connection | None = None

        try:
            connection = sqlite3.connect(
                path,
                timeout=5.0,
                isolation_level=None,
            )
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("PRAGMA busy_timeout = 5000")

            connection.execute("BEGIN IMMEDIATE")

            version = apply_migrations_to_connection(connection)

            connection.commit()

            return version

        except Exception as exc:
            if connection is not None and connection.in_transaction:
                connection.rollback()

            raise DatabaseTransferError(
                "Impossible de mettre à niveau la base importée. "
                f"Erreur SQLite : {type(exc).__name__}: {exc}. "     # DEBUG
                "La base active n'a pas été modifiée."
            ) from exc

        finally:
            if connection is not None:
                connection.close()
