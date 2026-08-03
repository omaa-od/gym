"""Diagnostic simple de la base, exécutable sans lancer Flet."""

from __future__ import annotations

from src.data.database import connection, initialize_database
from src.data.paths import DATABASE_PATH


def database_summary() -> dict[str, int | str]:
    initialize_database()
    with connection() as conn:
        version = conn.execute(
            "SELECT version FROM schema_version WHERE id = 1"
        ).fetchone()["version"]
        counts = {
            table: conn.execute(f"SELECT COUNT(*) AS count FROM {table}").fetchone()["count"]
            for table in (
                "exercise",
                "program",
                "program_exercise",
                "workout",
                "workout_program",
                "set_log",
                "app_setting",
            )
        }

    return {
        "database": str(DATABASE_PATH),
        "schema_version": version,
        **counts,
    }


if __name__ == "__main__":
    for key, value in database_summary().items():
        print(f"{key}: {value}")
