"""Every admin write records who, when, what and why (section 6.6)."""

import hashlib
import json

from django.db import transaction
from django.utils import timezone

from core.errors import ValidationFailed
from core.request_context import current_request_id
from users.rights import bump_rights_version

from .models import AdminAudit


def require_reason(reason: str) -> str:
    text = (reason or "").strip()
    if len(text) < 3:
        raise ValidationFailed(details={"reason": ["Give a reason of at least 3 characters."]})
    return text


def _json(value) -> str | None:
    if value is None:
        return None
    return json.dumps(value, default=str, sort_keys=True)


def record(
    request,
    *,
    capability: str,
    action: str,
    target_type: str,
    target_id: str,
    target_label: str,
    reason: str,
    before=None,
    after=None,
) -> None:
    """Append one audit row and bump the menu/rights version so the shell reloads."""
    text = require_reason(reason)
    user = request.user
    payload = {
        "action": action,
        "actor_name": user.user_name,
        "after": after,
        "before": before,
        "capability": capability,
        "reason": text,
        "target_id": str(target_id),
        "target_type": target_type,
    }
    with transaction.atomic():
        last = AdminAudit.objects.select_for_update().order_by("-id").first()
        prev = last.row_hash if last else ""
        digest = hashlib.sha256((prev + json.dumps(payload, default=str, sort_keys=True)).encode()).hexdigest()
        AdminAudit.objects.create(
            at=timezone.now(),
            actor_id=user.id,
            actor_name=user.user_name,
            capability=capability,
            action=action,
            target_type=target_type,
            target_id=str(target_id)[:150],
            target_label=target_label[:200],
            before=_json(before),
            after=_json(after),
            changes=_json({"before": before, "after": after}),
            reason=text,
            request_id=getattr(request, "request_id", "") or current_request_id(),
            ip=(request.META.get("REMOTE_ADDR") or "")[:45],
            method=request.method[:10],
            path=request.path[:300],
            profcen_cd=str((request.auth or {}).get("profcen_cd") or "")[:10],
            prev_hash=prev,
            row_hash=digest,
        )
    bump_rights_version()
