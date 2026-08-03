"""Smoke tests de la couche SQLite."""

from src.data.database import connection, initialize_database
from src.data.repositories import exercise_repository, program_repository


def test_database_initialization_and_seed():
    initialize_database()

    with connection() as conn:
        version = conn.execute(
            "SELECT version FROM schema_version WHERE id = 1"
        ).fetchone()["version"]

    assert version == 4
    assert len(exercise_repository.list_all()) == 10
    assert len(program_repository.list_all()) == 4
    assert len(program_repository.list_exercises(1)) == 4
