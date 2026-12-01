"""Every sign-in outcome is a row in erp_user_login_event (section 4.4, 6.2 rule 5)."""

from dataclasses import dataclass

from core.request_context import current_request_id

from ..models import LoginEvent


@dataclass(frozen=True)
class ClientInfo:
    ip: str
    user_agent: str

    @classmethod
    def from_request(cls, request) -> "ClientInfo":
        return cls(
            ip=(request.META.get("REMOTE_ADDR") or "")[:45],
            user_agent=(request.META.get("HTTP_USER_AGENT") or "")[:300],
        )


def record(
    event: str,
    client: ClientInfo,
    *,
    user_name: str,
    user_id: int | None = None,
    detail: str = "",
    session_id: str = "",
    profcen_cd: str = "",
    financial_year: str = "",
) -> LoginEvent:
    return LoginEvent.objects.create(
        event=event,
        user_id=user_id,
        user_name=(user_name or "")[:150],
        detail=detail[:40],
        ip=client.ip,
        user_agent=client.user_agent,
        session_id=session_id[:32],
        profcen_cd=(profcen_cd or "")[:10],
        financial_year=(financial_year or "")[:30],
        request_id=current_request_id()[:64],
    )
