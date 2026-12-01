"""Raw SQL on legacy tables. Parameterised only (house rule 16): values travel as %s parameters, never in the text."""

from collections.abc import Sequence
from typing import Any

from django.db import connection


def _rows(cursor) -> list[dict[str, Any]]:
    if cursor.description is None:
        return []
    names = [col[0] for col in cursor.description]
    return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]


def fetch_all(sql: str, params: Sequence[Any] = ()) -> list[dict[str, Any]]:
    with connection.cursor() as cursor:
        cursor.execute(sql, list(params))
        return _rows(cursor)


def fetch_one(sql: str, params: Sequence[Any] = ()) -> dict[str, Any] | None:
    rows = fetch_all(sql, params)
    return rows[0] if rows else None


def fetch_value(sql: str, params: Sequence[Any] = ()) -> Any:
    with connection.cursor() as cursor:
        cursor.execute(sql, list(params))
        row = cursor.fetchone()
        return row[0] if row else None


def execute(sql: str, params: Sequence[Any] = ()) -> int:
    """Runs a write and returns the number of rows it touched."""
    with connection.cursor() as cursor:
        cursor.execute(sql, list(params))
        return cursor.rowcount


def clean(value: Any) -> Any:
    """Legacy text columns are padded; compare and return them trimmed."""
    return value.strip() if isinstance(value, str) else value
