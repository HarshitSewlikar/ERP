from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.throttles import PasswordChangeThrottle
from core import scoping
from core.schema import ERROR_SCHEMA

from . import navigation, rights, services
from . import serializers as s

_ERRORS = {code: ERROR_SCHEMA for code in (400, 401, 403, 429)}


class MeView(APIView):
    @extend_schema(
        tags=["users"],
        summary="Who I am: identity, flags, session, company block, capabilities",
        responses={200: s.Me, **_ERRORS},
    )
    def get(self, request):
        return Response(services.me(request.user, scoping.session_context(request)))


class MyRightsView(APIView):
    @extend_schema(
        tags=["users"],
        summary="My eight flags per menu and per form in the session unit",
        responses={200: s.MyRights, **_ERRORS},
    )
    def get(self, request):
        return Response(services.my_rights(request.user, scoping.session_profcen(request)))


class ChangePasswordView(APIView):
    throttle_classes = [PasswordChangeThrottle]

    @extend_schema(
        tags=["users"],
        summary="Change my own password",
        request=s.ChangePasswordRequest,
        responses={204: None, **_ERRORS},
    )
    def post(self, request):
        body = s.ChangePasswordRequest(data=request.data)
        body.is_valid(raise_exception=True)
        data = body.validated_data
        services.change_password(request.user, data["current_password"], data["new_password"], data["confirm_password"])
        return Response(status=204)


class ModuleCatalogueView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["users"], summary="Every module, name and route only", responses={200: s.ModuleTile(many=True)}
    )
    def get(self, request):
        return Response(navigation.catalogue())


class MyModulesView(APIView):
    @extend_schema(
        tags=["users"],
        summary="The modules I can open in this session",
        responses={200: s.ModuleTile(many=True), **_ERRORS},
    )
    def get(self, request):
        return Response(navigation.my_modules(request.user, scoping.session_profcen(request)))


class MenuTreeView(APIView):
    @extend_schema(
        tags=["users"],
        summary="One module's menu tree with the eight rights",
        responses={200: s.MenuTree, **_ERRORS},
    )
    def get(self, request):
        module = request.query_params.get("module", "")
        return Response(navigation.menu_tree(request.user, scoping.session_profcen(request), module))


class EpochsView(APIView):
    @extend_schema(tags=["users"], summary="The menu and rights version", responses={200: s.Epochs, **_ERRORS})
    def get(self, request):
        scoping.session_profcen(request)
        return Response({"menus": rights.rights_epoch()})
