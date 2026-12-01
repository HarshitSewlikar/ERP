"""Test-only routes: a plain signed-in endpoint that reports the scope the session gives it."""

from django.urls import path
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core import scoping
from erp_project.urls import urlpatterns as real_urlpatterns


class ScopeEcho(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        context = scoping.session_context(request)
        return Response(
            {"profcen_cd": context.profcen_cd, "start": context.fy.start.isoformat(), "end": context.fy.end.isoformat()}
        )

    post = get


urlpatterns = [path("api/test/scope/", ScopeEcho.as_view()), *real_urlpatterns]
handler404 = "core.views.not_found"
