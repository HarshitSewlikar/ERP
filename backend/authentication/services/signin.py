"""Two-step sign-in (sections 4.4 and 6.2).

init      checks the password; returns the role, the units and the years the user may choose. No token.
finalize  checks everything again, then issues the token pair for the chosen unit and year.
"""

import uuid
from dataclasses import dataclass
from functools import lru_cache

from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.utils import timezone

from core.errors import ERPError, Forbidden, Locked, ValidationFailed
from core.fy import FinancialYear
from core.models import ProfitCentre
from users.models import User, UserAccount

from .. import tokens
from ..models import LoginEvent
from . import eligibility, events, lockout
from .events import ClientInfo

INVALID_CREDENTIALS = "Invalid username or password."
UNIT_NOT_ALLOWED = "You are not authorized for this profit center."


class InvalidCredentials(ERPError):
    status = 401
    code = "invalid_credentials"
    default_message = INVALID_CREDENTIALS


@lru_cache(maxsize=1)
def _dummy_hash() -> str:
    """Checked against for an unknown user, so the answer takes as long as for a wrong password."""
    return make_password(uuid.uuid4().hex)


def _locked_error(until) -> Locked:
    local = timezone.localtime(until)
    return Locked(
        f"This account is locked after too many failed sign-ins. Try again after {local:%H:%M}.",
        details={"locked_until": until.isoformat()},
    )


def verify_credentials(user_name: str, password: str, client: ClientInfo) -> User:
    """Raises 401 for a wrong password or an unknown user (same text), 423 when locked, 403 when inactive."""
    name = (user_name or "").strip()
    user = User.objects.select_related("role").filter(user_name=name).first()
    if user is None:
        check_password(password, _dummy_hash())
        events.record(LoginEvent.FAILURE, client, user_name=name, detail="unknown_user")
        raise InvalidCredentials()

    current = lockout.state(user.user_name)
    if current.locked:
        user.check_password(password)
        events.record(LoginEvent.FAILURE, client, user_name=user.user_name, user_id=user.id, detail="locked")
        raise _locked_error(current.locked_until)

    if not user.check_password(password):
        after = lockout.register_failure(user.user_name)
        events.record(LoginEvent.FAILURE, client, user_name=user.user_name, user_id=user.id, detail="bad_password")
        if after.locked:
            events.record(
                LoginEvent.LOCKOUT,
                client,
                user_name=user.user_name,
                user_id=user.id,
                detail="threshold_reached",
            )
            raise _locked_error(after.locked_until)
        raise InvalidCredentials()

    lockout.clear(user.user_name)
    if not user.is_active:
        events.record(LoginEvent.FAILURE, client, user_name=user.user_name, user_id=user.id, detail="inactive")
        raise Forbidden("This account is inactive. Contact your administrator.", code="account_inactive")
    return user


def must_change_password(user: User) -> bool:
    account = UserAccount.objects.filter(user_id=user.id).only("must_change_password").first()
    return bool(account and account.must_change_password)


@dataclass(frozen=True)
class InitResult:
    role_name: str
    profit_centres: list[ProfitCentre]
    financial_years: list[FinancialYear]
    must_change_password: bool


def init(user_name: str, password: str, client: ClientInfo) -> InitResult:
    user = verify_credentials(user_name, password, client)
    return InitResult(
        role_name=user.role.role_name if user.role else (user.role_name or ""),
        profit_centres=eligibility.eligible_profit_centres(user),
        financial_years=eligibility.financial_years_in_use(),
        must_change_password=must_change_password(user),
    )


@dataclass(frozen=True)
class FinalizeResult:
    access: str
    refresh: str
    session_id: str


def password_change_problems(user: User, current: str, new: str | None, confirm: str | None) -> dict:
    """Every problem with a new password at once: Django's validators, differs from the current, typed twice."""
    problems: dict[str, list[str]] = {}
    if not new:
        problems["new_password"] = ["You must choose a new password before signing in."]
    else:
        try:
            validate_password(new, user=user)
        except DjangoValidationError as exc:
            problems["new_password"] = list(exc.messages)
        if new == current:
            problems.setdefault("new_password", []).append("Choose a password different from the current one.")
    if not confirm:
        problems["confirm_password"] = ["Type the new password again."]
    elif new and confirm != new:
        problems["confirm_password"] = ["The two passwords do not match."]
    return problems


def finalize(
    user_name: str,
    password: str,
    profcen_cd: str,
    financial_year: str,
    client: ClientInfo,
    *,
    new_password: str | None = None,
    confirm_password: str | None = None,
) -> FinalizeResult:
    user = verify_credentials(user_name, password, client)
    unit = (profcen_cd or "").strip()
    year_from = (financial_year or "").strip()

    def fail(detail: str) -> None:
        events.record(
            LoginEvent.FAILURE,
            client,
            user_name=user.user_name,
            user_id=user.id,
            detail=detail,
            profcen_cd=unit,
            financial_year=year_from,
        )

    if unit not in eligibility.user_unit_codes(user):
        fail("unit_not_allowed")
        raise Forbidden(UNIT_NOT_ALLOWED, code="profit_centre_denied")

    problems: dict[str, list[str]] = {}
    if unit not in {pc.profcen_cd.strip() for pc in eligibility.eligible_profit_centres(user)}:
        problems["profcen_cd"] = ["This profit centre is not open for sign-in."]
    fy = eligibility.find_year_in_use(year_from)
    if fy is None:
        problems["financial_year"] = ["This financial year is not open for sign-in."]
    changing = must_change_password(user)
    if changing:
        problems.update(password_change_problems(user, password, new_password, confirm_password))
    if problems:
        password_problem = bool({"new_password", "confirm_password"} & problems.keys())
        fail("password_change_invalid" if password_problem else "invalid_choice")
        raise ValidationFailed(details=problems)

    sid = uuid.uuid4().hex
    now = timezone.now()
    with transaction.atomic():
        if changing:
            user.set_password(new_password)
            user.save(update_fields=["password"])
            UserAccount.objects.filter(user_id=user.id).update(
                must_change_password=False, password_changed_at=now, updated_at=now
            )
        user.last_login = now
        user.save(update_fields=["last_login"])
        pair = tokens.issue_pair(user, profcen_cd=unit, fy=fy, sid=sid)
        events.record(
            LoginEvent.SUCCESS,
            client,
            user_name=user.user_name,
            user_id=user.id,
            detail="password_changed" if changing else "",
            session_id=sid,
            profcen_cd=unit,
            financial_year=fy.claim,
        )
    return FinalizeResult(access=pair.access, refresh=pair.refresh, session_id=sid)
