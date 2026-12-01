"""Admin policies from erp_admin_policy, with the statement's defaults when a key is absent (section 4.4)."""

import logging

from .models import AdminPolicy

log = logging.getLogger(__name__)

LOCKOUT_THRESHOLD = "password.lockout_threshold"
LOCKOUT_MINUTES = "password.lockout_minutes"

DEFAULTS = {
    LOCKOUT_THRESHOLD: 10,
    LOCKOUT_MINUTES: 15,
}


def policy_int(key: str) -> int:
    """The policy's value as a positive integer; the default when the key is absent or not a positive number."""
    default = DEFAULTS[key]
    row = AdminPolicy.objects.filter(key=key).only("value").first()
    if row is None:
        return default
    try:
        value = int(str(row.value).strip())
    except ValueError:
        log.warning("Policy %s has a non-numeric value %r; using %s", key, row.value, default)
        return default
    if value < 1:
        log.warning("Policy %s must be at least 1, found %s; using %s", key, value, default)
        return default
    return value
