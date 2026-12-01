"""Optimistic concurrency (section 4.10): a detail read returns an ETag; every change sends it back in If-Match."""

import hashlib
import json
from datetime import date, datetime
from decimal import Decimal

from .errors import PreconditionFailed, PreconditionRequired


def _default(value):
    if isinstance(value, datetime | date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, bytes):
        return value.hex()
    raise TypeError(f"Cannot version a {type(value).__name__}")


def compute_etag(row: dict) -> str:
    """A version of a record's current state: a hash of its columns, so any change to any column changes it."""
    canonical = json.dumps(row, sort_keys=True, default=_default, separators=(",", ":"))
    return '"' + hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:32] + '"'


def require_if_match(request, current_etag: str) -> None:
    """428 when the client sent no version, 412 when the version it sent is not the current one."""
    sent = request.headers.get("If-Match", "").strip()
    if not sent:
        raise PreconditionRequired()
    if sent.startswith("W/"):
        sent = sent[2:]
    if sent != current_etag:
        raise PreconditionFailed()
