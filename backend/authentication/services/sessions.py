"""A session after sign-in (section 4.4): refresh, logout and switch. A session is the `sid` its tokens carry.

Revocation (decision D5): a logout writes an erp_user_login_event row for the sid; any token of that sid is then
refused at once, by the authentication class and by refresh.
"""

import hmac
from dataclasses import dataclass

from django.conf import settings
from django.db import transaction
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from core.errors import ERPError, Forbidden, ValidationFailed
from core.fy import FinancialYear, InvalidFinancialYear, parse_claim
from users.models import User

from .. import tokens
from ..models import LoginEvent
from . import eligibility, events
from .events import ClientInfo
from .signin import UNIT_NOT_ALLOWED

ENDING_EVENTS = (LoginEvent.LOGOUT,)


class SessionEnded(ERPError):
    status = 401
    code = "session_ended"
    default_message = "Your session has ended. Please sign in again."


class ContextClosed(SessionEnded):
    code = "session_context_closed"
    default_message = "Your profit centre or financial year is no longer open. Please sign in again."


class CsrfFailed(ERPError):
    status = 403
    code = "csrf_failed"
    default_message = "The request did not carry the session's CSRF token. Reload the page and try again."


@dataclass(frozen=True)
class Choices:
    profit_centres: list
    financial_years: list[FinancialYear]


def is_revoked(sid: str) -> bool:
    return LoginEvent.objects.filter(session_id=sid, event__in=ENDING_EVENTS).exists()


def check_csrf(request) -> None:
    """Double submit: the X-CSRF-Token header must equal the erp_csrf cookie (section 4.4)."""
    cookie = request.COOKIES.get(settings.CSRF_COOKIE_NAME_ERP, "")
    header = request.META.get(settings.CSRF_HEADER_NAME_ERP, "")
    if not cookie or not header or not hmac.compare_digest(cookie.encode(), header.encode()):
        raise CsrfFailed()


def _refresh_token(raw: str) -> tokens.SessionRefreshToken:
    """Signature, expiry, issuer, audience and the blacklist are checked here."""
    if not raw:
        raise SessionEnded("You are not signed in.")
    try:
        return tokens.SessionRefreshToken(raw)
    except TokenError as exc:
        raise SessionEnded() from exc


def _consume(token: tokens.SessionRefreshToken) -> None:
    """Blacklists the refresh token exactly once; a second use of the same token, even concurrent, fails."""
    outstanding = OutstandingToken.objects.select_for_update().filter(jti=token[api_settings.JTI_CLAIM]).first()
    if outstanding is None:
        raise SessionEnded()
    _, created = BlacklistedToken.objects.get_or_create(token=outstanding)
    if not created:
        raise SessionEnded()


def _open_context(user: User, unit: str, year_claim: str) -> tuple[str, FinancialYear]:
    """The session's unit and year, provided both are still open to this user."""
    try:
        fy = parse_claim(year_claim)
    except InvalidFinancialYear as exc:
        raise ContextClosed() from exc
    open_units = {pc.profcen_cd.strip() for pc in eligibility.eligible_profit_centres(user)}
    if unit not in open_units or eligibility.find_year_in_use(fy.from_date) is None:
        raise ContextClosed()
    return unit, fy


def refresh(raw: str) -> tokens.TokenPair:
    """A new pair for the same session; the presented refresh token is blacklisted (rotation)."""
    token = _refresh_token(raw)
    sid = str(token.get("sid") or "")
    if not sid or is_revoked(sid):
        raise SessionEnded()
    user = User.objects.select_related("role").filter(pk=token.get(api_settings.USER_ID_CLAIM)).first()
    if user is None or not user.is_active:
        raise SessionEnded()
    unit, fy = _open_context(user, str(token.get("profcen_cd") or "").strip(), str(token.get("financial_year") or ""))
    with transaction.atomic():
        _consume(token)
        return tokens.issue_pair(user, profcen_cd=unit, fy=fy, sid=sid)


def _blacklist_quietly(raw: str, sid: str) -> None:
    """Blacklists the cookie's refresh token when it belongs to this session; an expired one needs nothing."""
    if not raw:
        return
    try:
        token = tokens.SessionRefreshToken(raw)
    except TokenError:
        return
    if token.get("sid") == sid:
        token.blacklist()


def logout(user: User, claims, raw_refresh: str, client: ClientInfo) -> None:
    sid = str(claims.get("sid") or "")
    with transaction.atomic():
        _blacklist_quietly(raw_refresh, sid)
        events.record(
            LoginEvent.LOGOUT,
            client,
            user_name=user.user_name,
            user_id=user.id,
            session_id=sid,
            profcen_cd=str(claims.get("profcen_cd") or ""),
            financial_year=str(claims.get("financial_year") or ""),
        )


def choices(user: User) -> Choices:
    return Choices(eligibility.eligible_profit_centres(user), eligibility.financial_years_in_use())


def switch(
    user: User, claims, profcen_cd: str, financial_year: str, raw_refresh: str, client: ClientInfo
) -> tokens.TokenPair:
    """A new pair for another unit and/or year with the same sid; the user does not sign in again (4.4)."""
    sid = str(claims.get("sid") or "")
    unit = (profcen_cd or "").strip()
    year_from = (financial_year or "").strip()
    previous = f"from {claims.get('profcen_cd', '')} {claims.get('financial_year', '')}"

    def fail(detail: str) -> None:
        events.record(
            LoginEvent.FAILURE,
            client,
            user_name=user.user_name,
            user_id=user.id,
            detail=detail,
            session_id=sid,
            profcen_cd=unit,
            financial_year=year_from,
        )

    if unit not in eligibility.user_unit_codes(user):
        fail("switch_unit_not_allowed")
        raise Forbidden(UNIT_NOT_ALLOWED, code="profit_centre_denied")
    problems: dict[str, list[str]] = {}
    if unit not in {pc.profcen_cd.strip() for pc in eligibility.eligible_profit_centres(user)}:
        problems["profcen_cd"] = ["This profit centre is not open."]
    fy = eligibility.find_year_in_use(year_from)
    if fy is None:
        problems["financial_year"] = ["This financial year is not open."]
    if problems:
        fail("switch_invalid_choice")
        raise ValidationFailed(details=problems)

    with transaction.atomic():
        _blacklist_quietly(raw_refresh, sid)
        pair = tokens.issue_pair(user, profcen_cd=unit, fy=fy, sid=sid)
        events.record(
            LoginEvent.SWITCH,
            client,
            user_name=user.user_name,
            user_id=user.id,
            detail=previous,
            session_id=sid,
            profcen_cd=unit,
            financial_year=fy.claim,
        )
    return pair
