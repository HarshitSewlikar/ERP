from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.envelope import error_body
from core.schema import ERROR_SCHEMA

from . import serializers as s
from .cookies import clear_session_cookies, set_session_cookies
from .services import sessions, signin
from .services.events import ClientInfo
from .throttles import LoginAccountThrottle, LoginIPThrottle, TokenRefreshThrottle

_ERRORS = {code: ERROR_SCHEMA for code in (400, 401, 403, 423, 429)}


def _choices_body(choices: sessions.Choices) -> dict:
    return {
        "eligible_profit_centers": [
            {"profcen_cd": pc.profcen_cd.strip(), "profcen_desc": (pc.desc or "").strip()}
            for pc in choices.profit_centres
        ],
        "financial_years": [
            {"from_date": fy.from_date, "to_date": fy.to_date, "display_value": fy.claim}
            for fy in choices.financial_years
        ],
    }


def _session_response(access: str, refresh: str) -> Response:
    response = Response(
        {"access": access, "refresh_in_cookie": True, "session_timeout": settings.SESSION_TIMEOUT_SECONDS}
    )
    set_session_cookies(response, refresh)
    response["Cache-Control"] = "no-store"
    return response


class PublicSignInView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]
    throttle_classes = [LoginIPThrottle, LoginAccountThrottle]


class LoginInitView(PublicSignInView):
    @extend_schema(
        tags=["auth"],
        summary="Sign-in step 1: check the password, list units and years",
        request=s.LoginInitRequest,
        responses={200: s.LoginInitResponse, **_ERRORS},
    )
    def post(self, request):
        body = s.LoginInitRequest(data=request.data)
        body.is_valid(raise_exception=True)
        result = signin.init(
            body.validated_data["user_name"],
            body.validated_data["password"],
            ClientInfo.from_request(request),
        )
        return Response(
            {
                "available_roles": [result.role_name] if result.role_name else [],
                **_choices_body(sessions.Choices(result.profit_centres, result.financial_years)),
                "must_change_password": result.must_change_password,
            }
        )


class LoginFinalizeView(PublicSignInView):
    @extend_schema(
        tags=["auth"],
        summary="Sign-in step 2: issue the token pair for the chosen unit and year",
        request=s.LoginFinalizeRequest,
        responses={200: s.LoginFinalizeResponse, **_ERRORS},
    )
    def post(self, request):
        body = s.LoginFinalizeRequest(data=request.data)
        body.is_valid(raise_exception=True)
        data = body.validated_data
        result = signin.finalize(
            data["user_name"],
            data["password"],
            data["profcen_cd"],
            data["financial_year"],
            ClientInfo.from_request(request),
            new_password=data.get("new_password") or None,
            confirm_password=data.get("confirm_password") or None,
        )
        return _session_response(result.access, result.refresh)


class TokenRefreshView(APIView):
    """The refresh cookie plus X-CSRF-Token (double submit). Rotates: the presented refresh token is blacklisted."""

    authentication_classes: list = []
    permission_classes = [AllowAny]
    throttle_classes = [TokenRefreshThrottle]

    @extend_schema(
        tags=["auth"],
        summary="New access token from the refresh cookie (needs X-CSRF-Token)",
        request=None,
        responses={200: s.LoginFinalizeResponse, **_ERRORS},
    )
    def post(self, request):
        sessions.check_csrf(request)
        try:
            pair = sessions.refresh(request.COOKIES.get(settings.REFRESH_COOKIE_NAME, ""))
        except sessions.SessionEnded as exc:
            response = Response(error_body(exc.code, exc.message, exc.details), status=exc.status)
            clear_session_cookies(response)
            return response
        return _session_response(pair.access, pair.refresh)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    session_scope_exempt = True

    @extend_schema(tags=["auth"], summary="End the session", request=None, responses={204: None, **_ERRORS})
    def post(self, request):
        sessions.logout(
            request.user,
            request.auth,
            request.COOKIES.get(settings.REFRESH_COOKIE_NAME, ""),
            ClientInfo.from_request(request),
        )
        response = Response(status=204)
        clear_session_cookies(response)
        return response


class SwitchContextView(APIView):
    """GET lists the units and years again; POST issues a new pair for the same session (section 4.4)."""

    permission_classes = [IsAuthenticated]
    session_scope_exempt = True

    @extend_schema(
        tags=["auth"],
        summary="The units and years this session may switch to",
        responses={200: s.SwitchContextChoices, **_ERRORS},
    )
    def get(self, request):
        return Response(
            {
                "current": {
                    "profcen_cd": str(request.auth.get("profcen_cd") or ""),
                    "financial_year": str(request.auth.get("financial_year") or ""),
                },
                **_choices_body(sessions.choices(request.user)),
            }
        )

    @extend_schema(
        tags=["auth"],
        summary="Switch unit and/or year without signing in again",
        request=s.SwitchContextRequest,
        responses={200: s.LoginFinalizeResponse, **_ERRORS},
    )
    def post(self, request):
        body = s.SwitchContextRequest(data=request.data)
        body.is_valid(raise_exception=True)
        pair = sessions.switch(
            request.user,
            request.auth,
            body.validated_data["profcen_cd"],
            body.validated_data["financial_year"],
            request.COOKIES.get(settings.REFRESH_COOKIE_NAME, ""),
            ClientInfo.from_request(request),
        )
        return _session_response(pair.access, pair.refresh)
