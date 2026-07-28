import os
from pathlib import Path


def find_project_root():
    """
    Cherche automatiquement la racine du projet.

    On cherche un dossier contenant :
    - pyproject.toml
    - ou assets/

    Cela permet de fonctionner avec votre structure actuelle
    et avec une future structure utilisant src/.
    """

    current = Path(__file__).resolve()

    for parent in [current.parent, *current.parents]:

        if (
            (parent / "pyproject.toml").exists()
            or (parent / "assets").exists()
        ):
            return parent

    # Fallback de sécurité
    return current.parents[2]


# Racine du projet
PROJECT_ROOT = find_project_root()


# ============================================================
# ANCIEN STOCKAGE
# ============================================================

# Votre ancienne base SQLite.
#
# Elle sert uniquement pendant la première migration.
LEGACY_DATA_DIR = PROJECT_ROOT / "data"

LEGACY_DB_PATH = (
    LEGACY_DATA_DIR / "workouts.db"
)


# ============================================================
# SEED
# ============================================================

# Les JSON qui servent à initialiser SQLite.
SEED_DIR = (
    PROJECT_ROOT
    / "assets"
    / "seed"
)

EXERCISES_SEED_PATH = (
    SEED_DIR
    / "exercises.json"
)

PROGRAMS_SEED_PATH = (
    SEED_DIR
    / "programs.json"
)


# ============================================================
# STOCKAGE FLET
# ============================================================

# Flet fournit cette variable d'environnement
# lorsqu'une application est exécutée dans son environnement Flet.
#
# Sur Android :
# -> stockage privé et durable de l'application.
#
# En développement avec "flet run" :
# -> .flet/storage/data
#
# Le fallback permet également de lancer le programme
# directement avec "python".
flet_storage_data = os.getenv(
    "FLET_APP_STORAGE_DATA"
)


if flet_storage_data:

    APP_DATA_DIR = Path(
        flet_storage_data
    )

else:

    APP_DATA_DIR = (
        PROJECT_ROOT
        / ".flet"
        / "storage"
        / "data"
    )


# On s'assure que le dossier existe.
APP_DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# Base SQLite finale
DB_PATH = (
    APP_DATA_DIR
    / "workouts.db"
)


# Dossiers persistants supplémentaires
EXPORTS_DIR = (
    APP_DATA_DIR
    / "exports"
)

BACKUPS_DIR = (
    APP_DATA_DIR
    / "backups"
)


EXPORTS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

BACKUPS_DIR.mkdir(
    parents=True,
    exist_ok=True
)