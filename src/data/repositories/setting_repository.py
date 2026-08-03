"""Réglages persistants sérialisés en JSON."""

from __future__ import annotations

import json
import time
from typing import Any

from src.data.database import connection, transaction


def get(key: str, default: Any = None) -> Any:
    with connection() as conn:
        row = conn.execute(
            "SELECT value_json FROM app_setting WHERE key = ?",
            (key,),
        ).fetchone()
    return json.loads(row["value_json"]) if row else default


def set_value(key: str, value: Any) -> None:
    payload = json.dumps(value, ensure_ascii=False)
    with transaction() as conn:
        conn.execute(
            """
            INSERT INTO app_setting (key, value_json, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET
                value_json = excluded.value_json,
                updated_at = excluded.updated_at
            """,
            (key, payload, int(time.time())),
        )


def delete(key: str) -> bool:
    with transaction() as conn:
        cursor = conn.execute("DELETE FROM app_setting WHERE key = ?", (key,))
        return cursor.rowcount > 0


def list_all() -> dict[str, Any]:
    with connection() as conn:
        rows = conn.execute(
            "SELECT key, value_json FROM app_setting ORDER BY key"
        ).fetchall()
    return {row["key"]: json.loads(row["value_json"]) for row in rows}
