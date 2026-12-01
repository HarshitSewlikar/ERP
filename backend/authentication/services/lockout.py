"""Account lockout (section 4.4, 6.2 rule 6): N failed passwords lock the account for M minutes.

N and M come from erp_admin_policy (defaults 10 and 15). The count lives in erp_login_lockout.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone

from core import policies

from ..models import LoginLockout


@dataclass(frozen=True)
class LockState:
    locked: bool
    locked_until: datetime | None


def state(user_name: str, now: datetime | None = None) -> LockState:
    now = now or timezone.now()
    row = LoginLockout.objects.filter(user_name=user_name).first()
    if row and row.locked_until and row.locked_until > now:
        return LockState(True, row.locked_until)
    return LockState(False, None)


def register_failure(user_name: str, now: datetime | None = None) -> LockState:
    """Counts one failed password. Returns the state after it: locked when this failure reached the threshold."""
    now = now or timezone.now()
    threshold = policies.policy_int(policies.LOCKOUT_THRESHOLD)
    minutes = policies.policy_int(policies.LOCKOUT_MINUTES)
    for _attempt in range(2):
        try:
            with transaction.atomic():
                row = LoginLockout.objects.select_for_update().filter(user_name=user_name).first()
                if row is None:
                    row = LoginLockout(user_name=user_name, failures=0)
                    is_new = True
                else:
                    is_new = False
                    if row.locked_until and row.locked_until <= now:
                        row.failures = 0
                        row.locked_until = None
                row.failures += 1
                row.last_failure_at = now
                row.updated_at = now
                if row.failures >= threshold:
                    row.locked_until = now + timedelta(minutes=minutes)
                row.save(force_insert=is_new)
                return LockState(row.locked_until is not None and row.locked_until > now, row.locked_until)
        except IntegrityError:
            continue  # another request created the row first; count again on it
    raise RuntimeError("Could not record the failed sign-in")


def clear(user_name: str, now: datetime | None = None) -> None:
    """A correct password clears the count (6.2 acceptance: 'a success clears it')."""
    LoginLockout.objects.filter(user_name=user_name).exclude(failures=0, locked_until=None).update(
        failures=0, locked_until=None, updated_at=now or timezone.now()
    )
