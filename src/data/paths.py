"""Chemins de stockage centralisés pour desktop et Android.

Les données modifiables sont stockées dans ``FLET_APP_STORAGE_DATA``.
Les assets empaquetés sont lus via ``FLET_ASSETS_DIR`` lorsqu'il existe.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = PROJECT_ROOT / "src"


def _environment_path(name: str, fallback: Path) -> Path:
    """Retourne un chemin d'environnement Flet ou son fallback local."""

    raw_value = os.getenv(name)
    return Path(raw_value).expanduser().resolve() if raw_value else fallback.resolve()


APP_DATA_DIR = _environment_path(
    "FLET_APP_STORAGE_DATA",
    PROJECT_ROOT / ".flet" / "storage" / "data",
)
APP_CACHE_DIR = _environment_path(
    "FLET_APP_STORAGE_CACHE",
    PROJECT_ROOT / ".flet" / "storage" / "cache",
)
APP_TEMP_DIR = _environment_path(
    "FLET_APP_STORAGE_TEMP",
    Path(tempfile.gettempdir()) / "gym_tracker",
)
ASSETS_DIR = _environment_path(
    "FLET_ASSETS_DIR",
    SOURCE_ROOT / "assets",
)

DATABASE_PATH = APP_DATA_DIR / "workouts.db"
EXPORT_DIRECTORY = APP_DATA_DIR / "exports"
BACKUP_DIRECTORY = APP_DATA_DIR / "backups"
CACHE_DIRECTORY = APP_CACHE_DIR
SEED_DIRECTORY = ASSETS_DIR / "seed"
EXERCISES_SEED_PATH = SEED_DIRECTORY / "exercises2.json"
PROGRAMS_SEED_PATH = SEED_DIRECTORY / "programs2.json"


def ensure_directories() -> None:
    """Crée les dossiers modifiables nécessaires à l'application."""

    for directory in (
        APP_DATA_DIR,
        APP_CACHE_DIR,
        APP_TEMP_DIR,
        EXPORT_DIRECTORY,
        BACKUP_DIRECTORY,
    ):
        directory.mkdir(parents=True, exist_ok=True)


# Alias explicites demandés par l'architecture du projet.
database_path = DATABASE_PATH
export_directory = EXPORT_DIRECTORY
backup_directory = BACKUP_DIRECTORY
cache_directory = CACHE_DIRECTORY
