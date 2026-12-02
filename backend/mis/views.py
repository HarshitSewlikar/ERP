from rest_framework.response import Response
from rest_framework.views import APIView

from core import scoping
from core.permissions import HasMenuCRUDPermission
from core.schema import documented

from .summary import summary, tab


@documented("mis")
class MisView(APIView):
    permission_classes = [HasMenuCRUDPermission]
    module_code = "mis"
    form_name = "frmMISInfo"

    def get(self, request, tab_key: str | None = None):
        context = scoping.session_context(request)
        if tab_key is None:
            return Response(summary(context.profcen_cd, context.fy))
        refresh = request.query_params.get("refresh") == "1"
        return Response(tab(context.profcen_cd, context.fy, tab_key, refresh))
